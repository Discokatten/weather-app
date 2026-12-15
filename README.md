# Väderapp i NextJS

En väderapp skapad i **NextJS** och med **Typescript**. Målet är att hämta väderdata från ett externt api, sedan ge förslag på vilka ytterkläder som är lämpliga för dagen.
Detta projekt är skapat i utbildningssyfte för att fördjupa mig i NextJS, TypeScript, Python, Machine Learning och DevSec.

## Innehållsförteckning

- 📖 [Om projektet](#om-projektet)
- ✨ [Funktioner](#funktioner)
- 💡 [Kommande funktioner](#kommande-funktioner)
- 🛠️ [Teknologier](#teknologier)
- ⚙️ [Installation](#installation)
- ⚙️ [API-testning](#api-testning)

---

## 📖 Om projektet

Detta är ett projekt där målet var att bygga upp en minimalistisk väderapp för att få förslag på vilka ytterkläder som passar bäst under dagen.
Sidan hämtar väderdata från ett externt api.
Med hjälp av väderdatan och ett poängsystem för att kategorisera kläderna så ska sidan föreslå vilka kläder som är lämpliga för dagen, baserat på temperatur och förväntad nederbörd.

Syftet är att träna på att

- Hämta data från api
- Sätta upp hämta data från lokal json-fil
- Bryta ner krav och sprintplanera

Projektet är tänkt att byggas ut med mer funktionalitet.

---

## ✨ Funktioner

- [x] Dashboard med paralella routes
- [x] En **väder-widget** med animation som visar **vädret** i Stockholm **just nu**
- [x] En mer detaljerad överblick över vädret, som vind och luftfuktighet
- [x] Överblick över hur resterande dagen ser ut, med 3h intervall
- [x] Vädret för **kommande vecka**
- [x] **Förslag på kläder** från en lokal json-fil baserat på väderdatan
- [x] Poängsystem för att kategorisera kläder efter värme
- [x] Logik för att avgöra vad som räknas som nederbörd
- [x] Detaljerad information kring nederbörd samt en animation för övergripande väder under dagen.

### 💡 Kommande funktioner:

- [] Möjlighet att ändra location
- [x] Lägga till egna kläder
- [x] Lägga till storlek på kläderna
- [x] Detaljsida för att editera klädesplagg eller se mer information
- [x] Kommentera familjens delade kläder

---

## 🛠️ Teknologier

- [Next.js 16 App Router](https://nextjs.org/)
- [Python](https://www.python.org/)
- [Flask](https://flask.palletsprojects.com/en/stable/)
- [Scikit](https://scikit-learn.org/)
- [Supabase](https://supabase.com/docs)
- [TypeScript](https://www.typescriptlang.org/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Wave](https://wave.webaim.org/)
- [OpenMeteo](https://open-meteo.com/)
- [Meteocons](https://bas.dev/work/meteocons)
- [Lucide](https://lucide.dev/)

---

## ⚙️ Installation

### Lokal utveckling med Docker Compose

Förutsättningar: Docker Desktop med Docker Compose och ett Supabase-projekt.

1. Klona projektet och gå till projektmappen:

   ```sh
   git clone https://github.com/Discokatten/weather-app.git
   cd weather-app
   ```

2. Skapa `.env` i projektroten:

   ```dotenv
   NEXT_PUBLIC_SUPABASE_URL=https://<project-ref>.supabase.co
   NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=<supabase-publishable-key>
   CORS_ORIGINS=http://localhost:3000
   ```

3. I Supabase Dashboard, lägg till `http://localhost:3000/auth/callback` bland
   tillåtna redirect-URL:er för Auth.

4. Kör SQL-migreringarna i `supabase/migrations/` i tidsstämpelordning. De
   behöver köras mot Supabase-projektet innan familjeinbjudningar och
   inmatningsbegränsningarna används. Projektet innehåller ännu inte en
   fullständig grundmigration för alla tabeller; en ny Supabase-databas måste
   först få appens grundschema (`families`, `family_members`, `profile`,
   `clothing` och `clothing_comments`).

5. Bygg och starta tjänsterna:

   ```sh
   docker compose up --build
   ```

   Öppna <http://localhost:3000>. Next.js körs i utvecklingsläge; Flask-API:t
   finns lokalt på port 8080. Avsluta med `Ctrl+C` eller kör
   `docker compose down`.

Compose skickar Supabase-URL:en och publishable keyn till båda tjänsterna.
Next.js använder `http://server:8080` för Flask inne i Compose-nätverket.
Backendens Flask-API använder den inloggade användarens token så att Supabase
RLS-policies gäller.

### Lokal utveckling utan Docker

Använd Node.js 24 för att matcha frontendens CI. Backendens Docker-image kör
Python 3.12; Python-testernas CI kör 3.14. Skapa samma `.env` som ovan i
projektroten, installera beroenden och starta tjänsterna från projektroten:

```sh
npm ci
python -m venv .venv
```

Aktivera sedan miljön:

```sh
# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

Installera Python-paketen och starta backend och frontend i separata terminaler:

```sh
python -m pip install -r requirements.txt
python src/server/server.py
```

```sh
npm run dev
```

I Next.js utvecklingsläge används `http://localhost:8080` som standard för
`API_URL`. För andra miljöer måste `API_URL` anges uttryckligen.

### Produktion

`docker compose up` är konfigurerat för lokal utveckling och startar Next.js
med `next dev`; använd det inte som produktionsdeployment. Appens Dockerfile
har en separat produktions-`runner`-target och Flask-bilden körs med Gunicorn.
Driftsätt backend på en adress som frontend kan nå och sätt `API_URL` samt
Supabase-variablerna i plattformens miljökonfiguration. `NEXT_PUBLIC_*`
värden används även i klientkod och måste därför finnas när Next.js byggs;
bygg om appen om de ändras. `API_URL` är serverkonfiguration. När frontend
körs på Vercel kräver appen att `API_URL` använder HTTPS.

Lägg även till produktionssidans `/auth/callback`-URL i Supabase Auth redirect
allowlist och ange `CORS_ORIGINS` som de exakta frontend-origin-värdena. Använd
inte wildcard. Compose-hälsokontroller är endast lokala kontroller, inte
produktionsövervakning.

### Tester och kontroller

```sh
npx vitest run
npm run lint
npx tsc --noEmit
python -m pytest
```

Python-testberoenden finns i rotens `requirements.txt`. Backendens
`src/server/requirements.txt` används av servercontainern.

### Kommentarer på delade kläder

Familjemedlemmar kan läsa och lägga till kommentarer på delade plagg från Inställningar. Kommentarer är vanlig text, begränsade till 500 tecken. Författaren kan redigera och ta bort sina egna kommentarer och familjens ägare kan ta bort alla kommentarer.

## Loggning

Applikationen skriver strukturerade loggar till stdout/stderr. Loggarna
innehåller händelsetyp, status och tidsåtgång. Applikationens strukturerade
loggar ska inte innehålla lösenord, tokens, cookies eller request bodies.
Observera att Next.js- och driftplattformars accessloggar kan innehålla
request-URL:er och query-parametrar. Inbjudningstoken finns i inbjudnings-URL:en;
begränsa därför åtkomst till sådana loggar, konfigurera redigering av känsliga
parametrar där det stöds och återkalla/regenerera en inbjudan om dess token
loggats.

Se [incident- och logghanteringsplanen](SECURITY-INCIDENT-PLAN.md) för
incidentnivåer, eskalering, loggåtkomst och retention.

## API-testning

Importera `src/tests/weather.postman_collection.json` i Postman för att testa
endpoints.

## 👩‍💻 Anvädning

Enkel dashboard där vänstra sidan visar väderinformation och högra sidan visar information om föreslagna kläder.
Meny för att se alla kläder samt lägga till nya
