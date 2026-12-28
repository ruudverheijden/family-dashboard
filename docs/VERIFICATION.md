# Verificatie 0.1.0

## Privacy en Docker-distributie — 31 oktober 2026

Zie [PRIVACY_AUDIT.md](PRIVACY_AUDIT.md) voor scope, bevindingen en beperkingen.

- Geautomatiseerde bron-/geschiedenisscan: 82 oorspronkelijke gevolgde bestanden en
  384 historische bestandsblobs; geen aangetroffen echte credentials of eigen privéinhoud.
  Git-auteursmetadata bevat wel een persoonlijke naam en e-mailadres.
- Werkelijke Docker-build en inspectie van alle lagen vonden lokale bytecode met
  gebruikers-/werkpaden. Na recursieve `.dockerignore`-uitsluitingen ontbreken alle
  26 lokale bytecodebestanden. Git-bronmetadata met accountnaam verdween bij de
  gecontroleerde build met `BUILDX_GIT_INFO=false`.
- Definitieve arm64-export: negen lagen, 11.568 entries, 46 projectbestanden en negen
  JSON-metadataobjecten gecontroleerd; geen aangetroffen eigen geheimen, persoonlijke
  gebruikers-/werkpaden of lokale gegevensbestanden.
- `RUN_CONTAINER_TESTS=1 .venv/bin/python -m pytest tests/test_container_packaging.py -q`:
  **1/1 geslaagd**, met echte Docker-filtering en uitsluitend fictieve tijdelijke bestanden.
- `.venv/bin/python -m pytest -q`: **104 geslaagd, 1 bewust overgeslagen** (Docker opt-in),
  één bestaande Starlette/httpx-deprecationwaarschuwing.
- Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`, JavaScript-syntax
  en modulegrenzen: geslaagd.
- Beide gevolgde screenshots visueel gecontroleerd: lege installatie. ExifTool-controle:
  geen GPS-/auteurs-/apparaatmetadata aangetroffen.
- Geen push naar Docker Hub, amd64-build, browserrun, dependencykwetsbaarheidsscan of
  productie-runtimeacceptatie uitgevoerd. De eerste build met netwerk uit kon geen
  dependencies downloaden; de daaropvolgende gewone build en herbouw zijn geslaagd.

## Beheersessie en automatische verversing — 31 oktober 2026

| Controle | Resultaat |
|---|---|
| Backend, `.venv/bin/python -m pytest -q` | **96 geslaagd**; één upstream Starlette/httpx-deprecationwaarschuwing |
| Ruff lint en formattercontrole | Geslaagd |
| `git diff --check` | Geslaagd |
| Regresstest voor dashboardpolling | Vijf publieke `/api/state`-verzoeken wijzigen de beheersessie niet; een daaropvolgende beheerinstellingenaanvraag slaagt |

Codecontrole bevestigt dat polling `/api/state` aanroept, die route geen beheercontrole heeft,
en dat de beheersessie 30 minuten geldt en proceslokaal wordt opgeslagen. Geen handmatige
ontwikkelserver-herstarttest uitgevoerd.

## Pictogramkiezer voor beloningen — 31 oktober 2026

| Controle | Resultaat |
|---|---|
| Backend, `.venv/bin/python -m pytest -q` | **95 geslaagd**; één upstream Starlette/httpx-deprecationwaarschuwing |
| Ruff lint en formattercontrole | Geslaagd |
| `git diff --check` | Geslaagd |
| Browserregressie beloningspictogram | Bijgewerkt; Chromium crashte bij opstart met een macOS `bootstrap_check_in`-toegangsfout |
| JavaScript-opmaak en modulechecks | Niet uitgevoerd: `npm` en `node` zijn niet beschikbaar in deze omgeving |

Geen handmatige browsercontrole uitgevoerd.

## Beheervensters blijven na opslaan beschikbaar — 31 oktober 2026

| Controle | Resultaat |
|---|---|
| Backend, `.venv/bin/python -m pytest -q` | **95 geslaagd**; één upstream Starlette/httpx-deprecationwaarschuwing |
| Ruff lint en formattercontrole | Geslaagd |
| CSS formattercontrole | Geslaagd |
| `git diff --check` | Geslaagd |
| Browserregressies voor profiel-, belonings- en instellingenvensters | Bijgewerkt; vijf relevante gevallen konden niet starten omdat Chromium crashte met een macOS `bootstrap_check_in`-toegangsfout |
| JavaScript-opmaak en modulechecks | Niet uitgevoerd: `npm` en `node` zijn niet beschikbaar in deze omgeving |

Dezelfde terugkeer geldt voor gezinslid- en beloningsformulieren en voor algemene en apparaatinstellingen.
De Immich-albumkiezer opent als apart dialoogvenster en laat het beheerpaneel eronder staan.
Geen handmatige browsercontrole uitgevoerd.

## Profielrol en kindmodus — 31 oktober 2026

| Controle | Resultaat |
|---|---|
| Backend, `.venv/bin/python -m pytest -q` | **95 geslaagd**; één upstream Starlette/httpx-deprecationwaarschuwing |
| Ruff lint en formattercontrole | Geslaagd |
| CSS formattercontrole | Geslaagd |
| `git diff --check` | Geslaagd |
| Kindmodusbrowserregressie (Chromium) | Niet uitgevoerd: Playwright-browser crashte bij opstart door macOS `bootstrap_check_in`-toegangsfout |
| JavaScript-opmaak en modulechecks | Niet uitgevoerd: `npm` en `node` zijn niet beschikbaar in deze omgeving |

De backendregressie controleert opslag van de kind- en ouderrol en weigering van ongeldige rollen.
De browserregressie controleert dat de kindmodus alleen kinderprofielen toont; die browsercontrole
is toegevoegd maar kon lokaal niet starten. Geen handmatige browsercontrole uitgevoerd.

## Architectuurherstructurering — 31 oktober 2026

Stappen 1–5 uitgevoerd in de huidige werkboom, inclusief tussentijdse gebruikerswijzigingen
voor klokpopup, dialoogsluiting en agendataken. De onderstaande eerdere oplevernotities blijven
historisch bewijs; deze sectie beschrijft de laatste controle.

| Controle | Resultaat |
|---|---|
| Backend en units, `.venv/bin/python -m pytest -q` | **94 geslaagd**, inclusief 10 nieuwe architectuurgevallen |
| Volledige browsermatrix, Chromium en WebKit | **132 geslaagd** (66 per browser), 220,81 seconden |
| Ruff lint en formattercontrole | Geslaagd |
| Prettier JavaScript-opmaak en CSS-formattercontrole | Geslaagd |
| JavaScript-entrypoint en modulecontrole | **17 modules** correct geparseerd/gekoppeld, geen cyclische imports |
| `git diff --check` | Geslaagd |
| Vergelijking met tussentijdse gebruikerswijzigingen | Alle frontendmodules inhoudelijk behouden, behalve gecorrigeerde synchronisatiehulptekst; alle bestaande CSS-regels in dezelfde volgorde behouden |
| Vergelijking oorspronkelijke planning en puntenregels | Functie-inhoud ongewijzigd na verplaatsing naar services |

De eerste uitgangscontrole vóór herstructurering was 84 backend-/unittests en 120 browsergevallen.
De suite groeide daarna door de architectuurtests, gebruikerswijzigingen en de navigatieregressie.
De uiteindelijke applicatie- en testbronbestanden bleven tijdens de laatste volledige browserrun
ongewijzigd (gecontroleerd met bestandsvingerafdrukken).

Nieuwe regressies toetsen geïsoleerde app-instanties en startupconfiguratie, atomair terugrollen
van voltooiing/punten/historie, onafhankelijke integraties, gewijzigde instellingen tijdens
synchronisatie, ingetrokken foto-downloads en behoud van geldige downloads bij ongewijzigde
albumverversing. Netwerkantwoorden zijn fixtures, geen echte integratieaccounts.

Gevonden en opgelost tijdens verificatie:
- De interactieve klok kon op tabletbreedtes de knop Boodschappen bedekken. De navigatie
  krijgt daar een eigen rij; klok en hoofdnavigatie zijn samen getest op 768, 1024 en 1280 pixels.
- De routinevieringstest kon twee stappen opslaan voordat de eerste opslag was bevestigd.
  De test wacht nu expliciet op de bevestigde eerste stap en controleert nog steeds alle tien
  vieringsvarianten. Na een eerdere timingfout is de volledige matrix opnieuw groen gedraaid.
- De aanvankelijk gekozen JavaScript-formatter wijzigde een genest HTML-template. De wijziging
  is teruggedraaid en JavaScript gebruikt nu vastgepinde Prettier. Een structurele vergelijking
  bevestigde daarna behoud van alle templates en gebruikerslogica.

De browsertests starten een echte tijdelijke HTTP-server met expliciete configuratie en lezen
geen productie-`.env`. Ze testen onder meer agenda/taken/routines, boodschappen, beloningen,
instellingen, invoerbehoud, conflicten, foto’s, de klokpopup en de nieuwe dialoogbediening.

Grenzen: Firefox, fysieke apparaten, Docker/architectuurbuilds en echte CalDAV/Immich/HA-services
zijn in deze ronde niet opnieuw gevalideerd. De bestaande handmatige acceptatie hieronder wordt
hiermee niet vervangen. CI is bijgewerkt maar niet op GitHub uitgevoerd. Afhankelijkheden geven
nog de bestaande waarschuwingen over FastAPI/Starlette-TestClient en een pytest-Playwright-fixture;
de uitgevoerde tests slagen. De Node-modulecontrole gebruikt de expliciete experimentele VM-vlag.

Zie [architectuur en onderhoud](ARCHITECTURE.md) voor modulegrenzen, transactie- en lockafspraken,
en [testinstructies](TESTING.md) voor het opnieuw uitvoeren van de controles.


Gecontroleerd op 30 oktober 2026. Dit document onderscheidt implementatie van daadwerkelijke acceptatie. De aangeleverde requirements blijven het doel; 0.1.0 is nog geen volledig afgetekende P0-release.

## Handmatige integratievalidatie — 31 oktober 2026

De eigenaar heeft bevestigd dat de agenda-integratie, Immich en Home Assistant handmatig werken in de eigen omgeving. De integraties zijn daarom niet langer een algemene open acceptatie-TODO. Specifieke randgevallen blijven open waar ze niet afzonderlijk zijn bevestigd: CalDAV-herhalingen/uitzonderingen, tijdzones en storingen; HA-rechten op een gedeeld scherm; Immich-albumintrekking, cache-opruiming en EXIF-oriëntatie. Dit is een vastgelegde gebruikersvalidatie, geen onafhankelijk herhaalde test.

## IM-13 — analoge klok en eerstvolgende afspraak

De vaste datumweergave in het topmenu toont een analoge klok met twaalf cijfers en de eerstvolgende toekomstige afspraak. Als er geen afspraak is, staat er “Geen volgende afspraak gepland”. Gerichte Chromium-tests controleerden klokverversing, doorgaan naar de volgende afspraak en weergave zonder horizontale overflow op 320, 390, 750, 768 en 1440 CSS-pixels. Resultaat: **6/6 gerichte tests geslaagd**.

## QE-update: Playwright, 30 oktober 2026

- **28 scenario’s × Chromium en WebKit = 56 geslaagde browsertests**, Playwright 1.64.1 op macOS arm64; volledige run 80,50 seconden inclusief de Firefox-opstartpogingen.
- **26 backendtests geslaagd** (0,53 seconden). JavaScript-syntaxcontrole en compilatie van de testbestanden geslaagd.
- Firefox kon niet starten: `Could not find profile folder`. Alle 28 Firefox-gevallen eindigden tijdens browserinitialisatie; dit is geen geslaagde Firefox-acceptatie. Ook met volledig opgeloste macOS-paden trad de fout op.
- Hersteld: mobiele subnavigatie maakte de knop Taken circa 38,7 pixels breed. Minimum nu 48 pixels; regressietest slaagt op 320 pixels en in liggende mobiele weergave, in Chromium en WebKit.
- Dekking omvat echte HTTP-opslag, twee afzonderlijke browsersessies, gelijktijdige taakvoltooiing, versieconflicten, verloren opslagantwoord, fout-/offlinepaden, wintertijdweergave, routinehistorie, toetsenbord, tekstescaping, diavoorstelling en inactiviteitsguards.
- Testgegevens en caches zijn tijdelijk en gescheiden van de echte installatie. Externe integratie-antwoorden zijn fixtures; echte integraties zijn hiermee niet afgetekend.
- Zie [testplan, requirementdekking en uitvoerinstructies](TESTING.md). JUnit-uitvoer staat lokaal in `test-results/results.xml`; screenshots/traces worden bij fouten bewaard. De nieuwe GitHub Actions-browsermatrix is geconfigureerd, niet op GitHub uitgevoerd.

De onderstaande oorspronkelijke controles zijn historische oplevernotities; bovenstaande resultaten vervangen de oudere testaantallen en de beperkte browsercontrole. Fysieke apparaten, Docker-runtime en de duurtest blijven open.

## Uitgevoerde controles

- **15 pytest-tests geslaagd**, lokaal met Python 3.14.6, FastAPI TestClient en tijdelijke SQLite-databases.
- Beheertoegang, geheimenfiltering, cross-origin schrijfblokkering en ongeldige item-ID’s.
- Boodschappen-idempotentie, herstel van afgevinkte items en versieconflicten.
- Twee gelijktijdige voltooiingen van een gezamenlijke taak: één mutatie, één historie-item.
- Individuele uitvoeringen, routinevoortgang per dag/persoon en conflicten op verschillende stappen.
- Sjabloonwijzigingen bewaren snapshots; inhalen van gemiste dagen vóór wijziging.
- SQLite online back-up naar een lege installatie, inclusief herstel van integratiegeheimen; weigering van nieuwere schemaversies.
- CalDAV-fixtures: herhalingen, uitzondering, verschoven afspraak, hele-dagafspraak en overgang zomertijd/wintertijd in Europe/Amsterdam.
- CalDAV-mocks: wijzigen, verwijderen en behouden van de laatst succesvolle kopie bij een fout.
- Immich-mocks: niet-geselecteerde foto weigeren, ingetrokken albumfoto uit cache verwijderen en cache begrenzen.
- `python -m compileall` en `docker compose config --quiet` geslaagd.
- Browsercontrole in de Codex in-app browser: laden zonder JavaScript-fouten, beheerlogin, profiel toevoegen, boodschap toevoegen, routine maken, stap afvinken en herladen met behoud van voortgang.
- Desktopweergave op 1440 × 1000 gecontroleerd; schermafbeelding opgeslagen als `docs/screenshot.png`.
- Mobiele viewport 320 × 740: bij de boodschappenweergave was documentbreedte gelijk aan viewportinhoud (305 CSS-pixels exclusief scrollbar); geen horizontale overflow. De drie hoofdtabs blijven zichtbaar.

De TestClient geeft één upstream deprecation-waarschuwing over httpx versus httpx2. Dit is geen testfout; de dependencyversies zijn vastgelegd.

## Nog niet geverifieerd

- Docker-daemon was niet beschikbaar. Compose is syntactisch gecontroleerd, maar containerbuild/start, persistentie bij containervervanging en herstel naar een Docker-volume zijn lokaal niet uitgevoerd.
- Linux amd64- en arm64-builds staan in GitHub Actions. De workflow is nog niet op GitHub uitgevoerd; geen vooraf gebouwde images gepubliceerd.
- Echte CalDAV-, Immich- en HA-servers waren tijdens deze oorspronkelijke verificatieronde niet beschikbaar. De eigenaar heeft deze integraties op 31 oktober 2026 handmatig gevalideerd; zie de update hierboven.
- Home Assistant-iframe: echte login, cookies, frameheaders, mixed content, mobiele bediening en rechtenbeperking moeten met de eigen installatie worden gecontroleerd. Een directe link naar hetzelfde dashboard is beschikbaar als iframe-weergave niet werkt.
- Immich-oriëntatie en previewkwaliteit hangen af van de previews die Immich levert. Geen echte foto-/EXIF-test uitgevoerd.
- Nog geen 72-uurs duurtest of gemeten 200-ms/2-seconden prestatierapport, en geen meting van minimale RAM/CPU-hostvereisten.
- Geen volledige browsermatrix. De UI gebruikt moderne CSS Grid, dialog, fetch en Intl. Recente Chrome/Edge/Firefox/Safari zijn beoogd; alleen de genoemde in-app browser is daadwerkelijk gecontroleerd. Geen toezegging voor oude webviews of kioskbrowsers.
- Geen twee fysieke apparaten tegelijk getest. API-concurrentie is getest; automatische verversing is geïmplementeerd met 1,5-seconde polling.

## Acceptatieoverzicht

| Scenario uit requirements | Stand 0.1.0 |
|---|---|
| 1–2 Navigatie en 320 pixels | Geïmplementeerd; beperkte mobiele browsercontrole uitgevoerd |
| 3–4 CalDAV en tijdzones | Fixture-/mocktests geslaagd; echte server nog nodig |
| 5 Routinehistorie | Automatisch en in browser gecontroleerd |
| 6 Gelijktijdige taakvoltooiing | Automatisch gecontroleerd |
| 7–8 Gedeelde boodschappen | CRUD, polling en conflictcontrole geïmplementeerd; API en één browser getest |
| 9 Integratie-uitval geïsoleerd | Adapterfoutpaden getest; volledige netwerk-/HA-uitval nog testen |
| 10 Inactiviteit | Guards geïmplementeerd; nog geen lange browsertest met echte fotolijst |
| 11–12 Docker/platform/persistentie | Configuratie en CI aanwezig; runtimevalidatie open |
| 13 Back-up/herstel | SQLite-herstel getest; Docker-volumeherstel open |
| 14 Beheer afgeschermd | API-tests en browserlogin geslaagd |
| 15 Veilige distributie | Geen echte accounts/geheimen/foto’s in bron; publicatie nog niet uitgevoerd |

## Bewuste beperkingen / keuzes

- CalDAV alleen-lezen; afspraken kunnen niet via het dashboard worden aangemaakt, gewijzigd of verwijderd. Synchronisatievenster 90 dagen terug tot circa één jaar vooruit.
- Afzonderlijke uitvoeringen worden bij bekijken alvast vastgelegd, ook voor toekomstige datums. Sjabloonwijzigingen herschrijven deze niet. Inhalen van verlopen uitvoeringen is begrensd op twee jaar.
- Historie bevat mutaties en een puntenledger met herleidbare transacties, maar geen individuele actoridentiteit: dagelijks profielgebruik is geen authenticatie.
- Geen aparte achterstallige-takenlijst, geen routinevensters over middernacht en geen offline schrijfbuffer.
- Integratie- en beheersessiestaat deels proceslokaal: één applicatieproces/worker vereist.
- Integratiegeheimen staan onversleuteld in het beschermde servervolume; toegang tot host en back-ups is vertrouwelijk.
- De gedeelde dagelijkse API vertrouwt het thuisnetwerk. Externe toegang, fijnmazige rechten en publicatie zijn niet ingericht.
- Profielfoto’s worden verkleind naar JPEG en via een versiegebonden endpoint geladen; de profielstatus bevat alleen de URL. CalDAV/Immich-configuratie komt in de database; schermvoorkeuren blijven in de browser.
- Licentie: PolyForm Noncommercial 1.0.0, gekozen voor niet-commercieel gebruik en opgenomen in broncode en container. Nog geen publieke GitHub-repository.

## Eerste echte acceptatieronde

1. Start Compose en controleer `/api/health`, herstart en vervang daarna de container met behoud van volumes.
2. Configureer één echt account per integratie; test wijzigingen, uitzonderingen, verwijderingen en uitval.
3. Open op telefoon en gedeeld scherm; test gelijktijdige edits en afvinken.
4. Test het ingesloten HA-dashboard en de aanmelding op het daadwerkelijke scherm; controleer ook de frameheaders en browser-cookie-instellingen.
5. Test Immich-albumintrekking, een kapotte foto, EXIF-rotatie, shuffle en inactiviteit tijdens invoer.
6. Herstel een back-up naar een leeg Docker-volume. Draai vervolgens de 72-uurs duurtest en leg geheugen-/latencymetingen vast.


## Home Assistant-dashboard

Het HA-tabblad laadt het ingestelde Home Assistant-dashboard in een iframe; Samen haalt geen entiteiten op en rendert ze niet zelf. De browserproef bevestigt dat het ingestelde dashboardpad wordt gebruikt en dat er geen HA-entiteiten-API wordt aangeroepen. Deze proef gebruikt een nagebootste HA-pagina. Een echte HA-server was niet beschikbaar om login/cookies en frameheaders te verifiëren; controleer die instellingen bij ingebruikname. De link onder het dashboard opent dezelfde HA-pagina rechtstreeks in een nieuw tabblad.

## Update: punten en beloningen

BEL-01 t/m BEL-05 zijn geïmplementeerd. Voltooide taken boeken de ingestelde punten per uitvoering; een gedeelde taak boekt punten voor ieder toegewezen gezinslid. Een routine boekt uitsluitend punten wanneer alle stappen voltooid zijn, niet per onderliggende stap. Een voltooiing ongedaan maken maakt een herleidbare tegenboeking; een nieuwe voltooiing is een nieuwe transactie. SQLite-schema versie 1 migreert bij starten naar versie 2.

De beloningscatalogus wordt door een beheerder beheerd. Een gezinslid kan vanuit het tabblad Beloningen een aanvraag indienen; de punten worden gereserveerd zolang deze openstaat en pas bij beheergoedkeuring afgeschreven. Afwijzen geeft de reservering vrij. Aanvragen, besluiten en puntentransacties worden bewaard; request-ID’s en unieke ledger-bronnen voorkomen dubbele mutaties.

Dagelijkse profielkeuze blijft een filter en geen authenticatie. De nieuwe API-tests en browserflow controleren transacties, herroeping, reservering, idempotentie, catalogusbeheer en oudergoedkeuring. Echte gezinsacceptatie en gelijktijdige fysieke apparaten blijven onderdeel van de bredere acceptatieronde.

## Update: taken in de agenda zonder CalDAV

Lokale taakuitvoeringen staan in een aparte rij boven de afspraken in de dag-, drie-daagse en weekagenda, inclusief direct afvinken en filtering per gezinslid. Afspraken staan op een tijdlijn van 07:00 tot 22:00 met hoogte naar duur; overlappende afspraken krijgen aparte kolommen. Hele-dagafspraken en afspraken buiten die uren blijven in aparte rijen zichtbaar. De drie-daagse weergave toont de geselecteerde dag en de twee volgende dagen; voor een weekoverzicht vraagt de API alle zeven dagen op. CalDAV is optioneel en voegt uitsluitend privéafspraken toe; zonder account werkt de gezinsplanner normaal.

Gecontroleerd: **70 backend-/unittests** en **32 Chromium-end-to-endtests** geslaagd. De nieuwe acceptatietest controleert een dagelijkse taak op alle dagen van een week zonder CalDAV-koppeling.

## Update: tijdschaal in de agenda

Taken staan in een aparte rij boven de agenda-afspraken. Het tijdrooster beslaat 24 uur en scrolt verticaal; het opent rond de huidige tijd met twee uur terug en vier uur vooruit. Een rode horizontale indicator markeert de huidige tijd en beweegt mee met de klok. Tijdgebonden afspraken staan op hun werkelijke tijd en zijn proportioneel geplaatst; overlappende afspraken delen de beschikbare kolomruimte. Hele-dagafspraken blijven apart zichtbaar. Op mobiel scrollen de meerdaagse en weekroosters binnen de agenda.

Gecontroleerd: **78 backend-/unittests** en **50 Chromium-end-to-endtests** geslaagd, inclusief positie/duur, overlap, tijden buiten de oorspronkelijke schaal en mobiele weergave.

## Update: avatar-knoppen voor kindmodus

De Kindmodus-knop is uit het gezinsfilter verwijderd. In de header staat nu links van de hoofdtabs een ronde avatar-knop voor ieder kinderprofiel; die opent direct het gekozen kind. Avatars en tabs vormen één gecentreerde navigatiegroep. UI-12 is hierop aangepast; de browserregressie controleert de directe profielkeuze, de uitlijning en het terugicoon.

Gecontroleerd op 31 oktober 2026: backend **96/96 geslaagd**; Ruff lint en formatcheck geslaagd; CSS formatcheck geslaagd; `git diff --check` geslaagd. Na de uitlijningsaanpassing zijn de CSS-check, Ruff en `git diff --check` opnieuw geslaagd. De klok schaalt mee met de logomark en heeft geen extra rechter marge; de browserregressie controleert gelijke hoogte en marge. De oorspronkelijke Chromium-run kon toen niet starten door macOS `bootstrap_check_in`-toegangsfout 1100 en de JavaScriptchecks konden niet draaien doordat Node.js en npm ontbraken. Inmiddels is Node.js/npm geïnstalleerd en is Chromium buiten de sandbox gestart. De volledige Chromium-suite is op 31 oktober 2026 opnieuw uitgevoerd: **69/69 geslaagd**; de JavaScriptcontroles staan bij de update over dubbele taken hieronder.

## Update: profielfoto’s voor gezinsleden

Bij gezinsleden kan een JPEG-, PNG- of WebP-foto van maximaal 12 MB worden gekozen. De browser verkleint de foto naar maximaal 256 pixels en JPEG; de server valideert het formaat en de maximale opgeslagen grootte. De database bewaart de fotodata bij het profiel, dashboardverversingen sturen alleen een versiegebonden afbeeldings-URL en wijzigingen aan naam/kleur behouden de huidige foto. Foto verwijderen herstelt de initialenweergave. Historie bewaart geen fotodata.

Gecontroleerd op 31 oktober 2026: backend **100/100 geslaagd**, inclusief upload, URL-weergave, versiecontrole, behoud, verwijderen en ongeldige fotodata. Ruff lint/format, CSS-format en `git diff --check` geslaagd. De Chromium-profielregressie controleert upload, behoud en verwijderen en slaagt in de volledige Chromium-suite (**69/69**). Node.js/npm zijn inmiddels beschikbaar; de JavaScriptchecks slagen volgens de verificatie hieronder.

## Update: dubbele taak na wijziging van uitvoering

Na omschakelen tussen individuele en gezamenlijke uitvoering verbergt de dashboardselectie
vervangen open uitvoeringen wanneer voor dezelfde taak en dag een uitvoering met de actuele
verdeling bestaat. Dit geldt ook na eerder afvinken en heropenen. Opgeslagen snapshots,
historie en puntenboekingen blijven behouden; afgeronde uitvoeringen blijven zichtbaar.

Gecontroleerd op 31 oktober 2026:

- Backend-/unittests: **104/104 geslaagd**. Vier nieuwe API-regressiegevallen controleren
  beide omschakelrichtingen, toekomstige dagen, herhaald ophalen, behoud van snapshots,
  dagen zonder vervanging, afgeronde/heropende uitvoeringen en ongewijzigde puntenboekingen.
- Gerichte Chromium-/WebKit-run: **6/6 geslaagd**, voor individuele/gezamenlijke toewijzing
  en de nieuwe duplicaatregressie. Na uitbreiding van de duplicaatregressie met vooraf
  afvinken en heropenen is deze opnieuw uitgevoerd: **2/2 geslaagd**, inclusief herladen
  en afvinken van de overgebleven gezamenlijke taak. Browsers startten buiten de sandbox;
  binnen de sandbox blokkeerde macOS de browserstart. Volledige browsermatrix en Firefox
  zijn voor deze wijziging niet uitgevoerd.
- Ruff lint/format, CSS-format, Prettier (na `npm ci --ignore-scripts`), JavaScript-syntax,
  modulegrenzen en `git diff --check`: geslaagd.
- De volledige Chromium-suite is op 31 oktober 2026 buiten de sandbox uitgevoerd:
  **69/69 geslaagd**. Daarmee is ook de eerder geblokkeerde klok- en profielfotoregressie
  in Chromium gecontroleerd.
- Aanvullende geautomatiseerde alleen-lezen controle van de gemelde lokale taak:
  de aangepaste selectie levert voor 31 oktober precies één gezamenlijke uitvoering.
  Hiervoor is de bestaande database niet gewijzigd; dit is geen handmatige visuele acceptatie.

De runs bevatten alleen bestaande upstream-deprecationwaarschuwingen en Nodes waarschuwing
over experimentele VM-modules.

## Update: ronde uitsnede van profielfoto’s — 31 oktober 2026

De gedeelde avatarstijl knipt foto’s nu af aan de ronde rand. De bestaande
`object-fit: cover` vult de cirkel met behoud van de beeldverhouding.

- Geautomatiseerde Chromium-/WebKit-regressie: **4/4 geslaagd**, op 390×664 en
  1440×1000. Controleert geladen foto’s, ronde clipping, vierkante afmetingen en
  vulling in gezinsfilter, header, beheer, fotovoorbeeld en kindwelkomstscherm.
  Browserstart binnen de sandbox mislukte; de geslaagde run draaide buiten de sandbox.
- Backend-/unittests: **104/104 geslaagd**.
- Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`,
  JavaScript-syntax, modulegrenzen en `git diff --check`: geslaagd.
- Geen handmatige visuele acceptatie, volledige browsermatrix of Firefox-run uitgevoerd.

## Consistente marges in de taakpopup — 31 oktober 2026

De toevoeg-/bewerkpopup gebruikt 8 px tussen labels en invoer en 16 px tussen
veldgroepen, zonder opgetelde ondermarges onder de titel, beschrijving of gezinsleden.

- Geautomatiseerd: **6/6 gerichte Chromium-/WebKit-tests geslaagd**. De nieuwe regressie
  meet afstanden bij toevoegen en bewerken op 390×664 en 1440×1000, met verborgen
  en zichtbare weekdagkeuze; de bestaande pictogramselectie is ook gecontroleerd.
- Backend-/unittests: **104/104 geslaagd**.
- Ruff lint/format, CSS-format, Prettier (na `npm ci --ignore-scripts`), JavaScript-syntax,
  modulegrenzen en `git diff --check`: geslaagd.
- Screenshots van de bewerkpopup op beide afmetingen visueel geïnspecteerd.
- Browserstart binnen de sandbox mislukte; de geslaagde run draaide buiten de sandbox.
  Een eerste run daar gebruikte een onjuiste labelselector in de nieuwe test; na correctie
  van die selector zijn alle zes gevallen opnieuw uitgevoerd en geslaagd.
- Volledige browsermatrix, Firefox en fysieke apparaten zijn voor deze wijziging niet getest.


## Lokale Docker-build voor DS918+ — 31 oktober 2026

- Image `ruudv/family-dashboard:0.1.0` lokaal gebouwd met Docker Buildx voor
  `linux/amd64` op Docker Desktop 4.97.0 (Mac arm64; uitvoering via emulatie).
  Image-ID: `sha256:93ed79ddf4a605aea4f775c4a6ef1a269b5f070db90d293a835ba0f859fd2259`.
- Geautomatiseerde containercontrole met fictief beheerwachtwoord, uitsluitend tijdelijke
  tmpfs-opslag, geen extern netwerk, read-only rootfilesystem, init, alle capabilities
  verwijderd en `no-new-privileges`: Docker-healthstatus `healthy`; health-API,
  startpagina, login met sessiecookie en state-API geslaagd.
  Eerste twee loginprobes hadden onvolledige browserheaders en kregen 403;
  met de vereiste `X-Family-Request`- en Origin-headers is login geslaagd.
- In `/app` zijn geen `.env`, databasebestanden of Python-bytecode aangetroffen.
  Docker-buildcontextregressie met fictieve bestanden: **1/1 geslaagd**.
- Backend-/unittests: **104 geslaagd, 1 standaard overgeslagen Docker-test**;
  de Docker-test is vervolgens expliciet uitgevoerd en geslaagd, zoals hierboven vermeld.
- Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`, JavaScript-syntax
  en modulegrenzen: geslaagd. Bestaande upstream-deprecationwaarschuwing zichtbaar.
- De tijdelijke testcontainer is verwijderd. Echte configuratie is niet ingeladen.
- Niet uitgevoerd: Docker Hub-publicatie, uitvoering op de fysieke Synology,
  configuratieherstel op de NAS, containervervanging met persistent volume en browsermatrix.


## Docker Hub-publicatie — 31 oktober 2026

- `docker push ruudv/family-dashboard:0.1.0` geslaagd.
- Aansluitend `docker buildx imagetools inspect` tegen Docker Hub uitgevoerd:
  tag beschikbaar met `linux/amd64`-manifest en digest
  `sha256:93ed79ddf4a605aea4f775c4a6ef1a269b5f070db90d293a835ba0f859fd2259`.
- Repositoryzichtbaarheid zonder authenticatie, installatie op de NAS en
  configuratieherstel zijn nog niet gecontroleerd.


## Docker Hub-installatiehandleiding — 31 oktober 2026

- README lokaal en op GitHub bijgewerkt met de gepubliceerde amd64-tag 0.1.0,
  Compose-/Portainer-installatie, omgevingsvariabelen, volumes, updates en
  verwijzingen voor back-up/herstel. Bestaande lokale README-aanpassingen behouden;
  alleen de gerichte distributiewijzigingen naar GitHub geschreven.
- Voorstel voor de Docker Hub-overview opgeslagen in `docs/DOCKER_HUB.md`.
- `docker compose config --quiet` op het gedocumenteerde voorbeeld met een fictief
  wachtwoord en zonder echte `.env`: geslaagd. README na schrijven opnieuw via
  GitHub opgehaald en inhoud gecontroleerd; exact gelijk aan de bedoelde wijziging.
- YAML-blokken voor Compose in beide documenten geparseerd en vergeleken met
  de imagenaam en volumedeclaraties; geldig. `git diff --check`: geslaagd.
- Geen applicatiecode gewijzigd; backend- en browsertests niet opnieuw uitgevoerd.
- De Docker Hub-beschrijving is nog niet geplaatst. NAS-installatie en herstel
  blijven ongeverifieerd.

## Containerbeveiliging zlib/glibc — 31 oktober 2026

- De meldingen op de bestaande `ruudv/family-dashboard:0.1.0` (amd64,
  digest `sha256:93ed79ddf4a605aea4f775c4a6ef1a269b5f070db90d293a835ba0f859fd2259`)
  opnieuw bevestigd met Docker Scout 1.27.0: CVE-2026-85091 in Debian zlib
  `1:1.3.dfsg+really1.3.1-1` en CVE-2026-84243 in glibc `2.41-12+deb13u4`.
- Bronnen geraadpleegd: [Debian zlib-tracker](https://security-tracker.debian.org/tracker/CVE-2026-85091),
  [Debian glibc-tracker](https://security-tracker.debian.org/tracker/CVE-2026-84243)
  en [Alpine zlib-tracker](https://security.alpinelinux.org/vuln/CVE-2026-85091).
  Debian Trixie heeft voor beide nog geen opgeloste pakketversie. De precieze
  getroffen zlib-versiereeks is upstream onderwerp van discussie; de scannerbevinding
  is niet onderdrukt. Alpine vermeldt zlib `1.3.2-r1` als opgelost.
- Dockerfile omgezet naar `python:3.12-alpine3.23` (musl, geen glibc), met
  `apk upgrade`, minimaal zlib `1.3.2-r1` en tijdzonedata. UID/GID blijven 10001.
  Bestaande Python-dependencies installeren op beide architecturen zonder extra
  compiler of glibc-compatibiliteitslaag.
- Beide images daadwerkelijk met `--pull` gebouwd en lokaal getest op Docker Desktop
  op een arm64-Mac; amd64 via emulatie:
  - `family-dashboard:security-amd64`:
    `sha256:6603372a14c20a76ca8cacb4964829add60b1cfd4c9b25d909bdc9c4de525145`.
  - `family-dashboard:security-arm64`:
    `sha256:fe60bdfa01a436b32c24136a9700ba76648642fda8dbd63a3609a2e4a63c7500`.
- Automatisch: `docker scout cves --exit-code --only-cve-id
  CVE-2026-85091,CVE-2026-84243 local://family-dashboard:security-<architectuur>`
  vindt op beide images **geen van deze twee CVE's** (exitcode 0, 93 pakketten).
  Dit was een gerichte scan, geen uitspraak over alle andere CVE's.
- Automatisch: nieuwe containerregressie op beide images **1/1 geslaagd**:
  musl, geen glibc/compatibiliteitspakketten, gepatchte zlib-pakketversie en
  compressie/decompressie, UID/GID, Amsterdamse winter-/zomertijd, schrijfbare
  gegevensmappen, health/frontend/state en SQLite-integriteit. Uitgevoerd zonder
  netwerk, met alleen-lezen rootfilesystem, verwijderde capabilities en tijdelijke data.
- Automatisch: complete backendset op host én in beide Python 3.12-images:
  telkens **104 geslaagd, 2 opt-in Docker-tests overgeslagen**. De nieuwe runtimecheck
  is afzonderlijk uitgevoerd zoals hierboven vermeld. De bestaande verpakkingsregressie
  is in deze ronde niet opnieuw uitgevoerd. Bekende Starlette-deprecationwaarschuwing.
- Automatisch: beide images met het echte Uvicorn-entrypoint gestart, fictief
  beheerwachtwoord en tijdelijke tmpfs-opslag; health en frontend geven HTTP 200.
  Testcontainers daarna gestopt en verwijderd. Geen echte `.env` of gezinsdata gebruikt.
- Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`, JavaScript-syntax,
  modulegrenzen en `git diff --check`: geslaagd op de gecombineerde werkboom.
- Runtime-regressie toegevoegd aan de containerjob in CI; die workflow is niet op
  GitHub uitgevoerd. README, requirements en testinstructies bijgewerkt.
- Niet uitgevoerd: nieuwe Docker Hub-publicatie/herscan, NAS-uitvoering, browsermatrix
  en volumeherstel. De gepubliceerde `0.1.0` bevat deze fix nog niet; publiceer een
  nieuwe versietag en vervang de container om bestaande installaties bij te werken.


## Eerste start met lege opslag — 31 oktober 2026

Oorzaak: de app maakt een ontbrekende database al aan, maar UID/GID 10001 kan niet
schrijven in lege bind-mountmappen die bijvoorbeeld van root zijn (mode 0755).
`storage-init` in Compose stelt nu eerst de eigenaar en mode 0700 van de twee
opslagmappen in. Alleen deze korte service draait als root met CHOWN/FOWNER, zonder
netwerk. Het dashboard wacht op exitcode 0, behoudt zijn gewone gebruiker en krijgt
geen extra capabilities. De initializer verandert geen onderliggende bestanden.
Er is voor deze fix geen wijziging van de applicatie-image nodig.

Geautomatiseerd uitgevoerd op Docker Desktop op een arm64-Mac:

- Nieuwe regressie `tests/test_container_storage.py` tegen drie bestaande images:
  `ruudv/family-dashboard:0.1.0` (**2/2 geslaagd**, 16,10 s),
  `family-dashboard:security-amd64` (**2/2**, 13,54 s) en
  `family-dashboard:security-arm64` (**2/2**, 15,74 s).
- Elke run gebruikt twee lege root-owned opslagmappen, zowel benoemde Docker-volumes
  als echte bind mounts op het Linux-bestandssysteem van de Docker-host. Zonder de
  initializer is de oorspronkelijke SQLite-openfout gereproduceerd. Vervolgens
  starten de echte Compose-services, maakt de app een lege database met schema,
  worden health/frontend/state aangeboden en draait de app als UID/GID 10001.
  Na verwijderen en opnieuw aanmaken van beide containers blijven fictieve
  instellingen en SQLite-integriteit behouden. Alle testresources opgeruimd.
  amd64-uitvoering gebruikt emulatie; dit is geen fysieke Synology-test.
- Backend/unittests: **104 geslaagd, 4 opt-in Docker-gevallen overgeslagen** (4,08 s).
  De twee nieuwe Docker-gevallen zijn apart uitgevoerd zoals hierboven vermeld.
  De bestaande packaging-/securitytests zijn in deze ronde niet herhaald.
- `docker compose config --quiet`: geldig voor `compose.yaml`,
  `compose.portainer.yaml` en beide gedocumenteerde voorbeelden, met fictief
  beheerwachtwoord en zonder echte `.env`.
- Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`,
  JavaScript-syntax en modulegrenzen geslaagd. Bestaande Starlette- en
  experimentele-VM-modulewaarschuwingen blijven zichtbaar.

README, requirements, architectuur en testinstructies bijgewerkt. De aparte
`compose.portainer.yaml` gebruikt bestaande lokale NAS-mappen en standaardpoort
8090; bron-Compose blijft benoemde volumes gebruiken. De herstelopdracht in README
krijgt tijdelijk expliciete bestands-capabilities om toegang te houden tot de
nu afgeschermde datamap. Die herstelprocedure is niet opnieuw uitgevoerd.

Niet uitgevoerd: deployment op de NAS, Synology-ACL-controle, back-upherstel naar
Docker-opslag, browsermatrix, GitHub Actions of nieuwe imagepublicatie.


## Eén Compose-bestand en privacy van wijzigingen — 31 oktober 2026

- `compose.yaml` is nu het gedeelde installatiebestand voor Compose en Portainer.
  Beide services gebruiken `DASHBOARD_IMAGE` (standaard de gepubliceerde 0.1.0).
  `DATA_VOLUME` en `CACHE_VOLUME` kiezen standaard dezelfde benoemde volumes als
  eerder, of absolute hostpaden. Het aparte `compose.portainer.yaml` is verwijderd.
  Bronbuild en CI zijn aangepast aan expliciet bouwen en dezelfde image gebruiken.
- README, Docker Hub-voorstel en architectuur leggen de afweging voor `storage-init`
  uit: alleen de korte voorbereidingsservice heeft root met CHOWN/FOWNER; de webapp
  blijft zonder rootrechten. `Exited (0)` is normaal, de container wordt niet
  automatisch verwijderd. Migratie-instructies behouden bestaande paden, poort,
  wachtwoord en stacknaam; `STORAGE_ROOT` is vervangen door de twee padvariabelen.
- Geautomatiseerde opslagregressies en Docker-contextfiltering tegen
  `ruudv/family-dashboard:0.1.0`: **3/3 geslaagd** (15,11 s). Beide opslagtests
  gebruiken nu het echte gedeelde Compose-bestand en controleren de opgeloste
  image/mounts, gevolgd door eerste startup en containervervanging met behoud van
  fictieve instellingen. Geen echte data of `.env` gebruikt.
- `docker compose config --format json` controleert beide opslagvormen. De YAML in
  README en Docker Hub-voorstel is exact gelijk aan `compose.yaml`.
- Backend/unittests: **104 geslaagd, 4 opt-in Docker-tests overgeslagen** (3,97 s).
  De packagingtest en twee opslaggevallen zijn afzonderlijk uitgevoerd zoals hierboven.
- Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`, JavaScript-syntax,
  modulegrenzen en `git diff --check`: geslaagd.
- Git- en Docker-uitsluitingen uitgebreid voor `.env.*`, met behoud van `.env.example`.
  De echte Docker-contexttest controleert ook `.env.local` en `.env.production`.
- Alleen-lezen privacycontrole van 87 gevolgde en niet-genegeerde bronbestanden:
  vergeleken met het lokale beheerwachtwoord, integratiegegevens en namen uit SQLite;
  aanvullende controle op persoonlijke ontwikkelpaden en herkenbare sleutelpatronen.
  Overeenkomsten betroffen algemene programmatermen en boodschappenfixtures die al
  in HEAD aanwezig waren. Geen onverklaarde kandidaten of nieuwe privéconfiguratie.
  Referentiewaarden zijn niet in dit rapport of de controle-uitvoer opgenomen.
  `.env`, lokale varianten, databases, cache en back-ups worden door Git genegeerd.
- Handmatige gebruikersbevestiging: de eerdere NAS-installatie met de aparte
  Portainer-configuratie werkt. De nieuwe gedeelde configuratie is nog niet op de
  NAS uitgevoerd. Geen browsermatrix, CI-run, imagepublicatie, commit of push gedaan.


## Rechten na terugzetten van database en bestanden — 31 oktober 2026

De eerdere init wijzigde alleen de twee opslagmappen. Een gekopieerde database kon
wel worden geopend, maar `db.connect()` kon mode 0600 niet instellen als het bestand
nog van de kopieergebruiker was. De init verwerkt nu ook submappen en gewone bestanden
in `/data` en `/cache`: UID/GID 10001, mappen 0700, bestanden 0600. De inhoud wordt
niet gewijzigd. Alleen de tijdelijke service krijgt aanvullend DAC_OVERRIDE voor
het openen van private teruggezette bestanden en mappen; de apprechten blijven gelijk.
Bestandsdescriptoren, `O_NOFOLLOW` en niet-volgende traversal voorkomen het volgen
van symbolische links. Speciale bestanden worden overgeslagen en hardlinks naar
gewone bestanden worden geweigerd om gedeelde inodes buiten de opslag te beschermen.

Uitgevoerd:

- Nieuwe herstelfase van de bind-mountregressie eerst tegen de oude init uitgevoerd:
  **verwacht mislukt**, met dezelfde `PermissionError` op `family.db.chmod` (10,48 s).
- Na herstel van de init, beide containerregressies tegen de gepubliceerde
  `ruudv/family-dashboard:0.1.0`: **2/2 geslaagd** (19,27 s), op Docker Desktop
  arm64 met amd64-emulatie. Benoemde volumes en echte Linux-bind-mounts getest.
  Een consistente fictieve databaseback-up is met afwijkende UID/GID teruggezet;
  private geneste bestanden en mappen zijn met mode 000 aangemaakt. Na voorbereiding
  start de app zonder root, de database-integriteit is goed en de opgeslagen
  instellingen en fictieve bestandsinhoud zijn behouden. Eigenaar en modes kloppen.
  Symbolische links naar `/app` en de licentie blijven links zonder doelwijziging.
  Een gewone hardlink veroorzaakt de verwachte initfout. Testresources opgeruimd.
- Backend-/unittests: **104 geslaagd, 4 opt-in Docker-gevallen overgeslagen** (4,01 s).
  De twee opslaggevallen zijn apart uitgevoerd zoals hierboven vermeld.
- Compose gevalideerd zonder echte `.env`; README en Docker Hub-voorbeeld exact
  gelijk aan `compose.yaml`. Ruff lint/format, CSS-format, Prettier na
  `npm ci --ignore-scripts`, JavaScript-syntax/modulegrenzen en `git diff --check`
  geslaagd. Bekende upstream-/VM-modulewaarschuwingen blijven zichtbaar.
- Geen echte database of integratiegegevens gebruikt; alleen fictieve testbestanden.
  Geen imagewijziging of -publicatie, commit, push, browsermatrix of NAS-uitvoering.

Bij een restore: stop eerst het dashboard, zet uitsluitend een consistente database
terug en deploy de volledige stack met de aangepaste init. Alleen het dashboard
herstarten voert de aparte voorbereidingsservice niet opnieuw uit.
## Controle Prettier-fout in child-mode.js — 31 oktober 2026

- `npm ci --ignore-scripts` uitgevoerd. De huidige lokale `child-mode.js` bevatte
  de opmaakcorrectie al; Prettier `--write` rapporteerde `unchanged`.
- `npm run format:check`, JavaScript-syntax en modulegrenzen: geslaagd.
- Backend/unittests: **104 geslaagd, 4 opt-in Docker-tests overgeslagen**.
- Ruff lint/format, CSS-format en `git diff --check`: geslaagd.
- Geen browsertests of GitHub Actions uitgevoerd; uitsluitend opmaak gecontroleerd,
  zonder nieuwe gedragswijzigingen.


## Release 0.2.0 naar Docker Hub — 31 oktober 2026

- Versie in health-API en OCI-label naar `0.2.0` bijgewerkt; Compose, `.env.example`,
  README, SECURITY, Docker Hub-overviewbestand en testinstructies verwijzen naar 0.2.0.
  Bestaande historische verificatie van 0.1.0 blijft behouden.
- Nieuwe API-regressie bevestigt het volledige healthantwoord inclusief versie.
  Backend-/unittests: **105 geslaagd, 4 opt-in Docker-gevallen overgeslagen**.
- Exacte releaseimages lokaal gebouwd voor linux/amd64 en linux/arm64. Per architectuur
  beveiligings- en opslagregressies uitgevoerd: **3/3 geslaagd** (22,15 s en 15,96 s).
  Inclusief echte Compose-start, frontend/health/state, lege root-owned opslag,
  volumes en Linux-bind-mounts, herstel met afwijkende eigenaar en containervervanging.
  Alleen fictieve configuratie en tijdelijke opslag; testresources opgeruimd.
- Docker-buildcontextregressie afzonderlijk uitgevoerd: **1/1 geslaagd**.
- Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`, JavaScript-syntax,
  modulegrenzen en `git diff --check`: geslaagd. Compose-voorbeelden in README en
  `docs/DOCKER_HUB.md` geparseerd en exact gelijk aan `compose.yaml`.
- `BUILDX_GIT_INFO=false docker buildx build --platform linux/amd64,linux/arm64
  --provenance=false --sbom=false --tag ruudv/family-dashboard:0.2.0 --push .`: geslaagd.
  Geen Git-bronmetadata/attestations gepubliceerd. Tag bestond vooraf nog niet.
- Daarna het manifest rechtstreeks bij Docker Hub gecontroleerd:
  - Index: `sha256:1b202a4cbddab4ae3dbbb62cfc60cbf7a9e9e4d55acd7421819d299e3c10cdc3`.
  - amd64: `sha256:c77be2cb6b0382ee54299a774662f094c291a2a1d496ffbf22d2278bb57f700e`.
  - arm64: `sha256:4135bdc81edfa33d0187f909647ad4973051058a97be6a7b335769da2dc85dfd`.
  Beide platformdigests zijn exact gelijk aan de vooraf geteste lokale images.
- Docker Scout 1.27.0 vóór én na publicatie uitgevoerd. Na publicatie met
  `docker scout cves --platform linux/<architectuur> --exit-code --only-cve-id
  CVE-2026-85091,CVE-2026-84243 registry://ruudv/family-dashboard:0.2.0`:
  **beide gerichte scans schoon**, exitcode 0, elk 93 pakketten. Dit is geen volledige
  CVE-scan of bevestiging van de asynchrone Docker Hub-webscan.
- Niet uitgevoerd: fysieke NAS-installatie, browsermatrix, GitHub Actions of Git-push.
  Docker Hub-overview alleen lokaal bijgewerkt; de webbeschrijving is niet aangepast.
  Tag 0.1.0 en een eventuele latest-tag zijn niet gewijzigd.


## python-dotenv CVE-2026-28684 / release 0.2.1 — 31 oktober 2026

- [Upstream-advisory](https://github.com/theskumar/python-dotenv/security/advisories/GHSA-mf9w-mj56-hr94)
  en [CVE-record](https://www.cve.org/CVERecord?id=CVE-2026-28684) gecontroleerd:
  `python-dotenv 1.1.1` is kwetsbaar; de fix staat in `1.2.2`.
  De fout betreft schrijven via set_key/unset_key. De applicatie gebruikt alleen
  load_dotenv; geen aanroepen van set_key/unset_key, wget of subprocess in `app/` gevonden.
- `requirements.txt` naar python-dotenv 1.2.2 bijgewerkt. Nieuwe regressie voor
  set én unset simuleert een cross-device rename-fout met uitsluitend tijdelijke,
  fictieve bestanden. Met 1.1.1 eerst **2/2 verwacht mislukt**: het symlinkdoel werd
  daadwerkelijk overschreven. Na de update slagen beide gevallen.
- Volledige scan van de eerste kandidaat toonde daarnaast zes pip-meldingen en
  BusyBox CVE-2025-60876. Pip upgraden alleen bleek onvoldoende: daarin gebundelde
  msgpack/urllib3/setuptools leverden extra scanmeldingen op. Definitieve Dockerfile
  gebruikt pip 26.2.2 tijdens de build, controleert dependencies met `pip check` en
  verwijdert pip inclusief zijn vendored dependencies vóór afronding van de image.
  Er zijn geen applicatiedependencies voor deze pip-meldingen gewijzigd.
- Versie in health-API/OCI-label en actuele installatievoorbeelden naar 0.2.1.
  Containerregressie controleert nu ook minimaal python-dotenv 1.2.2 en afwezigheid
  van pip. README en Docker Hub-overviewbestand beschrijven de resterende melding.
- Automatisch op de host: **107 backend-/unittests geslaagd, 4 opt-in Docker-gevallen
  overgeslagen**. In de definitieve amd64- en arm64-images dezelfde complete set:
  elk **107 geslaagd, 4 overgeslagen**. Bekende Starlette-deprecationwaarschuwing.
- Automatisch op de definitieve images per architectuur: beveiligings- en
  opslagregressies elk **3/3 geslaagd** (amd64 32,21 s, arm64 16,42 s). Echte Compose-start,
  health/frontend/state, lege root-owned opslag, volumes en Linux-bind-mounts,
  teruggezette eigenaars/rechten en containervervanging getest. Tijdelijke data en
  fictieve credentials gebruikt; testresources opgeruimd. amd64 via emulatie op een arm64-Mac.
- Docker-buildcontextregressie afzonderlijk **1/1 geslaagd**.
- Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`, JavaScript-syntax,
  modulegrenzen en `git diff --check`: geslaagd. Compose-voorbeelden in README en
  Docker Hub-overview geparseerd en exact gelijk aan `compose.yaml`.
- Volledige Docker Scout 1.27.0-scans van beide definitieve lokale images zonder CVE-
  of ernstfilter: elk **0 critical, 0 high, 1 medium, 0 low**, 92 pakketten.
  CVE-2026-28684, de eerdere zlib/glibc-meldingen en de pip-meldingen ontbreken.
  Exitcode 2 wegens de enige resterende melding: **BusyBox 1.37.0-r30,
  CVE-2025-60876 (wget)**. Niet onderdrukt. De
  [Alpine-tracker](https://security.alpinelinux.org/vuln/CVE-2025-60876)
  vermeldt geen als opgelost gemarkeerde versie. De applicatie gebruikt wget niet;
  dit is geen bewijs dat het aanwezige pakket gepatcht is.
- Na expliciete toestemming voor 0.2.1, publicatie met
  `BUILDX_GIT_INFO=false docker buildx build --platform linux/amd64,linux/arm64
  --provenance=false --sbom=false --tag ruudv/family-dashboard:0.2.1 --push .`: geslaagd.
  0.2.1 bestond vooraf niet. Geen Git-bronmetadata/attestations gepubliceerd.
- Het manifest daarna rechtstreeks op Docker Hub gecontroleerd:
  - Index: `sha256:3045f95ca6307957bb01fda9d2a49666d5f78c393c0c5b9c94c6dcabcf5c40d8`.
  - amd64: `sha256:e8d55aa8482c42abf247f2f4c21b868464ca160bba726ca63a670a3817ad0ead`.
  - arm64: `sha256:cfbeb7055682a3eacaa16b3efe34eb0088c2485a1b311bd7270310f155a0ddbc`.
  Platformdigests exact gelijk aan de geteste definitieve lokale images.
- Niet uitgevoerd: browsermatrix, fysieke NAS-installatie, GitHub Actions, commit
  of Git-push. Docker Hub-webbeschrijving alleen lokaal voorbereid. Oudere tags
  en een eventuele latest-tag niet gewijzigd.
- Na publicatie dezelfde volledige scans rechtstreeks tegen
  `registry://ruudv/family-dashboard:0.2.1` uitgevoerd met respectievelijk
  `--platform linux/amd64` en `--platform linux/arm64`: elk dezelfde 92 pakketten,
  **0 critical, 0 high, 1 medium, 0 low**; uitsluitend BusyBox CVE-2025-60876.
  Beide exitcode 2 wegens die open melding. Dit is Docker Scout tegen de registry,
  geen bevestiging dat de asynchrone Docker Hub-webscan al is afgerond.

## Playwright-fouten in GitHub Actions — 31 oktober 2026

- Logs en WebKit-screenshot/trace van [run 41243103441](https://github.com/ruudverheijden/family-dashboard/actions/runs/41243103441)
  geïnspecteerd. Chromium slaagde; Firefox faalde op twee 48-pixelmetingen en
  kindmodus-overflow; WebKit faalde op dezelfde kindmodus-overflow.
- Automatisch vóór de fix onder Linux gereproduceerd: Firefox rapporteert
  47,99997 pixels voor een 48-pixelknop. Met `fonts-dejavu-core` gebruiken Firefox
  en WebKit DejaVu Sans als fallback; beide kindmodustests faalden dan opnieuw.
  Het raster werd circa 375,4 pixels breed bij 351 pixels beschikbare ruimte;
  de pagina kreeg een scrollbreedte van 401 bij een viewport van 390 pixels.
- Fix: begrensde rasterkolom en afbreekbare mobiele welkomstbalk. De bestaande
  minimum-aanraakmaat blijft 48 CSS-pixels; alleen de meetasserties krijgen
  0,001 pixel afrondingstolerantie. De kindmodusflow controleert nu ook kaartgrenzen
  en draait op 390×664, 750×342 en 768×1024.
- Automatisch na de fix: volledige Linux-browsermatrix **225/225 geslaagd**
  (75 per browser, 1052,14 seconden), zonder retries. Ubuntu 24.04 arm64 via
  `mcr.microsoft.com/playwright/python:v1.64.1-noble`, Python 3.12, Playwright 1.64.1,
  vastgepinde testdependencies en DejaVu Sans. Uitsluitend gekopieerde broncode,
  tijdelijke databases/caches en fictieve credentials; geen `.env` of echte data.
  De bekende pytest-playwright-deprecationwaarschuwing blijft zichtbaar.
- Aanvullend de mobiele WebKit-kindmodus **1/1 geslaagd** en de volledige
  paginascreenshot visueel geïnspecteerd: welkomstbalk, terugknop en alle kaarten
  passen binnen de viewport; de taaktekst breekt af.
- Automatisch op de host: **107 backend-/unittests geslaagd, 4 opt-in Docker-tests
  overgeslagen**. Ruff lint/format, CSS-format, Prettier na `npm ci --ignore-scripts`,
  JavaScript-syntax, modulegrenzen en `git diff --check`: geslaagd.
- Niet uitgevoerd: nieuwe GitHub Actions-run op de fix, Linux amd64-browsermatrix,
  fysieke apparaten, commit of Git-push. De tijdelijke Linux-testcontainer is opgeruimd.

## Datum en dagovergang kinddashboard — 1 november 2026

- Fix: volledige datum bij de begroeting; kindmodus vraagt bij de dagovergang of
  terugkeer naar het tabblad vandaag op in de ingestelde tijdzone. De ouderweergave
  schuift mee als die vandaag toonde; bewust gekozen andere datums blijven behouden.
  Ook de opgeslagen ouderdatum voor terugkeer uit kindmodus schuift zo nodig mee.
- Automatisch: `tests/e2e/test_day_rollover.py` en de bestaande
  `test_child_mode_personal_tasks_routines_and_rewards`, samen **14/14 geslaagd**
  in Chromium en WebKit (33,22 seconden). De nieuwe regressies simuleren middernacht
  en terugkeer na een tijdsprong zonder timerticks; taken en routinestappen beginnen
  op de nieuwe dag onafgevinkt en de vorige dag blijft via de echte API afgevinkt.
  De bestaande flow controleert ook kaartgrenzen, overflow en aanraakmaten op
  390×664, 750×342 en 768×1024, nu met de extra datum.
- Automatisch: backend/units **107 geslaagd, 4 opt-in Docker-tests overgeslagen**.
  Ruff lint/format, CSS-opmaak, Prettier na `npm ci --ignore-scripts`,
  JavaScript-syntax, modulegrenzen en `git diff --check`: geslaagd.
- Browserstart binnen de sandbox mislukte vóór applicatiebezoek; de geslaagde
  browserrun hierboven is buiten de sandbox uitgevoerd met de geïsoleerde fixtures.
- Niet uitgevoerd: volledige browsersuite, Firefox, fysieke apparaten, een echte
  nachtelijke duurtest of deployment. De terugkeertest simuleert het visibility-event;
  zij test geen daadwerkelijke OS-sluimerstand. Geen handmatige visuele controle.

### Aanvullende controle ouderdashboard en routinedagen — 1 november 2026

- Opslag en selectie geïnspecteerd: routine-uitvoeringen zijn uniek per sjabloon,
  kalenderdag en persoon. Alleen ingestelde weekdagen vanaf de startdatum krijgen
  een uitvoering. Afvinken wijzigt uitsluitend die uitvoering en legt een
  historie-item met tijdstip vast; dagovergangen wissen die gegevens niet.
- Extra browserregressie: routine in oudermodus afvinken, naar een niet-ingeplande
  dag overgaan (geen uitvoering), doorgaan naar de volgende ingeplande dag
  (nieuwe ID en lege voortgang), terugbladeren naar de originele afgevinkte dag.
  De volledige oorspronkelijke uitvoering en historie inclusief tijdstip blijven
  ongewijzigd via de echte API.
- Definitieve run van `tests/e2e/test_day_rollover.py`: **10/10 geslaagd** in
  Chromium en WebKit, 18,13 seconden. Een eerdere versie van de nieuwe test
  gebruikte een onvolledige knopnaam; na correctie hierboven opnieuw uitgevoerd.
  Ruff lint/format en `git diff --check`: geslaagd.
- Geen verdere productielogica gewijzigd: de eerdere fix voor het volgen van
  vandaag omvat ook de ouderweergave. RT-03 en de gebruikersdocumentatie verduidelijkt.
  Geen deployment of controle tegen de echte gezinsdatabase uitgevoerd.


## Routines als onderdeel van agenda en dagoverzicht — 1 november 2026

- Geïmplementeerd: routinekaarten per ingeplande dag in dag-, drie dagen- en
  weekagenda, met tijdvenster in het rooster en zonder tijdvenster in een aparte
  rij erboven. Gedeelde overlapindeling met afspraken; korte kaarten houden een
  aanraakvlak van minimaal 48 pixels. Voltooide kaarten blijven zichtbaar als Klaar.
- Een agendakaart opent een paneel met dezelfde stappen/uitvoerings-ID's als de
  routinetab. Afvinken/heropenen, voortgang per persoon, actuele versies, externe
  wijzigingen, foutmelding na mislukte opslag, datumselectie en focusterugkeer
  zijn in de browser gecontroleerd. Het paneel is opgenomen in de bestaande
  invoerbewaking; hiervoor is geen afzonderlijke inactiviteitstest uitgevoerd.
- Het routineoverzicht toont alleen de gekozen dag. Lege dagen tonen één brede
  melding en zo mogelijk een knop naar de volgende routinedag. Routines beheren
  toont sjablonen met personen, weekdagen, startdatum en tijdvenster.
- Tijdvensters zijn optioneel. De editor heeft een expliciete keuze; beide velden
  leegmaken schakelt die ook uit. Eén ontbrekende tijd wordt geweigerd. Bestaande
  uitvoeringen en hun historie blijven onveranderd bij sjabloonbewerkingen.
- Automatisch: backend/units **110 geslaagd, 4 opt-in Docker-tests overgeslagen**.
  Ruff lint/format, CSS-format, Prettier, JavaScript-syntax, modulegrenzen en
  `git diff --check`: geslaagd. `npm ci --ignore-scripts` was in deze sessie uitgevoerd.
- De brede browserrun leverde **179 geslaagd en 1 fout** (322,43 seconden): WebKit
  blokkeerde lege optionele tijdvelden met native invalid-events, hoewel de
  geraadpleegde validity-status geldig leek. De expliciete tijdvensterkeuze en
  het uitschakelen van lege velden verhelpen dit; beide invoerroutes krijgen een
  regressietest. De volledige matrix is na deze correctie niet opnieuw gedraaid;
  alle getroffen routine- en kindmodusflows zijn opnieuw gekozen.
- Definitieve gerichte browserrun: **40/40 geslaagd** in Chromium en WebKit
  (89,98 seconden), met `pytest tests/e2e --browser chromium --browser webkit
  -k "routine or child_mode"`. Inclusief beide manieren om tijdvensters uit te
  schakelen, de definitieve compacte kaarten en de bestaande routine-editors.
- Handmatig visueel: mobiele screenshots van het paneel en de tijdlijn
  geïnspecteerd. Het paneel kreeg een ondoorzichtige achtergrond; lege foutmeldingen
  zijn verborgen. Korte tijdlijnkaarten zijn compacter gemaakt met tijd naast het
  routinelabel en zichtbare voortgang.
- De publieke HTML, kalender-/shell-JavaScript en CSS van de bestaande lokale
  server op poort 8081 kwamen bij controle overeen met de werkbestanden.
- Niet uitgevoerd: Firefox, fysieke apparaten, Linux-browsermatrix, Dockerchecks,
  nieuwe release/image, commit of push. Browserdata blijft tijdelijk en fictief;
  er zijn geen tests tegen de echte gezinsdatabase uitgevoerd.

## Volledig routinebereik na terugkeer naar de agenda — 1 november 2026

- Geïsoleerd gereproduceerd vóór de fix: na het dagelijkse routineoverzicht wordt
  bij terugkeer naar de weekagenda geen weekverzoek verstuurd totdat de volgende
  poll loopt. De regressie pauzeert de klok vóór herladen en faalde vervolgens
  op het ontbreken van dat weekantwoord binnen vijf seconden.
- Fix in `shell.js`: directe geforceerde verversing bij terugkeer naar de agenda,
  afwijzen van antwoorden die niet meer bij de actuele datum/periode passen en
  direct uitvoeren van een geforceerde verversing die tijdens een lopend verzoek
  werd gevraagd. Gewone polling wordt bij een lopend verzoek niet extra ingepland.
- Nieuwe browserregressies: volledige week direct na het routineoverzicht, een
  vertraagd dagantwoord dat pas na terugkeer arriveert en een dagelijkse routine
  vanaf vandaag in drie dagen en de volledige volgende week. Datums vóór de
  startdatum krijgen geen uitvoering. De zes gerichte controles slaagden in
  Chromium en WebKit (vier in 7,55 seconden, twee in 3,92 seconden).
- Lokale state-API gecontroleerd: de dagelijkse routine start op 31 oktober 2026;
  de huidige kalenderweek eindigt op zondag 1 november. De week-API bevat voor
  die routine 31 oktober en 1 november. Deze controle gebruikt de normale
  state-API, die volgens het bestaande contract uitvoeringen kan aanmaken.
  De startdatum en weekdagen zijn niet aangepast.
- Backend/units: **110 geslaagd, 4 opt-in Docker-tests overgeslagen** (3,54 seconden).
  Ruff lint/format, CSS-opmaak, Prettier, JavaScript-syntax, modulegrenzen en
  `git diff --check`: geslaagd. Geen test gebruikt de echte gezinsdatabase.
- Volledige browseracceptatie na de fix: **188/188 geslaagd** in Chromium en
  WebKit (94 per browser, 355,61 seconden), zonder retries. Inclusief alle nieuwe
  bereikregressies, bestaande navigatie, kalender, routinepaneel, kindmodus,
  beloningen, inactiviteit, formulieren en verbindingsherstel. Alleen de bestaande
  pytest-playwright-deprecationwaarschuwing. Dit vervangt de eerdere gedeeltelijk
  geslaagde browserrun als meest recente volledige verificatie.
- De lokale server op 8081 levert de nieuwe `shell.js` byte voor byte gelijk aan
  het werkbestand. Een reeds geopend tabblad moet de gewijzigde JavaScript-module
  opnieuw laden. Firefox, fysieke apparaten en Dockerchecks zijn niet uitgevoerd.

## Concrete oorzaak en herstel van ‘Naar bed’ — 1 november 2026

- De echte lokale database alleen-lezen onderzocht. De dagelijkse routine had de
  juiste planning, maar tien toekomstige uitvoeringen (twee personen, 2–6 november)
  bevatten nog de oudere naam ‘Ochtend’, 07:00–08:00 en oude stappen. De eerdere
  navigatiefix loste deze opgeslagen toekomstige snapshots niet op.
- Vóór de codewijziging een consistente SQLite-back-up gemaakt:
  `backups/before-future-routine-repair-2026-11-01-e05c6c59.db` (0600; map genegeerd
  door Git). De bestaande vijf beschermde routine-uitvoeringen en de complete
  historie- en puntentabellen zijn met SHA-256 vastgelegd voor vergelijking.
- Planner herstelt voortaan toekomstige routines zonder vinkjes, afvinkhistorie of
  puntenboekingen naar het actuele sjabloon, binnen de bestaande transactie. Een
  gewijzigd uitvoeringsversienummer weigert oude stapindices. Heropenen beschermt
  de oorspronkelijke uitvoering via zijn historie. Vervallen, onaangeraakte plannen
  worden verborgen en kunnen niet vanaf een oude kaart worden voltooid; de records
  worden niet verwijderd. Vandaag en eerdere uitvoeringen worden niet herschreven.
- Bij routinewijzigingen gebeurt dit in dezelfde transactie als opslag, historie en
  verzoekdeduplicatie. Bestaande verouderde toekomstplannen worden ook bij normaal
  inhalen/ophalen hersteld. Er is geen handmatige SQL-update op de echte data gebruikt.
- Het lokale proces heeft na herladen tien lege toekomstplannen gecorrigeerd. Vergelijking
  met de back-up bevestigt uitsluitend wijzigingen op 2–6 november, met lege voortgang
  en één versieverhoging. Alle achttien gecontroleerde toekomstige uitvoeringen van
  ‘Naar bed’ bevatten daarna de juiste naam en 18:30–19:30. De beschermde uitvoeringen,
  historische tabel en puntentabel zijn exact gelijk gebleven.
- De echte lokale week-API voor 2–8 november levert ‘Naar bed’ op alle zeven dagen,
  twee personen per dag, 18:30–19:30 en de vier juiste stappen. Dit is een controle
  tegen de lokale installatie; alle geautomatiseerde tests gebruiken fictieve,
  geïsoleerde databases. De normale state-API kan geplande uitvoeringen aanmaken.
- Backend/units: **118 geslaagd, 4 opt-in Docker-tests overgeslagen** (4,28 seconden).
  Acht nieuwe API-regressies dekken herhaald wijzigen, oude browserversies, gedeeltelijk/
  volledig voltooide en heropende uitvoeringen, punten/historie, gewijzigde weekdagen,
  personen, startdatum, archivering en heractivering zonder records te verwijderen.
- De gerichte browserreproductie met een eerder bekeken ochtendwerkweek die naar
  elke avond verhuist slaagt in Chromium en WebKit (**2/2**, 5,13 seconden), inclusief
  de juiste stappen in het paneel en behoud van bestaande eerdere snapshots.
- Ruff lint/format, CSS-opmaak, Prettier, JavaScript-syntax, modulegrenzen en
  `git diff --check`: geslaagd. Geen Firefox, fysieke apparaten of Dockerchecks uitgevoerd.
- Definitieve routine-/kindmodusacceptatie: **50/50 geslaagd** in Chromium en
  WebKit (97,30 seconden), zonder retries. Inclusief aparte kaarten en paneelstappen
  voor een beschermde oude uitvoering naast een gewijzigd toekomstplan voor een
  andere persoon. Een bestaande stapassertie is op de juiste routinekaart gericht,
  omdat twee routines dezelfde stapnaam bevatten. De volledige overige browsermatrix
  is na deze snapshotwijziging niet opnieuw uitgevoerd.

## Routinecarrousel en klokken in kindmodus — 2 november 2026

| Controle | Resultaat |
|---|---|
| Kindmodusregressie met vaste klokpositie, `.venv/bin/python -m pytest tests/e2e/test_dashboard.py -k child_mode_personal_tasks_routines_and_rewards --browser chromium --browser webkit -q` | **6 geslaagd** (drie viewports per browser) |
| Firefox | Niet gevalideerd: Playwright Firefox start niet (`Could not find profile folder`), ook niet na herinstallatie en gebruik van `/tmp` |
| CSS, `.venv/bin/python tools/format_css.py --check` | Geslaagd |
| JavaScript-opmaak, `npm run format:check` | Geslaagd |
| JavaScript, `node --check app/static/app.js && node --experimental-vm-modules tools/check_frontend.mjs` | Geslaagd; 23 modules geparseerd/gekoppeld, geen cyclische imports |
| Ruff, `.venv/bin/ruff check tests/e2e/test_dashboard.py && .venv/bin/ruff format --check tests/e2e/test_dashboard.py`; diff, `git diff --check` | Geslaagd |

De browserregressie controleert de lopende routine, automatisch doorschakelen naar
de volgende starttijd en daarna een routine zonder tijd, de analoge en digitale
starttijdklok, de actuele bovenbalkklok en navigatie vooruit en terug. Een extra lange,
meerregelige routinetitel controleert dat de klok niet horizontaal of verticaal verspringt.
Geen handmatige apparaatcontrole uitgevoerd.

## Kinddashboard als hoofdnavigatietab — 2 november 2026

| Controle | Resultaat |
|---|---|
| Kinddashboard en hoofdnavigatie, `.venv/bin/python -m pytest tests/e2e/test_dashboard.py -k child_mode_personal_tasks_routines_and_rewards --browser chromium --browser webkit -q` | **6 geslaagd** (drie viewports per browser) |
| Terugkeer naar de ouderplanner, `.venv/bin/python -m pytest tests/e2e/test_day_rollover.py -k child_day_rollover --browser chromium -q` | **2 geslaagd** |
| Spelletjes en terug naar het kinddashboard, `.venv/bin/python -m pytest tests/e2e/test_games.py -k game_price_admin_and_child_entry --browser chromium -q` | **1 geslaagd** |
| JavaScript-, CSS- en Ruff-controles | Geslaagd |

De kindmodus opent nu een eigen tabblad naast de gewone hoofdtabbladen. De actuele
tijdklok blijft in de normale bovenbalk; de aparte knop om naar de ouderweergave te
gaan is verwijderd. De Kalender-tab herstelt de eerder geopende planner. Op smalle
schermen blijven de hoofdnavigatie en klok zichtbaar en voldoen de knoppen aan de
minimale aanraakmaat.


## Spelletjes als puntenbeloning — 2 november 2026

Automatisch gecontroleerd tegen de gecombineerde werkmap, met uitsluitend
fictieve profielen, tijdelijke databases en een lokale fictieve Immich-server:

| Controle | Uitgevoerd resultaat |
|---|---|
| `.venv/bin/python -m pytest -q` | **129 geslaagd, 4 overgeslagen**; containercontroles niet uitgevoerd |
| Nieuwe API-regressies `tests/test_games.py` | **8 geslaagd**, onderdeel van de backendrun |
| Spelletjes + betrokken navigatie: `.venv/bin/python -m pytest tests/e2e/test_games.py tests/e2e/test_dashboard.py -k 'game or child_mode_personal or points_reward_request or navigation_responsive or iphone13_touch' --browser chromium --browser webkit -q --tracing retain-on-failure --screenshot only-on-failure` | **36 geslaagd, 2 gefaald**; alle 16 spelletjesgevallen geslaagd. De twee fouten waren een dubbelzinnige saldo-selector in de bestaande beloningstest, door hetzelfde saldo in verborgen beheerinhoud. Selector gericht op `.rewards-summary`. |
| Hertest na die selectorcorrectie: `tests/e2e/test_dashboard.py -k points_reward_request --browser chromium --browser webkit -q` | **2 geslaagd**; daarmee zijn alle 38 betrokken gevallen over deze run en hertest geslaagd |
| `.venv/bin/ruff check .` en `.venv/bin/ruff format --check .` | Geslaagd |
| `.venv/bin/python tools/format_css.py --check` | Geslaagd, bestaande CSS-regelvolgorde behouden |
| `npm ci --ignore-scripts` en `npm run format:check` | Geslaagd |
| `node --check app/static/app.js` en `node --experimental-vm-modules tools/check_frontend.mjs` | Geslaagd; **23 modules**, geen cyclische imports |
| `git diff --check` | Geslaagd |
| Firefox-startpoging bij spelletjesmatrix | Niet gevalideerd: Playwright Firefox stopt vóór de tests met `Could not find profile folder` |

De speltests omvatten aankoop, onvoldoende saldo en reserveringen, beheerrechten,
prijsconflicten, twee gelijktijdige aankopen, idempotente verzoeken en zetten,
servergestuurd verlopen en stoppen, verborgen Memory-kaarten, alle drie
speldoelen, hervatten met dezelfde eindtijd, visuele orkestreeksen, mislukte
foto-preflight zonder afschrijving, behoud van andere instellingsconcepten en
onzekere HTTP-antwoorden na een al verwerkte aankoop/zet. De browsercontrole
gebruikt 390×664, 750×342 en 768×1024 en controleert ook de bestaande responsive
hoofdnavigatie en kindmodus. De navigatietest controleert zichtbare tabs, omdat
het gelijktijdig toegevoegde kinddashboardtab in de ouderweergave verborgen is.

Een eerder gestarte volledige browsermatrix is afgebroken omdat de kindnavigatie
en bijbehorende tests tijdens die run gelijktijdig wijzigden. Daarna is de
bovenstaande gerichte set uitgevoerd. De volledige overige browsermatrix is
na de laatste gecombineerde wijzigingen niet opnieuw afgetekend.

**Niet handmatig uitgevoerd:** fysieke touchscreens, hoorbare kwaliteit van de
synthetische dierentonen, de laatste-30-secondenaftelling, automatische
inactiviteitsonderdrukking en de echte Immich-installatie. Verlopen is wel via
de API getest. De browserproeven gebruiken testfoto's, geen persoonlijke albums.

## Confetti bij routine-stappen in kinddashboard — 2 november 2026

| Controle | Resultaat |
|---|---|
| `.venv/bin/python -m pytest tests/e2e/test_dashboard.py -k 'child_mode_personal_tasks_routines_and_rewards and size0' --browser chromium -q` | **1 geslaagd** |
| `node --check app/static/app.js` en `node --experimental-vm-modules tools/check_frontend.mjs` | Geslaagd; **23 modules**, geen cyclische imports |
| `npm run format:check`, Ruff voor de aangepaste E2E-test en `git diff --check` | Geslaagd |

De kindmodusregressie bevestigt dat zowel een gewone kindtaak als een afzonderlijke
routine-stap dezelfde confetti-animatie activeert. De bestaande routineviering blijft
voorbehouden aan het voltooien van de volledige routine.


## Dierenorkest: voorbereiding en geluidsknop — 2 november 2026

- Automatisch: `tests/e2e/test_games.py -k orchestra --browser chromium --browser webkit -q`
  geeft **8 geslaagd**. Naast het volledige spel controleert een gepauzeerde
  Playwright-klok de cijfers 3, 2 en 1 op telkens één seconde, daarna exact
  1,5 seconde zonder dier-aanwijzing en vervolgens de start van de reeks.
- Dezelfde regressie controleert op 390×664, 750×342 en 768×1024 dat de
  geluidsknop een icoon en toegankelijke aan/uit-status heeft, naast Stoppen
  staat en tijdens de overlay bedienbaar blijft. Schakelen onderbreekt de
  aftelling niet; herhaling en volgende rondes starten zonder nieuwe aftelling.
  Stoppen ruimt de presentatie-timers op zonder browserfouten.
- Automatisch: backendrun **129 geslaagd, 4 containercontroles overgeslagen**;
  Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax en modulegrenzen
  (**23 modules**, geen cycli) en `git diff --check` geslaagd.
- Geen nieuwe handmatige apparaat- of geluidscontrole uitgevoerd. Firefox
  is voor deze aanpassing niet opnieuw geprobeerd; de eerdere startbeperking
  blijft open. De overige volledige browsermatrix is niet herhaald.

- Aanvullend automatisch: `tests/e2e/test_games.py -k 'maze_purchase or game_price_admin'
  --browser chromium --browser webkit -q` geeft **8 geslaagd** voor de gedeelde
  spelkop, sessiebediening en de doolhof-layout op de drie schermformaten.

## Voltooid-geluid bij taken en routines

- `.venv/bin/python -m pytest tests/e2e/test_dashboard.py -k child_mode_personal_tasks_routines_and_rewards --browser chromium --browser webkit -q`: **6 geslaagd**. Een gemockte Web Audio-context bevestigt dat voltooien van een taak en routinestap het gewone geluid start, heropenen stil blijft en alleen de laatste routinestap in het kinddashboard het extra supersonische geluid afspeelt.
- `npm run format:check`, `npm run check:modules`, Ruff voor de aangepaste E2E-test en `git diff --check`: geslaagd; **23 modules**, geen cycli.
- Het supersonische geluid is het Pixabay-effect [Success 1](https://pixabay.com/sound-effects/film-special-effects-success-1-6297/) van Leszek_Szary (Freesound), onder de Pixabay Content License; lokaal opgenomen als `app/static/audio/routine-success-6297.mp3`. De browserregressie bevestigt dat het MP3-bestand wordt opgehaald en gedecodeerd. De hoorbare klank is niet handmatig op fysieke apparaten beoordeeld.


## Dierenorkest: vensterbrede blur en aftellen per ronde — 2 november 2026

- Automatisch: `tests/e2e/test_games.py -k orchestra --browser chromium --browser webkit -q`
  geeft **8 geslaagd**. De aangepaste regressie controleert een transparante
  blur van 12px, dekking tot de spelvensterrand, een volledig zichtbaar en
  gecentreerd cijfer op 390×664, 750×342 en 768×1024, en 3–2–1 plus 1,5 seconde
  rust bij zowel de eerste als de volgende ronde. De volledige spelstroom met
  zes reeksen slaagt in beide browsers. Handmatig herhalen binnen een ronde
  start zonder nieuwe aftelling; stoppen ruimt de timers en scrollblokkering op.
- Visuele controle: Chromium-screenshots van de daadwerkelijke spelmodal op
  390×664 en 750×342 bekeken. De blur volgt de buitenrand zonder binnenrechthoek;
  het cijfer is ook liggend volledig zichtbaar. Geluid en Stoppen blijven erboven
  bedienbaar. Dit is screenshotcontrole, geen fysieke touchscreenacceptatie.
- Backend: **129 geslaagd, 4 containercontroles overgeslagen**. Ruff lint/opmaak,
  CSS-opmaak, Prettier, JavaScript-syntax en modulegrenzen (**23 modules**, geen
  cycli), plus `git diff --check`: geslaagd.
- Firefox, fysieke apparaten en hoorbare geluidskwaliteit niet opnieuw getest.
  De volledige overige browsermatrix is voor deze kleine frontendwijziging
  niet herhaald. Deze wijziging vervangt de eerdere startaftelling die alleen
  bij een nieuw spel werd getoond.


## Dierenorkest: foutfeedback en echte dieropnames — 2 november 2026

- Backendrun: **129 geslaagd, 4 containercontroles overgeslagen**. De bestaande
  API-regressie controleert nu ook `feedback=mistake` na een foute keuze en het
  wissen daarvan na een juiste keuze.
- `tests/e2e/test_games.py -k 'mistake or local_audio or recording_can_play'
  --browser chromium --browser webkit -q`: **8 geslaagd**. Met geluid aan/uit
  worden foutoverlay, exact 2 seconden feedback, het juiste foutbestand,
  opnieuw aftellen, dezelfde ronde, ongewijzigd puntensaldo en herstel na een
  juiste keuze gecontroleerd. Beide browsers decoderen alle vijf lokale WAV's
  met de verwachte duur en zonder clipping. Een afzonderlijke test bevestigt
  dat de echte opname na inschakelen van geluid daadwerkelijk kan starten.
- `tests/e2e/test_games.py -k 'orchestra_visual or orchestra_countdown'
  --browser chromium --browser webkit -q`: **8 geslaagd** voor het volledige
  spel, aftellen per ronde, blur, headerbediening en de drie schermformaten.
- Visuele screenshotcontrole: foutoverlay in Chromium op 390×664 en 750×342
  bekeken; tekst en retry-symbool zijn volledig zichtbaar, de vensterbrede blur
  blijft intact en Geluid/Stoppen zijn bereikbaar. Geen fysieke apparaatcontrole.
- De vijf WAV-bestanden zijn lokaal opgenomen. De vier dieropnames zijn op hun
  primaire Freesound-pagina als CC0 gecontroleerd; bronnen en bewerkingen staan
  in `ORCHESTRA_AUDIO.md`. Piekniveau na bewerking is 0,60 voor de dieren; het
  eigen foutgeluid is zachter. Totale bestandsgrootte ongeveer 115 kB.
- Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax en modulegrenzen
  (**24 modules**, geen cyclische imports), plus `git diff --check`: geslaagd.
- Niet uitgevoerd: luisteren via de speakers van het uiteindelijke scherm,
  fysieke touchscreens, Firefox en de volledige overige browsermatrix.
  Geautomatiseerd starten/decoderen bewijst afspeelbaarheid; luisteracceptatie
  van herkenbaarheid en volume op het echte apparaat blijft handmatig open.


## Dierenorkest: dierenfeest, geluid standaard aan en herhaalicoon — 2 november 2026

- Automatisch: `tests/e2e/test_games.py -k orchestra --browser chromium --browser
  webkit -q`: **22 geslaagd**. De volledige zesrondenflow controleert het feest
  uitsluitend bij spelvoltooiing, 42 icoontjes met precies kikker/poes/hond/kuiken,
  zichtbare animatie-opacity, leesbare inhoud op 390×664, 750×342 en 768×1024,
  automatisch en handmatig sluiten en de rustige variant bij minder beweging.
  Een bewust vertraagd terminale-sessieantwoord mag de viering niet afbreken.
- Dezelfde set controleert standaard ingeschakeld geluid (ook echt afspelen na
  alleen de aankoopknop), expliciet dempen, foutfeedback en de herhaalknop met
  een zichtbaar SVG-icoon van minimaal 36px en toegankelijke naam.
- Automatisch: `tests/e2e/test_dashboard.py -k
  routine_completion_celebrates_only_the_last_step_with_rotating_variants
  --browser chromium --browser webkit -q`: **2 geslaagd**. De bestaande routine-
  animaties behouden tien wisselende thema's en niet-herhalende boodschappen.
- Visueel: Chromium-screenshots van het dierenfeest op 390×664 en 750×342
  bekeken met lopende animatie, plus de grote herhaalknop op mobiel. Alle vier
  de dieren zijn zichtbaar; tekst en sluitknop passen binnen de spelmodal.
- Backendrun: **129 geslaagd, 4 containercontroles overgeslagen**. Ruff lint en
  opmaak, CSS-opmaak, Prettier, JavaScript-syntax en modulegrenzen (**24 modules**,
  geen cycli), plus `git diff --check`: geslaagd. Een reeds gewijzigde kloktest
  is daarbij uitsluitend met Ruff geformatteerd; bestaande inhoud behouden.
- De gebruiker heeft de nieuwe dierengeluiden in deze chat goedgekeurd.
  Geen nieuwe fysieke touchscreen- of Firefox-controle en geen volledige
  overige browsermatrix uitgevoerd.


## Dierenorkest: ruimere popup en gecentreerde onderbediening — 2 november 2026

- Automatisch: `tests/e2e/test_games.py -k orchestra --browser chromium --browser
  webkit -q`: **24 geslaagd**. De uitgebreide layoutcontrole gebruikt 390×664,
  750×342, 768×1024 en 1280×900. Ze controleert het muziekicoon, de horizontaal
  gecentreerde herhaalknop, minstens 16px ruimte tussen uitleg/bord/onderbediening,
  ruimte onder de knop en een breder venster op grotere schermen. De bestaande
  timing-, foutfeedback-, audio- en dierenvieringstests slagen eveneens.
- Visueel: Chromium-screenshots van de actieve popup op 390×664, 750×342 en
  1280×900 bekeken. De titel heeft muzieknoten, uitleg en knoppen hebben meer
  ruimte, en Opnieuw staat midden onderaan. De lage liggende variant heeft vier
  dieren naast elkaar en behoudt zichtbare ondermarge. Ook de viering is in deze
  formaten via de tijdelijke screenshotrun uitgevoerd (**3 geslaagd**).
- Backendrun: **129 geslaagd, 4 containercontroles overgeslagen**. Ruff lint en
  opmaak, CSS-opmaak, Prettier, JavaScript-syntax en modulegrenzen (**24 modules**,
  geen cycli), plus `git diff --check`: geslaagd.
- Geen fysieke apparaat- of Firefox-controle en geen volledige overige
  browsermatrix uitgevoerd. De layoutaanpassing is op Dierenorkest begrensd.

## Release 0.3.0 — 3 november 2026

- Backend: 129 geslaagd, 4 optionele containercontroles overgeslagen.
- Ruff lint en opmaak, CSS-opmaak, Prettier, JavaScript-syntax en modulegrenzen
  (24 modules, geen cycli), en `git diff --check`: geslaagd.
- De release-image is met een vernieuwde basisimage en zonder automatische
  Git-bronmetadata gebouwd voor Linux amd64 en arm64. Beide varianten zijn lokaal
  gestart en gaven via `/api/health` status 200 en versie `0.3.0`.
- Browsermatrix voor 0.3.0: 240 geslaagd, 4 mislukt en 122 fouten.
  De twee varianten van de test voor een routine zonder tijdvenster mislukten
  in Chromium en WebKit. Firefox kon niet starten (122 tests).

## Compose gebruikt standaard latest — 5 november 2026

- `docker compose config` met een fictief wachtwoord en zonder lokale `.env`
  bevestigt dat beide services standaard `latest` gebruiken en de expliciete
  override naar `0.3.0` respecteren. De volledige Compose-voorbeelden in de
  README en het Docker Hub-overzicht zijn identiek aan `compose.yaml`.
- Beide lokale Docker-tags verwijzen naar dezelfde 0.3.0-image. Docker Hub
  weigerde de push met `insufficient_scope`; de publicatie is niet bevestigd.
- Bij de volgende poging zijn `0.3.0` en `latest` gepubliceerd. Controle op
  Docker Hub bevestigde voor beide tags Linux amd64 en arm64 en dezelfde digest:
  `sha256:d7cac0393ebaea1d9922ebc47885e7bacfd8639ebd3272baa71e432f90a94442`.

## Hoofdnavigatie na een frontendupdate — 5 november 2026

- Backend: 130 geslaagd, 4 optionele containercontroles overgeslagen.
  De regressietest bevestigt dat een wijziging in een geneste navigatiemodule
  het adres van de volledige moduleboom wijzigt.
- Playwright: de regressietest voor wisselen tussen Immich en Spelletjes
  is geslaagd in Chromium en WebKit.
- Ruff lint en opmaak, CSS-opmaak, Prettier, JavaScript-syntax, modulegrenzen
  en `git diff --check` zijn geslaagd.
- De installatie van de gebruiker is niet bijgewerkt of handmatig gecontroleerd.

## Spelletjes-icoon in de hoofdnavigatie — 5 november 2026

- Playwright (UI-01): 8 controles geslaagd in Chromium en WebKit op 390, 760,
  761 en 850 px. Het gamepad-icoon blijft zichtbaar met en zonder tablabels.
- Visueel: Chromium-schermafbeeldingen op 390 en 850 px bekeken.
- Ruff lint en opmaak, Prettier, JavaScript-syntax, modulegrenzen en
  `git diff --check` zijn geslaagd.

## Browseracceptatie voor 0.3.1 — 11 november 2026

- De GitHub-traces bevestigen overlappende navigatie en klok, horizontale
  overflow in kindmodus, een te smal aanraakdoel en een verouderde beloningenlijst
  na een gelijktijdige verversing. De Immich-test las een tweede module-instantie
  en de routinetest kon de weekagenda controleren terwijl de dagagenda nog laadde.
- Lokaal op macOS: 38 gerichte Playwright-controles geslaagd in Chromium en
  WebKit, plus de gecontroleerde verversingsregressie in beide browsers. Firefox
  kon lokaal geen tijdelijk browserprofiel openen. De backend gaf 130 geslaagde
  tests en 4 overgeslagen optionele containercontroles.
- GitHub Actions-run 43085992906 op `d1a7f30`: Chromium, Firefox en WebKit
  geslaagd met 124 tests per browser. Na de overstap naar Node.js 24 zijn de
  backend- en containerjobs op `932b0ef` geslaagd. De Chromium-job van run
  43088318352 gaf 124 geslaagde tests en uploadde het Playwright-artefact.

## Android-touchscreen als prestatiedoel — 4 december 2026

- Documentcontrole: de actuele fabrikantpagina van de iiyama TW2223AS-B3P
  geraadpleegd en het referentieprofiel met bronlink opgenomen in requirements.
  UI-13 en PERF-01–PERF-04 zijn P0-eisen met open acceptatiestatus;
  `TESTING.md` beschrijft de fysieke meetprocedure.
- Automatisch: `git diff --check` geslaagd voor de documentatiewijzigingen.
- Alleen documentatie gewijzigd; geen backend- of browsertests uitgevoerd.
  De gemelde traagheid is niet gereproduceerd of opgelost. De werkelijke
  hardware-/softwareversie van het gebruikersscherm, reactietijden, framerates
  en 72-uursstabiliteit zijn niet gemeten.

### Fullscreen en keuze browser/app — 4 december 2026

- Documentcontrole: iiyama-handleiding voor kiosk-URL-weergave, Fully Kiosk-
  documentatie over Android WebView en Google-documentatie over PWA-installatie
  geraadpleegd. UI-14 legt fullscreen vast; browser/app blijft een open keuze.
- Broncodecontrole: geen webappmanifest of `requestFullscreen`-implementatie
  gevonden onder `app/`. Een installeerbare fullscreen-PWA is niet gerealiseerd.
- Geen fysieke fullscreencontrole of vergelijking tussen Chrome, iiyama-kiosk
  en Fully Kiosk uitgevoerd. Er is geen prestatiewinst aangetoond.

### Camerabeweging en HA-schermactivering — 4 december 2026

- Documentcontrole: officiële HA Fully Kiosk-integratie en Fully-documentatie
  over detectie, externe camera's en schermactivering geraadpleegd. De
  fabrikantpagina vermeldt geen ingebouwde camera. UI-15 en HA-08 toegevoegd;
  Fully Kiosk PLUS aanbevolen, appkeuze blijft open.
- Geen apparaat, camera, HA-integratie of deurbelautomatisering geconfigureerd
  of getest; prestaties met detectie en activering vanuit slaap zijn onbevestigd.

### Lokale meting van de weekagenda — 4 december 2026

Een geïsoleerde proef in desktop-Chromium met 100 fictieve afspraken gaf een
mediane HTML-opbouwtijd van 72,5 ms. Bij hergebruik van zes datumformatters
was dat 3,1 ms met identieke HTML. Zie het [verbeterplan](FRONTEND_PERFORMANCE.md)
voor de omstandigheden, beperkingen en fysieke vervolgmetingen. Android,
tiklatentie, framerate en duurstabiliteit zijn hiermee nog niet gemeten.

## Eerste frontendoptimalisaties — 4 december 2026

- De drie nieuwe Chromium-regressies faalden vóór de wijziging op formatteraantal
  en het vervangen van iframe/foto. Na de wijziging slagen deze controles,
  inclusief vervanging bij een gewijzigde HA-bestemming en het verwijderen van
  een ingetrokken fotolijst. Testgegevens en servers zijn geïsoleerd.
- Backendtests geven 130 geslaagd en 4 overgeslagen optionele containercontroles.
  Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax, modulecontrole
  (24 modules, geen cycli) en `git diff --check` slagen.
- Gerichte Chromium/WebKit-run voor formatter-/integratiebehoud, foto's, klok,
  dagovergang en routines geeft 69 geslaagd en één geometriefout op de mobiele
  dagagenda (routinehoogte tijdelijk 0). De gerichte herhaling van dat geval
  en de drie bijgewerkte prestatieregressies geeft 4 geslaagd. De oorzaak van
  de eenmalige geometriefout is niet vastgesteld.
- De desktopproef met 100 afspraken geeft na wijziging 2,1 ms mediane HTML-opbouw,
  tegenover 72,5 ms vóór wijziging. Geen fysieke Android-/camera-/fullscreen-
  acceptatie, deurbeltest of 72-uursduurtest uitgevoerd.
- Uitgebreidere definitieve browserrun voor `test_frontend_performance.py`,
  `test_games.py` en `test_dashboard.py` geeft **188 geslaagd** in Chromium en
  WebKit (319 seconden). Dit omvat navigatie, spellen, timezonefilters,
  gebruikersinvoer, synchronisatie/conflicten en de nieuwe integratieregressies.

## Herbeoordeling van frontend en state-opvraag — 4 december 2026

- Desktop-Chromium op de gewijzigde werkboom met 100 zichtbare afspraken gaf
  5,8 ms mediane render inclusief synchrone layout. Met 900 extra afspraken
  buiten beeld was dit 16,7 ms bij hetzelfde aantal DOM-elementen.
- De weekopvraag op tijdelijke SQLite-data gaf circa 179 ms bij het huidige
  schema en circa 6,2 ms met twee extra historie-/puntenindexen. Het queryplan
  gebruikte beide indexen en de volledige antwoorden waren gelijk.
- In Chromium bleef na opnieuw kiezen van de actieve Immich-tab de eerste van
  twee testfoto's staan na het verstrijken van het ingestelde dia-interval.
- [Meetopzet en vervolgplan](FRONTEND_PERFORMANCE.md). Deze ronde bestond uit
  analyse en geïsoleerde proeven. Fysieke Android-acceptatie blijft open.

## Tweede prestatieronde — 4 december 2026

- Backendtests geven 131 geslaagd en 4 overgeslagen optionele containerchecks.
  Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax en modulecontrole
  slagen. De indexregressie bevestigt behoud van historie, idempotente upgrade
  van bestaande opslag en gebruik van de indexen in de queryplannen.
- Browserrun voor de nieuwe prestatieregressies, foto's, routines en dagovergang
  gaf 57 geslaagd en één mobiele geometriefout. De geometrie werd via een
  elementhandle gemeten die door polling losgemaakt kon worden. De test
  selecteert en meet nu in één browsertaak. Aanvullende Chromium/WebKit-tests
  voor beloningen, kindmodus, conceptinvoer en synchronisatie geven 12 geslaagd.
- De vijf prestatieregressies slaagden ook in een afzonderlijke WebKit-run.
- Desktopmeting met 1.000 afspraken geeft 6,8 ms voor render inclusief layout
  tegenover 16,7 ms vóór deze ronde. Tijdelijke SQLite-weekopvraag met de
  geïmplementeerde indexen geeft circa 7,8 ms. De fysieke apparaatacceptatie,
  camera-/HA-bediening en duurtest blijven open.
- Na de testcorrectie slaagt de volledige routine-agendarun in Chromium en
  WebKit met 32 controles, inclusief de eerder falende mobiele geometrie.

## Docker Hub-release 0.3.2 — 4 december 2026

Releasecommit `14c6e49ff78ef9bc8ce18a684ae1ba49fb5a66b2` is gecontroleerd in
[workflow 47324683538](https://github.com/ruudverheijden/family-dashboard/actions/runs/47324683538).
Backendchecks slagen met 131 tests en 4 overgeslagen optionele controles.
Chromium, Firefox en WebKit slagen elk met 129 tests. De containerjob slaagt,
inclusief de drie expliciete containerregressies en Compose-healthcheck.

De numerieke tag `ruudv/family-dashboard:0.3.2` is gepubliceerd en rechtstreeks
in Docker Hub geverifieerd voor Linux amd64 en arm64 met digest
`sha256:55bab5c0861555765ddbceb2c8d502b6e45172b33619c4a69a6808c379774221`.
De publicatiejob faalde daarna bij het vervangen van `latest`, omdat Docker Hub
voor die bestaande tag immutability afdwingt. De verificatiestap voor beide tags
is daardoor overgeslagen. Rechtstreekse registrycontrole bevestigt dat `latest`
nog digest `sha256:d7cac0393ebaea1d9922ebc47885e7bacfd8639ebd3272baa71e432f90a94442`
heeft. Gebruik de expliciete tag `0.3.2` voor deze release. Het repositorybeleid
moet bijwerken van `latest` toestaan om die tag naar deze versie te verplaatsen.
De bestaande versietag opnieuw publiceren is hiervoor niet nodig. De installatie
van de gebruiker is niet bijgewerkt of fysiek getest.

### Herstelde publicatie van latest — 4 december 2026

Na het wijzigbare tagbeleid is uitsluitend de mislukte publicatiejob herhaald
in workflow 47324683538, poging 2, voor dezelfde releasecommit `14c6e49`.
De publicatie en verificatiestap zijn geslaagd. Rechtstreekse registrycontrole
bevestigt dat `0.3.2` en `latest` beide Linux amd64 en arm64 bevatten en digest
`sha256:d3926e8d371066645d093694f1f1bdc19864fa3aa08455ad924622ca24c0829d`
hebben. De herhaalde build heeft een nieuwe digest en heeft beide tags bijgewerkt.
De eerdere digest blijft de oorspronkelijke build identificeren. De bestaande
backend-, container- en browserresultaten gelden voor dezelfde broncommit.

## Versie in Beheer en opstartlog — 4 december 2026

- Eén backendbron in `app/version.py` levert de versie voor `/api/health`, de
  bij paginalading ingevoegde paginametadata en de INFO-melding via de
  Uvicorn-logger tijdens startup. Beheer toont de versie onder beide tabs.
- Backendtests geven 132 geslaagd en 4 overgeslagen optionele containerchecks.
  De nieuwe test vergelijkt health, paginametadata en opstartlog met dezelfde
  versiebron. Chromium en WebKit geven elk een geslaagde footercontrole.
- Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax, modulecontrole en
  `git diff --check` slagen. Geen nieuwe image gepubliceerd of geïnstalleerd.

## Weer naast de klok — 4 december 2026

- Backendtests geven 133 geslaagd en 4 overgeslagen optionele containerchecks.
  Met fictieve Open-Meteo-antwoorden zijn zoeken vanuit Beheer, configuratie,
  0 °C, een ontbrekende neerslagkans, hergebruik van de gedeelde cache en uitval
  vóór en na een plaatswijziging gecontroleerd.
- Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax, modulecontrole
  en `git diff --check` slagen.
- De geselecteerde Playwright-tests voor weer en klok kwamen niet voorbij
  het starten van Chromium, Firefox en WebKit in de lokale sandbox.
  Live Open-Meteo-verzoeken en fysieke iiyama-bediening zijn niet geverifieerd.

## Gezamenlijk spaardoel — 4 december 2026

- Backendtests geven 135 geslaagd en 4 overgeslagen optionele containerchecks.
  De nieuwe API-regressies dekken gereserveerde sterren, gelijktijdige bijdragen,
  idempotentie, doelbedrag vergrendelen, terugboeken, annuleren, afronden,
  beheerrechten en het ongedaan maken van taakpunten na een bijdrage.
- Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax, modulecontrole
  en `git diff --check` slagen. De herstartte lokale testinstantie serveert de
  spaarmodule en het beheerendpoint met bestaande tijdelijke opslag.
- De toegevoegde Playwright-regressie kwam in de lokale sandbox niet voorbij
  het starten van Chromium. Browserbediening en het iiyama-scherm zijn nog open.

## Weerlocatie zoeken — 5 december 2026

- De herstartte lokale server geeft zoekresultaten voor Amsterdam via Open-Meteo.
  Een afzonderlijk live verzoek met dezelfde forecastintegratie levert 12 uur
  en 5 dagen gegevens. De API-tests en statische controles slagen.
- Handmatige invoer is beschikbaar bij een zoekstoring. De Playwright-test
  voor dat formulier is toegevoegd. Die flow is niet in de browser geverifieerd.

## Weer op de testserver — 5 december 2026

- De browsertestserver gebruikt vaste Open-Meteo-responsen bij de bron. De weerproeven
  sturen echte verzoeken naar de app voor zoeken, opslaan en voorspellen.
- De geïsoleerde API-flow met hetzelfde testweer gaf Eindhoven terug na zoeken
  en opslaan, met 0 °C, 12 uurwaarden en 5 dagwaarden. De lokale preview levert
  dezelfde voorbeeldgegevens met de aanduiding Testweer.
- Backendtests geven 136 geslaagd en 4 overgeslagen. Ruff, Prettier en de
  frontendmodulecontrole slagen. Chromium startte niet door macOS-permissies
  van de sandbox, dus de Playwright-stappen zijn hier niet uitgevoerd.

## Wandscherm in portretstand — 5 december 2026

- Backendtests geven 136 geslaagd en 4 overgeslagen optionele containerchecks.
  Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax, modulecontrole en
  `git diff --check` slagen.
- Vijf Playwright-scenario’s slagen met Chromium in één proces en HTTP-verzoeken
  doorgeleid naar een geïsoleerde FastAPI-testclient. Op 1080×1920 en 390×844
  wisselt het bovenvlak tussen een fictief HA-dashboard in het bestaande iframe
  en Immich. Het frame behoudt invoer en de kalender behoudt periode, gezinsfilter
  en scrollpositie. Een afzonderlijk scenario controleert de startvoorkeur in
  twee browsersessies. De twee bestaande scenario’s voor behoud van het losse
  HA- en Immich-tabblad bij verversen slagen eveneens.
- De reguliere Playwright-run met Uvicorn kwam in de lokale sandbox niet voorbij
  het starten van Chromium, Firefox en WebKit. De sandbox blokkeert ook het
  openen van een lokale luisterpoort. Fysieke bediening op de iiyama en de
  koppelingen met de echte Home Assistant- en Immich-installaties zijn nog open.

## Lokale startmodus met echte integraties

- `tools/start-local` start hetzelfde Uvicorn-entrypoint als de NAS-container.
  Met tijdelijke data/cache, een testwachtwoord en een afwijkende poort zijn
  de startpagina, healthcheck, het beheerlogin en SQLite-initialisatie
  gecontroleerd. De shellsyntax en `git diff --check` slagen.
- Live Open-Meteo via dit startpad is vanuit de beheerde sessie niet getest.
  Voor die controle moet het proces rechtstreeks in macOS Terminal of op een
  Docker-host met uitgaande HTTPS-toegang draaien.

## Firefox op macOS — 5 december 2026

- Met Playwright 1.64.1 op macOS 27.2.1 strandde de nieuwe herstarttest al bij
  de eerste Firefox-start. Het crashrapport toont `SIGABRT` in
  `_RegisterApplication` bij uitvoering vanuit Codex. Playwright ruimde het
  tijdelijke profiel daarna op.
- De herstarttest wordt verzameld in de browsermatrix en is overgeslagen voor
  Chromium en WebKit. De backendsuite geeft 136 geslaagd en 4 overgeslagen.
  Ruff, CSS-opmaak, Prettier, JavaScript-syntax en de modulecontrole slagen.
- Playwright 1.65.3 en Firefox 159 zijn lokaal geïnstalleerd en `pip check` slaagt.
  Met deze versie worden 411 browsertests verzameld. De herstarttest vanuit Codex
  stopt nog bij de eerste browserstart met dezelfde `SIGABRT` in
  `_RegisterApplication`.
- Vanuit macOS Terminal slaagde de geautomatiseerde herstarttest volgens de
  gemelde uitvoer: `1 passed in 4.47s`. Firefox startte tweemaal achter elkaar.
  De volledige browsermatrix met deze versie is nog niet uitgevoerd.
- Een rechtstreekse permissiecontrole in de beheerde Codex-shell toonde dat
  macOS toegang tot `com.apple.coreservices.launchservicesd` en
  `com.apple.windowserver.active` weigert. Hiervoor is Firefox niet gestart.

## Eén lokale dashboardserver

- De tijdelijke weerpreview is gestopt. `tools/start-local` start nu standaard
  op 8765. Op die poort zijn de HTML, frontendmodule, healthcheck, dashboard-API
  en beheerlogin van hetzelfde proces gecontroleerd.
- 136 backendtests slagen, 4 zijn overgeslagen en de frontendmodulecontrole
  slaagt. De weerfixture wordt alleen in de geautomatiseerde tests geladen.
  Live Open-Meteo is binnen deze uitvoeromgeving niet geverifieerd.

## Vaste dashboardindeling en Kindmodus

- De backendsuite geeft 136 geslaagd en 4 overgeslagen. Ruff, CSS-opmaak,
  Prettier, JavaScript-syntax, frontendmodulecontrole en `git diff --check`
  slagen.
- De volledige Chromium-suite geeft 137 geslaagd en 1 overgeslagen
  (de Firefox-specifieke herstarttest), verdeeld over drie runs. Chromium
  draaide lokaal in één proces per browser wegens macOS-permissies.
  Tests met twee browsercontexts gebruikten twee afzonderlijke processen.
  De browsermatrix met Firefox en WebKit is voor deze wijziging nog open.
- De lokale preview is via de browser gecontroleerd op 390 × 664. Immich en
  Home Assistant zijn bereikbaar, Vergroten houdt de header zichtbaar en Esc
  herstelt het kalenderpaneel. De preview gebruikt tijdelijke gegevens.
- De fysieke bediening op de iiyama en de echte Home Assistant- en
  Immich-installaties zijn voor deze dashboardindeling nog niet getest.

## Boodschappentab en vergrootstand

- 31 gerichte Chromium-tests slagen. Ze controleren de vaste Boodschappentab,
  de schermhoogte van het HA-frame en de Immich-fotoweergave, de weergave zonder
  ingestelde integratie, wijzigingen in schermoriëntatie en terugkeer naar het
  gekozen onderpaneel. De Chromium-run gebruikte één proces per browser.
- In Firefox is de lokale preview handmatig gecontroleerd zonder ingestelde
  integraties. Boodschappen opent via de onderste balk. De vergrote weergaven
  zijn bereikbaar en Esc herstelt het eerder gekozen onderpaneel.
- 136 backendtests slagen en 4 zijn overgeslagen. Ruff, CSS-opmaak, Prettier,
  JavaScript-syntax, frontendmodulecontrole en `git diff --check` slagen.

## Plaats zoeken na wegvallen van de lokale server

- De previewserver op 8766 is opnieuw gestart met dezelfde lokale gegevens.
  Een afzonderlijke aanvraag bij Open-Meteo liep vanuit deze omgeving tegen
  een time-out aan.
- Vier Chromium-tests slagen, waaronder plaatszoeken na een afgebroken
  verbinding en behoud van de opslagmelding bij een onzekere mutatie.
- 136 backendtests slagen en 4 zijn overgeslagen. Prettier, Ruff,
  JavaScript-syntax en `git diff --check` slagen.

## Lokale versie en testversie

- De persoonlijke plaats is verwijderd uit de lokale zoeklijst, regressietest
  en eerdere verificatienotitie. Een zoekcontrole vond geen verwijzingen meer
  in de broncode, tests of projectdocumentatie.
- De normale lokale server antwoordt op 8765. Live plaatszoeken en de
  verwachting slagen via een geïsoleerde API-test met Open-Meteo. Het
  losgestarte serverproces geeft voor een plaats buiten de lokale lijst
  vanuit deze omgeving nog een 502.
- De afzonderlijke testversie draait op 8767 met tijdelijke testgegevens en
  herkenbaar voorbeeldweer. Plaatszoeken en de verwachting zijn geverifieerd
  via de API. Chromium bevestigt de weerspopup, Boodschappen, vergrootstand
  van beide integratiepanelen en terugkeer uit Kindmodus.
- 136 backendtests en 7 gerichte Chromium-tests slagen. Ruff en
  `git diff --check` slagen.

## Lokale weerketen met Open-Meteo

Bij de architectuurbeoordeling van 6 december 2026 zijn de volgende controles uitgevoerd op de werkboom.

| Automatische controle | Resultaat |
|---|---|
| Bestaande backendsuite met `.venv/bin/python -m pytest -q -rs` | 136 geslaagd. Vier opt-in-Dockerchecks overgeslagen. De weer-API-regressie gebruikt een vervangen transport. |
| Bestaande Playwright-tests in `tests/e2e/test_weather.py` | Negen geslaagd, drie per browser in Chromium, Firefox en WebKit. De server gebruikte de vaste weerantwoorden uit de testfixture. De eerste start van Chromium in de macOS-sandbox strandde op een geweigerde Mach-poort. De geslaagde runs draaiden buiten die sandbox. |
| Afzonderlijke live proef met het normale `./tools/start-local` | Geslaagd in Chromium, Firefox en WebKit. Per browser startte een nieuwe lokale server met lege tijdelijke SQLite- en cachemappen, een tijdelijk beheerwachtwoord en `PYTHON_DOTENV_DISABLED=1`. Alle weerverzoeken liepen via de productieadapter. |

In elke live proef zocht en selecteerde de browser Delft via Beheer, sloeg de locatie op en opende na de opslagbevestiging de weerknop. Delft ontbreekt in de lokale stedenlijst. De zoekdienst gaf een treffer binnen het coördinatenbereik van Delft. De weer-API meldde `stale=false` en een actuele temperatuur van 7,7 °C. De eerste uurwaarde lag binnen twee uur van de controle, de 12 uurwaarden sloten op elkaar aan en de 5 kalenderdagen begonnen op 6 december in Europe/Amsterdam. De mobiele popup toonde een numerieke temperatuur, 12 uurregels en 5 dagregels. Een direct herhaald API-verzoek gaf hetzelfde antwoord.

De live proef is uitgevoerd met een tijdelijk controlescript. De repository heeft nog geen eigen opdracht om deze proef te herhalen. In deze beoordeling zijn geen live storing, tweede gelijktijdig scherm, volledige browserregressiematrix, Docker-installatie, fysieke iiyama of echte CalDAV-, Immich- en Home Assistant-koppelingen getest. De volgende stappen staan in het [verbeterplan](TESTING.md#verbeterplan-voor-lokaal-testen-met-echte-gegevens).

## Lokale live acceptatie met echte testdiensten

Op 6 december 2026 is de implementatie gecontroleerd op macOS arm64 en met de daadwerkelijk uit de werkboom gebouwde Linux-arm64-dashboardcontainer. `tools/test-local` voert de controles uit. `tools/prepare_live.py` heeft een eigen Radicale-, Immich- en Home Assistant-installatie aangemaakt met privéaccounts. De gegenereerde HA-eigenaar en Immich-sleutel met volledige rechten horen bij deze afzonderlijke testinstallaties. Zes openbare foto's zijn via de echte Immich-upload-API in het testalbum opgenomen.

| Uitgevoerde automatische controle | Resultaat |
|---|---|
| Backendsuite op de uiteindelijke werkboom | 140 geslaagd. Vier opt-in-containerchecks worden in deze gewone run overgeslagen. |
| De vier opt-in-containerchecks, met de gebouwde image en Docker-daemon | Vier geslaagd. Inclusief de echte buildcontext met uitsluiting van `.local-test/`, gebruikersrechten en opslagherstel. |
| Volledige Chromium-regressies | 142 geslaagd, één verwachte skip voor de Firefox-herstartproef. |
| Volledige Firefox-regressies | 143 geslaagd. |
| Volledige WebKit-regressies | 142 geslaagd, één verwachte skip voor de Firefox-herstartproef. |
| Live acceptatie met het gewone app-entrypoint | Vijftien geslaagd, vijf per browser. Echte Open-Meteo-, CalDAV-, Immich- en HA-responsen. |
| Live acceptatie met de productie-Compose-services uit de huidige broncode | Vijftien geslaagd, vijf per browser. Iedere proef gebruikt eigen volumes, poort en opslagvoorbereiding. |
| Ruff lint/opmaak, CSS-opmaak, Prettier, JavaScript-syntax, modulegrenzen en `git diff --check` | Geslaagd. `npm ci --ignore-scripts` is uitgevoerd. |
| Git-uitsluiting van de gegenereerde accounts, settings en browseraanmelding | `git check-ignore` bevestigt de uitsluiting. `git ls-files .local-test` geeft geen bestanden terug. |

De live weerproef configureert Delft via Beheer, controleert uur-/dagwaarden, een tweede browsercontext en herladen, onderbreekt de echte uitgaande weerverbinding en controleert warme uitval, koude uitval en herstel. Tijdens de storing blijft het opslaan van een boodschap werken. De lokale stedenlijst is tijdens de storing herkenbaar als fallback. Een afzonderlijke API-regressie bewijst dat verouderd weer na drie uur vervalt en daarna weer kan herstellen. Deze regressie faalde vóór de wijziging. De browserregressie controleert dat een eerdere dag na een dagovergang het juiste datumlabel krijgt.

De CalDAV-proef maakt via de echte server een tijdelijke afspraak aan, wijzigt en verwijdert die en vergelijkt telkens na een daadwerkelijke appherstart de gesynchroniseerde gegevens. De Immich-proef downloadt zes echte foto's, voltooit Memory en controleert dat intrekken van de albumselectie de fotolijst en downloads meteen intrekt. De andere lokale spelproeven voltooien Dierenorkest en Doolhof via de gewone spel-API. De lokale proef controleert verder taken, routines, punten, beloningen, sparen, historie en opgeslagen boodschappen. Het echte aangemelde HA-frame blijft gekoppeld bij paneelwisselingen.

De volledige browsermatrix bracht ook een statusmelding aan het licht die klikken onderschepte en ResizeObserver-foutmeldingen in WebKit. Statusmeldingen laten nu klikken door. De betrokken observaties plannen hun layoutwijziging via `requestAnimationFrame`. Een Firefox-geometriemeting gebruikt dezelfde tolerantie van 0,001 CSS-pixel als de bestaande regressies. Alle dertien eerder mislukte browsergevallen slaagden bij de gerichte herhaling en de daaropvolgende volledige matrix. De CalDAV-regressie voor een verse installatie faalde vóór de wijziging. Een poging zonder ingestelde accounts start nu de intervalbeperking niet.

De eerste containerbuild strandde op een downloadfout bij de Alpine-pakketbron. De herhaalde build slaagde. De eerste containeracceptatie vond een HA-frameblokkade. De bootstrap stelt bij de huidige HA-versie het HTTP-beleid via de beheer-API in en bevestigt de werkende configuratie. De uiteindelijk geslaagde live matrix is na dit herstel uitgevoerd. Elke browser draait in een eigen pytest-proces. De opstart- en opruimacties van Compose hebben begrensde looptijden.

Rapporten staan lokaal onder `test-results/local/host-matrix/`, `test-results/local/compose-matrix/` en `test-results/local/backend.xml`. De testafhankelijkheden geven nog de eerder zichtbare Starlette/httpx- en pytest-Playwright-deprecationwaarschuwingen. Deze uitvoering omvat geen fysieke iiyama-, camera-, touchscreen- of geluidsacceptatie en geen uitvoering van de nieuwe workflow op GitHub. De Linux-container is hier op arm64 getest.

De definitieve automatische voorbereiding is daarnaast gecontroleerd met `./tools/test-local --live-only --browser chromium --output test-results/local`. De bootstrap hergebruikte de accounts en het album, gevolgd door vijf geslaagde live scenario’s. Het bijbehorende `summary.json` meldt `completed=true` en appversie 0.3.2.


## Kerstmodus — 6 december 2026

Geïmplementeerd zijn de lokale schermkeuze Uit/Automatisch/Aan, de automatische
periode 6–26 december in de ingestelde tijdzone, headerdecoratie en afteller,
de routineboom op basis van opgeslagen vinkjes en cadeauverpakking voor Memory.

Daadwerkelijk uitgevoerde geautomatiseerde controles op deze werkboom

- Backend en Python-units via `.venv/bin/python -m pytest -q` — 140 geslaagd,
  4 overgeslagen. Een bestaande Starlette/httpx-deprecationwaarschuwing.
- `node --test tests/frontend/christmas.test.mjs` — 3 geslaagd. Datumgrenzen
  over drie jaren, aftelteksten, handmatige standen, tijdzone, ondertitelherstel
  en boomopbouw bij voltooien en heropenen. Minimale DOM-vervanging, geen browser.
- Ruff lint en formatcontrole, CSS-formatcontrole, Prettier, JavaScript-syntax
  en modulecontrole — geslaagd. 28 modules gekoppeld zonder cycli.
- De drie nieuwe Playwright-scenario's zijn in Chromium en WebKit gestart,
  maar alle zes uitvoeringen stoppen tijdens browseropstart, vóór paginabezoek.
  Chromium meldt `MachPortRendezvousServer: Permission denied (1100)` en SIGTRAP.
  WebKit stopt met `Abort trap: 6` en exitcode 134. Geen geslaagde browseracceptatie.

Open blijven uitvoering van de nieuwe browserscenario's en de bestaande
wand-/spelletjesregressies met een werkende browser, fysieke visuele controle
van de kerstversiering en leesbaarheid op het 22-inch Android-wandscherm.
Firefox en de volledige browsermatrix zijn voor deze wijziging niet uitgevoerd.

## Vormgeving van de weerpopup — 6 december 2026

- De nieuwe browserregressie faalde vóór de wijziging. De popup had 0 pixels binnenmarge, terwijl het gedeelde dialoogpatroon op mobiel 20 pixels gebruikt.
- De popup deelt nu de regels voor binnenmarges met de overige dialogen, met 26 pixels op desktop en 20 pixels op mobiel. De verwachting heeft afzonderlijke secties, bijpassende tussenruimte, scheidingslijnen en een bronvermelding in de bestaande gedempte tekstkleur.
- Automatisch zijn 60 weer- en klokcontroles geslaagd in Chromium, Firefox en WebKit. De opmaakproef omvat vier schermformaten en beide thema's. Verder zijn 140 backendtests geslaagd, met vier afzonderlijke opt-in-containerchecks overgeslagen. Ruff, Python-/CSS-/JavaScript-opmaak, JavaScript-syntax, modulegrenzen en `git diff --check` slagen.
- De bestaande live weerproef is in Chromium geslaagd met de gewone adapter en echte Open-Meteo-gegevens, inclusief twee schermen, herladen, uitval en herstel.
- Handmatig zijn de vastgelegde Chromium-schermafbeeldingen bekeken voor mobiel staand en liggend, tablet en desktop, verdeeld over het lichte en donkere thema. Dit is een visuele controle van browserbeelden. Fysieke schermacceptatie is niet uitgevoerd.
- De lokale server op 8765 is met de bijgewerkte frontend herstart. De healthcheck meldt versie 0.3.2 en status `ok`.


## Vergrendelde kindmodustaken — 6 december 2026

Afgeronde taken en routinestappen krijgen in kindmodus een uitgeschakelde knop
met de toegankelijke naam Afgerond. De klikhandler weigert heropenen in kindmodus
ook bij een achterhaalde ingeschakelde knop en negeert herhaalde klikken tijdens
een lopend verzoek. De gezinsweergave biedt heropenen voor correcties.

Daadwerkelijk uitgevoerd op de gecombineerde werkboom

- `node --test tests/frontend/*.test.mjs` — 6 geslaagd, waarvan 3 nieuwe controles
  voor kindmodus. Gedekt zijn vergrendelde taken/stappen, beschikbare open stappen,
  correcties via ouderbediening, nieuwe dagelijkse uitvoeringen en het negeren
  van klikken op afgeronde of al verwerkte bediening. Deze tests gebruiken een
  minimale DOM-vervanging.
- `.venv/bin/python -m pytest -q` — 140 geslaagd, 4 overgeslagen. De bestaande
  Starlette/httpx-deprecationwaarschuwing blijft zichtbaar.
- Ruff lint/opmaak, CSS-formatcontrole, Prettier, JavaScript-syntax,
  modulegrenzen en `git diff --check` — geslaagd.
- De gerichte Chromium-kindmodusflow is gestart voor drie viewports. Alle drie
  uitvoeringen stoppen tijdens browseropstart met MachPortRendezvousServer
  Permission denied (1100) en SIGTRAP, vóór paginabezoek.

De bestaande kindmodus-, dagovergang- en kerstboomtests zijn aangepast aan de
vergrendeling. Uitvoering van deze browserscenario's en fysieke touchacceptatie
blijven open. WebKit en Firefox zijn voor deze wijziging niet uitgevoerd.


## Releasevoorbereiding 0.4.0 — 6 december 2026

De minorrelease bundelt de vaste wandindeling met vergrootstand, weer en
locatiekeuze, samen sparen, kerstmodus, vergrendelde kindtaken, versieherkenning
en het starten van de lokale testomgeving. Dockerlabel, API-versie en
documentatie gebruiken 0.4.0.

Vóór publicatie uitgevoerd op de releasewerkboom

- Backend/Python-units — 140 geslaagd, 4 containerchecks overgeslagen.
- Native frontendtests — 6 geslaagd.
- Ruff, Python-/CSS-/JavaScript-opmaak, JavaScript-syntax, modulegrenzen en
  diffcontrole — geslaagd.
- De lokale Docker-engine is vanuit de uitvoeromgeving ontoegankelijk
  (permission denied op docker.sock). Browseropstart faalt zoals hierboven
  vastgelegd. De releaseworkflow voert de container- en volledige browsermatrix
  op GitHub uit vóór publicatie. Resultaten en digest worden na afloop toegevoegd.


## Browseracceptatie van releasebroncode 0.4.0 — 6 december 2026

Commit `1f3f8c9b8bed1bd341b342684750fb3ca8d192ad` is gecontroleerd in
[Browseracceptatie 47700872172](https://github.com/ruudverheijden/family-dashboard/actions/runs/47700872172).
Chromium en WebKit hebben elk 153 geslaagde scenario's en één overgeslagen
Firefox-specifieke opstartproef. Firefox heeft 154 geslaagde scenario's.
Totaal zijn 460 browserscenario's geslaagd en twee overgeslagen.
Kerstmodus, kindmodusvergrendeling, de vaste wandindeling, weer en samen sparen
zitten in deze matrix. Dit vervangt de eerdere open browseracceptatiepunten
voor deze wijzigingen. Fysieke Android-/touchscreenacceptatie blijft open.

De eerste releasevoorbereiding vond drie fouten in browserproeven. De
brandingproef schakelt kerstmodus nu expliciet uit, de seizoensproef zet haar
vaste klok op het tijdstip na de eindgrens en de boomproef gebruikt de
toegankelijke knopnaam Viering sluiten. De productcode is daarbij behouden.

Dezelfde releasebroncode slaagt in de containercontrole van
[Release Docker Hub 47701951747](https://github.com/ruudverheijden/family-dashboard/actions/runs/47701951747)
voor het bouwen van linux/amd64 en linux/arm64. De drie expliciete
container-/opslagtests slagen en de draaiende container retourneert
`{"status":"ok","version":"0.4.0"}` op `/api/health`.


## Docker Hub-release 0.4.0

De [releaseworkflow](https://github.com/ruudverheijden/family-dashboard/actions/runs/47701951747)
slaagde voor commit `1f3f8c9b8bed1bd341b342684750fb3ca8d192ad`, inclusief backend,
container, Chromium, Firefox, WebKit en de verificatie van beide Docker-tags.
Op 7 december 2026 is de Git-tag `v0.4.0` op die commit bevestigd met
`git ls-remote`. Docker Hub meldde toen voor `0.4.0` en `latest` dezelfde
digest `sha256:1e28632873f7e72494185ac9a573e6b5292d430f25957384656f7b004c591f36`
voor Linux amd64 en arm64.


## Release 0.4.1 via Git en Actions-API — 8 december 2026

Git-tag `v0.4.1` wijst op GitHub naar commit
`3e7e112cddd71c1ca601bef8ea6c6c20bd86e18e`. De Git-tagpush heeft de
releaseworkflow gestart. Tijdens de Actions-storing op 7 december stopte
deze vóór de eerste job met `startup_failure`. De herstarts bleven hangen.
Na herstel is dezelfde commit via de `workflow_dispatch`-API op `main`
gestart met versie `0.4.1`.

De [release-uitvoering 48127707092](https://github.com/ruudverheijden/family-dashboard/actions/runs/48127707092)
is volledig geslaagd. De resultaten zijn gecontroleerd in de joblogs en
rechtstreeks bij Docker Hub.

- Backend — 140 geslaagd, 4 optionele containerchecks overgeslagen en één
  Starlette/httpx-deprecationwaarschuwing.
- Frontend — 6 native moduletests geslaagd. Ruff, Python-/CSS-/JavaScript-opmaak,
  syntax en modulegrenzen slagen.
- Chromium en WebKit — elk 153 geslaagd en één Firefox-specifieke proef
  overgeslagen. Firefox — 154 geslaagd. Totaal 460 geslaagde browserscenario's.
- Container — amd64/arm64-builds en 3 expliciete container-/opslagtests geslaagd.
  De Compose-healthcheck geeft `{"status":"ok","version":"0.4.1"}`.
- Publicatie en de verificatiestap voor beide tags — geslaagd.
  `ruudv/family-dashboard:0.4.1` en `latest` bevatten Linux amd64 en arm64
  met dezelfde digest
  `sha256:72dfbe0c15fde20e2b9270aeeec53deaf7a34c40bd374f977edbd20ebd14d2d3`.

De API-start en herstelroute staan in DOCKER_HUB.md en de releaseskill.
Alle browsers in deze uitvoering draaien op GitHub.
Fysieke Android-/touchscreenacceptatie blijft open.

De oorspronkelijke tagrun 47900885479 is geannuleerd. De herstart 47904704304
blijft bij GitHub als `queued` staan zonder jobs. Ook `force-cancel` geeft
HTTP 409 met `Cannot cancel a workflow re-run that has not yet queued`.
Een geslaagde publicatie met push als trigger is voor deze versie daarmee
open. De geslaagde publicatie hierboven gebruikt de API-fallback.

## Vernieuwde kerstillustraties — 8 december 2026

- Backend — 140 geslaagd, 4 overgeslagen en één bestaande Starlette/httpx-waarschuwing.
- Frontend — 6 native moduletests geslaagd. Ruff, de opmaakcontroles,
  JavaScript-syntax, modulegrenzen en `git diff --check` slagen.
- Alle zes SVG-bestanden kwamen via het versiegebonden frontendpad terug met
  HTTP 200 en het juiste MIME-type. De SVG-bestanden zijn als XML gevalideerd.
- Met fictieve gegevens in de ingebouwde browser op 1280 × 720 gecontroleerd:
  de muts en de besneeuwde tak in de bovenbalk, de drie agenda-illustraties
  in de kerstweek en het afronden van de vierde routinestap. De boom kreeg
  vier ballen en een gouden piek. De voltooide stap bleef vergrendeld.
- Playwright kwam in de beheerde sessie op macOS voor Chromium, Firefox en
  WebKit niet voorbij het starten van de browser.

De volledige [browsermatrix op GitHub Actions](https://github.com/ruudverheijden/family-dashboard/actions/runs/48139357762)
slaagde op Linux voor commit `dc3e677ed6a80d3acc073deed5ea4d12233ba254` op
testbranch `codex/kerstmodus-browseracceptatie`. Chromium en WebKit hebben elk
154 geslaagde tests en slaan de Firefox-specifieke herstarttest over. Firefox
heeft 155 geslaagde tests. Alle vier kerstscenario's slagen in alle drie browsers.
De [reguliere controles en containercontrole](https://github.com/ruudverheijden/family-dashboard/actions/runs/48139349878)
slagen ook. Fysieke touchscreenacceptatie blijft open.

## Dagelijkse back-up en beheerimport — 8 december 2026

Geautomatiseerd uitgevoerd op de gecombineerde lokale werkboom, met uitsluitend
fictieve gegevens en tijdelijke databases.

- `.venv/bin/python -m pytest -q` — 149 geslaagd, 4 overgeslagen.
- `.venv/bin/python -m pytest -q tests/e2e/test_backups.py tests/e2e/test_admin_version.py tests/e2e/test_dashboard.py -k 'backup or admin' --browser chromium --browser firefox --browser webkit` — 24 geslaagd, 207 buiten de selectie.
- Ruff lint en formatting, CSS-formatcontrole, `npm run format:check`,
  JavaScript-syntax, frontendmodulecontrole en `git diff --check` — geslaagd.
  `npm ci --ignore-scripts` is vooraf uitgevoerd.

De nieuwe tests controleren volledige en opgeschoonde database-export/import,
optionele agenda, verwijderde geheimen en afbeeldingen, intacte routinevoortgang,
versies en puntenboekingen, verlopen back-ups na 14 kalenderdagen, geen dubbele
dagkopie bij herhaald uitvoeren, downloadrechten, privébestandsrechten,
authenticatie, afwijzen van triggers en nieuwere schema’s, en exclusieve toegang
voor herstel na lopend achtergrondwerk. Een gesimuleerde opslagfout tijdens het
maken van de herstelkopie laat de actieve database en koppelingen intact.
De browserproeven doorlopen downloaden, bestand kiezen, inhoudscontrole,
vervangen, opnieuw aanmelden en koppelingen hervatten voor beide varianten.

De eerste browserstart binnen de sandbox werd door macOS geweigerd. De genoemde
geslaagde browserproeven zijn daarna buiten de sandbox uitgevoerd. De tests melden
bestaande deprecatiemeldingen van Starlette/httpx en pytest-Playwright.

Niet uitgevoerd: uitrol op de NAS, herstel naar een echt Docker-volume, een
stroomonderbreking tijdens import, de volledige browseracceptatiesuite en fysieke
apparaatcontroles. De dagplanning is met expliciete testdatums gecontroleerd,
niet door veertien dagen te wachten. Er zijn geen productiegegevens geëxporteerd
of geïmporteerd.

## Schermvullend beheer — 8 december 2026

Geautomatiseerd uitgevoerd op de gecombineerde lokale werkboom, met tijdelijke
databases en fictieve gegevens.

- `.venv/bin/python -m pytest -q` — 151 geslaagd, 4 overgeslagen en één
  bestaande Starlette/httpx-deprecatiemelding. De nieuwe API-regressies
  controleren deelupdates van instellingen met behoud van integratiegeheimen
  en afzonderlijke synchronisatie van Agenda en Immich.
- `node --test tests/frontend/*.test.mjs` — 6 geslaagd. Ruff, de Python-,
  CSS- en JavaScript-formatcontroles, JavaScript-syntax, frontendmodulecontrole
  en `git diff --check` slagen.
- Playwright verzamelt 471 tests voor Chromium, Firefox en WebKit. De
  gerichte proef voor niet-opgeslagen wijzigingen kwam lokaal in Chromium
  niet voorbij een geweigerd macOS Mach-portverzoek en in WebKit niet
  voorbij het starten van de browser. De vernieuwde beheerflows en lay-out
  zijn daarom nog niet in een daadwerkelijke browser geaccepteerd.

## Kerstviering bij routinevoltooiing — 8 december 2026

- In de ingebouwde browser met een fictieve routine van twee stappen
  gecontroleerd: de eerste stap geeft geen routineviering. Bij de laatste
  stap verschijnen de kersticoontjes in de viering. De browser vraagt dan
  alleen het kerstmanfragment op als aanvullend audiobestand, met HTTP 200.
- Het lokale MP3-fragment van 1,6 seconde is met FFmpeg succesvol gedecodeerd.
  Het hoorbare geluid op het wandscherm is niet beoordeeld.
- Backend: 154 geslaagd, 4 overgeslagen en één bestaande waarschuwing.
  Frontend: 8 moduletests geslaagd. Lint, opmaak, syntax en modulegrenzen slagen.
- De uitgebreide Playwright-proef voor kersticoontjes en audioschakeling
  is toegevoegd. De browsermatrix voor deze wijziging is nog niet uitgevoerd.

## Directe beheerlinks en Home Assistant-voorvertoning — 8 december 2026

Geautomatiseerd uitgevoerd op de gecombineerde lokale werkboom, met tijdelijke
databases en fictieve gegevens.

- `.venv/bin/python -m pytest -q` — 154 geslaagd, 4 overgeslagen en één
  bestaande Starlette/httpx-deprecatiemelding. De drie routeproeven controleren
  dat directe beheerlinks de app openen en de instellingen-API zonder
  beheersessie HTTP 401 blijft geven.
- `node --test tests/frontend/*.test.mjs` — 8 geslaagd, inclusief omzetting
  tussen beheeronderdelen en URL’s. Ruff, de formatcontroles,
  JavaScript-syntax, frontendmodulecontrole en `git diff --check` slagen.
- Playwright verzamelt 480 tests voor Chromium, Firefox en WebKit. De drie
  nieuwe browserscenario’s kwamen lokaal in Chromium niet voorbij het
  starten van de browser vanwege een geweigerd macOS Mach-portverzoek.
  Er is geen GitHub-browserworkflow gestart. Navigatie en voorvertoning zijn
  nog niet in een daadwerkelijke browser geaccepteerd.

### Aanvullende browserproef — 9 december 2026

De ingebouwde browser draaide de huidige frontend met tijdelijke fictieve
API-antwoorden. De lokale HTTP-server draaide nog met oudere backendroutes.
De huidige backendroutes zijn afzonderlijk met de eerder genoemde API-proeven
gecontroleerd.

- De ingang via het tandwiel en de zes onderdelen waren bereikbaar na
  ontgrendeling. De frontend opende de gevraagde Home Assistant-pagina na het
  simuleren van een directe link en bood de instellingen pas na ontgrendeling.
- Browser Terug toonde de bevestiging bij een open concept. Verder bewerken
  behield de tekst. Na verwerpen kwam Boodschappen terug als actief onderdeel.
  Browser Vooruit opende de beheerpagina opnieuw zonder het verworpen concept.
- De Home Assistant-voorvertoning toonde een fictieve inlogpagina. Bij een
  geweigerde verbinding vanaf een andere oorsprong bleef de link voor een
  nieuw tabblad bereikbaar. De gekozen waarneming kwam in het overzicht en
  verviel na opslaan van een ander dashboardpad.

Dit is een gerichte browserproef met fictieve gegevens. Een echte Home
Assistant-installatie, herladen via de actuele HTTP-server en de volledige
Playwright-matrix zijn in deze proef niet getest. De tijdelijke fixture
is verwijderd.

### GitHub-browseracceptatie — 9 december 2026

De [eerste browsermatrix](https://github.com/ruudverheijden/family-dashboard/actions/runs/48262861778)
draaide op testbranch `codex/beheer-browseracceptatie-20261209` voor commit
`66771d6705240297aa300e228bc940805f7853de`. De drie nieuwe beheerproeven
slaagden in alle browsers. Firefox: 160 geslaagd. Chromium: 157 geslaagd,
1 overgeslagen en 2 gefaald. WebKit: 158 geslaagd, 1 overgeslagen en 1 gefaald.
De overgeslagen proef is de Firefox-specifieke browserherstart.

De versietest wachtte nog niet op het nieuwe beheerscherm en hield in Chromium
en WebKit een DOM-element vast dat tijdens navigatie werd vervangen. Op
750 × 342 CSS-pixels mat de Chromium-test de beheerknop en het pictogram in
twee afzonderlijke browseraanroepen terwijl de bovenbalk opnieuw uitlijnde.
De correcties wachten op het zichtbare doelonderdeel en meten beide
middelpunten in dezelfde layout. De oorspronkelijke
[backend- en containercontrole](https://github.com/ruudverheijden/family-dashboard/actions/runs/48262861820)
slaagde. In de gecombineerde lokale werkboom blijven 154 backendtests en 8
frontendmoduletests slagen. De testbranch is gebaseerd op de eerder
gepubliceerde kerstillustraties. De latere wijzigingen in het kerstgeluid
zijn op deze branch niet meegenomen.

De [herhaalde browsermatrix](https://github.com/ruudverheijden/family-dashboard/actions/runs/48264784697)
slaagde voor commit `2b616d4c2f671e5f8c8d2263c4e523cca4f6b668`. Chromium en
WebKit hebben elk 159 geslaagde tests en slaan de Firefox-specifieke
herstarttest over. Firefox heeft 160 geslaagde tests. De
[herhaalde backend- en containercontrole](https://github.com/ruudverheijden/family-dashboard/actions/runs/48264784724)
slaagde eveneens. De Home Assistant-voorvertoning is hierbij getest met
een fictief inlogscherm. Een echte installatie en een fysiek wandscherm
zijn in deze run niet getest.

## Docker Hub-release 0.5.0 — 9 december 2026

[Release Docker Hub](https://github.com/ruudverheijden/family-dashboard/actions/runs/48288351267)
publiceerde Git-tag `v0.5.0` vanaf commit
`d4820d11ce9616f5136a103989a595f3b7b1731c` op `main`.

- De versiecontrole, backend-, frontend- en containercontroles slaagden.
  De containerproef bevestigde `{"status":"ok","version":"0.5.0"}`.
- De Playwright-suite, inclusief de kerstviering met geluid, slaagde in
  Chromium en WebKit (elk 159 geslaagd en 1 Firefox-specifieke proef
  overgeslagen) en Firefox (160 geslaagd).
- De workflow en een aanvullende controle via Docker Hub bevestigden dat
  `ruudv/family-dashboard:0.5.0` en `ruudv/family-dashboard:latest` dezelfde
  digest hebben voor Linux amd64 en arm64:
  `sha256:f8768a42e51d22457196b8c099771f51f01fa8b3050ea0d05455e71b96744f70`.

## Renderartefacten in kindmodus — 14 december 2026

- Backend: 154 geslaagd, 4 overgeslagen. Ruff, Python-, CSS- en
  JavaScript-opmaak, JavaScript-syntax en modulegrenzen slaagden.
- De Playwright-regressie controleert de afwezigheid van achtergrondblur
  in de donkere kerststand en doorloopt de routineviering. Chromium,
  Firefox en WebKit stopten bij het lokaal opstarten, vóór de teststappen.
- Het verschoven beeld uit de foto blijft te verifiëren op het fysieke
  Android-wandscherm.

## Kindprofielen in de menubalk en gezamenlijke planner — 14 december 2026

- Backend: 154 geslaagd, 4 overgeslagen. Frontendmoduletests: 9 geslaagd,
  inclusief de gezamenlijke agenda, taken en routines met een gekozen
  beloningsprofiel. Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntax
  en modulegrenzen slaagden.
- Playwright bereikte de teststappen niet. Chromium kreeg een
  macOS-machtigingsfout bij het opstarten. Firefox en WebKit stopten ook vóór
  het openen van een pagina. Een afzonderlijke poging om een lokale
  testserverpoort te openen werd door de sandbox geweigerd. De visuele
  plaatsing blijft te verifiëren in een browser en op het fysieke wandscherm.

## Mediatabs en weer in de bovenbalk — 14 december 2026

- Backend: 154 geslaagd, 4 overgeslagen. Frontendmoduletests: 9 geslaagd.
  Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntax en
  modulegrenzen slaagden.
- Een vers gestarte app met tijdelijke testdata leverde via TestClient de
  horizontale tablijst in de bovenbalk, de kindprofielen in de onderbalk en
  de bijgewerkte weeropmaak en toetsenbordbediening onder de nieuwe asset-URL.
- Chromium stopte bij het opstarten door een macOS-machtigingsfout. De open
  dashboardtab op poort 8765 toonde na verversen de oude indeling. Controle
  van de nieuwe indeling in een browser en op het fysieke apparaat staat open.

## Kindmodus in het onderpaneel — 14 december 2026

- Backend 154 geslaagd en 4 overgeslagen. Alle 9 frontendmoduletests, Ruff,
  opmaakcontroles, JavaScript-syntax, modulegrenzen en git diff --check slaagden.
- De aangepaste Playwright-test voor het onderpaneel bereikte de teststappen
  niet. Chromium, Firefox en WebKit stopten bij het starten. De positie van de
  sluitknop en het wisselen van media in kindmodus zijn nog visueel te toetsen.

## Oudere HTML met nieuwe mediabediening — 14 december 2026

- In de ingebouwde browser op poort 8765 na herladen de profielknop en sluitknop
  in de onderbalk gemeten. In kindmodus van Immich naar Home Assistant en terug
  gewisseld en de kindmodus gesloten. Geen live foto of HA-inhoud geverifieerd.
- JavaScript-syntax, modulegrenzen, Prettier, Ruff check en git diff --check
  slaagden. Chromium stopte bij het starten voor de nieuwe Playwright-regressie.

## Verstelbare splitscreen — 14 december 2026

- In de ingebouwde browser op poort 8765 bleven de bovenbalk, de beheerknop en
  de paneelhoogte op dezelfde positie bij het inschakelen van de kindmodus.
  Vergroten en terugkeren werkten. De pijltoets wijzigde de verhouding van 40
  naar 42 procent en herladen behield 42 procent. Daarna is 40 procent hersteld.
- Backend 154 geslaagd, 4 overgeslagen. Alle 9 frontendmoduletests, Ruff,
  opmaakcontroles, JavaScript-syntax, modulegrenzen en git diff --check slaagden.
- De gerichte Chromium-tests voor paneelindeling en slepen bereikten de
  teststappen niet door een fout bij het opstarten. Verificatie op het fysieke
  aanraakscherm staat open.

## Zijmarges en menubalken in vergrootstand — 14 december 2026

- In de ingebouwde browser op poort 8765 hadden beide panelen links en rechts
  16 CSS-pixels marge. Beide balken en de mediatabs behielden hun positie bij
  vergroten. Wisselen naar Home Assistant werkte in vergrootstand. Spelletjes
  openen vanuit de onderbalk herstelde de paneelhoogte.
- Modulecontrole, JavaScript-syntax, opmaakcontroles, Ruff voor de gewijzigde
  test en git diff --check slaagden. Chromium stopte bij het starten, vóór
  de Playwright-teststappen.

## Compacte datum en vergroting naast de mediatabs — 14 december 2026

- De ingebouwde browser gebruikte voor de verificatie de actuele frontend via
  `/static/index.html`. De reguliere URL leverde nog eerder geladen modules.
  Bij 1280, 390 en 320 pixels breedte stond Vergroten 4 pixels naast de tabs.
  De datum stond naast de klok, was even hoog en toonde de weekdag op de tweede
  regel. Op die breedtes was er geen horizontale overflow.
- JavaScript-module- en syntaxcontrole, opmaak, Ruff voor de gewijzigde tests
  en git diff --check slaagden. Chromium stopte bij het starten, vóór de
  Playwright-teststappen.

## Eerstvolgende afspraak in de agendabalk — 14 december 2026

- In de ingebouwde browser via de actuele lokale preview stond de afspraak
  tussen Vandaag en de weergaveknoppen op 1280 pixels breedte. Op 390 pixels
  stond de melding op dezelfde regel als de weergaveknoppen. Beide breedtes
  hadden een transparante datum zonder rand en geen horizontale overflow.
- JavaScript-module- en syntaxcontrole, opmaak, Ruff voor de gewijzigde tests
  en git diff --check slaagden. Chromium stopte bij het starten, vóór de
  Playwright-teststappen.

## Afspraakmelding verwijderd uit de agendabalk — 14 december 2026

- De frontendregressie bevestigt dat de agendabalk Vandaag en de weergavekeuze
  toont, en dat afspraken in de kalender zelf verschijnen. De agendabalk toont
  geen melding over een volgende afspraak, ook bij een lege agenda.
- 16 frontendtests en 163 backendtests slaagden, met vier backendtests
  overgeslagen. Ruff, de opmaakcontroles, JavaScript-syntax, modulegrenzen
  en `git diff --check` slaagden.
- Chromium stopte bij het starten door een macOS-permissiefout. De
  Playwright-controle op vijf schermbreedtes bereikte de teststappen niet.

## Opmaak beheerlogin — 14 december 2026

- De beheerlogin is in de ingebouwde browser geopend. De pop-upinhoud had
  26 CSS-pixels binnenmarge, 16 CSS-pixels basistekst en normale regelhoogte.
  Het weer behield zijn eigen lettergrootte van 20 CSS-pixels.
- CSS-opmaak, Ruff voor de gewijzigde test en git diff --check slaagden.

## Back-upupload boven 2 MiB — 14 december 2026

- De vorige uploadmiddleware gaf voor een geldige SQLite-export van ruim
  2 MiB in meer dan 1024 delen op beide eindpunten HTTP 413 met de melding
  “Verzoek is te groot.” De regressie slaagt voor controle en herstel met de
  nieuwe uploadroute. Overschrijding van de ingestelde limiet geeft met en
  zonder Content-Length HTTP 413 en laat de actieve database intact.
- De volledige export wint vrije SQLite-pagina's terug. De hersteltest
  verifieert het behoud van integratie-instellingen, agenda en
  verzoekdeduplicatie en het buiten de export houden van de Immich-cache.
- De backendsuite had 161 geslaagde tests en 4 overgeslagen Docker-tests.
  Ruff, CSS- en JavaScript-opmaak, JavaScript-syntax en -modules en
  `git diff --check` slaagden.
- De Playwright-gevallen voor Chromium, Firefox en WebKit stopten bij het
  starten van de browsers. Herstel via de beheerinterface op een draaiende
  installatie is nog niet geverifieerd.

## Versienummer in beheer vanuit statische HTML — 14 december 2026

- De backendchecks voor health en de versiegebonden frontend slaagden. Een
  gerichte JavaScript-check controleerde de versieweergave bij ingevulde,
  onverwerkte en ontbrekende HTML-metadata.
- Prettier, Ruff voor de gewijzigde browsertest, modulecontrole en git diff
  --check slaagden. De Playwright-test bereikte de teststappen niet door een
  opstartfout in Chromium.
- Vier vaste frontendtests controleren ingevulde, onverwerkte en ontbrekende
  HTML-metadata en een onbereikbaar health-eindpunt. Alle 13 frontendtests en
  161 backendtests slaagden. Vier Docker-tests zijn overgeslagen. De gerichte
  Playwright-test stopte ook in Firefox en WebKit bij het starten van de browser.

## Beheer herladen met een oudere server — 14 december 2026

- De draaiende lokale server op poort 8765 gaf JSON met `Not Found` op de
  directe link naar Back-up en herstel. Via `localhost:8765` laadde de
  ingebouwde browser de gewijzigde frontend op dezelfde oudere server.
  Na ontgrendelen bleef Back-up en herstel zichtbaar na herladen op
  `/#/beheer/back-up-en-herstel`.
- De JavaScript-regressie bevestigt dat de beheerkeuze in een fragment blijft
  staan als de server geen beheerroutes meldt. De API-regressie bevestigt dat
  de huidige server bij een verzoek zonder cache HTML serveert op de directe
  beheerlinks en HTTP 401 teruggeeft voor onbevoegde API-verzoeken.
- 161 backendtests en 14 frontendtests slaagden. Vier Docker-tests zijn
  overgeslagen. Ruff, de CSS- en JavaScript-opmaak en de syntax- en
  modulecontrole slaagden.
- De Playwright-controle op herladen met een oudere server kwam door een
  macOS-permissiefout bij het opstarten van Chromium niet aan de teststappen toe.

## Back-up herstellen met een afwijkende SQLite-paginagrootte

- Een geldige back-up met een afwijkende paginagrootte slaagde vóór de fix
  voor inhoudscontrole maar kreeg HTTP 422 bij herstel. De regressie bevestigt
  herstel van de gegevens met behoud van de paginagrootte en WAL-modus van de
  actieve database.
- Een frontendtest doorloopt bevestigen, annuleren, voortgang, een afwijzing
  en opnieuw proberen. Alle 162 backendtests en 15 frontendtests slaagden.
  Vier Docker-tests zijn overgeslagen. Ruff, de opmaakcontroles, JavaScript-
  syntax, modulegrenzen en `git diff --check` slaagden.
- De gerichte Playwright-tests stopten bij het starten van Chromium, Firefox
  en WebKit. Herstel op de NAS is nog niet geverifieerd.

## Testexport herstellen op localhost

- De ingebouwde browser kreeg versie 0.3.2 terug van `localhost:8765/api/health`.
  Die versie bevat geen back-up-API. Een afzonderlijke 0.5.0-start bereikte de
  app-initialisatie, maar de omgeving weigerde het openen van poort 8766.
- Met twee geïsoleerde 0.5.0-testinstanties slaagden export zonder sleutels,
  inhoudscontrole en herstel naar de lege doelinstallatie. De herstelde
  testpersoon was via de dashboard-API beschikbaar.
- Alle 17 back-uptests en 15 frontendtests slaagden. De frontendtest controleert
  dat een HTTP 404 bij import naar de serverversie verwijst. JavaScript-opmaak,
  syntax, modulecontrole en `git diff --check` slaagden.

## Profielfoto’s in testkopieën

- De API-regressie bevestigt dat de foto na export en import opnieuw via
  het profiel beschikbaar is wanneer de optie is aangevinkt. De standaard
  testkopie laat de foto weg. Beide testkopieën verwijderen integratiegeheimen.
- De frontendtest controleert dat de export de fotokeuze doorgeeft. Alle
  163 backendtests en 15 frontendtests slaagden, met vier Docker-tests
  overgeslagen. Ruff, de opmaakcontroles, JavaScript-syntax, modulegrenzen
  en `git diff --check` slaagden.
- Playwright kon Chromium en WebKit niet starten op macOS. De zichtbaarheid
  en afmetingen van de profielknoppen zijn niet in de browser geverifieerd.

## Releasevoorbereiding 0.5.1 — 15 december 2026

- Lokaal slaagden 163 backendtests en 16 frontendtests. Vier Docker-tests
  zijn overgeslagen. Ruff, de opmaakcontroles, JavaScript-syntax,
  modulegrenzen en `git diff --check` slaagden.
- De releaseworkflow voert de containercontrole en de browseracceptatie uit.

## Automatische Docker Hub-release bij versieverhoging

- De workflow-YAML is lokaal ingelezen. De validatie- en tagstappen zijn
  uitgevoerd met een tijdelijke Git-repository en een lokale remote.
- Versieverhoging op `main`, een handmatige tagpush en een handmatige
  workflowstart leverden de verwachte versie op. Een ongewijzigde versie
  sloeg de release over. Een versieverlaging, afwijkend Docker-label en
  verkeerde tag werden geweigerd.
- De Git-proef bevestigde dat de tag op de geteste commit komt, bij een
  herstart kan worden hergebruikt en bij een andere doelcommit wordt geweigerd.

## Wanddashboard en Chromium als lokale standaard — 15 december 2026

- De gerichte Chromium-run controleerde navigatie, de vergrote
  integratieweergave, kindmodus, kerstmodus en bediening met touch-invoer
  op een viewport van 1920 × 1080. Alle 16 uitgevoerde tests slaagden.
  [GitHub Actions-run](https://github.com/ruudverheijden/family-dashboard/actions/runs/49634782242)
- Na de laatste klokcorrectie slaagden 21 gerichte tests in Chromium en
  20 in Firefox en WebKit. De touchscreenproef draait in Chromium.
  [Gerichte browsermatrix](https://github.com/ruudverheijden/family-dashboard/actions/runs/49636831189)
- De volledige browsermatrix voor commit `3f93821d353868e3e7200f93b6797f8db3b1fd01`
  slaagde. Chromium en Firefox hadden elk 163 geslaagde en 1 overgeslagen
  test. WebKit had 162 geslaagde en 2 overgeslagen tests.
  [Volledige browsermatrix](https://github.com/ruudverheijden/family-dashboard/actions/runs/49636831144)
- Lokaal slaagden 163 backendtests en 16 frontendtests. Vier Docker-tests
  zijn overgeslagen. Ruff, de opmaakcontroles, JavaScript-syntax,
  modulegrenzen en `git diff --check` slaagden. De
  [backend- en containerchecks op GitHub](https://github.com/ruudverheijden/family-dashboard/actions/runs/49636831147)
  slaagden eveneens.
- De lokale Chromium- en Google Chrome-processen stopten binnen de
  macOS-uitvoeromgeving vóór de browserstappen. Acceptatie in Fully
  Kiosk op het fysieke iiyama-scherm staat open.

## Docker Hub-release 0.5.2 — 15 december 2026

[Release Docker Hub](https://github.com/ruudverheijden/family-dashboard/actions/runs/49640300007)
startte automatisch bij de versieverhoging op `main` en plaatste
`v0.5.2` op commit `ceb694a92923ce5a52913433f590aa3a623dfba0`.

- De versiecontrole, backend-, frontend- en containerchecks slaagden.
- Chromium en Firefox hadden elk 163 geslaagde en 1 overgeslagen browsertest.
  WebKit had 162 geslaagde en 2 overgeslagen browsertests.
- De registrystap bevestigde dat `ruudv/family-dashboard:0.5.2` en
  `ruudv/family-dashboard:latest` dezelfde digest hebben en Linux amd64
  en arm64 aanbieden.
  `sha256:bc068253f960f579443f841d99f233ef7e52ee41bd272f8cf69e356fb80907d4`

## Gecentreerde agendatijdlijn

- Geautomatiseerd geslaagd: `node --test tests/frontend/agenda-scroll.test.mjs`
  controleert centreren, daggrenzen, vrij scrollen, behoud bij verversen en
  terugkeer na 60 seconden zonder interactie.
- De frontendmodulecontrole en Ruff-controle van de gewijzigde browsertest
  zijn geslaagd.
- De Chromium-regressies zijn geprobeerd, maar Chromium kon niet starten door
  een macOS MachPort-toegangsbeperking. De nieuwe browserregressie is daardoor
  nog niet geverifieerd.

## Automatisch hervatten van de Immich-slideshow

`node --test tests/frontend/slideshow-idle.test.mjs` slaagt en controleert
handmatig pauzeren, het opnieuw starten van de wachttijd en hervatten na
60 seconden. De frontendmodulecontrole, Prettier en Ruff voor de gewijzigde
browsertest slagen. De browserregressie is geprobeerd, maar Chromium kon
door een macOS MachPort-toegangsbeperking niet starten.

## Compacte kindmodus en beloningentabblad

- 19 frontendtests geslaagd, inclusief gescheiden inhoud van Mijn dag en
  Beloningen, het geselecteerde kind en de bestaande voltooiingsvergrendeling.
- 163 backendtests geslaagd; 4 Docker-tests overgeslagen.
- Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntax en modulegrenzen
  geslaagd.
- Vijf gerichte Chromium-scenario's voor kindmodus, spelletjes en samen sparen
  zijn geprobeerd. Chromium stopte vóór de teststappen door de macOS
  MachPort-toegangsbeperking. Visuele acceptatie en touchbediening op het
  fysieke wandscherm staan open.

## Doolhofbediening en stopbevestiging — 18 december 2026

- 163 backendtests en 21 frontendtests geslaagd; 4 Docker-tests overgeslagen.
- Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntax, modulegrenzen
  en `git diff --check` geslaagd.
- De browserregressie controleert de pijlen in kruisvorm op drie
  schermformaten, de aanraakmaten, doorgaan en Escape, behoud van de
  spelversie tijdens bevestiging en daadwerkelijk stoppen via de popup.
  De Chromium-run stopte bij het starten door de macOS
  MachPort-toegangsbeperking. Visuele acceptatie en touchbediening staan open.

## Fotowand in vergrootstand — 18 december 2026

- Backend: 163 tests geslaagd, 4 overgeslagen.
- Frontendmodules: 21 Node-tests geslaagd, waaronder de layout van gemengde
  foto's in liggende en staande schermformaten, vaste indeling en automatisch
  hervatten na inactiviteit. Syntax, modulegrenzen en opmaakcontroles geslaagd.
- Ruff: lint en Python-opmaak geslaagd.
- Browseracceptatie: de negen gevallen in `tests/e2e/test_wall.py` konden
  niet starten door een macOS-permissiefout bij Chromium MachPortRendezvous.
  Een aanvullende poging met Chrome kon eveneens niet starten. De nieuwe
  browserregressie en visuele acceptatie op het fysieke Fully Kiosk-scherm
  staan open.

## Lokale controle van het wanddashboard — 18 december 2026

Chromium kon buiten de macOS-sandbox starten. De tests gebruikten tijdelijke
opslag en fictieve gegevens.

- Met `./tools/test-local` slaagden 163 backendtests, 21 frontendtests en
  20 Chromium-smoketests. Vier lokale Docker-tests zijn overgeslagen.
  Ruff, de opmaakcontroles, JavaScript-syntax en modulegrenzen slaagden.
- Daarnaast slaagden 37 andere Chromium-gevallen voor onder meer navigatie,
  de agendatijdlijn (AG-01), kindmodus (UI-12), samen sparen, spelbediening,
  de diavoorstelling (IM-14) en de weerpopup. Samen met de smoketests
  omvat dit alle negen gevallen van `test_wall.py`, inclusief de fotowand
  (IM-15) en behoud van de scrollpositie na vergroten en sluiten (UI-16).
- De volledige browsermatrix, live integraties en bediening op het fysieke
  Fully Kiosk-scherm zijn in deze ronde niet gecontroleerd.

## 18 december 2026 — HER-01

Geautomatiseerd met tijdelijke gegevens. Backend 165 geslaagd, 4 overgeslagen.
Chromium 7 geslaagd in test_reminders.py en test_weather.py. De herinneringstest
controleert eenmalig instellen, aftellen op 390 × 664, Web Audio-toonstarts,
stoppen en herladen. API- en plannertests controleren onder meer validatie,
behoud bij andere wijzigingen, middernacht en de overgang naar zomertijd.
Ruff, CSS- en JS-opmaak, JS-syntaxis en modulecontrole geslaagd.
Geen handmatige luistertest, fysieke wandtablet of andere browsers getest.

Na toevoeging van de instelbare laatste waarschuwing opnieuw 165 backendtests geslaagd,
4 overgeslagen en 7 Chromium-tests geslaagd. Met drie minuten voorlooptijd en twee
minuten waarschuwing controleert de browsertest de kleur en tonen bij 02:00 en het
uitblijven van extra tonen bij 01:00 en 00:10. Geen fysieke luistertest uitgevoerd.

Na verplaatsing van HER-01 naar taken en routines zijn 166 backendtests geslaagd
en 4 overgeslagen. Beide soorten zijn getest op opslaan, validatie, voltooiing
en verwijderen van de herinnering. In Chromium zijn 8 tests geslaagd uit
test_reminders.py en test_weather.py, inclusief beide invoerformulieren en de
aftelklok met gesimuleerde tijd. Geen fysieke luistertest uitgevoerd.

## Lokale controle voor versie 0.6.0 — 18 december 2026

- 166 backendtests geslaagd, inclusief de versiecontrole van `/api/health`.
  Vier Docker-tests overgeslagen. 21 frontendtests geslaagd.
- Acht gerichte Chromium-tests voor herinneringen en weer geslaagd.
- Ruff, Python-, CSS- en JS-opmaak, JS-syntax, modulegrenzen en `git diff --check` geslaagd.
- De eerste twee releasepogingen brachten een CSP-probleem in de browsertests,
  een te laat geïnstalleerde audiomock en navigatie-overflow op 320 CSS-pixels
  aan het licht. Na correctie slaagden de betrokken kerst-, herinnerings-,
  kindmodus- en prestatieregressies in Chromium en 39 navigatie-, klok- en
  kindmodusgevallen in Chromium, Firefox en WebKit (één Firefox-geval na
  correctie van de subpixelafronding opnieuw uitgevoerd).
- Na de derde releasepoging zijn negen aanvullende Chromium-, Firefox- en
  WebKit-regressies geslaagd voor de agenda-inactiviteit en lege mediapanelen
  op lage liggende schermen. De agendatest wacht op het scroll-event en
  installeert de gesimuleerde klok vóór het laden van de app.
- In de aanvullende lokale Firefox- en WebKit-matrix voor spellen,
  herinneringen en mediapanelen slaagden 52 gevallen en zijn twee overgeslagen.
  De twee doolhofgevallen die faalden zijn na correctie van focusherstel bij de
  stopbevestiging en subpixelafronding opnieuw geslaagd, ook in Chromium.
- De volledige GitHub-matrix op commit `4fc4790` slaagde in Chromium.
  Firefox telde 158 geslaagde, één overgeslagen en twee mislukte tests voor
  herinneringsaudio op de Linux-runner. WebKit telde 159 geslaagde en twee
  overgeslagen tests, met één teardownfout tijdens een back-updownload.
- Na de downloadcorrectie en de fictieve Firefox-audiocontext slaagden
  alle twaalf gerichte back-up- en herinneringsgevallen in de drie browsers.
  De Node-regressie voor de back-updownload, Ruff, JavaScript-opmaak en
  modulecontrole slaagden eveneens. Een fysieke luistertest blijft open.

## Docker Hub-release 0.6.0 — 18 december 2026

[Release Docker Hub](https://github.com/ruudverheijden/family-dashboard/actions/runs/50389711510)
publiceerde `v0.6.0` vanaf commit `ffffc16ceaa0bb3e7475fb534b217d7821583d33`.

- Versiecontrole, backend-, frontend- en containerchecks zijn geslaagd.
- Chromium en Firefox hadden elk 160 geslaagde en één overgeslagen browsertest.
  WebKit had 159 geslaagde en twee overgeslagen tests.
- De registrystap en een afzonderlijke Docker Hub-controle bevestigden dat
  `ruudv/family-dashboard:0.6.0` en `ruudv/family-dashboard:latest` dezelfde digest
  hebben en Linux amd64 en arm64 aanbieden.
  `sha256:282a3cabce326b47f91045ffb5e4f96ad6082afbda9525909f2bf8cfe82377fd`
- Fysieke bediening en luisteracceptatie op het wanddashboard staan open.

## Klassieke fotowand in vergrootstand — 19 december 2026

- Backend: `pytest -q` gaf 166 geslaagde en vier overgeslagen tests.
- Frontend: 22 Node-tests slaagden, waaronder drie layoutregressies voor IM-15.
  Deze controleren twee tot vier afdrukken, gemengde en extreme beeldverhoudingen,
  gedraaide buitenranden, vaste celposities en een evenwichtige fotoverdeling.
- De wanddashboard-suite in Chromium, Firefox en WebKit gaf samen 25 geslaagde
  en twee overgeslagen tests. Na de laatste aanpassing van de layoutscore is
  de fotowandregressie opnieuw in alle drie browsers geslaagd.
- Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis en het parsen
  en koppelen van alle 35 browsermodules slaagden.
- Handmatige visuele controle van een Chromium-screenshot op 1920 × 1080
  met vier fictieve voorbeeldfoto's en ingeschakelde animaties. De controle
  liet afzonderlijke witte kaders, behoud van beeldverhoudingen en een
  evenwichtige verdeling zien. Fysieke schermacceptatie met echte
  Immich-albums staat open.

## Zoomgebaren op het dashboard — 19 december 2026

- De nieuwe Chromium-regressie met twee gesimuleerde aanraakpunten gaf vóór
  de wijziging een zoomfactor van 5. Na de wijziging bleef die factor 1,
  bleven beide menubalken volledig op hun oorspronkelijke positie en werkte
  scrollen door de agenda met één vinger en tikken op de boodschappenknop.
- Zeven gerichte Chromium-tests voor zoom, responsieve navigatie en
  touchbediening slaagden. Backend: 166 geslaagd, vier overgeslagen.
- Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis en
  modulegrenzen slaagden. Fysieke controle in Fully Kiosk staat open.

## Fotowand met handgeschreven onderschriften — 19 december 2026

- Backend: 166 tests geslaagd, vier overgeslagen. De Immich-API-regressies
  controleren locatie en opnamedatum voor ingesloten en gepagineerde albums,
  ontbrekende metadata, actuele metadata bij gelijke foto-ID's en het
  intrekken van albumrechten. Overige EXIF-informatie blijft buiten de API.
- Frontend: 22 Node-tests geslaagd, inclusief gedraaide fotokaders met en
  zonder onderschrift. Ruff, Python-, CSS- en JavaScript-opmaak,
  JavaScript-syntaxis en modulecontrole zijn geslaagd.
- De wanddashboard-suite gaf 25 geslaagde en twee overgeslagen gevallen
  in Chromium, Firefox en WebKit. De fotowandregressie controleert grijze
  onderschriften, lokale Caveat-fontlading, datumnotatie, ontbrekende velden,
  herschalen en wisselen van foto's.
- De werkende fotowand is visueel gecontroleerd in Chromium op 1920 × 1080
  met fictieve foto's, locaties en datums en ingeschakelde animaties.
  Fysieke schermacceptatie met echte Immich-metadata staat open.
- De aanvullende Immich-toegangs- en frontendprestatieregressies zijn in
  Chromium geslaagd (acht gevallen).

## Docker Hub-release 0.7.0 — 19 december 2026

[Release Docker Hub](https://github.com/ruudverheijden/family-dashboard/actions/runs/50499412189)
publiceerde `v0.7.0` vanaf commit `880730c31587d87e8f7c2738ea01d520c4d1e503`.

- De versiecontrole, backend-, frontend- en containerchecks zijn geslaagd.
  Een geïsoleerde lokale `/api/health`-controle bevestigde versie 0.7.0.
- Chromium en Firefox hadden elk 160 geslaagde en één overgeslagen browsertest.
  WebKit had 159 geslaagde en twee overgeslagen tests.
- De Git-tag `v0.7.0` verwijst naar de bedoelde commit op `main`.
- De registrystap en een afzonderlijke Docker Hub-controle bevestigden dat
  `ruudv/family-dashboard:0.7.0` en `ruudv/family-dashboard:latest` dezelfde digest
  hebben en Linux amd64 en arm64 aanbieden.
  `sha256:da83d15091d53a39dc68bdec8b1164573c515da802a1e3385a67cea9b9075a0f`
- Fysieke schermacceptatie met echte Immich-metadata staat open.

## Randloze zwarte fotowand — 19 december 2026

- De nieuwe Chromium-regressie faalde vóór de CSS-wijziging op de bestaande
  achtergrondkleur `rgb(20, 24, 22)`. Na de wijziging slaagden alle 30 gerichte
  regressies in Chromium, Firefox en WebKit. Ze controleren de fotowand,
  enkele foto's, lege integraties, schermformaten en paneelwisselingen.
- Backend: 166 geslaagde en vier overgeslagen tests. Frontend: 22 geslaagde
  Node-tests. Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis
  en modulecontrole zijn geslaagd.
- Een Chromium-screenshot op 1920 × 1080 met vier voorbeeldfoto's toont
  een doorlopende zwarte achtergrond zonder afgerond buitenkader tussen
  de menubalken. Fysieke schermacceptatie staat open.

## Verspringende fotowand — 20 december 2026

- Twee nieuwe Node-regressies faalden vóór de wijziging doordat de foto's
  in een stapel, rij of raster uitgelijnd bleven. Na de wijziging slaagden
  alle 24 Node-tests. De geometrieproef controleert twee tot vier afdrukken
  met verschillende beeldverhoudingen, rotaties en onderschriften op
  liggende en staande schermen, zonder overlap of afgesneden kaders.
- Twaalf gerichte Playwright-regressies voor de fotowand en paneelwisselingen
  slaagden in Chromium, Firefox en WebKit. Na de laatste richtingsaanpassing
  is de fotowandregressie opnieuw in alle drie browsers geslaagd.
- Backend: 166 geslaagde en vier overgeslagen tests. Ruff, Python-, CSS- en
  JavaScript-opmaak, JavaScript-syntaxis en modulecontrole zijn geslaagd.
- De visuele Chromium-controle liet drie verspringende afdrukken op
  1080 × 1920 en vier gemengde afdrukken op 1920 × 1080 zien.
  Fysieke schermacceptatie staat open.

## Splitspalen en schermvullende spelviering — 23 december 2026

- Backend: 199 tests geslaagd, vier overgeslagen. De nieuwe regel- en API-tests
  controleren de splitsgetallen 1–20, unieke rijen, nul, tweecijferige antwoorden,
  ongeldige invoer, voltooiing en verzoekdeduplicatie.
- Frontend: 27 Node-tests geslaagd, waaronder thema's van alle vier spellen,
  automatische en geforceerde kerstmodus, de eigen modale lifecycle (met een
  DOM-testdouble), Escape, automatische verwijdering na 4,6 seconden, focusherstel,
  minder beweging en numerieke invoer.
- Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis en modulecontrole
  (38 modules) zijn geslaagd.
- De gerichte Chromium-suite (`tests/e2e/test_games.py --browser chromium -q
  --tb=line -x`) is gestart, maar faalde vóór de eerste testactie bij het starten
  van Chromium: macOS `bootstrap_check_in` gaf `Permission denied (1100)`.
  De nieuwe viewport-, interactie- en geluidsregressies zijn daarom nog niet in
  een echte browser uitgevoerd; ook fysieke Fully Kiosk-acceptatie staat open.

## Releasepoging 0.8.0 — 23 december 2026

- GitHub Actions-run 51439009264: backend-, frontend- en containerchecks
  geslaagd. Chromium: 164 geslaagd, één overgeslagen; WebKit: 162 geslaagd,
  drie overgeslagen. Firefox: 162 geslaagd, twee overgeslagen, één fout.
- De fout betrof de geluidsregressie: Firefox blokkeerde de Playwright-aanroep
  `wait_for_function` onder het Content Security Policy. De test observeert nu
  een DOM-attribuut; het beveiligingsbeleid en de productiecode zijn
  ongewijzigd. De aangepaste test moet opnieuw in Firefox worden uitgevoerd.
- De workflow heeft 0.8.0 niet getagd of gepubliceerd.

## Releasepoging 0.8.1 — 23 december 2026

- GitHub Actions-run 51441713842: backend-, frontend- en containerchecks
  geslaagd. Chromium: 164 geslaagd, één overgeslagen; WebKit: 162 geslaagd,
  drie overgeslagen. Firefox: 161 geslaagd, twee overgeslagen, twee fouten
  in de kerstvieringsproef. De daadwerkelijke Web Audio-uitvoer was niet
  vastgesteld en de overlay verdween tijdens de viewportcontroles.
- De aangepaste proef gebruikt een vaste klok, controleert afspeelaanroepen
  met een Web Audio-testdouble en decodeert de twee echte opnames apart.
  De spelviering wacht ook op het ontgrendelen van de audiocontext.
  De aangepaste browserproeven moeten opnieuw worden uitgevoerd.
- 0.8.1 is niet getagd of gepubliceerd.
- Na de wijziging: 199 backendtests geslaagd, vier overgeslagen en 28
  frontendtests geslaagd (inclusief vertraagde audio-ontgrendeling en
  annulering). Ruff, Python- en JavaScript-opmaak, JavaScript-syntaxis en
  modulecontrole zijn geslaagd.

## Releasepoging 0.8.2 en reparatie geluidsproef — 24 december 2026

- GitHub Actions-run 51445188814: backend-, frontend- en containerchecks
  geslaagd. Chromium: 164 geslaagd, één overgeslagen; WebKit: 162 geslaagd,
  drie overgeslagen; Firefox: 163 geslaagd, twee overgeslagen. In elke browser
  faalde uitsluitend de kerstvieringsproef met geluid aan: de afspeelteller
  bleef op nul. Beide echte opnames konden wel worden gedecodeerd. 0.8.2
  is niet getagd of gepubliceerd.
- Oorzaak in de testopzet: de herinneringsmodule maakt de gedeelde AudioContext
  bij de eerste pointerdown. `prepare()` selecteerde het spelprofiel voordat de
  test de audioconstructor verving, waardoor de teller de afspeelaanroep op de
  bestaande context niet kon waarnemen. De proef installeert de testdouble nu
  vóór het herladen, verifieert de aanmaak van de gedeelde context en controleert
  expliciet dat er vóór de voltooiing niets wordt afgespeeld. Productiecode
  en beveiligingsbeleid zijn ongewijzigd.
- Een gerichte lokale Chromium-poging vóór de wijziging strandde bij browserstart
  op macOS `bootstrap_check_in: Permission denied (1100)`; daarom is een
  gerichte browseracceptatie in GitHub Actions nodig.
- Na de wijziging: 199 backendtests geslaagd, vier overgeslagen en 28
  frontendtests geslaagd. Ruff, Python-, CSS- en JavaScript-opmaak,
  JavaScript-syntaxis en modulecontrole zijn geslaagd. De korte suite
  verzamelt nu beide kerstvieringsvarianten. De browsermatrix van 0.8.3
  is nog niet uitgevoerd.

## Releasepoging 0.8.3 — 24 december 2026

- GitHub Actions-run 51537701964: reguliere controles, containerchecks en de
  volledige Chromium- en Firefox-suites geslaagd. WebKit: 162 geslaagd,
  drie overgeslagen en één fout in `test_maze_purchase_resume_complete_and_layout`.
  De kerstvieringsproeven slaagden in alle drie browsers. De release heeft de
  tag- en publicatiestappen overgeslagen.
- De doolhofviering was aanvankelijk zichtbaar, maar de sluitknop was tijdens
  het controleren van de opeenvolgende schermformaten niet meer aanwezig.
  De test race met de automatische sluiting na 4,6 seconden is weggenomen door
  de browserklok vóór de laatste zet te pauzeren. Memory en Splitspalen gebruiken
  dezelfde aanpak voor hun sluitcontroles; de productiecode, animatieduur en
  bestaande automatische-sluitregressies zijn ongewijzigd.
- Na de aanpassing voor 0.8.4: 199 backendtests geslaagd, vier overgeslagen;
  28 Node-tests geslaagd. Ruff, Python-, CSS- en JavaScript-opmaak,
  JavaScript-syntaxis, modulecontrole (38 modules) en `git diff --check` geslaagd.
- Gerichte lokale WebKit-testpoging strandde vóór de eerste testactie bij
  browserstart (`Abort trap: 6`, exitcode 134). De drie aangepaste browserproeven
  moeten nog op GitHub worden uitgevoerd; publicatie van 0.8.4 is niet bevestigd.

## dnspython CVE-2026-128089 — 24 december 2026

- [GitHub Advisory GHSA-vvf4-9x63-8xvv](https://github.com/advisories/GHSA-vvf4-9x63-8xvv)
  en [PyPI 2.9.2](https://pypi.org/project/dnspython/2.9.2/) gecontroleerd:
  de kwetsbaarheid betreft het parsen van WKS-records uit DNS-zonetekst
  (Denial of Service, CVSS 7,5); versie 2.9.2 bevat de fix. De huidige
  dependency 2.9.1 is via CalDAV geïnstalleerd en niet door `apk upgrade`.
  In de applicatie is geen verwerking van DNS-zonebestanden aangetroffen.
- `requirements.txt` bijgewerkt naar dnspython 2.9.2. De voorgestelde
  patchrelease is 0.8.5. Een unitregressie controleert de veilige grensvalidatie
  en de bestaande containerregressie controleert de geïnstalleerde versie.
- Automatisch lokaal met de nog geïnstalleerde dnspython 2.9.1:
  de nieuwe grensproef reproduceert de fout; de geldige bovengrens slaagt.
  De volledige backendrun: 200 geslaagd, vier overgeslagen en uitsluitend
  de nieuwe foutregressie gefaald. `pip check`, Ruff, Python-, CSS- en
  JavaScript-opmaak, JavaScript-syntaxis en modulecontrole (38 modules) geslaagd.
- Installatie van 2.9.2 lokaal niet mogelijk: pip vindt geen distributie en
  `curl` kan pypi.org niet resolven. `docker build --pull` is geblokkeerd door
  ontbrekende Docker-sockettoegang. Geen gepatchte runtime, nieuwe browseracceptatie,
  registry-scan of publicatie geverifieerd; deze controles staan nog open.

## Handmatige timers — 24 december 2026

- De handmatige timer heeft drie typen, snelle duurkeuzes 2/3/5/10/15,
  optionele kindselectie, schermvullend aftellen en minimaliseren. Er zijn
  geen naamvelden, favorieten of dempknoppen. De bestaande slimme herinnering
  deelt alleen tijdopmaak, tijdafronding en de bestaande signalen.
- Automatisch lokaal: 32 Node-tests geslaagd (waaronder vier nieuwe
  timerlogica-regressies). JavaScript-syntaxis, modulecontrole (41 modules),
  Prettier, Ruff, Python- en CSS-opmaak en `git diff --check` geslaagd.
- Volledige backendrun: 200 geslaagd, vier overgeslagen en één fout in de
  reeds aanwezige beveiligingsregressie
  `test_wks_rejects_out_of_range_service_number`. Lokaal is nog dnspython
  2.9.1 geïnstalleerd (zie hierboven); de timer verandert geen backendgedrag.
- Gerichte Chromium-poging voor timers, bestaande herinneringen en
  hoofdmenunavigatie strandde bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`), vóór de eerste
  testactie. De 14 gerichte browsertestgevallen worden wel verzameld.
  De volledige browsermatrix, de visuele weergave en het echte geluid
  op het iiyama/Fully Kiosk-scherm zijn nog niet geverifieerd.

## Verificatie voor de commit van 0.8.5

- Dnspython 2.9.2 is lokaal geïnstalleerd. `pip check` slaagt en de volledige
  backendrun telt 201 geslaagde en vier overgeslagen tests.
- Alle 32 Node-tests, de JavaScript-syntaxis- en modulecontrole (41 modules),
  Ruff, Python-, CSS- en JavaScript-opmaak en `git diff --check` slagen.
- Gerichte Chromium-run buiten de sandbox voor `test_timers.py` en
  `test_clock_popup.py`: 11 geslaagd, één gefaald. De doeltimertest vereist een
  volledig zichtbare wijzerplaat bij het wisselen van viewport. Chromium mat
  83% zichtbaarheid. WebKit stopte binnen de sandbox bij het opstarten.

## Splitspalen op een open kioskscherm — 24 december 2026

- Een geïsoleerde Chromium-proef met de spelcoördinator van vóór Splitspalen
  (`abb6cd8`) en de huidige testserver toont dat de oude pagina de nieuwe
  spelkaart laat zien en een aankoop zonder splitsgetal verstuurt. De server
  weigert de aankoop en meldt dat het dashboard herladen moet worden. Na
  herladen met de huidige modules opent de getalkeuze en start het spel met
  het gekozen getal. De API-regressie faalde vóór de wijziging op de oude
  melding en controleert ook dat saldo en sessies bij weigering gelijk blijven.
- Backend: 204 geslaagd, vier overgeslagen. Gerichte Splitspalen-browsertests:
  vier geslaagd, twee overgeslagen. Chromium test ook tikbediening op
  1920×1080. De volledige spelflow slaagt in Chromium, Firefox en WebKit.
  Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis,
  modulecontrole en `git diff --check` zijn geslaagd.
- Het fysieke iiyama-scherm met Fully Kiosk is nog niet gecontroleerd.

## Doeltimer voor meerdere kinderen en puntenaftrek — 24 december 2026

- De dropdown is vervangen door selecteerbare profielfoto's. Gebruikers kunnen
  kinderen individueel als klaar markeren; na afloop volgt een beoordeling
  per kind. Minpunten zijn optioneel, maximaal 10 per kind, met expliciete
  beheerbevestiging. De bestaande puntenadministratie gebruikt een unieke
  timer-ID en één transactie voor alle aftrekken.
- Gecombineerde werkboom: 204 backendtests geslaagd, vier overgeslagen,
  inclusief de nieuwe API-tests voor dubbele gelijktijdige verzoeken,
  gewijzigde saldi, beschikbare en gereserveerde punten, autorisatie en
  invoervalidatie. Alle 36 Node-tests geslaagd, waaronder acht timerproeven.
  Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis,
  modulecontrole (41 modules) en `git diff --check` geslaagd.
- De gerichte Chromium-run strandde bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`); geen browserhandeling
  uitgevoerd. Zeven gerichte timer-/herinneringsbrowsertestgevallen worden
  verzameld, inclusief profielselectie, individuele voltooiing, herladen,
  saldo-aftrek en beheerlogin. De wijzerplaat is bovendien aangepast
  om binnen de beschikbare gridcel te passen; het eerder gemelde probleem
  bij het wisselen van viewport is nog niet visueel opnieuw geverifieerd.
  Fysieke acceptatie op het iiyama-scherm met Fully Kiosk blijft open.

## Doeltimer met plus- en minpunten — 24 december 2026

- De punteninstelling geldt in beide richtingen. Ook bij vroegtijdig
  afronden is ouderbevestiging nodig als punten zijn ingesteld. Gemengde
  uitkomsten worden atomair verwerkt; oude minpuntentimers behouden hun
  regels en delen de bestaande deduplicatie.
- Gecombineerde werkboom: 205 backendtests geslaagd, vier overgeslagen;
  alle 37 Node-tests geslaagd (negen timerproeven). Ruff, Python-, CSS- en
  JavaScript-opmaak, JavaScript-syntaxis, modulecontrole (41 modules)
  en `git diff --check` geslaagd.
- De gerichte Chromium-run strandde opnieuw bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`); de bijgewerkte
  browserproeven en fysieke acceptatie zijn nog niet uitgevoerd.

## Releaseherstel 0.9.1 — 25 december 2026

- Release 0.9.0 ([workflow 51647494365](https://github.com/ruudverheijden/family-dashboard/actions/runs/51647494365)):
  versie-, backend- en containerchecks geslaagd. Publicatie geblokkeerd
  door overlopende tekst op de boodschappenknop bij smalle viewports
  (Chromium, Firefox en WebKit), een time-out in de timeraudioproef
  (alle drie) en één WebKit-paginafout bij een Splitspalen-statusverzoek.
- Navigatieknoppen verdelen beschikbare breedte naar tekstlengte. De
  audiotestdouble wordt nu als init-script uitgevoerd in plaats van alleen
  een ongebruikte functie te definiëren. Spelpolling overlapt niet en
  annuleert leesverzoeken bij het verlaten van de pagina; nieuwe regressie
  simuleert een nog lopend statusverzoek en terugkeer.
- Lokaal: 205 backendtests geslaagd, vier overgeslagen; 37 Node-tests
  geslaagd. Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis,
  modulecontrole (41 modules) en `git diff --check` geslaagd.
- Gerichte Chromium-run strandde bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`); WebKit strandde eveneens
  bij browserstart (Abort trap 6). 33 gerichte browsertestgevallen worden
  verzameld voor de drie engines. De herstelde browserproeven en publicatie
  moeten nog door GitHub Actions worden geverifieerd.

## Releaseherstel 0.9.2 — 25 december 2026

- Release 0.9.1 ([workflow 51744740907](https://github.com/ruudverheijden/family-dashboard/actions/runs/51744740907)):
  backend- en containerchecks geslaagd. De drie oorspronkelijke
  browserproblemen zijn niet meer opgetreden; per browser resteert één
  regressie bij 390 × 664: knoppen van circa 62–65 CSS-pixels breed in
  plaats van de vereiste 72. De matrix rapporteerde respectievelijk
  171, 169 en 168 geslaagde tests voor Chromium, Firefox en WebKit.
- De minimummaat van 72 pixels is hersteld op normale mobiele schermen;
  48 pixels blijft toegestaan op extra smalle schermen en in kindmodus.
  De labels behouden hun flexibele breedte. De 390 × 664-proef controleert
  minimummaat en tekstoverflow ook in de korte smoke-suite.
- Lokaal: 205 backendtests geslaagd, vier overgeslagen; 37 Node-tests
  geslaagd. Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis,
  modulecontrole (41 modules) en `git diff --check` geslaagd. De gewijzigde
  smoke-test is verzameld; browseracceptatie moet nog in CI plaatsvinden.

## Dierenorkest: voortgangsvakjes en afwisselende dieren — 25 december 2026

- De backend kiest vier unieke dieren uit acht bij aankoop. De selectie
  blijft onderdeel van het sessiebord; bestaande sessies zonder selectie
  behouden de oorspronkelijke vier dieren en hun positie. De renderer
  toont één vakje per stap met een vinkje bij een bevestigde juiste tik;
  foutfeedback en de volgende ronde herstellen de lege vakjes.
- Backend: 208 geslaagd, vier overgeslagen, inclusief de nieuwe regeltests
  en de bijgewerkte API-regressie. Na toevoeging van een afzonderlijke
  test voor de lokale WAV-bestanden is de gerichte backendset opnieuw
  uitgevoerd: 14 geslaagd. Alle 38 Node-tests geslaagd, inclusief de
  feestanimatie met de gekozen dieren. Ruff, Python-, CSS- en
  JavaScript-opmaak, JavaScript-syntaxis, modulecontrole (41 modules)
  en `git diff --check` geslaagd.
- De negen WAV-bestanden zijn ook direct met Python gedecodeerd: mono,
  16-bit PCM, 22.050 Hz; alle duren tussen 0,25 en 0,8 seconde en hebben een
  piekniveau tussen 0,05 en 0,7. De vier aanvullende CC0-bronnen en
  bewerkingen staan in `ORCHESTRA_AUDIO.md`.
- De gerichte Chromium-run strandde bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`); geen nieuwe
  browserhandeling uitgevoerd. De 11 gerichte Dierenorkestgevallen zijn
  verzameld. Visuele acceptatie, daadwerkelijke browserweergave en
  beluisteren op het fysieke iiyama-scherm met Fully Kiosk blijven open.

## Zoek de verschillen — 25 december 2026

- Acht originele kinderillustraties (inclusief eenhoorn) zijn als lokale
  1024 × 1024-JPEG's meegeleverd. Elke illustratie definieert vijftien
  mogelijke verschillen. De server kiest 5, 7 of 10 details naar
  moeilijkheid en bewaart de selectie en voortgang bij hervatten.
- Backend: 216 geslaagd, vier overgeslagen. De tests controleren aankopen,
  saldi, verzoekdeduplicatie, hintverbruik, de acht JPEG-responses, het
  vermijden van herhaling van het vorige thema, voltooiing en alle 120
  detailcentra in beide volgordes.
- Node: 38 geslaagd, inclusief de nieuwe spelviering en de kerstvariant.
  Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis,
  modulecontrole (43 modules) en `git diff --check` geslaagd.
- Aanvullende lokale afbeeldingscontrole: de acht JPEG's zijn gedecodeerd
  en de daadwerkelijke JavaScript-kleurfunctie is uitgevoerd met een
  in-memory pixelbuffer. Elk van de 103 kleurafwijkingen verandert
  minstens 460 pixels (drempel 30 voor het totale RGB-verschil). Ook
  gecombineerd per illustratie zijn er geen veranderde pixels buiten de
  opgegeven regio's. Dit is geen Canvas- of browseracceptatie van de
  overige 17 vormen en lokale vervangingen.
- De gerichte Chromium-run strandde bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`); ook het binden van
  een lokale testserverpoort is niet toegestaan in deze omgeving.
  Negen browsergevallen zijn verzameld voor Chromium, Firefox en
  WebKit (de afzonderlijke touchproef is alleen voor Chromium).
  De browserflows, Canvas-vergelijking van alle details, review bij
  verlopen tijd en daadwerkelijke visuele acceptatie op het iiyama-scherm
  met Fully Kiosk blijven open.

### Zichtbaarheid herstelknop Zoek de verschillen — 25 december 2026

- De algemene knopstijl (`display: inline-flex`) overschreef de
  standaardweergave van het HTML-attribuut `hidden`. De herstelknop is
  nu expliciet verborgen zolang dat attribuut aanwezig is.
- De bestaande Playwright-proeven controleren de verborgen knop bij
  normaal spelen en een foute tik, zichtbaarheid bij een onzeker
  serverantwoord en opnieuw verbergen na idempotent herstel.
- CSS-opmaak, Ruff, Python-opmaak en `git diff --check` geslaagd.
  Backend: 216 geslaagd, vier overgeslagen.
  Beide gerichte Chromium-proeven strandden bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`).

## Foto-memory: moeilijkheidsniveaus en afwisselende foto's — 25 december 2026

- Makkelijk, Normaal en Moeilijk hebben respectievelijk 6, 8 en 10
  fotoparen. De server selecteert willekeurig uit de toegestane foto's,
  met zo weinig mogelijk hergebruik van het vorige Memory-spel van
  het gezinslid. De browser controleert de voorbereide foto's vóór
  aankoop; de server accepteert geen ingetrokken of verouderde keuze.
- Backend: 224 geslaagd, vier overgeslagen, inclusief de nieuwe
  regel- en API-tests voor de drie niveaus, afwisseling, kaartgrenzen,
  voltooiing, kleine albums, saldo, hervatten en aankoopretry.
  Alle 38 Node-tests, Ruff, Python-, CSS- en JavaScript-opmaak,
  JavaScript-syntaxis, modulecontrole (43 modules) en `git diff --check`
  geslaagd.
- De gerichte Chromium-run strandde bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`), vóór uitvoering
  van de spelhandelingen. Zes gerichte browsergevallen zijn verzameld voor
  Chromium, Firefox en WebKit. De keuze-popup, het responsieve bord,
  de browserlaadcontrole en fysieke bediening in Fully Kiosk moeten
  nog visueel worden geverifieerd; geen echte Immich-installatie gebruikt.

## Direct terugkeren na stoppen van een spel — 25 december 2026

- De gezamenlijke sessiecoördinator sluit beide spelpopups zodra de server
  de status `stopped` teruggeeft, ook bij hervatten, polling of herhaling
  van een stopverzoek. De renderer, timers en geluid worden opgeruimd.
  Eindschermen bij voltooiing en verlopen tijd blijven behouden.
- De bestaande browserproeven zijn aangepast voor alle vijf spellen.
  Aanvullende controles dekken een onzeker stopantwoord, een stop vanaf
  een ander scherm en het behoud van de puntenafschrijving.
- Backend: 216 geslaagd, vier overgeslagen; Node: 38 geslaagd. Ruff,
  Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis,
  modulecontrole (43 modules) en `git diff --check` geslaagd.
  De gerichte Chromium-run strandde bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`).

## Releaseherstel 0.10.1 — 25 december 2026

- Release 0.10.0 ([workflow 51820375012](https://github.com/ruudverheijden/family-dashboard/actions/runs/51820375012)):
  versie-, backend- en containerchecks geslaagd. In alle drie browsers
  faalde uitsluitend de Canvas-pixelproef voor Zoek de verschillen:
  een ster in de onderwaterplaat viel volledig binnen de controlezone
  van een kleurafwijking en kreeg daardoor nul pixels toegewezen.
  Chromium: 175 geslaagd, één overgeslagen; Firefox: 172 geslaagd,
  vier overgeslagen; WebKit: 171 geslaagd, vijf overgeslagen.
  De tag en Docker Hub-publicatie zijn overgeslagen.
- De ster is verplaatst naar de schatkist. Twee vergelijkbare
  overlappende vormen in Ruimteavontuur zijn verplaatst naar de mouw
  van de astronaut en de rover. Een regeltest voorkomt volledig
  overlappende vormlocaties. De pixelproef controleert ieder detail
  afzonderlijk en zijn eigen bijdrage aan het volledige plaatje,
  behoudt de oorspronkelijke drempel van 100 pixels en is onderdeel
  van de korte smoke-suite.
- Lokaal: 225 backendtests geslaagd, vier overgeslagen; 38 Node-tests
  geslaagd. Ruff, Python-, CSS- en JavaScript-opmaak, JavaScript-syntaxis,
  modulecontrole (43 modules) en `git diff --check` geslaagd.
- Aanvullende lokale pixelcontrole met de gedecodeerde JPEG's en de
  daadwerkelijke JavaScript-kleurfunctie: alle 120 individuele
  wijzigingen en hun bijdrage aan de gecombineerde plaat gecontroleerd;
  vormen en lokale vervangingen zijn benaderd in een in-memory
  pixelbuffer. Minimaal 245 veranderde pixels per detail, geen pixels
  buiten de afzonderlijke regio's (RGB-drempel 30).
  Deze benadering is geen echte browser-Canvas-verificatie.
- De gerichte Chromium-proef strandde opnieuw bij browserstart
  (`bootstrap_check_in: Permission denied (1100)`). De bijgewerkte
  Canvas-proef en publicatie moeten in GitHub Actions worden geverifieerd.

## Developer Experience en releasekandidaten — 25 december 2026

- De gecombineerde workflow selecteert op basis van gewijzigde bestanden een
  gerichte Chromium-suite met smoke of volledige Chromium. De releasekandidaat
  vereist de volledige browsermatrix en kan vóór tagging onder dezelfde versie
  worden gerepareerd. De promotie controleert ref, tag, versie en fast-forward;
  de Docker Hub-verificatie levert een digest-/SHA-artifact. `DEVELOPMENT.md`
  en `AGENTS.md` zijn leidend, boven de oudere lokale skills.
- 20 nieuwe Python-tests voor versieafleiding, CI-selectie, release-intent,
  tag-/versieconflicten en promotie zijn geslaagd. De Git-proef gebruikt een
  tijdelijke lokale kale remote en bevestigt dat main/tag onveranderd blijven
  vóór promotie, een gerepareerde kandidaat dezelfde versie kan publiceren,
  een stale tip wordt geweigerd, main en tag samen worden gepromoveerd en een bestaande tag
  niet naar een andere commit wordt verplaatst. Een aparte proef bevestigt dat
  CI-selectie op een tweede commit eerdere featurewijzigingen behoudt.
- `./tools/test-local --no-browser`: 245 Python-tests geslaagd, vier container-
  tests overgeslagen en één bestaande Starlette-deprecationwaarschuwing;
  38 Node-tests, Ruff, Python-/CSS-/JavaScript-opmaak, JS-syntaxis en
  modulecontrole (43 modules) geslaagd. Runner rapporteert expliciet geen browser.
- Alle vier workflow-YAML-bestanden zijn lokaal geparseerd en hun shellstappen
  slagen voor `bash -n`; dit is geen GitHub Actions-schema-/runtimevalidatie.
  De gerichte Chromium-selectie `smoke or test_games or test_timers` verzamelt
  52 gevallen; de volledige drie-enginematrix verzamelt 537 gevallen, inclusief
  de twee nieuwe helperproeven. Gedeelde audioprobes en klokhelper zijn toegepast
  op spellen, timers, herinneringen en routine-/kindmodusproeven. De echte
  audio-decodeproeven zijn behouden.
- De preflight rapporteert `.git` alleen-lezen, geen `gh` in PATH en lokale
  browser-/poortprobe geblokkeerd of niet beschikbaar. `.agents` is in deze
  sessie eveneens alleen-lezen; de bestaande skillbestanden zijn niet fysiek
  gewijzigd. Geen echte browseracties, containerbuild, GitHub-promotie of
  Docker Hub-publicatie met de nieuwe workflow lokaal geverifieerd. De
  gebruikelijke fysieke Fully Kiosk-acceptatie blijft open.

## Woordenpret — 25 december 2026

- De Nederlandse catalogus bevat 118 verschillende pictogrammen. De
  regeltests doorlopen iedere mogelijke doelwoordkeuze op vier niveaus,
  controleren unieke juiste antwoorden, lettercombinaties, hints, tien
  opdrachten en de afwisseling bij een volgende sessie. API-tests omvatten
  geldige en ongeldige aankopen, idempotentie, versieconflicten, bevestigde
  lettervoortgang, sessies zonder klok, voltooiing en stoppen.
- `./tools/test-local --no-browser` is geslaagd: 251 Python-tests, vier
  overgeslagen containertests, 40 Node-tests, Ruff, Python-/CSS-/JS-opmaak,
  JS-syntaxis en 45 gekoppelde browsermodules. `git diff --check` is geslaagd.
  De eerdere Node-fout door het ontbrekende Woordenpret-thema in de
  vieringstest is hersteld en de volledige lokale set opnieuw uitgevoerd.
- Vier Chromium-gevallen voor Woordenpret zijn verzameld, maar niet
  uitgevoerd. De eenmalige browser-/poortprobe was geblokkeerd en de
  lokale Docker-daemon is niet toegankelijk. De Nederlandse WAV-opnames
  worden in de Docker-build gegenereerd en de containertest controleert
  of alle opnames lokaal worden geserveerd. De bouw, browseracceptatie
  en daadwerkelijke uitspraak op Fully Kiosk zijn nog niet geverifieerd.
- GitHub `main` kwam bij de leescontrole overeen met lokale basis-SHA
  `59dfcc5bd0d8761f0e2a467b8c2ba97c3af88849`. De automatische
  goedkeuringscontrole blokkeerde het aanmaken van een broncodeblob voor
  een aparte testbranch wegens ontbrekende specifieke toestemming voor
  de upload. Er is geen testbranch of CI-run aangemaakt.

## Direct sluiten van een bevestigd spel — 25 december 2026

- De gedeelde stopcoördinator blijft in de bevestigingspopup gedurende het
  stopverzoek. Een vertraagde eindtijd of een gelijktijdige voltooiing op een
  ander scherm kan geen eindscherm tonen wanneer de gebruiker stoppen heeft
  bevestigd. Bij een onzeker antwoord blijft dezelfde actie herhaalbaar.
- De nieuwe Node-regressie oefent de daadwerkelijke coördinator met een
  DOM-double en een uitgesteld serverantwoord, zowel na het verstrijken van
  de clientklok als bij een 409 met terminale sessiestatus. Geslaagd.
- `./tools/test-local --no-browser`: 251 Python-tests geslaagd, vier
  containertests overgeslagen, 41 Node-tests geslaagd; alle opmaak-, lint-,
  syntaxis- en modulechecks geslaagd. De 34 Chromium-gevallen uit de twee
  speltestbestanden zijn verzameld, inclusief drie nieuwe stopgevallen.
  Browseruitvoering blijft open vanwege de eerder vastgestelde lokale
  browser-/poortblokkade. Er is geen nieuwe testbranch of release gemaakt.

## Verjaardagen uit meerdere contactbronnen — 26 december 2026

- `./tools/test-local --no-browser` uitgevoerd op de gecombineerde lokale
  werkmap: 263 Python-tests geslaagd, vier opt-in containertests overgeslagen,
  41 Node-tests geslaagd. Ruff lint/format, CSS-format, Prettier, JavaScript-syntax,
  koppeling van 47 browsermodules en `git diff --check` geslaagd.
- Twaalf nieuwe backendtestgevallen controleren vCard-datums, ontdekking van
  meerdere CardDAV-adresboeken, Google-tokenverversing en paginering met fictieve
  HTTP-antwoorden, dubbele contacten, meldingstijd, schrikkeldag, gezamenlijke
  idempotente afhandeling, herstart, uitsluiting, accountverwijdering,
  foutbehoud, afwijzing van verouderde resultaten en credentialhergebruik,
  volledige versus testback-ups en schema-3-import.
- De nieuwe Chromium-regressie voor beheer, agenda en afhandeling op twee
  schermen is verzameld (één geval). Uitvoering blijft open vanwege de
  eenmalig geconstateerde browser-/poortblokkade. Er is geen echte
  Infomaniak- of Google-accountautorisatie, containerbuild, fysieke
  schermacceptatie, CI-run of publicatie uitgevoerd.
- Lokale basis-SHA `59dfcc5bd0d8761f0e2a467b8c2ba97c3af88849`.
  De werkmap bevat ook bestaande wijzigingen; Git-schrijfrechten ontbreken.

## Zoek de verschillen — rasteruitlijning — 26 december 2026

- De renderer bewerkt kleurverschillen en lokale vervangingen op het volledige
  1024 × 1024-pixelraster met vaste rijlengte; gekopieerde gebieden worden
  rechtstreeks met de oorspronkelijke bron gemengd. De Node-regressie met
  een positieafhankelijk testraster controleert uitlijning, volledige
  dekking, randgevallen, behoud van ongemodificeerde pixels en bronbehoud.
- `npm ci --ignore-scripts` en `./tools/test-local --no-browser` geslaagd:
  263 Python-tests, vier opt-in containertests overgeslagen, 42 Node-tests;
  alle lint-, opmaak-, syntaxis- en modulechecks geslaagd (47 modules).
  `git diff --check` geslaagd.
- De drie gerichte Chromium-gevallen zijn verzameld, inclusief de uitgebreide
  controle op kleur- en transparantieartefacten op alle acht illustraties.
  De eenmalige browser-/poortprobe was geblokkeerd; de browsergevallen en
  daadwerkelijke weergave op Android/Fully Kiosk zijn niet uitgevoerd.
  De gemelde zwarte balkjes zijn lokaal niet visueel gereproduceerd.
- Lokale basis-SHA `59dfcc5bd0d8761f0e2a467b8c2ba97c3af88849`.
  Er zijn bestaande werkmapwijzigingen en geen Git-schrijfrechten; geen
  commit, CI-run of publicatie uitgevoerd.

## Woordenpret — Marleen-stempakket — 26 december 2026

- ElevenLabs rapporteerde een succesvolle generatie van Marleen
  (`KhYneopLIEaUSIqd0XIG`, Multilingual v2): één begininstructie (32 credits)
  en de 118 woorden plus drie instructies (961 credits). De geretourneerde
  133 woordtijdcodes van de lange opname matchen de catalogus volledig.
- `./tools/test-local --no-browser` op de gecombineerde werkmap: 266 Python-tests
  geslaagd, vier opt-in containertests overgeslagen, 42 Node-tests geslaagd;
  Ruff lint/format, CSS-format, Prettier, JavaScript-syntax en de koppeling
  van 47 browsermodules geslaagd. De regressies controleren de tijdcodes,
  knipgrenzen en toepassing van een compleet stempakket met fictieve WAVs.
- De netwerkblokkade verhindert lokale overdracht van de ElevenLabs-MP3's.
  Echte import, inhoudelijke uitspraak-/knipcontrole, containerbuild, Fully
  Kiosk, CI en publicatie zijn niet uitgevoerd. Zonder het geïmporteerde
  stempakket blijft de huidige eSpeak-terugval in werking. De 14 fonetische
  beginklanken blijven vooralsnog eSpeak-opnames.
- Lokale basis-SHA `59dfcc5bd0d8761f0e2a467b8c2ba97c3af88849`; bestaande
  wijzigingen behouden, geen Git-schrijfrechten, geen commit gemaakt.

## Woordenpret — Marleen-audio geïmporteerd — 27 december 2026

- Beide door de gebruiker aangeleverde originele MP3's met ffprobe gecontroleerd:
  65,294512 en 1,811156 seconden, conform de ElevenLabs-tijdcodes. De echte
  offline import is geslaagd: 122 WAVs (118 woorden, vier instructies),
  24 kHz mono/16-bit, totaal 3.920.024 bytes. Alle catalogusnamen aanwezig,
  geen stille fragmenten en geen samples op digitale clippinggrens. De
  122 lokale afspeelbestanden komen byte voor byte overeen met het stempakket.
- `./tools/test-local --no-browser` geslaagd op de gecombineerde werkmap:
  267 Python-tests (vier opt-in containertests overgeslagen), 42 Node-tests;
  Ruff lint/format, CSS-format, Prettier, JavaScript-syntax en de koppeling
  van 47 browsermodules geslaagd. `git diff --check` geslaagd.
  Nieuwe regressie controleert de echte meegeleverde WAV-bestanden.
- Werkelijke uitspraak en knipgrenzen nog niet auditief gecontroleerd; geen
  browseracceptatie, containerbuild, CI-run of publicatie uitgevoerd. De 14
  losse letterklanken worden in de Docker-build nog door eSpeak NG gemaakt.
- Lokale basis-SHA `59dfcc5bd0d8761f0e2a467b8c2ba97c3af88849`; de bron-WAVs
  zijn niet genegeerd door Git, de lokale afspeelkopie wel. Geen commit gemaakt;
  Git-schrijfrechten ontbreken. Geen extra ElevenLabs-credits verbruikt.

## Release 0.12.2 — Firefox-afronding — 27 december 2026

- CI-run `52095821489` op commit `88a15b527348a0df559059ba0a3f2dd5b7352d4b`:
  backend, container, Chromium en WebKit geslaagd. Firefox: 181 geslaagd,
  vijf overgeslagen en één fout in `test_analog_clock_and_agenda_toolbar_IM13`
  (1440 × 1000). Het verschil was 8,000122 CSS-pixels bij een ingestelde gap
  van 8. De bestaande rechthoek-tolerantie van 0,001 CSS-pixel geldt nu ook
  voor die grens; de product-CSS en de nominale eis blijven ongewijzigd.
- `./tools/test-local --no-browser` geslaagd: 267 Python-tests, vier opt-in
  containertests overgeslagen, 42 Node-tests en alle opmaak-, lint-, syntaxis-
  en modulechecks geslaagd. Vijf gerichte Firefox-gevallen verzameld.
  Eenmalige lokale browser-/poortprobe geblokkeerd; daadwerkelijke browser-
  uitvoering van de correctie blijft een CI-controle. Geen tests verwijderd.

## Spelvensters in de onderste schermhelft (GAME-13) — 28 december 2026

- `./tools/test-local --no-browser` geslaagd op de werkmap met de aanwezige
  lokale wijzigingen: 267 Python-tests geslaagd, vier opt-in containertests
  overgeslagen en 43 Node-tests geslaagd. Lint, opmaak, JavaScript-syntaxis,
  koppeling van 47 browsermodules en `git diff --check` geslaagd.
- Voor Chromium zijn 34 gevallen uit `test_games.py` en `test_words.py`
  verzameld. De lokale Chromium-/poortprobe was geblokkeerd. Automatische
  goedkeuring weigerde overdracht van de bronwijzigingen naar GitHub voor
  een testbranch vóór de expliciete toestemming hieronder.
- Lokale basis-SHA `88a15b527348a0df559059ba0a3f2dd5b7352d4b`.
- Na toestemming is de spelwijziging afzonderlijk naar de CI-testbranch
  gestuurd. Run `52346288185` op `e9f13deea20890b40828b22fdde986a9e3675c30`:
  code- en containercontroles geslaagd. Volledige Chromium-suite: 183
  geslaagd, één overgeslagen en drie fouten in nieuwe zichtbaarheidstoetsen.
  De traces en screenshots toonden de bediening aan de scrollrand; de
  gemeten zichtbare fractie was 0,996–0,998. De vervolgcommit laat de
  bediening eerst naar het midden scrollen en behoudt de eis van volledige
  zichtbaarheid.
- [CI-run 52348608892](https://github.com/ruudverheijden/family-dashboard/actions/runs/52348608892)
  op `3902373122167a62704261f6e7d4dde7be3a0a9d` geslaagd. Volledige
  Chromium-suite: 186 geslaagd en één overgeslagen. Codecontroles,
  containerbuild en healthcheck geslaagd. Browseracceptatie op Firefox,
  WebKit en het fysieke wandtouchscreen staat open.

## Geluid van handmatige timers (TIMER-02) — 28 december 2026

- `./tools/test-local --no-browser` op de gecombineerde werkmap: 267
  Python-tests geslaagd, één fout en vier opt-in containertests overgeslagen.
  De fout zit in `test_all_scene_catalog_entries_have_fifteen_valid_details`:
  de bestaande lokale test verwacht meer illustraties dan de catalogus bevat.
  De drie gerichte timer-API-tests, 43 Node-tests en de lint-, opmaak-,
  syntaxis- en modulechecks zijn geslaagd.
- Een afzonderlijke Node-proef met een Web Audio-testdouble bevestigde de
  piekversterking van 0,21 voor de timerpingels en 0,07 voor de standaardtonen,
  plus het laden en starten van beide lokale routinefragmenten via de gedeelde
  audiofuncties. Zes Chromium-tests voor timers en herinneringen verzameld.
- De lokale browser-/poortprobe was geblokkeerd. Automatische goedkeuring
  weigerde overdracht van bestanden naar GitHub voor de CI-testbranch. Er is
  geen CI-run gestart. Browseracceptatie en hoorbaarheid op het fysieke
  scherm blijven open. Lokale basis-SHA `88a15b527348a0df559059ba0a3f2dd5b7352d4b`.

- Na expliciete toestemming draaide [CI-run 52349991873](https://github.com/ruudverheijden/family-dashboard/actions/runs/52349991873)
  op `codex/timer-geluid`, commit `d8c89012220bb44b7e6a5543616271d25cce1d0c`.
  De commit bevat drie JavaScript-bestanden en twee testbestanden voor het
  timergeluid. De volledige Chromium-suite gaf 186 geslaagde tests en één
  overgeslagen test. Backend gaf 267 geslaagde tests en vier overgeslagen
  tests. Lint, opmaak, modulecontrole, containerbuild en healthcheck slaagden.
  De lokale hercontrole op de gecombineerde werkmap gaf 268 geslaagde
  Python-tests en vier overgeslagen tests, met alle overige checks groen.
  Hoorbaarheid op het fysieke scherm blijft een apparaatcheck.

## Woordenpret — duidelijkere beginklanken — 28 december 2026

- De 14 lokale beginklankbestanden zijn opnieuw aangemaakt met
  `.venv/bin/python -m app.games.word_audio`, zonder eSpeak NG of extra
  ElevenLabs-credits. De fragmentgrenzen zijn gekozen op basis van de
  golfvormen en spectrogrammen van de bestaande Marleen-WAVs.
- De gerichte woordspel- en audiotests: 10 geslaagd. De regressie controleert
  dat het volledige Marleen-pakket zonder synthesizer wordt verwerkt, de
  bestaande woorden en instructies byte-identiek blijven, en de klanken
  hoorbare niveaus, twee herhalingen, stilte en geen clipping hebben.
- `./tools/test-local --no-browser` op de gecombineerde werkboom: 267 Python-
  tests geslaagd, 4 containerchecks overgeslagen en 1 fout in de gelijktijdig
  gewijzigde catalogustest voor Zoek de verschillen (verschillende aantallen
  scènes). Ruff, CSS-/JS-opmaak, frontendchecks (43 tests) en de modulecheck
  (47 modules) geslaagd.
- Er is geen fysieke luistertest gedaan; het herkennen van de klanken door
  kinderen en afspelen op het Fully Kiosk-wandscherm blijven open.

## Zoek de verschillen — tien nieuwe illustraties — 28 december 2026

- De tien nieuwe 1024 × 1024-JPEG's zijn gedecodeerd en via de bestaande
  spel-API-proef opvraagbaar, samen met de acht eerdere illustraties.
  De regeltests controleren alle 270 detailcentra in beide volgordes.
- Een aanvullende lokale pixelproef gebruikte de productie-JavaScript-renderer
  en een native Canvas-implementatie onder Node. Voor alle achttien thema's
  zijn de afzonderlijke en gecombineerde afwijkingen gecontroleerd op
  zichtbaarheid en wijzigingen buiten de bedoelde gebieden. Elke nieuwe
  afwijking veranderde minstens 353 pixels bij beide metingen.
- `npm ci --ignore-scripts` en `./tools/test-local --no-browser` geslaagd.
  268 Python-tests en 43 Node-tests geslaagd, vier opt-in containertests
  overgeslagen. Lint, opmaak, JavaScript-syntaxis en alle 47 modulekoppelingen
  zijn gecontroleerd. `git diff --check` geslaagd.
- De drie gerichte Chromium-proeven zijn verzameld. De eenmalige browser- en
  poortprobe was geblokkeerd of niet beschikbaar. Browseracceptatie, CI en
  publicatie zijn open. Lokale basis-SHA
  `88a15b527348a0df559059ba0a3f2dd5b7352d4b`.

## Kerstmodus tot en met 6 januari — 28 december 2026

- `./tools/test-local --no-browser` uitgevoerd op de gecombineerde werkmap.
  Alle 43 Node-tests en de lint-, opmaak-, syntaxis- en modulechecks slaagden.
  Python rapporteerde 266 geslaagde tests, vier overgeslagen containertests
  en één fout in `test_all_scene_catalog_entries_have_fifteen_valid_details`
  bij de afzonderlijke wijzigingen aan de catalogusverwachting van Zoek de
  verschillen. De lokale Chromium-/poortprobe was geblokkeerd.
- [CI-run 52346249720](https://github.com/ruudverheijden/family-dashboard/actions/runs/52346249720)
  op testbranch `codex/kerstmodus-6-januari`, commit
  `5c7bd5f53b1d80272729977c49bd4842b2797748` vanaf lokale basis
  `88a15b527348a0df559059ba0a3f2dd5b7352d4b`. De volledige Chromium-suite
  slaagde met 186 geslaagde en één overgeslagen test. De regressie controleert
  dat de kerstmodus actief blijft op 6 januari en op 7 januari om middernacht
  in de dashboardtijdzone uitschakelt. In CI slaagden ook 267 Python-tests
  (vier overgeslagen), de statische controles, containerbuild en healthcheck.
  Firefox, WebKit en het fysieke scherm zijn voor deze wijziging niet getest.

## Zoek de verschillen — Chromium op testbranch — 28 december 2026

- [CI-run 52350311956](https://github.com/ruudverheijden/family-dashboard/actions/runs/52350311956)
  op `codex/zoek-de-verschillen-illustraties`, commit
  `264a3ade89de66027bb007a6464713225ed1aace` vanaf de geverifieerde
  GitHub-basis `ff5769b37f68387fad8f29f3d785ffd31927e861`.
- De volledige Chromium-suite rapporteerde 186 geslaagde en één overgeslagen
  test. Het JUnit-rapport bevestigt dat alle drie de proeven voor Zoek de
  verschillen slaagden, inclusief aanraakbediening, hints, hervatten,
  tijdsverloop en de canvascontrole van 270 afwijkingen. De overgeslagen
  proef geldt alleen voor Firefox.
- Ook de backendtests (267 geslaagd, vier overgeslagen), statische controles,
  containerbuild en healthcheck zijn geslaagd. Firefox, WebKit en het fysieke
  scherm zijn voor deze wijziging niet getest. De publicatiestap was
  overgeslagen.

## Releasekandidaat 0.12.3 — 28 december 2026

- `./tools/test-local --no-browser` op de gecombineerde release-inhoud:
  268 Python-tests en 43 Node-tests geslaagd, vier opt-in containertests
  overgeslagen. Versiecontrole, Ruff, CSS- en JavaScript-opmaak,
  JavaScript-syntaxis en koppeling van 47 browsermodules geslaagd.
- De lokale Chromium- en poortprobe was geblokkeerd of niet beschikbaar.
  De volledige browsermatrix en containercontrole zijn onderdeel van de
  releasepipeline. Hoorbaarheid op het fysieke wandtouchscreen is niet getest.
- [Eerste CI-run 52357816488](https://github.com/ruudverheijden/family-dashboard/actions/runs/52357816488)
  op `b6d4e5e3699b2707e6ba64c626a2aee83ff1d8d7`: codecontroles,
  containerbuild en healthcheck geslaagd. Chromium: 185 geslaagd, één
  overgeslagen. Firefox: 180 geslaagd, vijf overgeslagen en één fout in
  de orkesttest. De gemeten afstand was 15,999985 CSS-pixel. Beide
  afstandscontroles gebruiken nu de bestaande afrondingsmarge van
  0,001 CSS-pixel bij de nominale minimumafstand van 16 pixels.
  De lokale controles zonder browser zijn na deze testcorrectie opnieuw
  geslaagd met dezelfde aantallen.
- WebKit in diezelfde run: 181 geslaagd, vijf overgeslagen en één
  fout bij het opruimen van de integratietest. WebKit meldde een
  toegangscontrolefout voor de gemockte foto. De test wacht nu op de
  geladen foto vóór een paneelwissel en vóór het opruimen. De lokale
  controles zonder browser zijn opnieuw geslaagd met dezelfde aantallen.
