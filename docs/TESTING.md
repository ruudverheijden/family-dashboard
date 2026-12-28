# QE-acceptatie met Playwright

Uitgangspunt: [requirements v0.4 met status per requirement en resterende TODO’s](REQUIREMENTS.md). P1 is geen acceptatiecriterium voor deze eerste versie. Een geslaagde testset is geen verklaring dat alle P0-eisen zijn afgetekend.

## Uitvoeren

Installeer de ontwikkeldependencies, Node-packages en Chromium bij het
inrichten van de checkout of wanneer de bijbehorende versie verandert.

```sh
.venv/bin/pip install -r requirements-dev.txt
npm ci --ignore-scripts
.venv/bin/python -m playwright install chromium
```

| Doel | Opdracht |
|---|---|
| Dagelijks Python, JavaScript, opmaak en Chromium smoke | `./tools/test-local` |
| Alleen codechecks bij lokaal geblokkeerde browser | `./tools/test-local --no-browser` |
| Eenmalige Git/browser/poort-preflight | `.venv/bin/python tools/dev_preflight.py --browser` |
| Alleen de korte browsercontrole | `./tools/test-local --browser-only` |
| Korte browsercontrole in lokaal geïnstalleerde Chrome | `./tools/test-local --browser-only --chrome` |
| Alle regressies in Chromium | `./tools/test-local --browser-only --full-browser` |
| Alle regressies in Chromium, Firefox en WebKit | `./tools/test-local --browser-only --all-browsers` |
| Regressies voor het gewijzigde onderdeel, hier het wanddashboard | `.venv/bin/python -m pytest tests/e2e/test_wall.py -q --tb=line` |

De korte suite gebruikt de Pytest-markering `smoke`. Ze dekt onder meer
touchbediening, kindmodus bij dagwisseling en hervatten, beheer na herladen,
grote en opgeschoonde back-ups, punten, boodschappen, agenda en mediapanelen.
Vul haar bij een wijziging aan met de regressies voor het betrokken onderdeel.
Installeer voor een lokale matrix eenmalig de browsers met
`.venv/bin/python -m playwright install chromium firefox webkit`.

Deze runs gebruiken tijdelijke gegevens en fictieve integraties. De runner
stopt een browserjob bij de eerste fout en meldt die kort. Bij een testfout
staan het screenshot, de trace en het JUnit-resultaat onder
`test-results/local/`. De duur per stap staat in `summary.json`.
Draai pytest rechtstreeks voor meerdere fouten in één run of voeg
`--durations=15` toe om de langzaamste tests te meten.

Fully Kiosk gebruikt de Android WebView-provider van het apparaat. Chromium
met een breed touchscreenviewport en touch-invoer geeft een snelle regressiecheck.
Voor definitieve acceptatie op het iiyama-scherm noteer je in Fully onder
**Other Settings → Device Info** de WebView-versie. Open dan een testinstallatie
in Fully en controleer tikbediening, wisselen tussen de panelen, vergroten en
terugkeren, kindmodus met foto en geluid en herstel na het wekken van het scherm.
Zie de [Fully-documentatie](https://www.fully-kiosk.com/docs/en/faq/badweb).

Op Linux installeert `python -m playwright install --with-deps` ook de
systeempackages. De gewone `pytest`-opdracht draait uitsluitend Python-tests.
`requirements-dev.txt` bevat de testdependencies, Ruff en de CSS-formatter.
Prettier staat vast in `package-lock.json`.

De [ontwikkel- en releasewerkwijze](DEVELOPMENT.md) is leidend. De hoofdworkflow
**Controle en release** draait de code- en containerchecks één keer per push.
Een `codex/`-branch voert automatisch smoke plus relevante Chromium-regressies
uit. Bij gedeelde/ onbekende codewijzigingen draait alle Chromium-acceptatie.
Een `release/vX.Y.Z`-branch vereist de volledige matrix voordat exact die commit
naar main wordt gepromoveerd en gepubliceerd. Bij een lokaal geblokkeerde
browserstart mag een lokale codecheck niet worden gepresenteerd als browserbewijs.
Start **Browseracceptatie** handmatig voor een aparte matrix of een expliciete
Chromium-selectie (`selection` is een pytest `-k`-expressie), zonder publicatie.

Gebruik voor audio en tijdafhankelijke browserproeven `tests/e2e/browser_helpers.py`.
`install_audio_probe` registreert de testdouble vóór herladen/eerste klik en
registreert context, tonen, buffers en decodeerbytes via DOM-attributen.
`expect_audio` wacht op het resultaat zonder CSP-gevoelige `wait_for_function`.
`pause_clock` voorkomt dat een animatie verdwijnt tijdens layout-inspectie;
controleer automatisch sluiten afzonderlijk met expliciet voortzetten van tijd.
De real-audio-decodeproeven blijven zonder testdouble; hoorbare audio blijft een
fysieke apparaatcheck.

Iedere browsertest gebruikt een Uvicorn-server op een vrije lokale poort,
een nieuwe tijdelijke SQLite-database, een afzonderlijke fotocache en een
fictief beheerwachtwoord. Twee-apparatentests gebruiken gescheiden sessies en
localStorage. GitHub bewaart screenshots, traces en testresultaten 14 dagen.

De beheerregressies gebruiken de navigatie **Beheeronderdelen**. Ze controleren
onder andere directe toegang vanuit Home Assistant na het ontgrendelen, omgaan
met niet-opgeslagen wijzigingen, afzonderlijke opslag van dashboard- en
spelinstellingen, en back-upcontrole voorafgaand aan het bevestigen van herstel.
`test_admin_navigation.py` dekt ook directe links met ontgrendeling, herladen
op een server met en zonder beheerroutes, browsernavigatie met niet-opgeslagen
wijzigingen en de Home Assistant-voorvertoning met een fictief inlogscherm op
een andere oorsprong.

## Verbeterplan voor lokaal testen met echte gegevens

`./tools/start-local` start de frontend, API, SQLite en achtergrondtaken uit de huidige werkboom. Beheer kan de echte diensten instellen. Open-Meteo levert plaatsgegevens en verwachtingen aan de server. CalDAV en Immich zijn ook vanaf de server bereikbaar te maken. Voor Home Assistant moet juist de **browser** het ingestelde adres kunnen openen en zich kunnen aanmelden. De handmatige lokale installatie mag haar eigen instellingen tussen starts bewaren.

De huidige algemene Playwright-server in `tests/e2e/conftest.py` installeert bij iedere start `tests/weather_fixture.py`. Daardoor kan ook een browserproef die via de echte interface zoekt en opslaat een vaste 0 °C laten zien. De backendtest vervangt eveneens het transport. De ingebouwde stedenlijst kan een geslaagde zoekopdracht opleveren bij uitval van Open-Meteo. `/api/health` controleert SQLite en een geslaagde `/api/weather` kan een lege of verouderde verwachting bevatten. Deze signalen afzonderlijk zijn onvoldoende voor live acceptatie.

De weeradapter bewaart de laatste verwachting in het geheugen. Bij een fout probeert hij het na een minuut opnieuw. Zolang de storing duurt kan hij dezelfde gegevens onbeperkt teruggeven, en de popup noemt de eerste dag altijd “Vandaag”. Na een herstart is de cache leeg.

| Stap | Uit te voeren wijziging | Acceptatie |
|---|---|---|
| 1. Eén lokaal testcommando | Maak een opdracht die ook Codex kan uitvoeren. Start het normale app-entrypoint op een vrije poort, met lege eigen data- en cachemappen, een tijdelijk beheerwachtwoord en uitgeschakelde project-`.env`. Laat de bestaande regressies hun vaste antwoorden expliciet kiezen. Gebruik voor alle live scenario’s de gewone adapters, zonder route-intercepties. | Een nieuwe run vanaf een schone checkout kan alle benodigdheden controleren, de app starten, resultaten per scenario vastleggen en alleen zijn eigen processen en opslag opruimen. Voor Linux/Compose bouwt de runner de huidige werkboom en kiest hij de bijbehorende image expliciet. |
| 2. Live weer als eerste scenario | Zoek in Beheer een plaats buiten de lokale lijst, bijvoorbeeld Delft. Selecteer de Nederlandse treffer, sla op en open de popup. Controleer herladen en een tweede scherm. Gebruik de contracten van de [zoekdienst](https://open-meteo.com/en/docs/geocoding-api) en [verwachting](https://open-meteo.com/en/docs). | Op een koude start levert de provider de gekozen coördinaten, een eindige temperatuur, 12 opeenvolgende uren en 5 lokale kalenderdagen vanaf vandaag. De popup komt overeen met de API. Beide schermen tonen dezelfde locatie en ophaaltijd. Een ontbrekend, oud of onbereikbaar providerantwoord maakt de gevraagde live proef zichtbaar onvoltooid. |
| 3. Uitval en herstel met werkelijk opgehaald weer | Maak de herkomst van zoekresultaten en de laatste geslaagde verversing herkenbaar. Registreer bij fouten de operatie en foutcategorie. Spreek af tot wanneer oude gegevens bruikbaar zijn. Onderbreek in de testomgeving na een live succes alleen het uitgaande verkeer naar de provider en herstel het daarna. | Test koude en warme uitval, herstel, wisselen van plaats en een dagovergang. Een oud eerste dagrecord mag na middernacht niet als “Vandaag” verschijnen. Tijdens de storing blijft bijvoorbeeld het toevoegen van een boodschap werken. |
| 4. De overige functies aansluiten | Begin met een lege app. Maak via de normale bediening onder meer een gezinslid, routine, taak, puntenboeking, beloning en spaardoel aan en doorloop de gebruikersacties. Koppel een echte CalDAV-testagenda, een Immich-testalbum met minstens zes echte foto's voor Memory en een bereikbaar Home Assistant-testdashboard met beperkte gebruiker. De diensten mogen lokaal of extern draaien. | De agenda toont een bij de bron aangemaakte, gewijzigde en verwijderde afspraak correct. De browser toont een echte albumfoto en kan Memory starten. De browser opent het aangemelde HA-dashboard en behoudt het frame bij wisselen. Leg per overige functie het scenario en de bijbehorende requirement vast. |
| 5. Dezelfde opdracht lokaal en op een runner | Voer de browser- en integratiescenario’s vanuit dezelfde opdracht uit op de ontwikkelmachine en op een Linux-runner met toegang tot de gekozen testdiensten. Laat de runner endpointbereikbaarheid vanuit de juiste component controleren en gebruik afzonderlijke testaccounts. | Het rapport noemt per scenario de browser, appversie en uitkomst. Een ontbrekende dienst of testaccount wordt apart gemeld en houdt de volledige live acceptatie open. De bestaande snelle tests blijven bruikbaar om nulwaarden, time-outs en gelijktijdige wijzigingen gericht te reproduceren. |

De softwarematrix omvat Chromium, Firefox en WebKit. De fysieke criteria voor aanraakbediening, Android-prestaties, camera en schermactivering vereisen daarnaast de beschreven apparaatopstelling. De resultaten van de uitgevoerde weerproeven staan in [VERIFICATION.md](VERIFICATION.md#lokale-live-acceptatie-met-echte-testdiensten).

## Uitgevoerde implementatie van de lokale testomgeving

`./tools/test-local --live-only` maakt de echte testdiensten en hun privéaccounts automatisch gereed. Met het volgende bootstrapcommando kun je ze ook afzonderlijk voorbereiden. Docker, de ontwikkeldependencies en de gekozen Playwright-browser moeten beschikbaar zijn. De opdracht gebruikt de Compose-configuratie van de gekozen Immich-release, Radicale en Home Assistant. Ze bewaart haar eigen opslag en geheimen onder `.local-test/` en in afzonderlijke Docker-volumes. Een volgende uitvoering hergebruikt de accounts en het album.

```sh
.venv/bin/python tools/prepare_live.py --start
```

Met `--with-live` draai je de dagelijkse controles én de live suite.
Chromium is de standaard. Voeg `--all-browsers` toe voor Chromium, Firefox
en WebKit. De live suite leest automatisch `.local-test/settings.json`.
Met `--settings /absoluut/pad/settings.json` kun je eigen **testdiensten**
kiezen. Gebruik een agenda waarin de proef tijdelijk een afspraak mag
aanmaken, wijzigen en verwijderen. De proef ruimt die afspraak ook bij een
fout op.

```sh
# Alleen de echte integratieproeven en lokale gebruikersacties
./tools/test-local --live-only
# Hetzelfde met de huidige dashboardcode in productie-Compose
./tools/test-local --live-only --container
# Expliciet beperkt tot weer en lokale gebruikersacties
./tools/test-local --live-only --scope weather --browser chromium
```

`--container` bouwt de huidige broncode en start per scenario de productie-Compose-opstelling met eigen volumes en een vrije poort. De gegenereerde testdiensten zijn via een afzonderlijk Docker-netwerk bereikbaar. De Home Assistant-bestemming blijft bereikbaar vanuit de browser. Een mislukte build stopt deze proef. De lokale dashboardserver wordt na iedere proef beëindigd en de tijdelijke Compose-volumes worden opgeruimd.

De live proeven vervangen geen HTTP-antwoorden. De weerproef onderbreekt alleen haar eigen HTTPS-verbinding via een lokale CONNECT-proxy. Zij controleert zoeken buiten de stedenlijst, opslag, de echte verwachting, twee schermen, herladen, warme en koude uitval en herstel. De CalDAV-proef vergelijkt de echte agenda met de app na aanmaken, wijzigen, verwijderen en herstarten. Immich levert zes echte foto's voor downloaden en het voltooien van Memory. Home Assistant wordt met een aangemelde browser in het werkelijke iframe geopend. Lokale gebruikersacties maken via de API onder meer een profiel, taak, routine, punten, beloning en spaardoel aan, voltooien de andere spellen en controleren de opgeslagen boodschappen in de browser. De uitgebreide interacties blijven ook onderdeel van de bestaande browserregressies.

De bootstrap gebruikt zes openbare fotografische afbeeldingen van Lorem Picsum in een eigen Immich-album. Deze foto's dienen als echte invoer voor Immich. De nieuw aangemaakte HA-installatie heeft een eigen eigenaar en een lokale schakelaar, zonder koppeling aan apparaten in huis. De privésleutel voor Immich heeft toegang tot deze afzonderlijke testinstallatie. Wachtwoorden, tokens, browseraanmelding en gegenereerde servicebestanden staan onder de via Git en Docker uitgesloten map `.local-test/`. De map is 0700, JSON-geheimen zijn 0600. De Radicale-configuratie is binnen die map leesbaar voor de containergebruiker.

De blijvende testdiensten kun je stoppen met de volgende opdracht. Een volgende live run met de standaarddiensten start ze opnieuw.

```sh
docker compose --env-file .local-test/.env -f .local-test/compose.yaml -f .local-test/services.yaml stop
```

JUnit-resultaten en `summary.json` komen standaard in `test-results/local/`.
Een fout in een vereiste koppeling geeft een foutresultaat. Met
`--scope weather` beperk je de integratieproeven tot weer. De handmatige
workflow **Live integratieacceptatie** start dezelfde testomgeving op Linux
en bewaart de rapporten. Kies daar optioneel ook Firefox en WebKit of de
dashboardcontainer.

## Handmatige timer

`node --test tests/frontend/timer-state.test.mjs` controleert tijdafronding,
herstel na een vertraagde tick, waarschuwingsfasen, pauzeren, verlengen,
individuele voltooiing, beoordeling, plus- en minpuntenpreview, vroege
voltooiing met ouderbevestiging, migratie van oudere timers en opslagvalidatie.
`.venv/bin/python -m pytest tests/test_app.py -k "timer_penalty or timer_points" -q` controleert
autorisatie, invoervalidatie, atomische boeking, gereserveerd saldo,
verouderde previews, gemengde plus- en minpuntenboekingen en idempotente herhaling.
`.venv/bin/python -m pytest tests/e2e/test_timers.py tests/e2e/test_reminders.py -q`
controleert de schermvullende bediening, minimaliseren, geluidssignalen met
een audiotestdouble (geïnstalleerd vóór de eerste pointeractie; controle van
het aantal start- en waarschuwingstonen, de piekversterking en het afspelen
van het routinegeluid bij afloop, inclusief de kerstvariant na herladen),
afsluiten, herladen, profielselectie, individuele
voltooiing, ouderbevestiging van plus- en minpunten en bestaande geplande
herinneringen. De timerproef voor de doeltimer hoort bij de korte browsersuite.
Controleer aanvullend op het fysieke Fully Kiosk-scherm het geluid, de
afleesbaarheid, slaap/hervatten en dat de menubalk bruikbaar blijft.

## Browserregressies

De hoofdnavigatieproef in `tests/e2e/test_dashboard.py` controleert ook op
320 en 390 pixels dat alle zichtbare knoppen volledig in beeld staan,
minimaal 48 × 48 CSS-pixels meten en geen overlopende tekst hebben. De
390 × 664-regressie controleert bovendien de bestaande 72 × 72-minimummaat
van de normale hoofdnavigatie en draait mee in de korte smoke-suite.
De spelpollingproef in `tests/e2e/test_games.py` houdt een gesimuleerd
statusverzoek open, controleert dat een tweede poll niet start en dat
pagehide de poll annuleert; bij terugkeer en herladen blijft de sessie
hervatbaar.

De dashboardregressie in `tests/e2e/test_wall.py` controleert onafhankelijke
paneelnavigatie, vergroten en terugkeren met hetzelfde HA-frame en dezelfde
Immich-foto. De test controleert ook de mediakeuze boven het kinddashboard, de sluitknop in de onderbalk en herstel van de ouderweergave. Sleep de scheiding en controleer de hoogte na vergroten, sluiten en herladen.

De kindmodusregressie controleert de volledige taak-/routine-/beloningsflow op
390×664, 750×342 en 768×1024, inclusief horizontale overflow en kaartgrenzen.
Linux-lettertypen horen bij deze controle: met Ubuntu's DejaVu Sans werd overflow
zichtbaar die op macOS en met Liberation Sans niet optrad. Gebruik voor lokale
Linux-reproductie ook `fonts-dejavu-core`. De aanraakmaat blijft minimaal 48 CSS-pixels;
de geometrieasserties tolereren alleen 0,001 pixel meetafronding voor Firefox.

### Firefox herstarten op macOS

Playwright 1.64.1 levert een Firefox-versie die op macOS 27 bij het opstarten kan
vastlopen op de beschermde Firefox-profielmap, ook als Playwright een tijdelijk
profiel opgeeft. Mozilla heeft dat opgelost vanaf Firefox 158. De testdependency
is bijgewerkt naar Playwright 1.65.3 met Firefox 159.
Zie [Mozilla-bug 2069536](https://bugzilla.mozilla.org/show_bug.cgi?id=2069536).

Installeer na de update opnieuw de Playwright-browsers. Als een testbrowser crasht,
sluit de macOS-crashmelding en start pytest opnieuw. Playwright maakt dan een nieuw
testprofiel aan. De knop **Open opnieuw** in macOS start de losse testbrowser buiten
de testrun en kan opnieuw een profielmelding geven.

De beheerde Codex-sandbox kan toegang tot macOS LaunchServices en WindowServer
blokkeren. Firefox breekt dan ook in headless-modus af bij `_RegisterApplication`,
voordat de test het dashboard opent. Voer de browsercontrole in dat geval uit
vanuit macOS Terminal of via de bestaande Linux-browserworkflow in GitHub Actions.
Zie [Codex-issue 30043](https://github.com/openai/codex/issues/30043).

```sh
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m playwright install chromium firefox webkit
.venv/bin/python -m pytest tests/e2e/test_browser_startup.py --browser firefox -q
```

### Firefox-console en `file:///`

Zie je de melding dat de dashboardpagina `file:///` niet mag laden, herlaad
dan eerst met de webconsole open. Mozilla heeft dezelfde incidentele melding
geregistreerd bij het openen van de ontwikkelaarstools, in combinatie met
sourcemaps en browserextensies. Samen serveert de JavaScript-modules rechtstreeks
via HTTP. Als de melding bij het openen van de tools terugkomt, kun je in de
instellingen van de ontwikkelaarstools **Enable Source Maps** uitzetten.
Die instelling bepaalt of de ontwikkelaarstools bronkaarten gebruiken.
[Mozilla Bug 2094296](https://bugzilla.mozilla.org/show_bug.cgi?id=2094296)

## Frontendprestaties op Android-touchscreens

UI-13 en PERF-01–PERF-04 vereisen metingen op een fysieke iiyama TW2223AS-B3P
met de ingebouwde Android-computer, of aantoonbaar vergelijkbare ARM-hardware.
Desktop-viewports en CPU-throttling zijn nuttig voor diagnose, maar vervangen
deze acceptatie niet.

De browser/app is nog niet gekozen. Vergelijk eerst actuele Chrome met de
ingebouwde iiyama-kiosk-URL-weergave en eventueel Fully Kiosk, met dezelfde
gegevens, viewport en opgewarmde cache. Noteer Chrome en Android System WebView
afzonderlijk. Laat extra kioskfuncties zoals camerabewegingsdetectie uit tijdens
de basisvergelijking. Herhaal de acceptatie met alle uiteindelijk ingeschakelde
functies. Controleer voor UI-14 dat adres-/tabbalk en Android-status-/navigatiebalk
tijdens normale bediening verborgen blijven, ook na een dialoog of toetsenbord.
Test na een herstart of terugkeer uit de achtergrond opnieuw fullscreen wordt
bereikt volgens de gekozen startprocedure; automatisch starten is nog geen eis.

Voor UI-15 en HA-08 is Fully Kiosk PLUS de aanbevolen kandidaat. Bevestig eerst
een werkende camera; iiyama vermeldt geen ingebouwde camera en externe
USB-camera's werken niet vanzelfsprekend met Android/Fully. Begin als
insteladvies met 1–3 detectiebeelden per seconde en zonder gezichtsherkenning;
meet detectiebetrouwbaarheid en UI-prestaties met detectie aan versus uit.
De definitieve prestatie- en duuracceptatie gebeurt met detectie aan.

Test afzonderlijk camerabeweging en een HA-deurbelgebeurtenis, zowel vanuit een
screensaver als met het scherm uit maar Android/netwerk actief. Controleer
dat HA het beeld inschakelt en de screensaver sluit, ook zonder camerabeweging.
Herhaal na langere inactiviteit en vanuit elk dashboardtabblad, met open invoer
en een actief spel; de pagina wordt niet herladen en voortgang blijft behouden.
Noteer activeringsvertraging en mislukkingen. Test bij weinig licht en na
Android-/WebView-/kiosk-updates opnieuw; Android kan achtergrondcamera en
bereikbaarheid tijdens slaap beperken. Volledige apparaatuitval valt buiten
deze activeringstest.

1. Noteer appversie/commit, SoC, RAM, Android- en browser/WebView-versie,
   kioskconfiguratie, oriëntatie, fysieke resolutie, CSS-viewport en device pixel
   ratio. Gebruik een geïsoleerde testinstallatie met fictieve gegevens en noteer
   serverhardware, LAN/wifi, netwerklatentie en API-responstijden.
2. Gebruik als reproduceerbare basis zes profielen, 100 afspraken verspreid over
   de geselecteerde week, 100 taakuitvoeringen, 30 routine-uitvoeringen met elk
   tien stappen, 100 boodschappen en een testalbum met 50 foto's. Noteer de
   werkelijke aantallen en afbeeldingsafmetingen. Herhaal met een grotere
   fictieve dataset als de gemelde traagheid daarmee beter wordt gereproduceerd.
3. Meet na opwarmen minimaal 50 tikken en 50 wisselingen verdeeld over tabs,
   datumselectie en profielen. Neem ook taak-/routinestappen, boodschappen,
   dialogen en kindmodus mee. Leg p95 voor tik-tot-eerste-zichtbare-feedback,
   lokale navigatieduur en totale wachttijd vast; onderscheid frontendwerk van
   netwerk-/serververtraging. Een schermopname met voldoende tijdresolutie of
   browsertrace moet het zichtbare resultaat onderbouwen.
4. Leg browsertraces vast van minimaal 30 seconden scrollen, foto-overgangen en
   elk spel met animaties, terwijl normale polling en klokupdates actief zijn.
   Controleer de frame-intervallen tegen PERF-03 en controleer invoer, focus,
   scrollpositie en spelvoortgang tijdens verversingen. Test beide oriëntaties.
5. Voer de 72-uursduurtest uit met fotowissels en polling. Wissel periodiek naar
   de dagelijkse bediening en spelletjes en terug. Registreer minimaal ieder uur
   browserprocesgeheugen en, waar beschikbaar, JS-heap en DOM-aantallen; leg
   crashes/herstarts vast. Vergelijk na dezelfde terugkerende gebruikscyclus om
   aanhoudende groei te onderscheiden van een begrensde cache. Herhaal stap 3
   en 4 aan het einde.

Bewaar meetmethode, ruwe traces/resultaten en eventuele instrumentatie-overhead
bij het rapport. Noteer resultaten pas na uitvoering in `VERIFICATION.md`;
ontbrekende fysieke metingen blijven expliciet open. Een backend- of
Playwright-regressietest alleen bewijst geen soepele bediening op dit apparaat.

## Unittests en backendregressies

`tests/test_container_storage.py` controleert echte eerste startup met lege,
root-owned opslag, zowel benoemde volumes als bind mounts op het Linux-bestandssysteem
van de Docker-host. Eerst wordt de oorspronkelijke SQLite-fout zonder voorbereiding
gereproduceerd. Daarna moeten de echte Compose-services de opslag voorbereiden,
de app als UID/GID 10001 starten, een lege database maken en de frontend en state-API
aanbieden. Na containervervanging moeten fictieve opgeslagen instellingen behouden zijn.
Alle resources hebben unieke testnamen en worden na afloop verwijderd. Geen echte
`.env`, databases of integratiegegevens worden gebruikt.
Beide opslagvormen worden uit hetzelfde `compose.yaml` opgebouwd via de standaard
volumes of de padvariabelen `DATA_VOLUME`/`CACHE_VOLUME`. De tests controleren ook de
door Compose daadwerkelijk opgeloste image en mounts, zodat de Portainer-variant
geen afwijkende configuratie kan krijgen.
De vervangingsfase zet een consistente fictieve database terug met een andere UID/GID
en reproduceert de `PermissionError` bij `chmod`. Ook private submappen en bestanden
worden teruggezet. Na init moeten hun eigenaar, map-/bestandsrechten en inhoud kloppen,
de database moet intact zijn en de app moet als UID/GID 10001 starten. Links naar
bestanden en mappen buiten de opslag worden niet gevolgd; hardlinks worden geweigerd.

```sh
CONTAINER_TEST_IMAGE=ruudv/family-dashboard:0.3.0 .venv/bin/python -m pytest tests/test_container_storage.py -q
```

Zonder `CONTAINER_TEST_IMAGE` worden deze Docker-tests overgeslagen.

De Docker-contextregressie gebruikt de echte Docker-builder met uitsluitend fictieve
bestanden in een tijdelijke map. Ze controleert onder andere geneste Python-caches,
losse bytecode, `.env`, gegevens, back-ups en testartefacten. Hiervoor is een lokale
Docker-daemon nodig; de gewone backendrun slaat deze test over:

```sh
RUN_CONTAINER_TESTS=1 .venv/bin/python -m pytest tests/test_container_packaging.py -q
```

De beveiligingsregressie controleert het daadwerkelijk gebouwde runtime-image op musl,
afwezigheid van glibc, minimaal zlib 1.3.2-r1, python-dotenv 1.2.2 en dnspython 2.9.2, UID/GID 10001, tijdzones, SQLite en
HTTP-antwoorden. Ze gebruikt tijdelijke gegevens, geen netwerk en een alleen-lezen
container met dezelfde beveiligingsbeperkingen als Compose. Voer haar per gebouwde
architectuur uit (de standaard backendrun slaat haar over):

```sh
BUILDX_GIT_INFO=false docker build --pull -t family-dashboard:security-test .
CONTAINER_TEST_IMAGE=family-dashboard:security-test .venv/bin/python -m pytest tests/test_container_security.py -q
docker scout cves --exit-code local://family-dashboard:security-test
```

De scan controleert alle door Scout herkende CVE's, zonder filter op CVE of ernst.
`tests/unit/test_dotenv_security.py` simuleert de cross-device rename-fallback en
controleert dat set/unset een symbolisch-linkdoel niet overschrijven (CVE-2026-28684).
`tests/unit/test_dnspython_security.py` controleert de veilige grensvalidatie van
WKS-records voor CVE-2026-128089 zonder netwerk of grote geheugentoewijzingen.
De bestaande configuratietest controleert dat `.env` lezen omgevingswaarden respecteert.
De containerjob
in CI voert de runtime-regressie uit na de Compose-build, vóór de healthcheck.

De standaardrun ontdekt tests onder `tests/`, met uitzondering van `e2e/`. Alleen de nieuwe unittests draaien met `.venv/bin/python -m pytest tests/unit -q`. Deze starten geen server, openen geen database en maken geen netwerkverbinding.

De unitreview voegde 35 gevallen toe: planning rond startdatum en schrikkeldag, weekdagen, individuele en gezamenlijke uitvoering, archivering, invoergrenzen voor stappen/punten/tijdvensters, datum-normalisatie, Home Assistant-selectie en hergebruik van geheimen. Twee aanvullende API-regressies controleren dat zowel opslaan als ontdekken een gewijzigd CalDAV- of Immich-adres weigert voordat een opgeslagen geheim wordt doorgestuurd. Bij weigering blijft de eerdere configuratie intact.

**Backendrun na de beloningsimplementatie: 68 geslaagd** (33 unit- en 35 API/backendtests). De latere run na de agenda-aanpassing staat onderaan.

## Koppeling aan requirements

| Requirements | Geautomatiseerd bewijs |
|---|---|
| UI-01–09, UI-11 | Hoofdtabs en subnavigatie, geselecteerde datum, maandag, iPhone 13: 390×664, 750×342, 768×1024, 1024×768, 1440×1000; overflow en aanraakmaten; toetsenbordfocus; herkenbare profielen |
| UI-10 | Weigeren van navigatie en Escape bij conceptinvoer; behoud na opslagfout en versieconflict |
| UI-12 | Kindmodus als eigen hoofdnavigatietab voor het gekozen kinderprofiel, taken/routines/beloningsaanvraag, selectie en navigatie van routines met starttijdklokken, zichtbare hoofdnavigatie en bovenbalkklok, verborgen beheerbediening en terugkeer naar de planner via Kalender; kaartgrenzen, overflow en aanraakmaten op mobiel en tablet |
| GEZ-01–05 | Inloggen met fout/goed wachtwoord, profiel maken/bewerken, foto uploaden/vervangen/verwijderen en behouden bij andere wijzigingen, filtering, vergrendelen en onbevoegde API-toegang |
| UI-03, AG-01 | Lokale taakuitvoeringen zichtbaar in een aparte rij boven de agenda op hun geplande dagen in dag-, drie-daagse en weekweergave; alle gezinsleden zichtbaar en direct afvinken |
| AG-01, AG-04 | Scrollbaar 24-uursrooster dat initieel de huidige tijd ±2/4 uur toont, met actuele-tijdindicator; duurafhankelijke afspraakhoogte en overlapindeling; vroege/late en hele-dagafspraken, tijdzones en meerdaagse afspraken; browserfixtures |
| AG-02–08, AG-10 | CalDAV optioneel en uitsluitend-lezen; backendtests voor herhaling, uitzonderingen, atomair vervangen/verwijderen, behoud bij storing en geheimen; eigenaar heeft de agenda-integratie handmatig gevalideerd |
| TK-01–04 | Taak met beschrijving/punten, individuele en gezamenlijke toewijzing, dagelijkse uitvoering, voltooien/heropenen, herladen, historie en gezamenlijk overzicht |
| RT-01–04 | Geordende stappen, voortgang persistent na herladen, volgende dag leeg en vorige dag ongewijzigd; backendtests voor conflict/snapshots/inhaalperiode |
| BEL-01–05 | Punten per taakuitvoering en volledig afgeronde routine, tegenboeking bij ongedaan maken, unieke transacties, gedeelde taakbeloning per verantwoordelijke, gereserveerde aanvraag, beheergoedkeuring/-afwijzing en idempotente herhaling |
| BO-01–08 | Toevoegen, details, bewerken, verwijderen, afvinken/herstellen/opruimen; tweede browser ziet toevoeging binnen 2 seconden; conflict bewaart invoer; verloren antwoord en herhaling veroorzaken geen duplicaat |
| HA-01, HA-03–05 | Ingesloten Home Assistant-dashboard, ingesteld dashboardpad, schermvullende weergave en afwezigheid van de oude entiteiten-API; backendtests voor instellingen en verwijdering van oude HA-geheimen |
| IM-02–06, IM-09–12 | Foto vooruit/achteruit/pauze, standaard contain, niet-beschikbare afbeeldingen, navigatie, fotoaanraking, inactiviteit en guards voor formulier/concept/routine |
| IM-01, IM-05, IM-07–08 | Backendtests voor toelatingslijst, ingetrokken albumrechten en cachelimiet; eigenaar heeft Immich handmatig gevalideerd, maar EXIF-oriëntatie en albumintrekking niet afzonderlijk bevestigd |
| IM-13 | Analoge klok met twaalf zichtbare cijfers, compacte datum, afspraken in de kalender en geen afspraakmelding in de agendabalk; responsive overflow |
| SYS-01–05, SYS-08 | Lokale HTTP-server zonder externe diensten, verbroken verbinding/herstel, mislukte opslag, dubbele taakvoltooiing vanaf twee browsers met één historie-item, XSS-tekstescaping en schermlokale voorkeuren |
| SYS-06–07 | Bestaande backendtests voor back-up/herstel en weigeren nieuwere schemaversie |
| GH-04 | Vastgelegde testdependencies, bestaande backend/containerworkflow en nieuwe browsermatrix met foutartefacten |

## Grenzen van dit bewijs

- Integratie-fixtures testen de frontend, niet interoperabiliteit met echte CalDAV-, Home Assistant- of Immich-installaties. Geheimen, caching en synchronisatie worden aanvullend server-side getest.
- De eigenaar heeft op 31 oktober 2026 bevestigd dat agenda-integratie, Home Assistant en Immich in de eigen omgeving werken. Dit is handmatige acceptatie en geen door deze testset reproduceerbare of onafhankelijk herhaalde controle.
- WebKit is een browserengine-test, geen test op een echte iPhone/Safari-installatie. Viewports vervangen geen fysiek touchscreen.
- De 2-secondenassertie is een functionele grens op een lokale testmachine, geen netwerk-SLA. Geen 72-uurs duurtest, 200-ms responsbenchmark of minimale RAM/CPU-meting.
- Dockerstart, amd64/arm64, containervervanging en herstel naar een Docker-volume blijven aparte acceptatiepunten; de CI-configuratie is geen bewijs dat die workflow al op GitHub is uitgevoerd.
- CalDAV-/albumontdekking via echte servers, EXIF-oriëntatie, grote datasets, publieke repositorycontrole en de overige P1-functies vallen buiten deze browserrun.

## Resultaat van deze uitvoering — 30 oktober 2026

| Controle | Resultaat |
|---|---|
| Chromium 156.0.8078.4 | 28/28 geslaagd |
| WebKit 27.2 | 28/28 geslaagd |
| Firefox (Playwright build 1555) | 28 opstartfouten vóór applicatiebezoek: `Could not find profile folder` op deze Mac |
| Backend | 26/26 geslaagd |
| JavaScript-syntax en Python-testcompilatie | Geslaagd |

De totale browsermatrix duurde 80,50 seconden. Playwright 1.64.1, Python 3.14, macOS arm64. De backendrun duurde 0,53 seconden. Upstream deprecation-waarschuwingen van Starlette/httpx en pytest-playwright/pytest blijven zichtbaar; geen onderdrukte testfouten of retries.

**Gevonden en hersteld:** de mobiele subnavigatie overschreef de minimale knopbreedte met nul; Taken was circa 38,7 pixels breed. De minimummaat is nu 48 pixels. De regressietest controleert de maat en behoud van horizontale passing in beide mobiele oriëntaties.

Firefox blijft in CI opgenomen voor uitvoering op Linux. De lokale Firefox-opstartfout is geen bewijs van een fout in de app en ook geen geslaagde browseracceptatie.

## Update na implementatie BEL-01–05

- Backend en unittests: **68/68 geslaagd**.
- Chromium: **29/29 end-to-endtests geslaagd**.
- WebKit: de nieuwe beloningsaanvraag-/goedkeuringsflow **1/1 geslaagd**; de volledige WebKit-suite is niet opnieuw uitgevoerd.
- Firefox is voor deze update niet opnieuw uitgevoerd.

## Update: lokale taken in de agenda zonder CalDAV

De week-API levert nu geplande taakuitvoeringen voor alle zeven dagen; de agenda toont en laat deze direct afvinken, ook als geen CalDAV-account is ingesteld. De browser toont in dat geval dat CalDAV optioneel is voor privéafspraken.

- Backend en unittests: **70/70 geslaagd**.
- Chromium: **32/32 end-to-endtests geslaagd**, inclusief dagelijks terugkerende taken op alle zeven dagen zonder CalDAV.

## Update: analoge klok en eerstvolgende afspraak (IM-13)

De vaste datumweergave toont nu een analoge klok met de cijfers 1–12 en de eerstvolgende toekomstige agenda-afspraak. De gerichte Chromium-tests controleren ook het bijwerken naar de daaropvolgende afspraak, de lege toestand en viewportbreedtes van 320 tot 1440 pixels.

- Gerichte Chromium-tests: **6/6 geslaagd**.
- De volledige browser- en backendtestsuites zijn voor deze wijziging niet opnieuw uitgevoerd.

## Mobiele ondergrens — iPhone 13

De minimale mobiele acceptatie is iPhone 13, staand en liggend. De Playwright-apparaatprofielen gebruiken 390×664 en 750×342 CSS-pixels beschikbare browserruimte, inclusief ruimteverlies door browserbediening. De eerdere grens van 320 pixels is vervangen; er is geen vaste minimale paginabreedte toegevoegd.

Verificatie op 31 oktober 2026: 20 navigatie-, datum- en adminpaneelcontroles en 4 iPhone 13-emulatietests geslaagd in Chromium en WebKit. De emulatietests controleren aanraaknavigatie, horizontale pagina-overflow en het opslaan van apparaatinstellingen in beide oriëntaties. Dit is geen test op een fysieke iPhone.

## Herstelde testverwachtingen — 31 oktober 2026

De browsertests volgen nu de huidige interface: lokale taken worden zonder CalDAV weergegeven en afgevinkt zonder een aparte informatietekst; Home Assistant laadt rechtstreeks in het ingebouwde dashboard; de datum blijft zichtbaar in de bovenbalk bij Home Assistant en Immich. De tests blijven het geladen HA-dashboard, de afwezigheid van losse entiteitsaanroepen en volledige schermvulling onder de bovenbalk controleren. De schermvulling wordt ook in liggende iPhone 13-afmetingen gecontroleerd, inclusief horizontale overflow.

Volledige browserrun: **92/92 geslaagd** in Chromium en WebKit (116,20 seconden). Eén deprecation-waarschuwing uit pytest-playwright; geen testfouten.

## Architectuurregressies

`tests/test_architecture.py` controleert onafhankelijke applicatie-instanties zonder `.env`,
atomair terugrollen van taakvoltooiing bij een puntenfout, niet-blokkerende CalDAV/Immich-afhandeling,
en het verwerpen van verouderde synchronisatie- en fotoantwoorden na gewijzigde instellingen.
De bestaande API- en browsercontracten blijven het vangnet voor de herstructurering.

De browserfixture start `create_app(AppConfig(...))` met tijdelijke paden en fictieve credentials.
Zij gebruikt expliciete configuratie, zodat de productie-`.env` niet wordt gelezen.

Formatters toepassen: `.venv/bin/ruff format .`, `npm run format` en `.venv/bin/python tools/format_css.py`.
De CSS-formatter wijzigt geen regelvolgorde. Na wijzigingen aan schermgedrag moeten ook de
browserchecks draaien; formatter- en modulecontroles bewijzen geen correct schermgedrag.

## Laatste architectuurcontrole — 31 oktober 2026

- Backend en units: **94 geslaagd**, inclusief de 10 architectuurregressies.
- Chromium en WebKit: **132 geslaagd** (66 scenario’s per browser).
- Python/JavaScript/CSS-opmaak, Ruff, JavaScript-syntax en modulegrenzen: geslaagd.
- De navigatieregressie controleert ook dat de interactieve klok geen tabknoppen overlapt.
- Zie [VERIFICATION.md](VERIFICATION.md) voor de volledige uitslag en niet-uitgevoerde controles.

## Dagovergang van een open dashboard

`tests/e2e/test_day_rollover.py` gebruikt de Playwright-klok rond middernacht in de
geconfigureerde tijdzone. De tests controleren de zichtbare datum in kindmodus,
nieuwe onafgevinkte dagelijkse taken en routines, behoud van de vorige voortgang,
terugkeer naar het tabblad na een tijdsprong en behoud van bewust gekozen
ouderdatums. Ze gebruiken de echte state-API met tijdelijke gegevens.

Gericht uitvoeren:

```sh
.venv/bin/python -m pytest tests/e2e/test_day_rollover.py --browser chromium --browser webkit -q
```

De aanvullende oudermodusregressie controleert ook expliciet ingestelde weekdagen:
voltooien op de eerste dag, geen uitvoering op een overgeslagen dag, een lege
uitvoering op de volgende ingeplande dag en terugbladeren met onveranderde
uitvoeringsgegevens en voltooiingshistorie inclusief tijdstip.

## Routines in de agenda en het dagoverzicht

`tests/e2e/test_routine_agenda.py` controleert de echte dagelijkse uitvoeringen via
geïsoleerde API-fixtures, met uitsluitend een afspraak als CalDAV-browserfixture:

- Dag-, drie dagen- en weekweergave op mobiel (390×664) en desktop (1440×1000),
  ingeplande kaarten met tijdvenster in het rooster, kaarten zonder tijdvenster
  erboven, aanraakmaten en overlap met afspraken.
- Routine openen in een paneel, afvinken/heropenen per persoon, gedeelde voortgang
  met het routineoverzicht, afgeronde kaarten zichtbaar als Klaar en persistentie
  na herladen. Escape/sluiten herstelt de focus op de kaart.
- Openen van een andere dag werkt de gedeelde datumselectie bij. Het paneel volgt
  externe voortgangswijzigingen; na een netwerkfout blijft de stap beschikbaar om
  opnieuw te proberen, met een foutmelding in het paneel.
- Een lege routinedag toont geen sjablonen van andere dagen; de vervolgknop opent
  de eerstvolgende geplande dag. Routines beheren toont planning los van uitvoeringen.
- Nieuwe routines kunnen vanuit de editor zonder tijdvenster worden opgeslagen,
  zowel via Tijdvenster gebruiken als door beide velden leeg te maken. Opnieuw
  inschakelen herstelt geldige tijden. Dit vangt ook de native WebKit-validatie af.

De validator-unitchecks testen lege tijdvensters, onvolledige vensters en ongeldige
tijden. Routine-uitvoeringen van vandaag en eerdere dagen en uitvoeringen met
voortgang of afvinkhistorie behouden hun snapshot. Onaangeraakte toekomstige
routine-uitvoeringen volgen wijzigingen, ook na eerder bekijken.


De bereikregressies in `test_routine_agenda.py` installeren en pauzeren de browserklok
vóór het herladen. Ze controleren dat terugkeer vanuit het daggebonden routineoverzicht
direct de volledige agenda ophaalt, zonder een volgende polling-tick af te wachten.
Een afzonderlijke test houdt het dagantwoord tegen tot na de terugkeer; dat antwoord
mag de weekgegevens niet vervangen. Een routine met startdatum vandaag verschijnt op
alle drie komende dagen en alle zeven dagen van de volgende kalenderweek, maar niet
vóór de startdatum.


## Eerder bekeken toekomstplannen van routines

De API-regressies in `tests/test_app.py` controleren dat gewijzigde naam, tijd en
stappen ook worden toegepast op reeds aangemaakte toekomstplannen. Een versieconflict
voorkomt dat een oude browser de oude stapindex opslaat. Herhaald verversen blijft
stabiel en een volgende wijziging blijft mogelijk zolang er geen afvinkhistorie is.
Gedeeltelijk voltooide, voltooide en heropende toekomstuitvoeringen behouden hun
snapshot, historie en punten. Gewijzigde weekdagen, personen, startdatum en
archivering verbergen vervallen onaangeraakte plannen zonder opslagrecords te
wissen; opnieuw activeren gebruikt dezelfde uitvoerings-ID's.

De browserregressie `test_previously_viewed_future_week_updates_after_routine_is_renamed_and_rescheduled`
bootst de eerder bekeken werkweek met een ochtendroutine na, waarna die routine
naar elke avond verhuist. Alle zeven kaarten en de stappen in het paneel moeten
vervolgens de nieuwe routine tonen. Eerder opgeslagen historische uitvoeringen
worden via de API vergeleken met hun oorspronkelijke inhoud.


Een aanvullende browserregressie combineert op één toekomstige dag een al afgevinkte
oude ochtenduitvoering voor één persoon en de gewijzigde avondplanning voor een
ander. Kaarten en panelen moeten de afzonderlijke namen, tijden en stappen tonen;
het oude stappenpakket mag het nieuwe plan niet overschrijven bij groeperen.


## Spelletjes

`tests/test_games.py` controleert geïsoleerd de HTTP-contracten voor prijsbeheer,
gereserveerde punten, gelijktijdige aankopen, verzoekdeduplicatie, prijs- en
sessieversies, verstrijken, stoppen en het afronden van alle vijf spellen.
`tests/e2e/test_games.py` controleert aankoop, hervatten na herladen, behoud van
voortgang/eindtijd, visueel Dierenorkest, prijsbeheer, toegang vanuit kindmodus
en de drie mobiele/tabletformaten. Aanvullende tests controleren behoud van andere
instellingsconcepten bij het opslaan van een spelprijs en onzekere HTTP-antwoorden
na een reeds verwerkte aankoop of zet. De Memory-tests gebruiken een lokale fictieve
Immich-server met zes of 24 testafbeeldingen; geen echte fotoaccounts of `.env`.
De regel- en API-regressies voor Memory controleren 6, 8 en 10 paren,
willekeurige fotokeuze met maximale afwisseling ten opzichte van de vorige
sessie, hergebruik bij kleine albums, verborgen kaarten, voltooiing,
ongeldige keuzes, ingetrokken foto's, hervatten en idempotente aankoop.
De browserproeven controleren de moeilijkheidskeuze, uitgeschakelde niveaus,
annuleren zonder kosten, de laadcontrole, een speelbord met 20 kaarten op
390 × 664, 750 × 342 en 1920 × 1080, nieuwe foto's en hervatten.
De stopproeven van alle vijf spellen controleren dat na bevestiging beide
popups sluiten zonder eindscherm of restitutie. Zoek de verschillen test ook
herstel van een onzeker stopantwoord; de pollingproef controleert een stop
vanaf een ander scherm.

```sh
.venv/bin/python -m pytest tests/test_games.py -q
.venv/bin/python -m pytest tests/e2e/test_games.py --browser chromium --browser firefox --browser webkit -q --tracing retain-on-failure --screenshot only-on-failure
```

Fysieke touchscreens, luisteracceptatie van de dieropnames op fysieke apparaten en
gebruik met de echte Immich-installatie vragen aparte handmatige acceptatie.

Voor Splitspalen tikt de Chromium-touchproef op 1920×1080 de startknop, het
splitsgetal en de bevestiging aan. Ze controleert de zichtbaarheid van de
getalkeuze en het toetsenbord en controleert het saldo vóór en na bevestiging.
Herlaad in Fully Kiosk na een dashboardupdate de startpagina als het dashboard
sinds vóór de update openstaat. Open daarna **Spelletjes → Splitspalen** en
controleer of de getalkeuze verschijnt vóór de aankoop.


Voor Zoek de verschillen controleren de regeltests in
`tests/unit/test_differences.py` de drie aantallen, willekeurige nieuwe thema's,
alle 270 aanklikbare detailcentra, aparte locaties voor toegevoegde vormen,
dubbele vondsten, fouten en drie hints.
De API-proef controleert aankoopvalidatie, saldo, idempotente hints, hervatten,
voltooien, de lokale illustratiebestanden en een volgend thema. De browserproef
controleert annuleren, kiezen, gelijke plaatjes op vier schermformaten, hints,
beide plaatjes als invoer, dubbele tikken, progressie, hervatten en voltooiing.
Een Chromium-touchproef controleert echte aanrakingen, foutfeedback en de
groene en oranje markeringen wanneer de tijd verstrijkt.
Een afzonderlijke browserproef in de korte smoke-suite vergelijkt de echte canvaspixels van alle 270
afwijkingen afzonderlijk en gecombineerd. Bij overlappende regio's vergelijkt
de proef het volledige plaatje met hetzelfde plaatje zonder het betrokken
detail, zodat iedere afwijking aan haar eigen pixels wordt toegerekend. De
zichtbaarheidsdrempel van minstens 100 gewijzigde pixels blijft gelden, evenals
de controle op onverwachte wijzigingen buiten de bedoelde regio's. Alle
afwijkingen en thema's worden gerapporteerd als er fouten zijn. De proef
controleert ook volledige ondoorzichtigheid en het toegestane RGB-bereik
van afzonderlijke kleurverschillen. De Node-regressie
`tests/frontend/difference-art.test.mjs` controleert de volledige rastertransfers,
pixeluitlijning, kleurverschillen met oneven breedte en aan de afbeeldingsrand,
en lokale vervanging vanuit de onbewerkte bron.

```sh
.venv/bin/python -m pytest tests/unit/test_differences.py tests/test_games.py -q
.venv/bin/python -m pytest tests/e2e/test_games.py -k 'differences or difference_art' --browser chromium -q
```

Controleer op het fysieke wandtouchscreen ook de begrijpelijkheid van de
verschillen, aanraakmarge en hints, en de gelijktijdige zichtbaarheid van beide
afbeeldingen.

De Dierenorkest-regressie gebruikt een gepauzeerde Playwright-klok om de
3–2–1-overlay, de extra 1,5 seconde rust en het eerste oplichtende dier exact te
controleren. Ze controleert ook dat de geluidsknop naast Stoppen staat op
390×664, 750×342 en 768×1024, dat geluid schakelen de aftelling niet herstart,
dat de overlay het hele spelvenster zonder binnenranden bedekt, het cijfer
binnen het zichtbare venster blijft en
`backdrop-filter: blur(12px)` gebruikt. Ook de volgende ronde telt 3–2–1 af
met 1,5 seconde rust; handmatig herhalen binnen de ronde begint direct.
Stoppen ruimt de timers op.


De foutfeedbackregressie kiest bewust een verkeerd dier en controleert de
foutoverlay gedurende 2 seconden, het juiste foutbestand bij geluid aan,
stilte bij geluid uit, opnieuw aftellen, behoud van de ronde en het saldo,
en het verdwijnen van de fout na een juiste keuze. Afzonderlijke browsertests
decoderen alle negen lokale WAV-bestanden, controleren duur/piekniveau en
controleren dat een echte opname na inschakelen van geluid kan afspelen.
De API-regressie controleert het vastleggen en wissen van `feedback`,
dezelfde dierenselectie bij aankoopretry, zetten en statusverzoeken.
De regeltest controleert willekeurige selecties van vier uit acht en
compatibiliteit met bestaande sessies. Een aparte API-test controleert
dat alle negen lokale WAV-bestanden worden geserveerd en geldige mono
PCM-audio van 22.050 Hz bevatten, met de vereiste duur en piekniveau. De browserflow controleert de
zichtbare vakjes per ronde, vinkjes na bevestigde zetten en het terugzetten
van de vakjes bij een fout na gedeeltelijke voortgang.


De volledige Dierenorkest-flow controleert de dierenviering op 390×664,
750×342, 1920×1080 en 1080×1920: alleen na alle zes reeksen, de vier bij aankoop gekozen diersoorten in
42 vliegende icoontjes, daadwerkelijk zichtbare CSS-opacity, leesbare tekst,
automatisch en handmatig sluiten, behoud na een laat sessieantwoord en de
rustige variant bij minder beweging. De geluidstests verwachten standaard
inschakeling, controleren echt afspelen na alleen de aankoopknop en behouden
dekking voor expliciet dempen. De herhaalknop heeft een SVG van minstens 36px.
De routinevieringstest controleert na hergebruik nog steeds tien verschillende
thema's en niet-herhalende boodschappen.

De nieuwe feestregressies controleren dat de modale viering en de overlay het
volledige viewport beslaan (inclusief dashboardhoekpunten), met een focusbare
sluitknop en focusherstel naar het eindscherm. Doolhof en Memory hebben nu ook
een eigen variant. Splitspalen controleert de getalkeuze, annuleren zonder
kosten, invoer met één en twee cijfers, fouten, hervatten en voltooiing.
De voltooiingsproeven voor Doolhof, Memory en Splitspalen pauzeren de browserklok
vóór voltooiing, zodat de automatische sluiting na 4,6 seconden niet kan
samenvallen met de layout-, focus- of sluitcontroles. De Dierenorkest-proef
controleert nog steeds automatisch sluiten en de Node-proef de exacte termijn.
De kersttest controleert bij geluid aan/uit de kersticoontjes, het lokale
kerstmanbestand en de Web Audio-voltooiing. Deze test draait ook in de korte
Chromium-suite. De audiotestdouble wordt vóór het herladen geïnstalleerd,
omdat de herinneringsmodule de gedeelde audiocontext al bij de eerste aanraking
maakt. De proef controleert dat die context daadwerkelijk door de testdouble
is gemaakt. Een aparte browsertest decodeert de twee echte opnames; fysieke
audio-uitvoer blijft een apparaatcheck. De Node-test controleert de
seizoensgrenzen, geforceerd aan/uit en de vier normale spelvarianten.


De Dierenorkest-layoutregressie controleert ook 1280×900 naast de mobiele en
tabletformaten. Ze controleert het titelicoon, een breder venster op grotere
schermen, zichtbare ruimte tussen uitleg en dierenknoppen, en een gecentreerde
herhaalknop onder het speelbord met ruimte tot de onderrand. De lage liggende
variant zet de vier dieren op één rij. De bestaande overlay- en vieringstests
blijven de venstergrenzen voor de aftelling en de viewportgrenzen voor de viering controleren.

## Regressies voor frontendprestaties — 4 december 2026

`tests/e2e/test_frontend_performance.py` controleert formatterhergebruik voor
100 afspraken, tijdzonewisselingen rond de zomertijd en exclusieve einddatums
van hele-dagafspraken. Een geforceerde verversing met gewijzigde boodschappen
behoudt het HA-frame en de huidige foto/diatimer. Een gewijzigde HA-bestemming
vervangt het frame en een ingetrokken fotolijst verwijdert de foto en cache.
Deze controles dekken PERF-02/03 functioneel. De tijdgrenzen voor het fysieke
Android-apparaat blijven onderdeel van de beschreven apparaatacceptatie.

`tests/e2e/test_wall.py` controleert UI-16 op 1080×1920 en op mobiel, inclusief
tab- en toetsenbordbediening, het werkelijke iframe met fictieve HA-inhoud,
de foto-integratie, behoud van datum en agenda-scrollpositie en de lokale
startvoorkeur in twee afzonderlijke browsercontexts.

De prestatieregressies controleren ook het doorlopen van de diavoorstelling na
opnieuw kiezen van de Immich-tab en het behouden van de agenda bij overlappende
ongewijzigde polls. `tests/unit/test_performance_indexes.py` simuleert een
bestaande database zonder de nieuwe indexen, controleert idempotente
initialisatie en bevestigt dat de zoekplannen de indexen gebruiken.


## Kerstmodus

Voer `node --test tests/frontend/christmas.test.mjs` uit voor datumgrenzen,
handmatige standen, tijdzone, herstel van de ondertitel en de boom bij
voltooien/heropenen. Deze logische controles gebruiken native frontendmodules
met een minimale DOM-vervanging en vormen geen visuele browseracceptatie.

`tests/e2e/test_christmas.py` controleert een open dashboard rond middernacht,
het bewaren van de schermkeuze via Beheer, de kalenderdecoraties, de eenmalige
sneeuwanimatie, het uitpakken van een Memorykaart en echte routinevoortgang via de normale bediening, inclusief herladen,
heropenen, smalle schermen en verminderde beweging.

```sh
.venv/bin/python -m pytest tests/e2e/test_christmas.py --browser chromium --browser firefox --browser webkit -q
```

Controleer op het fysieke wandscherm de leesbaarheid van klok, weer en afspraak,
de versiering bij een eigen logo, en de header bij vergroten/sluiten van media.

De weerpopupregressie `test_weather_popup_matches_dialog_spacing` vergelijkt de binnenmarges met het gedeelde dialoogpatroon, controleert de bronkleur, horizontale overflow en de sluitknop. De proef draait op 390×664, 750×342, 768×1024 en 1440×1000, in lichte en donkere weergave en in alle drie browserengines.


## Vergrendelde voltooiing in kindmodus

`node --test tests/frontend/child-mode.test.mjs` controleert de weergave van
vergrendelde voltooide taken en routinestappen, beschikbare open stappen,
heropenbediening in de ouderweergave en nieuwe dagelijkse uitvoeringen.
De bestaande kindmodusflow in `test_dashboard.py` controleert ook dat opnieuw
aanroepen van de klikhandler geen geluid of gewijzigde voortgang veroorzaakt.
De dagovergang- en kerstboomproeven volgen dezelfde vergrendeling en laten
correcties vanuit de ouderweergave uitvoeren.


## Back-up, export en import — SYS-06

`tests/test_backups.py` gebruikt uitsluitend tijdelijke databases en fictieve
gezinsgegevens en geheimen. De suite controleert volledige en opgeschoonde
export/import, optionele offline agenda, retentie, toegangscontrole, herstelkopie,
pauzeren van koppelingen en weigeren van onbekende schema’s en triggers.
De uploadregressies gebruiken een geldige SQLite-export van ruim 2 MiB in meer
dan 1024 delen en controleren de groottebegrenzing met en zonder Content-Length.
De exportregressie controleert het terugwinnen van vrije SQLite-pagina's en het
behoud van agenda, integratie-instellingen en verzoekdeduplicatie.
`tests/e2e/test_backups.py` doorloopt downloaden, uploaden, inhoudscontrole,
vervangen en opnieuw aanmelden voor beide exportvarianten, met een volledige
export van ruim 2 MiB.

`tools/start-local` bewaart standaard zijn database en cache onder
`~/Library/Application Support/Family Dashboard/Testkopie/`, buiten de checkout
en Synology Drive. Bestaande opslag onder `data/local-integration` wordt niet
verplaatst. Na starten kun je een export via de lokale beheerinterface importeren.
Kies een privémap buiten Git voor browserdownloads. `DATA_DIR` en `CACHE_DIR`
kunnen het standaardpad overschrijven. Gebruik bij echte data uitsluitend een pad
buiten de checkout en synchronisatiemappen. Automatische tests gebruiken tijdelijke
fictieve data en mogen nooit op deze privétestkopie worden gericht.

## Kindprofielen in de menubalk en gezamenlijke planner

`node --test tests/frontend/calendar.test.mjs` controleert dat een gekozen
beloningsprofiel afspraken, taken en routines van anderen zichtbaar laat.
`tests/e2e/test_dashboard.py` controleert de linkerpositie van de profielen in
de onderste navigatie op mobiel en tablet, focusherstel na kindmodus en het
behoud van alle afspraken na een persoonskeuze bij Beloningen.

### Woordenpret

`tests/unit/test_word_game.py` controleert de catalogus, alle mogelijke vragen,
unieke antwoorden, klankgroepen, de selectie en hints. `tests/test_games.py`
controleert prijs, aankoop-idempotentie, actieve sessies zonder eindtijd,
versies, hervatten, lettervoortgang, voltooiing en stoppen.
`tests/e2e/test_words.py` doorloopt alle niveaus, bevestigt voortgang na herladen,
gebruikt de virtuele klok voor een sessie zonder aftelling en controleert
viering, touchdoelen en gesimuleerde lokale audio. Dit is geen fysieke
uitspraak- of audioproef. Controleer op Fully Kiosk bij een gebouwde image
ook de Nederlandse uitspraak (vooral losse klanken), luidsprekers, afbeeldingen
en de zichtbaarheid van de knoppen. `tests/unit/test_word_audio.py` controleert
het bereik van de Marleen-tijdcodes, het splitsen zonder een aangrenzend woord
mee te nemen, de lokale stempakketvoorkeur en de behouden fonetische opnames.
De test controleert ook dat alle meegeleverde Marleen-WAVs geldig, niet stil
en compleet zijn; elk beginklankbestand bevat twee gelijke genormaliseerde
fragmenten, gescheiden door stilte, zonder clipping.
De buildgenereerder valideert de WAV-headers; zie README voor de eenmalige
import van de originele Marleen-opnames. Lokaal kun je zonder eSpeak NG de
bestanden uit het meegeleverde Marleen-stempakket maken via `python -m app.games.word_audio`. Beluister na import de
losse woorden en instructies op knipartefacten; tijdcodes en gesimuleerde audio
zijn geen bewijs van correcte uitspraak.

De stopregressies voor Woordenpret controleren annuleren, direct sluiten na
bevestiging en een gelijktijdige voltooiing op een ander scherm. Een algemene
doolhofregressie laat de clientklok verlopen terwijl de stopbevestiging onderweg
is. In beide races mag geen eindscherm verschijnen.


## Verjaardagen

`tests/test_birthdays.py` gebruikt fictieve accounts en HTTP-transportfixtures
voor CardDAV en Google. Controleer daarnaast de gezamenlijke agenda en
afhandeling op twee schermen met
`pytest tests/e2e/test_birthdays.py --browser chromium`. De browsertest gebruikt
een geïsoleerde database met een synthetische jarige; echte accountautorisatie
en providerinteroperabiliteit worden afzonderlijk gecontroleerd met een eigen
testadresboek. Gebruik geen privécontacten in de automatische tests.
