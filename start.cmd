@echo off
rem Pokrece sve od nule. Koristi se iz foldera projekta: start.cmd
if not exist .env (
  echo Nema .env fajla. Pokreni: copy .env.example .env i upisi OCM kljuc.
  exit /b 1
)
docker compose up -d --wait || exit /b 1
call bin\npm install || exit /b 1
call bin\npm run deploy || exit /b 1
call bin\npm run invoke -- syncChargers || exit /b 1
call bin\npm run upload || exit /b 1