# Architectuur en onderhoud

Dit dashboard blijft één FastAPI-applicatie met SQLite en een frontend zonder buildstap.
De herstructurering van 31 oktober 2026 maakt verantwoordelijkheden expliciet; zij verandert
geen API-adressen, gegevensformaat, databaseversie of functionele planningsregels.

## Backend: waar hoort een wijziging?

| Onderdeel | Verantwoordelijkheid |
|---|---|
| `app/main.py` | Alleen het Uvicorn-entrypoint `app.main:app`. |
| `application.py`, `config.py`, `runtime.py` | Applicatie samenstellen, configuratie bij startup en eigen instanties voor database, sessies en integraties. |
| `routes.py`, `schemas.py` | HTTP-verzoeken, autorisatiegrenzen, verzoekmodellen en antwoorden. |
| `auth.py`, `security.py` | Beheersessies, loginbeperking, cookiebeleid, verzoekgrootte en oorsprongcontrole. |
| `validation.py`, `errors.py` | Bestaande normalisatie/validatieregels en fouten die de HTTP-grens vertaalt. |
| `services/planner.py` | Planning, inhalen van dagen, actuele toekomstige routineplannen en beschermde uitvoeringssnapshots. |
| `services/entities.py` | Versiebeveiligde mutaties, voltooiing, historie en herkenning van dubbele verzoeken. |
| `services/points.py`, `services/rewards.py` | Puntenboekingen, tegenboekingen, reserveringen en ouderbeslissingen. |
| `services/dashboard.py` | Het bestaande samengestelde dashboardantwoord en historie. |
| `services/settings.py` | Instellingen valideren, geheimen afschermen en verouderde integratiegegevens intrekken. |
| `db.py`, `backup.py` | SQLite-verbindingen, schema-initialisatie/compatibiliteit, gegevens lezen en online back-up. |
| `integrations/caldav.py` | Alleen-lezen CalDAV-adapter en eigen synchronisatiebewaking. |
| `integrations/immich.py` | Immich-adapter, toegestane foto's, downloads en begrensde cache. |
| `integrations/common.py`, `scheduler.py` | Endpointbeleid, veilige foutdiagnose en onafhankelijke periodieke taken. |

Afhankelijkheden lopen van HTTP naar services en opslag/adapters. Services importeren geen
FastAPI en hoeven geen HTTP-server te starten. `DomainError` wordt uitsluitend aan de
applicatiegrens naar een HTTP-status en Nederlandse melding vertaald.

`create_app(AppConfig(...))` maakt geïsoleerde applicaties mogelijk. De configuratie wordt
bij startup gebruikt, en expliciete configuratie leest nooit `.env`. Het productie-entrypoint
laadt de omgeving bij startup; importeren start geen achtergrondwerk en berekent geen
wachtwoordhash. Gebruik nog steeds één Uvicorn-worker: sessies en foto-toelatingslijsten
zijn bewust per applicatie-instantie in het geheugen opgeslagen.

## Frontend

`app/static/app.js` importeert `js/app.js`. De browser laadt native ES-modules; er is geen
npm-installatie of bundler nodig voor productie. Alleen de ontwikkelchecks gebruiken npm voor de vastgepinde Prettier-formatter.

| Module | Verantwoordelijkheid |
|---|---|
| `app.js` | Opstarten, callbacks aansluiten, globale gebruikersinteractie en timers. |
| `state.js` | Expliciete gedeelde schermtoestand: datum, gekozen profiel, navigatie, ontvangen gegevens en voorkeuren. |
| `shell.js` | Vernieuwen, navigatie, schermopbouw, routinepaneel en gedeelde actiecoördinatie. |
| `api.js` | HTTP-verkeer, foutvertaling en mutatie-enveloppen. |
| `calendar.js` | Agenda, taken/routines, gedeelde routinekaart-/stappenmarkup, datumweergave en klok. |
| `split.js` | Verstelbare hoogte en lokale voorkeur per schermoriëntatie. |
| `wall.js` | Bovenpaneel met tabs in de bovenbalk en vergrootstand. Hetzelfde HA-frame blijft gekoppeld. De onderste navigatie staat hier los van. |
| `groceries.js`, `rewards.js`, `photos.js`, `home.js` | Weergave en functies voor boodschappen, beloningen, Immich en Home Assistant. |
| `editor.js`, `dialogs.js` | Bewerkformulieren, dialooggedrag en invoerbehoud. |
| `admin.js`, `admin-settings.js`, `backups.js` | Schermvullende navigatie, gedeelde instellingen per pagina en back-upbeheer. |
| `helpers.js`, `icons.js`, `celebrations.js` | Gedeelde presentatiehulpen, pictogrammen en voltooiingsanimaties. |
| `christmas.js` | Seizoensdatum, headerdecoratie en decoratieve routineboom, aangestuurd door de lokale schermvoorkeur. `app.js` ververst de datum en `shell.js` werkt de presentatie na rendering bij. |
| `actions.js` | Kleine verzameling callbacks voor coördinatie tussen schermonderdelen. |

`actions` wordt één keer door `app.js` gevuld vóórdat gebruikersinteractie wordt gekoppeld.
Zo kunnen schermonderdelen bijvoorbeeld opnieuw renderen of een editor openen zonder
cirkelafhankelijkheden te introduceren. Voeg hier alleen schermcoördinatie aan toe; gewone
hulpfuncties horen bij hun eigen module en krijgen normale imports.

Beheer gebruikt de bestaande modale focusgrens op volledige schermgrootte. Daardoor
blijven het geselecteerde dashboardpaneel en het Home Assistant-frame beschikbaar
bij terugkeer. De beheerpagina’s tonen één formulier tegelijk. Gedeelde
instellingen sturen alleen de velden van de gekozen pagina en de configuratieversie
naar de bestaande instellingen-API. CalDAV en Immich kunnen afzonderlijk worden
gesynchroniseerd. De app serveert dezelfde HTML onder `/beheer` en meldt in
de HTML dat deze routes beschikbaar zijn. Bij een oudere server gebruikt de
frontend het dashboardadres met een fragment zoals `/#/beheer/dit-scherm`.
Bij herladen ontvangt de server dan het dashboardadres en opent de frontend
het gekozen beheeronderdeel. De dashboardweergave blijft bewaard tijdens
navigatie via de browsergeschiedenis. De instellingen-API blijft afgeschermd.
De Home Assistant-voorvertoning gebruikt hetzelfde dashboardadres als het
bovenpaneel. De browser toont de pagina rechtstreeks in een iframe. De
beheerder registreert de waarneming in het huidige tabblad.

Het routinepaneel bewaart zijn geselecteerde uitvoering (sjabloon, dag en uitvoerings-ID) privé in
`shell.js`. Het gebruikt dezelfde `data-run`-actie en ontvangen uitvoeringen als de
routinetab. Polling vernieuwt de paneelinhoud alleen als de markup verandert en
herstelt de focus op dezelfde stap. Kaarten groeperen alleen gelijke routine-inhoud;
als één persoon een oude uitvoering met voortgang heeft en een ander een nieuw
toekomstplan volgt, opent elke kaart zijn eigen snapshot en stappen. Het paneel geldt als actieve invoer voor de
inactiviteitsbewaking. Voltooiingsanimaties worden in de actieve dialoog geplaatst
om boven de modale achtergrond bedienbaar te blijven.

De handmatige timer is een onafhankelijk dialoogvenster met een knop in de
hoofdnavigatie. `timers.js` bewaart de actieve, gepauzeerde of afgesloten timer
in sessionStorage van het huidige tabblad. `timer-state.js` bevat de tijd-
en faseovergangen.
`countdown.js` deelt tijdafronding, opmaak en bestaande signalen met
`reminders.js`; geplande herinneringen blijven van de server komen. Timerstatus
wordt niet gesynchroniseerd tussen apparaten. Het aftellen volgt een
absoluut eindtijdstip; overgeslagen ticks spelen niet meerdere achterstallige
waarschuwingen af. De doeltimer bewaart gekozen kinderen, voortgang, maximale
punten en een unieke timer-ID. Bij afloop of vroege voltooiing met punten
is de beoordeling expliciet. Het verzoek met de getoonde bedragen (positief
bij succes, negatief of nul bij falen) wordt vóór verzending lokaal
vastgelegd. `POST /api/admin/timers/points` vereist een beheersessie en
gebruikt `services/points.py` voor actuele saldocontrole, alle boekingen en
verzoekdeduplicatie in één SQLite-transactie. Bij een afwijkend bedrag wordt
niets geboekt. Geldige herhalingen leveren dezelfde uitkomst terug, ook
bij nul aftrek. De oude minpuntenroute deelt dezelfde timer-ID-namespace
en herkent dezelfde uitkomst na migratie. De timer geeft zelf geen
autorisatie voor puntenmutaties.

Foto-object-URL's, downloadannulering en de diavolgorde horen bij `photos.js`. Tijdelijke
formulierinhoud blijft in de editor/dialoog. Zet nieuwe gegevens alleen in `state.js` als
meer dan één onderdeel ze nodig heeft. Imports van veranderlijke exports mogen niet vanuit
een andere module worden overschreven: gebruik een functie van de eigenaar, zoals `stopPhotos()`.

De modulecontrole in `tools/check_frontend.mjs` controleert syntax, ontbrekende imports/exports
en cirkelafhankelijkheden zonder de DOM-code uit te voeren. Browsertests blijven noodzakelijk.
CSS is geformatteerd met behoud van de oorspronkelijke regelvolgorde en de tussentijdse
gebruikerswijzigingen; het samenvoegen van CSS-overschrijvingen is een aparte vervolgstap.

## Gedragsregels die behouden moeten blijven

- Een sjabloon en een uitvoering zijn verschillende records. Taaksnapshots blijven
  behouden. Routines van vandaag en eerdere dagen, en routine-uitvoeringen met
  voortgang, afvinkhistorie of puntenboekingen, behouden eveneens hun snapshot.
  Toekomstige routines zonder die gegevens volgen de actuele planning, ook als ze
  al door een kalenderbezoek zijn aangemaakt. `refresh_future_routines` gebruikt de
  bestaande transactie en verhoogt bij gewijzigde inhoud het uitvoeringsversienummer.
  Een oudere browser kan daardoor geen oude stapindex op een nieuwe routine toepassen.
  Heropenen maakt een uitvoering niet opnieuw wijzigbaar: de historie blijft tellen.
  Niet meer geplande toekomstige, onaangeraakte uitvoeringen worden bij selectie
  verborgen; opslagrecords, historie en puntenboekingen worden niet verwijderd.
  Verversen gebeurt bij routinewijzigingen, planning inhalen en vóór routinevoortgang
  wordt opgeslagen. Ook een mutatie van een vervallen plan wordt geweigerd.
- Bij een gewijzigde taakverdeling verbergt de dashboardselectie oude open uitvoeringen
  wanneer dezelfde taak en dag uitvoeringen met de actuele verdeling hebben. Ook eerder
  heropende uitvoeringen vallen hieronder; opgeslagen snapshots, historie en puntenboekingen
  blijven intact. Afgeronde uitvoeringen en dagen zonder vervanging blijven zichtbaar.
- Het bekijken van een datum kan uitvoeringen aanmaken, ook in de toekomst. `GET /api/state`
  is daardoor bewust nog geen zuivere leesoperatie. Verplaats dit niet zonder apart besluit.
- De taakweergave mag actuele sjabloontekst en punten tonen; de daadwerkelijke puntenboeking
  volgt het uitvoeringssnapshot. Dat bestaande onderscheid is geen onderdeel van deze refactor.
- Een voltooiing, puntenboeking/tegenboeking, historie en idempotent antwoord horen in één
  SQLite-transactie. Helpers gebruiken de bestaande verbinding; ze openen geen eigen transactie.
- Gelijktijdig dezelfde eindstatus opslaan geeft geen dubbele punten. Andere wijzigingen
  met een verouderd versienummer worden afgewezen. Een herhaald verzoeknummer wordt alleen
  hergebruikt als de inhoud overeenkomt.
- Punten voor een beloningsaanvraag worden gereserveerd. Alleen een beheerder mag beslissen;
  goedkeuring controleert opnieuw het beschikbare saldo.
- De profielkeuze bepaalt voor wie kindmodus, spellen of beloningen worden getoond. Integratiegeheimen gaan niet naar de
  browser en volgen niet automatisch een gewijzigd serveradres.
- Terugkeer naar de agenda vraagt direct het bijbehorende dag-/drie dagen-/weekbereik
  op. `shell.js` vergelijkt de query na ontvangst opnieuw met de actuele selectie;
  verouderde antwoorden worden niet gepubliceerd. Een tijdens een lopend verzoek
  gevraagde geforceerde verversing wordt direct na afloop uitgevoerd.
- Polling blijft elke 1,5 seconde lopen wanneer het scherm zichtbaar is. Conceptinvoer,
  conflictafhandeling, scrollpositie en de bestaande foto-/inactiviteitsregels blijven behouden.
- Ook de tijdens het werk toegevoegde klokpopup, achtergrondsluiting van dialogen en het
  vertraagd verbergen van voltooide agendataken horen bij de huidige browserregressies.

## Integraties en gelijktijdigheid

CalDAV en Immich hebben elk een eigen synchronisatieslot. Die sloten voorkomen twee
onderling overlappende synchronisaties van dezelfde integratie; ze blokkeren elkaar niet.
De planner, CalDAV en Immich hebben afzonderlijke periodieke taken met een interval van
180 seconden na afloop van hun eigen werk. De CalDAV-startbeperking van 180 seconden geldt
ook bij handmatig synchroniseren.

Netwerkverkeer houdt geen SQLite-transactie of fotocacheslot vast. Een synchronisatie neemt
eerst een configuratiesnapshot, haalt gegevens op en controleert vóór publicatie opnieuw de
configuratieversie. Een antwoord voor een inmiddels gewijzigde configuratie wordt weggegooid.
CalDAV publiceert per account atomair en bewaart de vorige agenda bij een fout.

Immich heeft daarnaast een korte lock voor toegestane foto's en de cache. Bij gewijzigde
albumselectie, endpoint of sleutel wordt de generatie verhoogd en de cache ingetrokken.
Een download controleert na ontvangst opnieuw de generatie en toelating. Ingetrokken foto's
worden zo niet alsnog teruggestuurd of opgeslagen. Een onveranderde albumverversing onderbreekt
een geldige download niet. De fotolijst bevat voor toegestane foto’s ook de
beschikbare opnamedatum (lokale kalenderdag) en plaats/land uit Immich. De
zoekpagina’s vragen EXIF-informatie op; overige EXIF-velden worden niet naar
de browser doorgegeven. Als albumrechten niet vastgesteld kunnen worden, wordt de
fotolijst leeg gemaakt en de cache opgeruimd.

**Lockvolgorde:** als beide nodig zijn, eerst de fotolock, dan SQLite. Het dashboard sluit
zijn databasetransactie voordat het een fotosnapshot opvraagt. Er mag geen pad ontstaan dat
SQLite vasthoudt terwijl het op de fotolock wacht.

Publieke foutmeldingen blijven begrijpelijk en generiek. Serverlogs bevatten alleen de
operatie en foutklasse, geen ruwe upstream-antwoorden, credentials of exceptionteksten.

## Verificatie en verdere keuzes

Zie `TESTING.md` voor reproduceerbare checks en `VERIFICATION.md` voor daadwerkelijk
uitgevoerde controles. Tests gebruiken uitsluitend tijdelijke gegevens.

Niet inbegrepen in deze ronde: polling optimaliseren, schema/JSON-opslag vervangen,
versiegestuurde migraties verder uitbouwen, CSS consolideren, historische tabellen begrenzen,
of een andere betekenis geven aan snapshots en getoonde punten. Beoordeel die wijzigingen
apart, met hun eigen gegevens- en gebruikersimpact.

## Containeropslag bij eerste start

`compose.yaml` wordt gedeeld door Compose en Portainer. Standaard gebruikt het
benoemde volumes; `DATA_VOLUME` en `CACHE_VOLUME` kunnen absolute hostpaden bevatten.
Beide services gebruiken dezelfde opslag en `DASHBOARD_IMAGE`. Eerst draait `storage-init`.
Deze service gebruikt dezelfde image en draait kort als root met CHOWN/FOWNER en
DAC_OVERRIDE, zonder netwerk. Ze stelt recursief de eigenaar van `/data`, `/cache`,
submappen en gewone bestanden in op 10001:10001, met mappen 0700 en bestanden 0600.
Ze wijzigt geen inhoud en opent databases niet via SQLite. Symbolische links worden
niet gevolgd en speciale bestanden overgeslagen; hardlinks naar gewone bestanden
worden geweigerd. Bestandsdescriptoren met `O_NOFOLLOW` voorkomen dat bij openen
alsnog een symlink gevolgd wordt. Onleesbare mappen veroorzaken een fout in plaats
van stilzwijgend overgeslagen te worden. DAC_OVERRIDE maakt verwerking van private
teruggezette bestanden mogelijk, ook als ze nog van een andere gebruiker zijn.
Het dashboard wacht via `service_completed_successfully` en blijft draaien als
UID/GID 10001 met alle capabilities verwijderd. `db.init()` blijft verantwoordelijk
voor een ontbrekende database en de schema-initialisatie. Een opslagfout stopt de
voorbereiding; de app wijkt nooit stilzwijgend uit naar niet-persistente opslag.


## Spelletjes

`app/games/` bevat per spel de geïsoleerde regels met `create(photos)`,
`play(board, value)` en `view(board)`. De registry in `__init__.py` koppelt een
stabiele spel-ID aan regels en catalogusteksten. `view` schermt verborgen
Memory-kaarten af. Een spelregel kent geen HTTP, database of puntenledger.

`services/games.py` beheert prijsversies, aankopen, sessies en geldige zetten.
Schema 3 voegt `game_settings` en `game_sessions` toe; bestaande gegevens blijven
behouden. Aankoop, afschrijving, historie en verzoekdeduplicatie gebruiken één
`BEGIN IMMEDIATE`-transactie. Acties gebruiken versies en verzoeknummers binnen
dezelfde transactie. Iedere aankoopretry leest de actuele sessie terug en start
geen nieuw bord of nieuwe timer. Geldigheid wordt ook op de server gecontroleerd;
verlopen records blijven bewaard maar tellen niet als actieve sessie.
De spelcoördinator in `games/index.js` houdt maximaal één statusverzoek
tegelijk actief en annuleert dit bij een zet, sluiten, verbergen of verlaten
van het tabblad. Bij terugkeer hervat de intervalcontrole de statusverversing.
Mutaties behouden hun eigen idempotente retrymechanisme.

Een foto-snapshot wordt vóór de databasetransactie opgehaald. Geen nieuwe
upstream-aanvragen, cache of fotolock binnen de puntentransactie. De bestaande
foto-API blijft de actuele albumrechten controleren. Foto-memory gebruikt
`GET /api/games/memory/photos` voor een willekeurige selectie van 6, 8 of 10
unieke foto-ID's, bij voorkeur buiten het vorige Memory-bord van de speler.
De browser decodeert precies deze foto's vóór aankoop en stuurt
`memory_pairs` en `memory_photo_ids` mee in het aankoopverzoek. De service
controleert opnieuw het aantal, de unieke toegestane ID's en de maximale
afwisseling met de vorige sessie; de engine schudt de kaartposities en
bewaart alleen het spelbord. De aankoopfingerprint bevat de gekozen opties;
bestaande verzoeken zonder opties behouden hun oude fingerprint en het
standaardaantal van zes paren. Een latere upstreamstoring geeft geen
automatische restitutie. Een profiel blijft een filter, zoals bij bestaande beloningen;
het is geen nieuwe authenticatiegrens.

`static/js/games/index.js` bezit aankoopretry's, de spelerkeuze, de modal en
sessiecoördinatie. Private speltoestand komt niet in `state.js`. Renderers onder
`static/js/games/` implementeren `mount(root, board, move, sound)` en leveren een
cleanupfunctie voor timers en eventlisteners. Alleen gewijzigde sessieversies
bouwen het spel opnieuw op; dashboardpolling onderbreekt een spel niet. De
server bewaart de voortgang; de browser voegt alleen presentatie, tonen en
animaties toe. De modal sluit direct zodra de server een gestopte sessie
bevestigt (ook via polling), inclusief opruimen van de renderer, geluid en
timers. Een bevestigde stop houdt de stoppopup open tijdens het verzoek. Ook
als de sessie intussen is verlopen of op een ander scherm is voltooid, sluit
het spel bij de terminale serverbevestiging zonder tussentijds eindscherm.
Een onzeker antwoord blijft herhaalbaar. Normale voltooiing of tijdsverloop
toont het eindscherm. Escape volgt dezelfde
stopactie. De bestaande inactiviteitswissel raadpleegt
`isGameOpen()`.

Een nieuw spel voegt een engine en renderer toe en registreert dezelfde ID in
beide registries. Voeg daarbij regeltests, API-/sessietests en browseracceptatie
toe. Prijzen en de algemene levenscyclus hoeven daarvoor niet te worden aangepast.


De Dierenorkest-aftelling gebruikt een transparante blurlaag over de volledige
spelmodal. De kop blijft erboven bedienbaar. Tijdens het aftellen wordt de modal
naar boven gezet en scrollen tijdelijk geblokkeerd, zodat cijfers op liggende
schermen zichtbaar blijven. De renderer ruimt die tijdelijke klasse samen met
zijn timers op. Elke nieuwe ronde en nieuwe poging krijgt de voorbereiding;
handmatig herhalen binnen een ronde start zonder nieuwe aftelling.


Dierenorkest bewaart het resultaat van de laatste geldige zet als `feedback`
in zijn serverbord: `mistake` bij een verkeerde keuze, leeg bij een juiste.
De browser toont daarop 2 seconden foutfeedback vóór de nieuwe voorbereiding.
Polling bouwt een ongewijzigde sessie niet opnieuw op en herhaalt daardoor
het foutgeluid niet. Een volgende zet wist het vorige resultaat.

Dierenorkest kiest bij aankoop vier verschillende dier-ID's uit acht en bewaart
hun volgorde als `animals` in het serverbord. Reeksen blijven indices 0–3
gebruiken; oude borden zonder `animals` gebruiken de oorspronkelijke vier
dieren in de oorspronkelijke volgorde. Renderer, audio en feestanimatie
gebruiken dezelfde sessieselectie. De visuele voortgang bestaat uit één vakje
per stap, gevuld vanuit de bevestigde `input` in het serverbord.

`games/orchestra-audio.js` bevat een private pool van lokale audio-elementen,
met één tegelijk klinkend fragment. De gekozen vier opnames worden vooraf geladen en lopen
bij gewone renderupdates door, zodat een snelle API-respons de dierenroep niet
afbreekt. De optionele rendererhook `stopAudio()` wordt door de sessiecoördinator
aangeroepen bij dempen, sessie-einde en sluiten. Audiofouten geven een melding;
visueel spelen blijft mogelijk. Zie `ORCHESTRA_AUDIO.md` voor bronopnames,
licenties en de bewerkingen van de lokale WAV-bestanden.


Splitspalen kiest vóór aankoop via de optionele rendererhook `chooseOptions()`
een `total` van 1–20. Het veld is verplicht voor Splitspalen en maakt deel uit
van de aankoopfingerprint; bij afwezigheid blijft de oude fingerprint gelijk.
De engine verwerkt scalaire zetten `rij:antwoord`; alleen juiste antwoorden
worden opgeslagen. De renderer beheert conceptinvoer privé en gebruikt
`number-pad.js`. Bij een onzeker HTTP-antwoord blijft de oorspronkelijke zet
vaststaan tot dezelfde zet is bevestigd.

Zoek de verschillen gebruikt `chooseOptions()` voor `difference_count` (5, 7
of 10). Het veld is verplicht voor dit spel en onderdeel van de
aankoopfingerprint. De service haalt in dezelfde aankooptransactie het laatst
gekozen thema van het gezinslid op. De engine kiest een ander thema en
selecteert details naar moeilijkheid; de catalogus in `difference_scenes.py`
definieert vijftien afwijkingen per illustratie. Het sessiebord bevat de
gekozen details, genormaliseerde posities, gevonden ID's, resterende hints en
feedback. De engine valideert zetten `x:y` op een schaal van 0–1000 en de
actie `hint`; opnieuw tikken op een gevonden detail telt niet mee.

De achttien originele, lokaal meegeleverde JPEG-illustraties staan onder
`app/static/images/differences/`. `games/difference-art.js` bouwt uit één
bronafbeelding twee 1024 × 1024-canvassen op, waarbij alleen de gekozen regio's
van de tweede afbeelding worden aangepast. Kleur en lokale vervanging
bewerken een volledig, vast uitgelijnd RGBA-raster op de oorspronkelijke
pixelposities, zonder kleine pixelbuffers terug te plaatsen. Lokale
vervanging mengt de onbewerkte bron met een zachte elliptische rand.
Extra vormen worden in de bestaande detailvolgorde getekend. Een cache
met één afbeeldingspaar voorkomt herberekening bij voortgang, hints en polling.
`games/differences.js` projecteert markeringen en invoer op de genormaliseerde
posities en ruimt tijdelijke feedback op. De optionele rendererhook
`review(root, board)` wordt bij een verlopen sessie gebruikt om nog gemiste
details te tonen. De bronillustraties en het spel vragen geen externe dienst.

Woordenpret kiest vóór aankoop `word_level` (1–4), opgenomen in de
aankoopfingerprint. De engine kiest tien unieke opdrachten, met voorkeur voor
woorden die niet in de vorige sessie van het gezinslid voorkwamen. De
expliciete catalogus koppelt pictogrammen, rijmfamilies en leesbare
lettercombinaties. De server bewaart de volledige vragenreeks, het huidige
woord, de juiste letterpositie en fouten. De browser ontvangt alleen de actieve
vraag, plus een hint na twee fouten. Bij niveau 4 is elke juist geplaatste
lettercombinatie een bevestigde zet. Woordenpret gebruikt de bestaande
niet-null eindtijdkolom met waarde 0 en publiceert `expires_at: null`.
De sessie telt actief totdat die is afgerond of gestopt; de andere spellen
houden de bestaande eindtijdcontrole. Er is geen databaseschemamigratie nodig.

`games/words-audio.js` speelt lokale WAV-opnames achter elkaar, waarbij een nieuwe
vraag de vorige gekozen woordopname kan laten uitklinken. Dempen, stoppen en
sluiten ruimen de wachtrij op. `app.games.word_audio` kopieert een volledig
geïmporteerd lokaal Marleen-stempakket (`app/games/marleen_audio/`) tijdens de
Docker-build naar dezelfde WAV-paden. De eenmalige offline import knipt de 122
woorden en instructies uit twee ElevenLabs-opnames met vastgelegde tijdcodes;
een incompleet stempakket wordt afgewezen. De 14 fonetische beginklanken worden
uit vaste tijdvensters in de Marleen-WAVs afgeleid, genormaliseerd met een korte
faderand en tweemaal afgespeeld met een pauze. Alleen als het stempakket ontbreekt
worden alle opnames met eSpeak NG gegenereerd. De synthesizer wordt daarna uit
de image verwijderd. Zonder gegenereerde
bestanden is lokaal uitgesproken Nederlands via een apparaatstem optioneel.
Een geïsoleerde klank wordt nooit vervangen door een uitgesproken letternaam.

Elke renderer exporteert een `celebrationVariant` met spel-ID en icoontjes.
De sessiecoördinator roept `celebrateGameCompletion()` uit `games/celebration.js`
alleen aan bij de overgang van actief naar voltooid en bewaart de opruimfunctie.
De helper hergebruikt de routineviering in een afzonderlijke schermvullende
`dialog` in de browser-toplaag, zodat het effect niet wordt begrensd door de
vervaagde spelmodal. Kerstmodus volgt `christmasStatus()` en vervangt zowel de
icoontjes als het voltooiingsgeluid. Web Audio wordt tijdens een gebruikerszet
voorbereid, nooit bij een gewone poll. De routinevariantrotatie blijft
onafhankelijk. De bovenliggende viering sluit via Verder, Escape of na 4,6
seconden, ruimt zichzelf idempotent op en herstelt focus op het einde van het
spel. Ongewijzigde terminale sessieantwoorden herstarten de viering niet.
Minder beweging toont alleen het rustige eindscherm; geluid begint aan en de
keuze voor dempen blijft binnen de geladen pagina behouden.

De spelmodal krijgt `data-game` voor gescheiden layoutregels per spel. Een
renderer kan optioneel `titleIcon` aanbieden; de sessiecoördinator ontsnapt die
waarde en plaatst het decoratieve icoon bij de titel. Dierenorkest groepeert de
uitleg en onderbediening afzonderlijk. De ruimere popup en de compacte variant
met vier dieren naast elkaar op lage schermen zijn uitsluitend op dit spel
van toepassing; andere spelmodules behouden hun eigen layout.

## Frontendprestaties op Android — 4 december 2026

`helpers.js` hergebruikt maximaal 32 datumformatters, met locale en alle opties
(inclusief tijdzone) als sleutel. De agenda deelt de afspraakselectie per dag
met de tijdlijn.
`shell.js` behoudt het HA-iframe en de fotoweergave bij gelijke markup en
integratiegegevens, ook bij een geforceerde verversing. Gewijzigde HA-bestemming,
fotolijst, schermvoorkeuren of dia-interval bouwen het betrokken onderdeel weer
op. Een foutweergave zonder foto kan opnieuw worden opgebouwd. De bestaande
pollfrequentie en bescherming tegen verouderde antwoorden blijven gelden.

De volgende prestatieronde voegt idempotent indexen toe op `history(kind,
entity_id)` en `point_transactions(related_id)`, ook bij bestaande schema-3-data.
De agenda verdeelt afspraken per opbouw over de dagkolommen. Een overlappende
gewone poll zet geen uitgestelde UI-verversing meer klaar. Geforceerde
vervolgverzoeken en uitgestelde updates bij invoer blijven afzonderlijk werken.
De fotomodule beheert de diatimer bij navigatie. Het beloningenoverzicht wordt
eenmaal opgebouwd.

## Lokale live acceptatie en weer

`tools/test-local` coördineert de checks en `tests/live/`. De live fixtures starten het normale `app.main:app` met lege opslag en uitgeschakelde project-`.env`, of de huidige image met de productie-Compose-services. `tools/prepare_live.py` maakt uitsluitend de eigen testdiensten en privéaccounts aan onder `.local-test/`. De bestaande `tests/e2e/`-suite blijft haar vaste integratieresponsen expliciet installeren.

`integrations/weather.py` bezit de gedeelde cache en het synchronisatieslot. Een geslaagde ophaling wordt 15 minuten gedeeld. Na een fout volgt na 60 seconden een nieuwe poging. Eerder opgehaalde gegevens vervallen na drie uur. `last_success` blijft beschikbaar als de verwachting is verlopen. `POST /api/admin/weather/refresh` vereist een beheersessie en vraagt direct een nieuwe ophaling aan. De adapter sluit de configuratietransactie vóór netwerkverkeer en controleert de configuratie opnieuw vóór publicatie. Foutdiagnose gebruikt de bestaande geschoonde logging. Zoekresultaten uit de lokale noodlijst krijgen `source=local`. De frontend meldt dat de zoekdienst niet bereikbaar is en bepaalt “Vandaag” via de werkelijke datum in de ingestelde tijdzone.

Een CalDAV-poging zonder ingestelde accounts start de drie-minutenbeperking niet. Zo kan een nieuw gekoppeld account direct synchroniseren. Bestaande ingestelde koppelingen behouden de intervalbeperking.


## Back-up en import

`services/backups.py` beheert selectie, dagelijkse retentie, export en validatie.
De export zonder koppelingen bouwt een nieuwe database met toegestane velden op.
`maintenance.py` biedt een gedeelde toegangspoort voor HTTP en schedulerwerk.
Een import krijgt exclusieve toegang tot alle lopende bewerkingen zijn afgerond.
Vervanging gebruikt de SQLite Backup API op de bestaande database, waardoor ook
WAL-gegevens consistent blijven. Bij een afwijkende SQLite-paginagrootte krijgt
de tijdelijke upload vóór vervanging de paginagrootte van de actieve database.
Een marker `DATA_DIR/integrations-paused` blijft
buiten de database behouden. `db.settings` maskeert daarmee effectieve koppelingen.
Beheer kan de oorspronkelijke instellingen bekijken en de pauze expliciet opheffen.


## Verjaardagen en contactkoppelingen

`integrations/contacts.py` leest CardDAV via PROPFIND/REPORT en Google Contacts
via de People API met een OAuth-refresh token. Beide gebruiken eenzelfde lokale
normalisatie. De contactplanner heeft een eigen synchronisatieslot en verwerkt
elk account afzonderlijk. De scheduler controleert elke drie minuten of de
zesuurstermijn is verstreken; configuratiewijzigingen en handmatig vernieuwen
kunnen eerder verversen. Netwerkverkeer vindt buiten de transactie plaats.
Publicatie controleert de configuratieversie; verwijderen of wijzigen van een
account trekt de bijbehorende contactkopie en status in.

Schema 4 bevat `birthday_contacts` (per account, genormaliseerde identiteit en
eerste waarneming) en `birthday_dismissals` (identiteit en kalenderdatum). De
aggregatie in `services/birthdays.py` genereert jaarlijks terugkerende
hele-dagafspraken in het opgevraagde bereik en open meldingen volgens de
werkelijke dag in de dashboardtijdzone. Afhandeling is idempotent en gedeeld.
De normale dashboardpolling houdt de afzonderlijke banner in
`js/birthdays.js` actueel. De beheerpagina gebruikt de bestaande
versiebeveiligde instellingentransactie. OAuth-tokens en wachtwoorden zijn
alleen server-side beschikbaar. Volledige back-ups bewaren gegevens en
instellingen; testkopieën laten ze weg. Oudere schema-3-back-ups kunnen nog worden geïmporteerd en migreren naar schema 4.
