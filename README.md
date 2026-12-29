# EV punjači u Srbiji

Web aplikacija koja na mapi prikazuje punjače za električna vozila u Srbiji, sa podacima sa
[Open Charge Map](https://openchargemap.org). Radi lokalno, na emulatoru MiniStack.

## Arhitektura
- `syncChargers` (Lambda): na svakih 5 minuta preuzima punjače i upisuje ih u DynamoDB.
- `getChargers` (Lambda): `GET /chargers?town=...` vraća punjače za grad.
- `planRoute` (Lambda): `GET /route?from=...&to=...` vraća put i punjače do 5 km od njega.
- Web stranica u S3 bucket-u.

## Pokretanje (Windows, cmd)
Potrebni su Docker Desktop, Chrome ili Firefox, internet i OCM API ključ.

1. Pokrenuti Docker Desktop.
2. `copy .env.example .env` i upisati svoj OCM API ključ.
3. Iz foldera projekta pokrenuti `start.cmd` (u PowerShell-u `.\start.cmd`).
4. Otvoriti adresu koju skripta ispiše na kraju.

Gašenje: `docker compose down`. Posle toga ponovo pokrenuti `start.cmd`.

## Proširenja
- Punjači duž rute između dva grada (ruta se dobija od servisa OSRM).
- Grupisanje markera (Leaflet.markercluster).

## Ograničenja
- Udaljenost punjača od puta meri se vazdušnom linijom.
- Za rutu se mogu izabrati samo gradovi u kojima postoji punjač.