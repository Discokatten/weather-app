# Incident- och logghanteringsplan

## Ägarskap och kontaktvägar

- Utse en incidentansvarig
- Förvara kontaktvägar till leverantörer i teamets åtkomstskyddade dokumentation
- Incidentansvarig har hand om tidslinje, allvarlighetsbedömning och kommunikation
- Teknikansvarig begränsar påverkan, åtgärdar och verifierar

## Bevaka och logga

Bevaka tillgänglighet, felprocent, autentiseringsfel, nekad åtkomst,
deployar och relevanta säkerhetsnotiser.
Lokala Compose hälsokontroller kontrollerar att respektive process svarar
Flask har `/healthz`
Next.js har `/health`

Logga endast nödvändiga tekniska uppgifter: tid, tjänst, händelsetyp,
HTTP-metod/status, begränsad resurs och varaktighet. Logga aldrig lösenord,
access-/refresh-token, cookies, API-nycklar, request bodies eller känsliga uppgifter. Begränsa loggåtkomst till personer som behöver den

Ip-adresser och konton är personuppgifter som behöver behandlas därefter. Spara ingenting utöver det nödvändiga. Sätt log-retention till kortast möjliga tid för att hinna utföra felsökning och incidenthantering

## Allvarlighetsnivåer

Kritisk
Pågående intrång, exponerad produktionsnyckel eller kapat administratörskonto.

Agera direkt, återkalla nycklar/sessioner och isolera berörd tjänst för att stoppa skada.

Hög  
 Bekräftad obehörig åtkomst eller allvarlig sårbarhet i en funktion
Agera direkt. Begränsa åtkomst och kontrollera om data påverkats.

Måttlig
Avgränsade återkommande fel eller misstänkt aktivitet
Undersök snabbt, bevaka och åtgärda.

Låg
Enstaka misslyckad inloggning eller scanning utan tecken på påverkan Dokumentera om det behövs. Eskalera vid mönster eller ökad volym.

## Incidentflöde

1. Registrera upptäcktstid, rapportör, berörda tjänster och observerade fakta.
2. Utse incidentansvarig och bedöm påverkan på konton, data och tillgänglighet.
3. Begränsa skadan med minsta effektiva åtgärd: återkalla credentials,
   spärra sessioner, inaktivera berörd endpoint eller rulla tillbaka deploy.
   Stäng ned en tjänst om pågående exponering inte kan stoppas på annat sätt.
4. Bevara relevanta loggar och tidslinje säkert innan retention eller rotation
   gör att underlaget försvinner.
5. Patcha eller konfigurera om, granska behörigheter/RLS och verifiera åtgärden
   innan tjänsten återöppnas.
6. Dokumentera beslut, omfattning, kommunikation och förebyggande åtgärder.

## Anmälan och kommunikation

Bedöm varje personuppgiftsincident enligt GDPR. Kontakta Integritetsskyddsmyndigheten inom 72 timmar från rapporterad incident.
Dokumentera bedömningen samt åtgärder.

Överväg polisanmälan vid misstanke om brott

## Övervakningens nuvarande begränsningar

- Compose-hälsokontroller gäller lokal utveckling och är inte produktionslarm.
- Client-loggendpointens 60/minut-gräns är processlokal och kan kringgås genom
  flera serverless-instanser. Den är en grundläggande skyddsåtgärd, inte en
  distribuerad rate limiter.
- Automatiska larm, leverantörsretention och produktionsåtkomst
  konfigureras och verifieras hos respektive driftleverantör.
- Tills automatiska larm är konfigurerade ska ansvarig kontrollera relevanta
  driftloggar efter varje produktionsdeploy och minst en gång per vecka.
