# Väderapp i NextJS

En väderapp skapad i **NextJS** och med **Typescript**. Målet är att hämta väderdata från ett externt api, sedan ge förslag på vilka ytterkläder som är lämpliga för dagen.
Detta projekt är skapat i utbildningssyfte för att fördjupa mig i NextJS, TypeScript, Python, Machine Learning och DevSec.

## Innehållsförteckning

- 📖 [Om projektet](#om-projektet)
- ✨ [Funktioner](#funktioner)
- 💡 [Kommande funktioner](#kommande-funktioner)
- 🛠️ [Teknologier](#teknologier)
- ⚙️ [Installation](#installation)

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

3. Bygg och starta tjänsterna:

   ```sh
   docker compose up --build
   ```

   Öppna <http://localhost:3000>. Next.js körs i utvecklingsläge; Flask-API:t
   finns lokalt på port 8080. Avsluta med `Ctrl+C` eller kör
   `docker compose down`.

### Kommentarer på delade kläder

Familjemedlemmar kan läsa och lägga till kommentarer på delade plagg från Inställningar. Kommentarer är vanlig text, begränsade till 500 tecken. Författaren kan redigera och ta bort sina egna kommentarer och familjens ägare kan ta bort alla kommentarer.

## Loggning

Applikationen skriver strukturerade loggar till stdout/stderr. Loggarna
innehåller händelsetyp, status och tidsåtgång. Applikationens strukturerade
loggar ska inte innehålla lösenord, tokens, cookies eller request bodies.

Se [incident- och logghanteringsplanen](SECURITY-INCIDENT-PLAN.md) för
incidentnivåer, eskalering, loggåtkomst och retention.
