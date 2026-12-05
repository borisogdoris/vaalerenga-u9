import json, re, hashlib
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
from playwright.sync_api import sync_playwright
from icalendar import Calendar, Event
URL='https://kalender.sportello.no/booking/53?calview=listMonth&team=40009'
TZ=ZoneInfo('Europe/Oslo')

def parse(s):
    d=datetime.fromisoformat(str(s).replace('Z','+00:00'))
    return d.replace(tzinfo=TZ) if d.tzinfo is None else d.astimezone(TZ)

def walk(x):
    if isinstance(x,list):
        for v in x: yield from walk(v)
    elif isinstance(x,dict):
        if 'start' in x and 'end' in x and 'title' in x: yield x
        else:
            for v in x.values(): yield from walk(v)

all_events={}
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(timezone_id='Europe/Oslo',locale='nb-NO')
    responses=[]
    def capture(r):
        try:
            if r.request.resource_type in ('xhr','fetch'):
                responses.append((r.url,r.json()))
        except Exception: pass
    page.on('response',capture)
    page.goto(URL,wait_until='domcontentloaded',timeout=60000)
    page.wait_for_timeout(7000)
    for month in range(7):
        # Prefer the visible calendar's own event objects, already filtered by its UI.
        events=page.evaluate('''() => { const out=[]; if(window.jQuery) { document.querySelectorAll('.fc').forEach(el=>{try {const e=window.jQuery(el).fullCalendar('clientEvents'); if(Array.isArray(e)) out.push(...e.map(v=>({id:v.id,title:v.title,start:v.start?.format(),end:v.end?.format(),location:v.location,description:v.description})));}catch(e){} }); } return out; }''')
        # Only accept network responses explicitly scoped to the requested team.
        if not events:
            for url,data in responses:
                if re.search(r'(?:[?&](?:team|teamId|team_id)=40009(?:&|$)|/teams?/40009(?:/|$))',url,re.I):
                    events.extend(walk(data))
        for e in events:
            if not e.get('start') or not e.get('end'): continue
            try: start,end=parse(e['start']),parse(e['end'])
            except (ValueError,TypeError): continue
            if end<=start: continue
            title=str(e.get('title') or 'U9 istid')
            key=str(e.get('id') or hashlib.sha256(f'{start}|{end}|{title}'.encode()).hexdigest())
            all_events[key]=(start,end,title,e)
        if month==6: break
        nxt=page.locator('.fc-next-button').first
        if not nxt.count() or not nxt.is_visible(): raise RuntimeError('Fant ikke neste måned i Sportello')
        responses.clear(); nxt.click(); page.wait_for_timeout(3500)
    browser.close()
if not all_events: raise RuntimeError('Ingen verifiserbare U9-oppføringer. Eksisterende kalender beholdes. Sportello-integrasjonen må undersøkes.')
cal=Calendar(); cal.add('prodid','-//Vaalerenga U9//Sportello sync//NO'); cal.add('version','2.0'); cal.add('x-wr-calname','Vålerenga Hockey U9'); cal.add('x-wr-timezone','Europe/Oslo')
for key,(start,end,title,e) in sorted(all_events.items(),key=lambda x:x[1][0]):
    ev=Event(); ev.add('uid',key+'@vaalerenga-u9'); ev.add('summary',title); ev.add('dtstart',start.astimezone(ZoneInfo('UTC'))); ev.add('dtend',end.astimezone(ZoneInfo('UTC'))); ev.add('dtstamp',datetime.now(ZoneInfo('UTC'))); ev.add('url',URL)
    for field in ('location','description'):
        if e.get(field): ev.add(field,str(e[field]))
    cal.add_component(ev)
Path('public').mkdir(exist_ok=True); Path('public/kalender.ics').write_bytes(cal.to_ical())
print(f'Publiserer {len(all_events)} oppføringer')
