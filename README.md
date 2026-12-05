# Vålerenga U9 – forsøksintegrasjon
1. Opprett offentlig repository `vaalerenga-u9` på GitHub.
2. Pakk ut ZIP og legg sync.py og .github/workflows/calendar.yml i repositoryets rot (behold mappestrukturen). Bruk git eller opprett workflow-filen med hele stien i GitHub.
3. Settings → Pages → Source → GitHub Actions.
4. Actions → U9 kalender → Run workflow.
5. Kontroller loggen og sammenlign kalenderen med Sportello før deling.
6. Abonner på https://gauteboris.github.io/vaalerenga-u9/kalender.ics i Apple Kalender.

Dette er en uprøvd integrasjon. Sportello har ikke gitt lesbare kalenderdata i utviklingsmiljøet. Scriptet forsøker eldre FullCalendar-grensesnitt og eksplisitt lagfiltrerte JSON-svar med start/end/title. Hvis dette ikke fungerer, må avlesningen tilpasses. Tomt resultat stopper publisering for å beskytte eksisterende kalender. Scriptet forsøker inneværende måned og seks måneder fremover. GitHub kan forsinke kjøringer og Apple styrer oppdateringsfrekvensen. Offentlig Pages betyr offentlig kalender. GitHub kan deaktivere planlagte kjøringer etter 60 dager uten repositoryaktivitet.
