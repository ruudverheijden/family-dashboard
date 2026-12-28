# Requirements — lokaal gezinsdashboard
Versie 0.4 — 31 oktober 2026

Aanvulling frontendprestaties op Android-touchscreens — 4 december 2026.

## 1. Doel en uitgangspunten

Doel: een zelfstandig te hosten gezinsdashboard dat planning, taken, routines, boodschappen, Home Assistant en een Immich-fotolijst combineert.

| Uitgangspunt | Status |
|---|---|
| De toepassing draait via Docker, zonder afhankelijkheden van een specifiek NAS-merk. | Deels: Compose-configuratie aanwezig; runtimeacceptatie open |
| De interface werkt op kleine en grote touchscreens, tablets en mobiele telefoons, in liggende en staande oriëntatie. | Deels: browser-viewports getest; fysieke apparaten niet getest |
| De broncode en installatie-instructies worden publiek op GitHub gepubliceerd. | Deels: code en instructies aanwezig; repository nog niet gepubliceerd |
| Lokale basisfunctionaliteit vereist geen abonnement of externe clouddienst. | Gereed |
| De volledige app kan lokaal draaien. Elke functie moet via de normale bediening met echte gegevens te testen zijn. Een ontwikkelaar of Codex kan de geautomatiseerde tests herhalen op een geïsoleerde installatie met echte koppelingen. Externe testdiensten zijn toegestaan. | Geïmplementeerd met één testcommando en echte lokale CalDAV-, Immich- en Home Assistant-testdiensten, plus Open-Meteo. Fysieke apparaatacceptatie blijft afzonderlijk. Zie het [testplan](TESTING.md#verbeterplan-voor-lokaal-testen-met-echte-gegevens). |
| Lokale taken, routines en boodschappen werken zonder agenda-integratie. CalDAV is optioneel en voegt privéafspraken toe. | Gereed |
| Home Assistant en Immich zijn bestaande, afzonderlijke services. | Gereed |
| Recepten, maaltijdplanning, voedingswaarden en voorraadbeheer vallen buiten scope. | Buiten scope |

Dit document beschrijft de gewenste eigen toepassing. HiveFamily dient als functionele inspiratie; het document pretendeert geen volledige reconstructie van de ingelogde Hive-app.

## 2. Prioriteiten

- **P0:** eerste bruikbare versie.
- **P1:** latere uitbreiding.
- **Open keuze:** vóór implementatie beslissen.

Status betekent:
- **Gereed**: implementatie is aanwezig en door de vastgelegde tests of bestandscontrole gedekt.
- **Deels**: implementatie is aanwezig, maar een deel van de eis of acceptatie moet nog worden gecontroleerd.
- **Open (P1)**: bewust uitgesteld; geen blokkade voor de eerste bruikbare versie.
- **Open**: implementatie, besluit of acceptatie staat nog open.
- **Buiten scope**: bewust geen functionaliteit of opleveractie voor deze versie.

**Statussamenvatting op 31 oktober 2026:** van de 96 requirement-ID’s zijn er 71 gereed, 19 deels gereed (verdere acceptatie open) en 6 bewust uitgesteld als P1. De eigenaar heeft de agenda-integratie, Immich en Home Assistant handmatig gevalideerd. Er is geen P0-ID waarvan de kernfunctionaliteit nog gebouwd moet worden; resterende P0-TODO’s zijn aanvullende randgevallen en technische acceptatie.

## 3. Navigatie en responsive interface

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| UI-01 | P0 | De ouderweergave heeft een vast bovenpaneel met Immich en Home Assistant en een onderpaneel met Kalender, Spelletjes en Boodschappen. De standaardkeuze is Immich boven en Kalender onder. Versleep de scheiding via aanraking, muis of toetsenbord. Bewaar de verhouding per browser en schermoriëntatie, met 40% boven als standaard en opties voor vergrendelen en herstellen. Beheer staat rechtsboven. | Geïmplementeerd; browsermatrix en fysieke acceptatie open |
| UI-02 | P0 | De horizontale tabs in de bovenbalk en de vaste onderste navigatie wisselen hun eigen paneel onafhankelijk. Met de knop Vergroten direct naast de mediatabs vult Immich of Home Assistant tijdelijk de ruimte tussen de twee menubalken. Beide balken behouden hun positie. Zoomen met twee vingers vergroot het dashboard niet, zodat de menubalken bereikbaar blijven. Scrollen met één vinger blijft mogelijk. Sluiten, Esc of een keuze in de onderbalk herstelt de eerdere schermverdeling. | Gereed |
| UI-03 | P0 | Kalender is het standaardtabblad en bevat de gezinsplanner, met subnavigatie naar Agenda, Taken, Routines en Beloningen. Eén gedeelde datumselectie boven de gezinsplanner geldt voor de datumgebonden onderdelen. De agenda toont lokale taakuitvoeringen op hun geplande datum, ook zonder CalDAV. | Gereed |
| UI-04 | P0 | De beveiligde beheerknop opent een schermvullende beheerweergave met Gezin, Punten en beloningen, Dashboard, Koppelingen, Dit scherm en Back-up en herstel. Elk onderdeel heeft een directe link onder `/beheer` die zo nodig eerst om het beheerwachtwoord vraagt. Opslaan houdt de huidige pagina open. Terug naar dashboard herstelt de actieve dashboardweergave. | Browseracceptatie geslaagd in Chromium, Firefox en WebKit |
| UI-05 | P0 | De indeling past zich aan beschikbare schermruimte aan; op mobiel mag een weekoverzicht veranderen in een leesbare dag- of lijstweergave. Op voldoende hoge schermen scrolt het onderpaneel onafhankelijk en blijft het bovenpaneel in beeld. De interactieve klok en hoofdnavigatie overlappen elkaar niet. Hoofdnavigatieknoppen behouden hun leesbare tekst en minimale aanraakvlakken, ook met de timer en op smalle schermen. In de normale weergave zijn de knoppen vanaf 390 pixels breedte minimaal 72 × 72 CSS-pixels; op extra smalle schermen en in kindmodus mag de breedte afnemen tot 48 pixels. | Gereed |
| UI-06 | P0 | Geen vaste afhankelijkheid van schermresolutie, apparaatmodel of oriëntatie. Minimaal ondersteund mobiel apparaat: iPhone 13, in staande en liggende oriëntatie, zonder verlies van kernfunctionaliteit. Verifieer beschikbare browser-viewports van 390×664 en 750×342 CSS-pixels. | Deels: fysieke apparaten niet getest |
| UI-07 | P0 | Aanraakvlakken minimaal 48 × 48 CSS-pixels; bediening vereist geen hover. Ondersteun ook toetsenbordbediening en zichtbare focus. | Gereed |
| UI-08 | P0 | Nederlandse interface, 24-uursklok, maandag als eerste weekdag en configureerbare tijdzone, standaard Europe/Amsterdam. | Deels: echte apparaat-/tijdzoneacceptatie open |
| UI-09 | P0 | Bij wisselen van tabblad relevante toestand behouden, zoals de geselecteerde kalenderdatum. | Gereed |
| UI-10 | P0 | Niet-opgeslagen invoer beschermen tegen onbedoeld verlies. | Gereed |
| UI-11 | P0 | Gezinsleden herkenbaar maken met naam en kleur; kleur mag niet het enige onderscheid zijn. | Gereed |
| UI-12 | P0 | Een optionele kindmodus is via een ronde avatar-knop per kinderprofiel linksonder in de menubalk bereikbaar. De knop opent direct het kinddashboard in het onderste paneel en toont Mijn dag met taken en routines, grote bediening, zichtbare voltooiing en een compacte begroeting met avatar, naam en volledige datum naast elkaar waar de breedte dat toelaat. Beloningen en het gezamenlijke spaardoel staan op een eigen tabblad Beloningen; Spelletjes is bereikbaar via het bestaande tabblad. Afgevinkte taken en routinestappen zijn in kindmodus vergrendeld en heten Afgerond; heropenen kan vanuit de ouderweergave. Het voltooien van een routine-stap toont dezelfde confetti als het voltooien van een kalender-taak; het afronden van de volledige routine behoudt de routineviering en speelt een extra supersonisch geluid af. Kindmodus toont Mijn dag, Beloningen, Spelletjes, de klok en Kindmodus sluiten. Houd Immich en Home Assistant bovenin zichtbaar en wisselbaar. Houd de bovenbalk op dezelfde positie en plaats het kruisje voor Kindmodus sluiten linksonder. Sluiten herstelt de eerdere ouderweergave, inclusief geselecteerde onderdelen en scrollpositie. Toon bij routines één routine tegelijk: standaard de op dat moment lopende, nog niet afgeronde getimede routine, anders de eerstvolgende nog niet afgeronde getimede routine. Als die ontbreekt, toon een nog niet afgeronde routine zonder tijd; na getimede routines zijn alle overige routines van vandaag bereikbaar met navigatie vooruit en terug. Getimede routines tonen hun starttijd met een analoge en digitale klok. Toon ook de analoge huidige tijd in de bovenbalk. Een open kinddashboard schakelt bij de dagovergang of terugkeer naar het tabblad automatisch naar vandaag in de ingestelde tijdzone; nieuwe dagelijkse uitvoeringen beginnen onafgevinkt en eerdere voortgang blijft bewaard. Gezinsleden hebben de rol kind of ouder; alleen kinderen kunnen de kindmodus openen. Dit is een vereenvoudigde bediening, geen beveiligingsgrens of authenticatie. | Nieuwe indeling getest in Chromium. Fysieke touchacceptatie staat open. |

### Doelhardware en frontendprestaties (4 december 2026)

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| UI-13 | P0 | De volledige frontend draait soepel op de ingebouwde Android-computer van een iiyama ProLite TW2223AS-B3P en vergelijkbare ARM-touchscreens met beperkte CPU/GPU-capaciteit en 4 GB gedeeld systeemgeheugen. Dagelijkse bediening, kindmodus, spelletjes, fotoweergave en achtergrondverversing voldoen aan PERF-01–PERF-04. Een krachtige externe pc is niet vereist. | Deels: formatterhergebruik, minder agendawerk en behoud van HA-/fotoweergave geïmplementeerd; fysieke prestatieacceptatie open |
| UI-14 | P0 | Het gedeelde Android-touchscreen toont het dashboard fullscreen, zonder blijvend zichtbare adresbalk, tabbladen, Android-statusbalk of navigatiebalk tijdens normale bediening. Fullscreen mag door de browser/app of apparaatconfiguratie worden verzorgd. Het dashboard blijft ook in een gewone browser werken. PERF-01–PERF-04 gelden in de gekozen fullscreenconfiguratie. | Open: Fully Kiosk is in gebruik. Fysieke fullscreenacceptatie en prestatiemeting staan nog open. |
| UI-15 | P0 | Camerabewegingsdetectie kan het gedeelde scherm activeren en een actieve screensaver sluiten. De detectie draait lokaal op het Android-apparaat via de gekozen kiosk-app met een compatibele camera. PERF-01–PERF-04 blijven gelden met detectie ingeschakeld. | Open: camera, Android-compatibiliteit, detectie en prestatie-impact fysiek te verifiëren |
| UI-16 | P1 | Een portretweergave toont bovenin Immich of het ingestelde Home Assistant-iframe over de volle breedte, met horizontale tabs in de bovenbalk om te wisselen. Op smalle schermen tonen de tabs alleen pictogrammen met toegankelijke namen. Eronder blijft de kalender met Dag, 3 dagen en Week zichtbaar, inclusief behoud van datum en scrollpositie. Zonder opgeslagen agendavoorkeur is 3 dagen de standaard. De startweergave is per browser instelbaar. | Geïmplementeerd; fysieke schermacceptatie open |
| UI-17 | P1 | Kerstmodus is per browser instelbaar als Uit, Automatisch (standaard) of Aan. Automatisch geldt van 6 december t/m 6 januari volgens de ingestelde tijdzone, inclusief omschakelen van een open dashboard. Op brede schermen toont de header een getekende kerstmuts en een besneeuwde dennentak met korte sneeuwanimatie bij inschakelen. De ondertitel toont een afteller/kerstgroet. De agenda toont een ster, dennenboom en belletjes bij 24, 25 en 26 december. In kindmodus volgt een kerstboom de opgeslagen routinestappen met een bal per voltooide stap en een piek bij voltooiing. Alleen nieuwe ballen bewegen kort. Sneeuw en ballen respecteren verminderde beweging. Gesloten Foto-memorykaarten tonen dezelfde getekende cadeauverpakking. Bij voltooiing van een volledige routine in kindmodus toont de viering kersticoontjes en speelt het lokale kerstmanfragment ‘ho ho ho’. | Geïmplementeerd; browseracceptatie van de verlengde periode en fysieke acceptatie open |

Referentieprofiel volgens de [actuele iiyama-productspecificaties](https://iiyama.com/gb_en/products/prolite-tw2223as-b3p/), geraadpleegd op 4 december 2026:

| Onderdeel | Referentie |
|---|---|
| Scherm en touch | 21,5-inch IPS, 1920 × 1080 fysieke pixels, 10-punts capacitieve touch; liggende en staande oriëntatie |
| SoC | Rockchip RK3576, octacore |
| GPU | ARM G52 MC3 |
| Geheugen en opslag | 4 GB LPDDR4, 32 GB eMMC; geheugen wordt gedeeld met Android en de browser |
| Besturingssysteem | Android 14 met GMS; fabrikant vermeldt Android 16 beschikbaar vanaf Q4 2026 |
| Netwerk en inzet | Gigabit-LAN/PoE en wifi; geschikt voor 24/7-gebruik |

Dit is een referentieprofiel, geen bevestiging van de uitvoering of softwareversie
van het scherm van de gebruiker. Leg bij acceptatie de werkelijke SoC, RAM,
Android-versie, browser/WebView-versie en CSS-viewport vast; fysieke resolutie is
niet gelijk aan de beschikbare CSS-viewport. De frontend blijft apparaatonafhankelijk;
dit model is het concrete prestatiedoel, geen modelspecifieke toegangseis.

De fabrikant vermeldt een microfoon, maar geen ingebouwde camera. Voor UI-15
moet de aanwezige camera worden bevestigd of een compatibele externe camera
worden aangesloten; USB-cameracompatibiliteit met Android en de kiosk-app is
niet aangetoond. Fully Kiosk PLUS is de aanbevolen kandidaat voor UI-14/UI-15
en HA-08, nog geen definitieve appkeuze. De [detectie-instellingen](https://www.fully-kiosk.com/docs/en/configuration/motion-detection)
ondersteunen schermactivering, maar waarschuwen voor beperkte externe
cameracompatibiliteit en extra CPU-belasting bij hogere detectieframerates.

## 4. Gezinsprofielen en toegang

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| GEZ-01 | P0 | Gezinsleden beheren met naam, kleur en optionele profielfoto. Profielfoto’s vullen hun ronde avatar met behoud van verhouding en worden aan de cirkelrand afgeknipt. | Gereed |
| GEZ-02 | P0 | Gezamenlijke overzichten voor agenda, taken en routines. Persoonskeuze bij spellen en beloningen. | Gereed |
| GEZ-03 | P0 | Onderscheid tussen beheerrechten en dagelijkse bediening op een gedeeld scherm. | Gereed |
| GEZ-04 | P0 | Profielkeuze zonder herhaald inloggen op het gedeelde scherm; profielkeuze geldt niet als authenticatie. | Gereed |
| GEZ-05 | P0 | Beheerinstellingen en integratiegeheimen afschermen met authenticatie. | Gereed |

## 5. Lokale agenda en optionele CalDAV

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| AG-01 | P0 | Dag-, 3-daags en weekoverzicht met afspraken, taken en routines van alle gezinsleden en hun kleuren. Toon lokale taken altijd bovenaan op de juiste datum, visueel gescheiden van afspraken. Toon een scrollbaar 24-uursrooster met afspraken op hun tijd en hoogte naar duur; centreer de rode huidige-tijdlijn verticaal bij openen en volg de tijd zolang de gebruiker niet bladert. Na 60 seconden zonder agenda-interactie keert het rooster terug naar de huidige tijd. Aan de daggrenzen wordt het rooster begrensd. Op dagen zonder vandaag blijft vrij scrollen beschikbaar. Hele-dagafspraken blijven apart zichtbaar. Toon lokale routine-uitvoeringen op hun ingeplande dagen: met tijdvenster tussen de afspraken (eigen herkenbare kaart, overlapindeling gedeeld), zonder tijdvenster boven het rooster. Bij terugkeer naar de agenda wordt direct het volledige zichtbare datumbereik geladen; een verouderd dagantwoord mag dat bereik niet overschrijven. Kaarten tonen personen en voortgang; openen toont stappen in een paneel zonder de agenda te verlaten. Afgeronde routines blijven zichtbaar als Klaar. | Gereed |
| AG-02 | P0 | Optioneel één of meer CalDAV-accounts configureren via serveradres en inloggegevens voor privéafspraken. | Gereed (handmatig door gebruiker gevalideerd) |
| AG-03 | P0 | Beschikbare agenda’s ophalen, selecteren en aan gezinsleden koppelen. | Gereed (handmatig door gebruiker gevalideerd) |
| AG-04 | P0 | Afspraken, herhalingen, uitzonderingen, hele-dagafspraken en tijdzones correct verwerken. | Deels: integratie handmatig bevestigd; randgevallen via fixtures getest, niet allemaal live geaccepteerd |
| AG-05 | P0 | Nieuwe, gewijzigde en verwijderde afspraken synchroniseren zonder duplicaten. | Deels: integratie handmatig bevestigd; alle wijzigings-/duplicaatgevallen niet afzonderlijk bevestigd |
| AG-06 | P0 | Laatste succesvolle synchronisatie en fouten tonen; eerder opgehaalde gegevens bij storingen behouden. | Deels: foutbehoud getest; live storingsgedrag niet afzonderlijk bevestigd |
| AG-07 | P0 | Voor gekoppelde privéafspraken is CalDAV de bron en wordt lokaal een gesynchroniseerde kopie bewaard. Taken en routines zijn lokale gegevens en vereisen geen CalDAV. | Gereed |
| AG-08 | P0 | Inloggegevens uitsluitend server-side gebruiken. | Gereed |
| AG-10 | P0 | Het dashboard toont agenda-afspraken uitsluitend-lezen. Afspraken aanmaken, wijzigen of verwijderen via het dashboard en terugschrijven naar CalDAV vallen buiten scope. | Gereed |

| AG-11 | P1 | Meerdere alleen-lezen Infomaniak/CardDAV- en Google Contacts-accounts kunnen gelijktijdig worden gekoppeld. Verjaardagen met bekende dag en maand worden samengevoegd op naam en datum, lokaal bewaard bij tijdelijke verbindingsproblemen en jaarlijks in de hele-dagrij getoond. Beheer kan contacten uitsluiten en agenda, leeftijd en meldtijd instellen. | Geïmplementeerd; provideracceptatie en browseracceptatie open |
| AG-12 | P1 | Gezamenlijke verjaardagsmelding boven de dashboardpanelen, onafhankelijk van de geselecteerde agenda-datum. De melding blijft ook na de verjaardag zichtbaar tot afhandeling, die alle schermen delen en serverherstarts overleeft. Afhandeling verwijdert de agenda-afspraak niet; volgende jaren hebben eigen meldingen. | Geïmplementeerd; browseracceptatie open |

Geen afzonderlijke ICS-import of leveranciersspecifieke agenda- en schoolkoppelingen.

## Slimme herinneringen

**HER-01 (P1)** Elk taak- en routineformulier biedt één optionele slimme herinnering met een eigen tijdstip in de dashboardtijdzone, 1–180 minuten voorlooptijd en optioneel geluid. De klok volgt de titel en actuele planning en verschijnt alleen voor niet-gearchiveerde items zolang minstens één geplande uitvoering openstaat. Het geopende dashboard toont een aftelklok met voortgang, een kleurwisseling bij de laatste waarschuwing en optionele signalen bij start, laatste waarschuwing en afloop. De waarschuwing wordt ingesteld in hele minuten vóór het eindtijdstip, korter dan de voorlooptijd. Nul schakelt de waarschuwing uit. Standaard geldt één minuut, of nul bij één minuut voorlooptijd. Stoppen geldt per tabblad voor de zichtbare uitvoeringen. Bij de zomertijdwisseling vervalt een niet-bestaand tijdstip en geldt bij een dubbel tijdstip de eerste uitvoering.

## Handmatige timers

**TIMER-01 (P1)** Vanuit de onderste navigatie is in ouder- en kindmodus één
handmatige timer per geopend tabblad mogelijk. De twee typen zijn Doeltimer
en Gewone timer. Er is geen naamveld of geluidsknop.
Snelkeuzes zijn 2, 3, 5, 10 en 15 minuten; plus/min maakt 1–180 minuten
mogelijk. Nul, één of meerdere kinderen zijn selecteerbaar via hun
profielfoto, met vinkje en rand bij selectie. Bij het openen van de
doeltimerinstellingen of het wisselen naar Doeltimer zijn alle kinderen
voorgeselecteerd, ook in kindmodus. Bij de gewone timer is in kindmodus
het actieve kind voorgeselecteerd. Eigen favorieten zijn niet nodig.

**TIMER-02 (P1)** Start toont de schermvullende klok met ring en resterende
tijd. Minimaliseren behoudt de lopende klok in de menubalk. Pauzeren,
hervatten, één minuut verlengen en stoppen zijn mogelijk. Bij een doeltimer
wordt de klok rood in de laatste minuut en bij een gewone timer blijft de
kleur gelijk. Beide timers starten met een luider signaal dan de geplande
herinneringen. De doeltimer waarschuwt op hetzelfde volume bij één minuut
en tien seconden. Bij afloop spelen beide timers het routinevoltooiingsgeluid,
met de kerstvariant in kerstmodus.
Bij een doeltimer zonder kinderen verschijnt bij verlopen tijd een verdrietige
smiley; bij eerder afronden via Klaar! een vrolijke. Bij geselecteerde kinderen
blijven hun profielfoto's tijdens het aftellen zichtbaar; individueel afvinken
is mogelijk en de timer stopt zodra iedereen klaar is (met beoordeling
indien punten zijn ingesteld). Bij de gewone timer verschijnt een neutrale klok.
De eindmelding blijft staan totdat die wordt gesloten; annuleren blijft
zonder eindmelding. Opnieuw laden van hetzelfde tabblad herstelt de actieve
of gepauzeerde timer en reeds gegeven waarschuwingen. Een eerder opgeslagen
speeltimer gaat verder als gewone timer met dezelfde resterende tijd. De timer is niet
serverbreed en heeft geen pushmelding bij een gesloten browser.
Routineherinneringen behouden hun bestaande gedrag en delen de aftel- en
signaalhulpen met de handmatige timer.

**TIMER-03 (P1)** Alleen een doeltimer met minimaal één geselecteerd kind
biedt 0–10 punten per kind, standaard 0. Bij behalen krijgt het kind het
ingestelde aantal punten erbij, bij niet behalen gaan deze eraf. Na afloop
of als iedereen eerder klaar is en punten zijn ingesteld, bevestigt een
ouder per kind Ja/Nee; eerder afgevinkte kinderen zijn voorgeselecteerd als
Ja. Stoppen of verlengen boekt geen punten. De popup toont de plus- en
minpunten per kind en de totalen; aftrek is beperkt tot beschikbaar saldo
zonder gereserveerde punten aan te spreken. Een geldige beheersessie is
vereist voor beide soorten boekingen. De backend verwerkt de bevestigde
uitkomsten atomair en idempotent op het unieke timer-ID, ook bij nul
beschikbare punten. Bij gewijzigde saldi wordt de hele boeking geweigerd
totdat de nieuwe bedragen zijn bevestigd. Een niet-bevestigde uitkomst kan
later worden beoordeeld; herladen bewaart de selectie en een onzekere
boeking wordt alleen met exact dezelfde inhoud opnieuw geprobeerd.
Puntenhistorie toont de reden Doeltimer – doel behaald of Doeltimer – doel
niet behaald. Eerder gestarte minpuntentimers behouden hun oorspronkelijke
regels.

Status: geïmplementeerd; browser- en apparaatacceptatie nog te verifiëren.

## 6. Taken en routines

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| TK-01 | P0 | Taken met titel, icoon, beschrijving, verantwoordelijke, datum en optionele punten. De toevoeg-/bewerkpopup gebruikt 8 px tussen labels en invoer en 16 px tussen veldgroepen. | Gereed |
| TK-02 | P0 | Eenmalige en herhalende taken, met een aparte voltooiingsstatus per uitvoering. | Gereed |
| TK-03 | P0 | Afvinken, ongedaan maken en historie bewaren. Speel bij succesvol voltooien een voltooid-geluid; ongedaan maken blijft stil. | Gereed |
| TK-04 | P0 | Bij meerdere verantwoordelijken kiezen tussen individuele uitvoeringen en één gezamenlijke uitvoering. Na wijziging van deze keuze verdwijnen vervangen open uitvoeringen uit het overzicht zodra een uitvoering met de nieuwe verdeling voor dezelfde dag bestaat; afgeronde uitvoeringen en historie blijven behouden. | Gereed |
| RT-01 | P0 | Routines maken uit geordende stappen met pictogram en tekst. | Gereed |
| RT-02 | P0 | Routines toewijzen aan gezinsleden en weekdagen, met optioneel tijdvenster. Gebruik de keuze Tijdvenster gebruiken: aan vereist beide tijden, uit slaat geen tijdvenster op. Beide tijden leegmaken schakelt de keuze ook uit. Het routineoverzicht toont uitsluitend uitvoeringen op de geselecteerde dag. Een lege dag toont één melding en, indien gepland, een knop naar de eerstvolgende routinedag voor het gezin. Toekomstige uitvoeringen zonder vinkjes, afvinkhistorie of puntenboekingen volgen gewijzigde naam, stappen, personen, dagen en tijdvenster, ook na eerder bekijken. Oude schermen mogen geen oude stappen toepassen na zo’n wijziging. Bij archiveren of planningwijziging verdwijnen vervallen onaangeraakte toekomstplannen uit de weergave, met behoud van hun opslagrecord. Routines beheren toont alle sjablonen met personen, weekdagen, startdatum en tijdvenster; andere dagen worden niet als uitvoerbare kaarten bij een lege dag getoond. | Gereed |
| RT-03 | P0 | Voortgang per persoon en ingeplande kalenderdag tonen, volgens de ingestelde weekdagen. Elke ingeplande dag krijgt een afzonderlijke uitvoering die onafgevinkt begint; op niet-ingeplande dagen is er geen uitvoering. Terugbladeren toont de bewaarde voortgang van die datum. Voltooiingshistorie met tijdstippen blijft behouden. Agenda, routineoverzicht en kindmodus delen dezelfde voortgang. Het agendapaneel volgt vernieuwde voortgang, ondersteunt heropenen en houdt bij openen van een andere dag de gedeelde datumselectie bij. Speel bij het succesvol afvinken van een routinestap een voltooid-geluid; heropenen blijft stil. | Gereed |
| RT-04 | P0 | Gemiste stappen nooit automatisch voltooien. | Gereed |

## 7. Punten en beloningen

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| BEL-01 | P1 | Optioneel puntensaldo per persoon en beloningen met instelbare puntenprijs. | Gereed |
| BEL-02 | P1 | Punten als herleidbare transacties bewaren; dubbele verzoeken leveren geen dubbele punten op. | Gereed |
| BEL-03 | P1 | Ongedaan maken corrigeert de oorspronkelijke puntentoekenning. | Gereed |
| BEL-04 | P1 | Beloningen aanvragen en door een ouder laten goedkeuren. | Gereed |
| BEL-05 | P1 | Onbedoelde dubbele beloning van routine en onderliggende stappen voorkomen. | Gereed |
| BEL-06 | P1 | Ouders kunnen per gezinslid een puntencorrectie boeken; een reden is optioneel, transacties zijn herleidbaar en verlagingen tasten gereserveerde beloningspunten niet aan. | Gereed |
| BEL-07 | P1 | De beheerder beheert één gezamenlijk spaardoel tegelijk met titel, pictogram en een doelbedrag. Het doelbedrag staat vast na de eerste bijdrage. Een bereikt doel blijft zichtbaar tot de beheerder het afrondt. Afgeronde en geannuleerde doelen blijven bewaard. | Geïmplementeerd; browseracceptatie open |
| BEL-08 | P1 | Kinderen dragen vanuit hun eigen profiel vrijwillig beschikbare sterren bij. De kaart toont dezelfde gezinsvoortgang voor ieder kind en de eigen bijdrage. Bijdragen beschermen gereserveerde sterren en zijn bestand tegen herhaalverzoeken en gelijktijdige bediening. Een ouder kan een bijdrage terugboeken of bij annuleren alle bijdragen teruggeven. | Geïmplementeerd; browseracceptatie open |

## 8. Boodschappenlijst

De gedeelde boodschappenlijst is onderdeel van de eerste versie en staat los van recepten of maaltijdplanning.

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| BO-01 | P0 | Eén gedeelde boodschappenlijst voor het gezin. | Gereed |
| BO-02 | P0 | Items toevoegen, wijzigen en verwijderen. | Gereed |
| BO-03 | P0 | Per item een naam, optionele hoeveelheid/eenheid en optionele notitie vastleggen. | Gereed |
| BO-04 | P0 | Items afvinken en opnieuw openzetten. | Gereed |
| BO-05 | P0 | Openstaande en afgevinkte items duidelijk scheiden; afgevinkte items kunnen opruimen. | Gereed |
| BO-06 | P0 | Beheren vanaf zowel het gedeelde touchscreen als een telefoon. | Deels: fysieke apparaten niet getest |
| BO-07 | P0 | Opgeslagen wijzigingen automatisch zichtbaar maken op andere verbonden apparaten. | Gereed |
| BO-08 | P0 | Gelijktijdige wijzigingen afhandelen zonder stil gegevensverlies; een opnieuw verstuurd verzoek mag hetzelfde item niet dubbel aanmaken. | Gereed |

## Weer

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| WEER-01 | P1 | Een optionele weerknop naast de analoge klok toont het weersymbool en de afgeronde temperatuur op basis van één gedeelde thuislocatie. Beheer kan een plaats zoeken, kiezen en de knop aan- of uitzetten. | Geïmplementeerd |
| WEER-02 | P1 | De weerknop opent een afzonderlijke dialoog met gevoelstemperatuur, wind, neerslagkans, de komende 12 uur en 5 dagen inclusief vandaag. Weer wordt onafhankelijk van de agenda opgehaald; schermen delen de servercache. Bij uitval blijven opgehaalde gegevens maximaal drie uur zichtbaar met een melding. Daarna toont de app dat de verwachting tijdelijk niet beschikbaar is. Datumlabels volgen de werkelijke datum in de ingestelde tijdzone. | Live zoeken, verwachting, uitval en herstel op 6 december 2026 geverifieerd in drie browserengines, met het gewone app-entrypoint en Linux-arm64-Compose. Datumlabels en cacheverval via regressies getest. Fysieke schermacceptatie staat open. |

## 9. Home Assistant

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| HA-01 | P0 | Een Home Assistant-weergave in het bovenpaneel, met een vergrootstand onder de vaste header. Hetzelfde frame blijft geladen bij wisselen, vergroten en sluiten. | Gereed (handmatig door gebruiker gevalideerd) |
| HA-02 | P0 | Serveradres en dashboard configureerbaar; geen hardgecodeerde apparaten of entiteiten. | Gereed |
| HA-03 | P0 | Aanmelding en bediening werken zonder de gezinsapp te verlaten. | Gereed (handmatig door gebruiker gevalideerd) |
| HA-04 | P0 | Een storing blijft beperkt tot dit onderdeel; Kalender en Immich blijven bereikbaar. | Gereed |
| HA-05 | P0 | Gevoelige acties en beheerrechten niet standaard ontsluiten op een gedeeld scherm. | Deels: rechten-/iframe-gedrag met echte HA-installatie controleren |
| HA-07 | P1 | Aanwezigheid en dag/nachtinformatie gebruiken voor optioneel schermgedrag. | Open (P1) |
| HA-08 | P0 | Home Assistant kan via een lokale apparaatintegratie het gedeelde scherm activeren en een actieve screensaver sluiten, bijvoorbeeld bij een deurbelgebeurtenis. Dit werkt onafhankelijk van camerabeweging en van het geopende dashboardtabblad, zonder paginaherlading of verlies van invoer/spelvoortgang. Scherm uit betekent hier beeld uit met Android en netwerk bereikbaar, geen volledige uitschakeling van het apparaat. | Open: kiosk-app, HA-integratie en deurbelautomatisering nog configureren en fysiek testen |
| HA-09 | P1 | Beheer toont de ingestelde Home Assistant-weergave in een voorvertoning op het huidige scherm. De beheerder kan het dashboard ook afzonderlijk openen en vastleggen of het dashboard zichtbaar is, om aanmelding vraagt of niet zichtbaar is. | Browseracceptatie met fictief Home Assistant geslaagd; echte installatie nog niet getest |

Voor Fully Kiosk vereist de [officiële HA-integratie](https://www.home-assistant.io/integrations/fully_kiosk/)
Remote Admin en een betaalde Fully PLUS-licentie. HA maakt rechtstreeks
verbinding met het scherm; de gezinsdashboardbackend hoeft geen camera of
schermbesturing over te nemen. Remote Admin-gegevens horen in de kiosk-/HA-
configuratie, niet in de dashboardfrontend. Automatisch deurbelbeeld tonen is
met HA-08 nog geen requirement.

Tijdens implementatie vaststellen of het bestaande dashboard betrouwbaar kan worden ingesloten. Zo niet, een geïntegreerde weergave kiezen die de vaste tabnavigatie behoudt. Een configureerbaar extern dashboard moet zelf eveneens geschikt zijn voor mobiel gebruik.

## 10. Immich-fotolijst

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| IM-01 | P0 | Foto’s uitsluitend uit expliciet geselecteerde Immich-albums tonen. | Deels: Immich handmatig gevalideerd; albumtoegangsrandgevallen open |
| IM-02 | P0 | Fotolijst altijd handmatig bereikbaar via het tabblad Immich. | Gereed |
| IM-03 | P0 | Instelbare wisseltijd, willekeurige volgorde en vorige/volgende/pauze. | Gereed |
| IM-04 | P0 | Foto’s correct roteren en zonder vervorming tonen; volledig weergeven is standaard, uitsnijden optioneel. | Deels: Immich handmatig gevalideerd; EXIF-oriëntatie niet afzonderlijk getest |
| IM-05 | P0 | Vooruit laden en een begrensde lokale cache gebruiken. | Gereed |
| IM-06 | P0 | Niet-beschikbare foto’s overslaan; een duidelijke lege toestand tonen wanneer geen foto’s beschikbaar zijn. | Gereed |
| IM-07 | P0 | Albumwijzigingen verwerken en niet langer toegestane foto’s uit de cache verwijderen. | Deels: Immich handmatig gevalideerd; intrekking en cache-opruiming niet afzonderlijk bevestigd |
| IM-08 | P0 | Geen bronfoto’s of albums wijzigen of verwijderen. | Gereed |
| IM-14 | P0 | Een handmatig gepauzeerde diavoorstelling hervat na 60 seconden zonder bediening. Aanraken, aanwijzerbeweging, scrollen, toetsen en invoer starten de wachttijd opnieuw. | Geïmplementeerd |
| IM-09 | P0 | Na configureerbare inactiviteit kan alleen het bovenpaneel naar Immich wisselen. Dit is uitschakelbaar per apparaat. | Gereed |
| IM-10 | P0 | Kalender of Spelletjes blijft toegankelijk tijdens de diavoorstelling. In de vergrootstand blijven beide menubalken zichtbaar. | Gereed |
| IM-15 | P0 | In vergrootstand toont Immich standaard drie of vier foto’s tegelijk op een randloze, egaal zwarte achtergrond tussen de menubalken. Vervang stapsgewijs foto’s met zachte overgangen. Iedere foto wordt als klassieke afdruk met een strak wit kader, subtiele schaduw en willekeurige rotatie van maximaal 3° getoond; de originele beeldverhouding blijft behouden. In de dynamische indeling verspringen foto’s of rijen licht waar de beschikbare ruimte dat toelaat. Beschikbare locatie en opnamedatum uit Immich verschijnen in een grijs handgeschreven onderschrift op de witte onderrand. Stel per scherm het aantal (automatisch of 2–4), wisseltijd, dynamische indeling en animaties in. Respecteer verminderde beweging en de bestaande slideshowbediening. | Geïmplementeerd; fysieke schermacceptatie open |
| IM-11 | P0 | Bediening in het bovenpaneel herstart de timer. Bij focus in Home Assistant of in vergrootstand blijft de mediakeuze staan. Bediening in het onderpaneel heeft geen invloed op de timer. | Geïmplementeerd; browsermatrix open |
| IM-12 | P0 | Aanraken van een foto activeert geen bediening van een ander tabblad. | Gereed |
| IM-13 | P1 | Analoge klok met cijfers 1–12 in de bovenbalk. Plaats rechts naast de klok een even hoge, randloze datumweergave met de datum boven en de weekdag eronder. Toon afspraken in de kalender zelf. | Geïmplementeerd; browsermatrix open |

## 11. Docker en platformonafhankelijkheid

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| DEP-01 | P0 | De volledige applicatie wordt via Docker Compose gestart, inclusief eventuele database. | Lokaal geverifieerd met lege opslag en echte Compose-services; fysieke NAS-acceptatie open |
| DEP-02 | P0 | Geen afhankelijkheid van NAS-specifieke apps, paden, API’s of besturingssystemen. | Gereed (configuratie-/codecontrole) |
| DEP-03 | P0 | Containerimages ondersteunen Linux amd64 en arm64; dezelfde configuratieopzet geldt voor beide. | 0.2.0 gepubliceerd voor amd64 en arm64; beide builds, runtime en opslag lokaal getest (amd64 via emulatie); fysieke NAS-acceptatie open |
| DEP-04 | P0 | Frontend wordt vanuit de containeropstelling aangeboden; clients hebben alleen een ondersteunde browser nodig. | Frontend via echte Compose-services geverifieerd op 0.2.0 voor amd64 en arm64; fysieke NAS-acceptatie open |
| DEP-05 | P0 | Persistente opslag voor gegevens en configuratie; cache afzonderlijk begrensd en vervangbaar. | Containervervanging behoudt instellingen in Docker-volumes en Linux-bind-mounts; Docker-volumeherstel open |
| DEP-06 | P0 | Configureerbare poorten, volumes, serviceadressen en tijdzone. | Gereed (configuratie aanwezig) |
| DEP-07 | P0 | Automatisch herstarten en healthchecks. | Gereed (Compose-configuratie aanwezig) |
| DEP-08 | P0 | Geen privileged-modus of toegang tot de Docker-socket vereist. | Gereed (Compose-configuratie gecontroleerd) |
| DEP-09 | P0 | Installatie vereist geen ontwikkeltools op de host. | Gereed (Compose-installatie beschreven) |
| DEP-10 | P0 | Minimale hostvereisten en ondersteunde browsers documenteren op basis van verificatie. | Deels: minimumvereisten en volledige browserondersteuning nog vaststellen |
| DEP-11 | P0 | De vervangende containerimage bevat de zlib-fix voor CVE-2026-85091 en geen kwetsbare glibc voor CVE-2026-84243. | 0.2.0 gepubliceerd voor amd64/arm64 met Alpine/musl en zlib 1.3.2-r1; gerichte Docker Scout-scans rechtstreeks op beide registry-images schoon |
| DEP-12 | P0 | Eerste installatie start met lege lokale data- en cachemappen zonder vooraf gekopieerde database of handmatige eigenaarswijziging. Een aparte voorbereidingsservice stelt de maprechten in; de app draait daarna als UID/GID 10001 en behoudt bestaande gegevens. | Lokaal geverifieerd met root-owned volumes en Linux-bind-mounts op gepubliceerde 0.1.0 en beide security-images (amd64/arm64); fysieke NAS-acceptatie open |
| DEP-13 | P0 | Eén Compose-bestand voor opdrachtregel en Portainer, met configureerbare image en optionele absolute opslagpaden; geen privéconfiguratie in gedeelde YAML. | Lokaal geverifieerd met beide opslagvormen en de gepubliceerde image; voorbeelden identiek aan compose.yaml; nieuwe versie nog niet op NAS uitgevoerd |
| DEP-14 | P0 | De opslagvoorbereiding herstelt ook de eigenaar en rechten van teruggezette bestanden en submappen, zonder inhoud te wijzigen of symbolische links te volgen. Hardlinks naar gewone bestanden worden geweigerd. | Geautomatiseerd geverifieerd op gepubliceerde 0.1.0 met volumes en Linux-bind-mounts; inhoud en instellingen behouden, links niet gevolgd en hardlinks geweigerd; NAS-acceptatie open |
| DEP-15 | P0 | De container bevat de python-dotenv-fix voor CVE-2026-28684; de veiligheidscontrole inspecteert alle CVE's zonder filter op ernst of CVE-ID. | python-dotenv 1.2.2 in patchrelease 0.2.1; pip 26.2.2 alleen tijdens de build, verwijderd uit de runtime; regressies en volledige scan vastgelegd in VERIFICATION.md. BusyBox CVE-2025-60876 blijft open bij Alpine |
| DEP-16 | P0 | De container bevat de dnspython-fix voor CVE-2026-128089 (minimaal 2.9.2). | Dependency bijgewerkt, unit- en containerregressies toegevoegd; nieuwe build, tests met 2.9.2 en registry-scan nog te verifiëren |

“Platformonafhankelijk” betekent ondersteuning van de gedocumenteerde Docker- en browseromgevingen, zonder productspecifieke hardwarevereisten.

Fullscreen op het gedeelde Android-scherm is verplicht (UI-14). Vergrendeling
tot één app, automatisch starten en helderheidsregeling zijn aanvullende
apparaatfuncties; de keuze daarvoor staat nog open. Camerabewegingsdetectie en
schermactivering vanuit HA zijn verplicht voor deze schermopstelling
(UI-15, HA-08). De kernapplicatie blijft op andere apparaten zonder deze
apparaatintegraties volledig werken.

## 12. Beveiliging, betrouwbaarheid en gegevens

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| SYS-01 | P0 | Lokale taken, routines en boodschappen blijven zonder internet werken zolang server en thuisnetwerk bereikbaar zijn. | Gereed (lokale backendtests) |
| SYS-02 | P0 | Bij uitval van de eigen backend geen succesvolle opslag suggereren. Offline wijzigingen synchroniseren valt buiten P0. | Gereed |
| SYS-03 | P0 | Gelijktijdige wijzigingen en dubbele verzoeken veilig verwerken. | Gereed |
| SYS-04 | P0 | Geheimen server-side bewaren; geen tokens, wachtwoorden of gevoelige inhoud in frontendbundels en logs. | Deels: opslag en API-tests gedekt; distributie-/logcontrole open |
| SYS-05 | P0 | Integratiefouten isoleren en begrijpelijk tonen. | Gereed (foutpaden getest) |
| SYS-06 | P0 | Dagelijkse volledige databasekopie in /data/backups met datum en appversie, bewaartermijn 14 kalenderdagen. Beheer biedt een compacte volledige export en een opgeschoonde testexport met optionele profielfoto’s, met import tot 100 MiB, controle en herstelkopie. | Geïmplementeerd; NAS/Docker-volumeherstel open |
| SYS-07 | P0 | Updates, gegevensmigraties en versiecompatibiliteit documenteren. | Gereed (documentatie en migratietests) |
| SYS-08 | P0 | Instellingen voor een specifiek scherm gescheiden houden van gedeelde gezinsinstellingen. | Gereed |
| SYS-11 | P0 | De beheernavigatie toont in elk onderdeel de serverversie. Dezelfde versie staat in het opstartlog en in /api/health. | Gereed in code en regressietests; installatieacceptatie open |

P0-prestatie-eisen voor UI-13, te meten op het fysieke referentieapparaat of
vergelijkbare hardware onder de omstandigheden uit [TESTING.md](TESTING.md#frontendprestaties-op-android-touchscreens):

| ID | Requirement | Status |
|---|---|---|
| PERF-01 | Bij minimaal 95% van de gemeten tikken verschijnt zichtbare feedback binnen 200 ms. Dit betreft lokale feedback; definitieve opslag wordt pas na serverbevestiging getoond. | Open: niet gemeten |
| PERF-02 | Bij minimaal 95% van de gemeten tab-, datum- en profielwisselingen is de lokale weergave binnen 500 ms bedienbaar zodra benodigde gegevens beschikbaar zijn. Meet eventuele netwerk-/servertijd afzonderlijk, samen met de totale wachttijd. | Open: niet gemeten |
| PERF-03 | Tijdens scrollen, foto-overgangen en spelanimaties wordt minimaal 30 fps gehaald: minimaal 95% van de gemeten frame-intervallen is hoogstens 33,3 ms. Normale polling, klokupdates en onveranderde gegevens veroorzaken geen zichtbare hapering of onderbreking van invoer, spel of scrollpositie. Zo nodig worden decoratieve effecten vereenvoudigd om deze eis te halen, met behoud van functies en duidelijke feedback. | Open: niet gemeten |
| PERF-04 | Tijdens 72 uur gebruik met polling en fotowissels blijft de frontend bedienbaar, zonder vastlopers, browsertabherstarts of onbeperkte geheugengroei. Herhaal interactiemetingen aan begin en einde; PERF-01–PERF-03 blijven gelden. | Open: duurtest niet uitgevoerd |

Aanvullende synchronisatiedoelen onder gedocumenteerde testomstandigheden:

| Doel | Status |
|---|---|
| Opgeslagen wijzigingen normaal binnen 2 seconden zichtbaar op andere verbonden apparaten. | Deels: functionele 2-secondenassertie getest; prestatierapport/netwerkmeting ontbreekt |

## 13. Publiek GitHub-project

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| GH-01 | P0 | Broncode bevat geen persoonlijke gegevens, echte serveradressen, geheimen of privéfoto’s. | Bron en lokale image gecontroleerd op 31 oktober; bytecodelek hersteld. Git-auteursmetadata bevat persoonsgegevens; zie PRIVACY_AUDIT.md |
| GH-02 | P0 | Voorbeeldconfiguratie met placeholders en uitsluitend fictieve demonstratiegegevens. | Gereed (bestandscontrole) |
| GH-03 | P0 | README met functies, installatie, configuratie, updates, back-up/herstel en bekende beperkingen. | Gereed |
| GH-04 | P0 | Reproduceerbare build en geautomatiseerde controles voor relevante applicatielogica en containerbuilds. | Backend-/frontendchecks, amd64/arm64-builds, containeropslag en healthcheck op GitHub geslaagd voor 0.4.1; zie VERIFICATION.md |
| GH-05 | P0 | Beveiligingsbeleid met instructies voor het melden van kwetsbaarheden. | Gereed |
| GH-06 | P0 | Geen Hive-merkassets, overgenomen recepten of andere niet-vrij beschikbare inhoud meeleveren. | Gereed (bestandscontrole) |
| GH-07 | P0 | Projectlicentie is PolyForm Noncommercial 1.0.0 en wordt met de broncode en container meegeleverd. Publiek zichtbare broncode is niet automatisch open source. | Gereed |
| GH-08 | P1 | Bijdragerichtlijnen, release-instructies en versiegebonden containerimages. | Gereed; AGENTS.md en publicatie via Git-tags beschreven, API-fallback en Docker-tags 0.4.1/latest geverifieerd |

## 14. Technische indeling

| Technisch uitgangspunt | Status |
|---|---|
| Responsive webinterface voor gedeelde schermen en persoonlijke apparaten. | Gereed; fysieke apparaattest open |
| Backend met lokale database voor gezinsgegevens. | Gereed |
| Afzonderlijke integratiemodules voor CalDAV, Home Assistant en Immich. | Gereed; eigenaar heeft de integraties handmatig gevalideerd |
| Achtergrondprocessen voor synchronisatie en terugkerende taken. | Gereed |
| Docker Compose voor installatie en beheer. | Deels: configuratie aanwezig; runtimeacceptatie open |

| Bron van gegevens | Status |
|---|---|
| CalDAV blijft de bron voor afspraken, Home Assistant voor huisautomatisering en Immich voor foto’s. | Gereed; integraties handmatig gevalideerd door eigenaar |

Herhalingssjablonen en concrete uitvoeringen van taken en routines worden afzonderlijk opgeslagen, zodat wijzigingen geen historie herschrijven. Toekomstige routine-uitvoeringen zonder voortgang, afvinkhistorie of puntenboekingen volgen het actuele sjabloon; vandaag, eerdere dagen en eerder afgevinkte uitvoeringen behouden hun snapshot, ook na heropenen. **Status: gereed; snapshots en historie zijn door backendtests gedekt.**

## 15. Acceptatiescenario’s voor P0

| # | Acceptatiescenario | Status |
|---|---|---|
| 1 | Immich, Home Assistant, Kalender, Spelletjes en Boodschappen blijven bereikbaar op mobiel, tablet en groot touchscreen in beide oriëntaties. | Deels: viewporttests gedaan; fysieke apparaten niet getest |
| 2 | De interface werkt op een iPhone 13 in staande en liggende oriëntatie zonder horizontale pagina-overflow of essentiële bediening buiten beeld (browser-viewports 390×664 en 750×342 CSS-pixels). | Gereed in browser-viewports; fysieke acceptatie open |
| 3 | CalDAV-afspraken worden correct ingelezen en bijgewerkt; het dashboard maakt of wijzigt geen afspraken. | Deels: agenda-integratie handmatig bevestigd; alle wijzigings-/duplicaatgevallen niet afzonderlijk bevestigd |
| 4 | Herhalingen, uitzonderingen en zomer-/wintertijd worden correct weergegeven. | Deels: fixtures geslaagd; volledige live acceptatie van randgevallen niet bevestigd |
| 5 | Een routine behoudt voortgang na herladen; de volgende uitvoering begint opnieuw. | Gereed |
| 6 | Twee apparaten voltooien dezelfde taak tegelijk; er ontstaat één voltooiing. | Gereed via geïsoleerde browsercontexts/API-test |
| 7 | Een boodschappenitem wordt op een telefoon toegevoegd en verschijnt op het gedeelde scherm. | Deels: twee browsercontexts getest; fysieke apparaten niet getest |
| 8 | Afvinken en herstellen van boodschappen werkt op beide apparaten zonder duplicaten. | Deels: browser/API-tests geslaagd; fysieke apparaten niet getest |
| 9 | Uitval van CalDAV, Home Assistant of Immich blokkeert de overige onderdelen niet. | Deels: foutfixtures getest; echte integraties werken handmatig, maar live uitval niet getest |
| 10 | Automatisch wisselen naar Immich respecteert actieve invoer en behoudt de tabnavigatie. | Gereed in browsertests; langdurige fysieke schermtest open |
| 11 | De toepassing start met de gedocumenteerde Compose-configuratie op amd64 en arm64. | Open: containerstart en architectuurbouw niet uitgevoerd |
| 12 | Containervervanging behoudt opgeslagen gegevens. | Lokaal geverifieerd met fictieve instellingen, benoemde volumes en Linux-bind-mounts; fysieke NAS-acceptatie open |
| 13 | Een back-up kan naar een lege installatie worden hersteld. | Deels: SQLite-herstel getest; Docker-volumeherstel open |
| 14 | Beheerinstellingen en integratiegeheimen zijn niet toegankelijk vanuit onbevoegde dagelijkse bediening. | Deels: API- en login-tests geslaagd; echte HA-rechten en distributiecontrole open |
| 15 | De publieke repository en distributie bevatten uitsluitend veilige voorbeeldgegevens. | Deels: bron/geschiedenis en lokaal image gecontroleerd; Git-auteursmetadata beoordelen en definitieve publicatie open |
| 16 | De volledige frontend voldoet op de ingebouwde Android-computer van de iiyama TW2223AS-B3P of vergelijkbare hardware aan UI-13 en PERF-01–PERF-04, met actieve polling en fotowissels. | Open: traagheid gemeld; fysieke prestatie- en duurmetingen ontbreken |

## 16. Resterende TODO’s

Deze oorspronkelijke bouwvolgorde is grotendeels uitgevoerd. De onderstaande open punten zijn de resterende TODO’s; status per requirement staat hierboven.

### P0: resterende implementatie- en acceptatie-TODO’s

De oorspronkelijke kernfunctionaliteit is aanwezig. Voor UI-13 is traagheid gemeld;
onderzoek en eventuele frontendoptimalisaties zijn aanvullend P0-werk, naast verificatie en acceptatie:

1. **Integratie-randgevallen:** CalDAV-herhalingen/uitzonderingen/tijdzones, dubbele of verwijderde afspraken en storingsbehoud; HA-rechten op een gedeeld scherm; Immich-albumintrekking, cache-opruiming en EXIF-oriëntatie.
2. **Docker/platformacceptatie (DEP-01, DEP-03–DEP-05, GH-04):** Compose starten, amd64/arm64-builds draaien, container vervangen en persistentie controleren.
3. **Back-up/herstel in Docker (SYS-06):** herstel naar een leeg Docker-volume uitvoeren.
4. **Doelapparaten en prestaties (UI-06, UI-08, UI-13, PERF-01–PERF-04, BO-06):** traagheid op de iiyama TW2223AS-B3P onderzoeken en optimaliseren; op de ingebouwde Android-computer feedback, navigatie, scrollen/animaties, polling en geheugengedrag meten. Telefoon, ondersteunde browsers, synchronisatie, 72-uursgebruik en hostvereisten blijven onderdeel van acceptatie.
5. **Distributiecontrole (GH-01, GH-04):** repository, voorbeeldconfiguratie, geheimen/logs en containerdistributie voor publicatie nalopen; CI daadwerkelijk uitvoeren.

### P1: bewust uitgestelde uitbreidingen

- **HA-07:** aanwezigheid en dag/nachtinformatie gebruiken voor schermgedrag.

BEL-01 t/m BEL-05 waren oorspronkelijk P1 maar zijn inmiddels geïmplementeerd. GEZ-06 en SYS-09/SYS-10 zijn op verzoek uit scope verwijderd.

## 17. Open keuzes

Toegang buitenshuis valt buiten deze versie. Gegevens-export en import vallen onder SYS-06.

Specifieke NAS-modellen zijn geen vereiste invoer voor de implementatie. Voor
frontendprestaties geldt de iiyama TW2223AS-B3P als concreet referentieapparaat
(UI-13); vergelijkbare Android-touchscreens blijven ondersteund.


## Spelletjes — uitbreiding 2 november 2026

De eerdere statussamenvatting hierboven betreft de oorspronkelijke requirements.
Onderstaande eisen voegen het afzonderlijke spelletjesonderdeel toe.

| ID | Prioriteit | Requirement | Status |
|---|---|---|---|
| GAME-01 | P0 | Eigen hoofdtabblad Spelletjes, ook bereikbaar vanuit kindmodus, met expliciete spelerkeuze en beschikbaar saldo. | Gereed: Chromium/WebKit-regressies |
| GAME-02 | P0 | Beheerder stelt per spel een positieve puntenprijs in. Aankoop boekt direct één sessie af, met behoud van reserveringen, atomair en bestand tegen dubbele verzoeken. | Gereed: API-regressies |
| GAME-03 | P0 | Eén actieve sessie per gezinslid; server bewaart voortgang, versie en vaste eindtijd. Hervatten/herladen verlengt de sessie niet. Einde bij doel, stoppen bevestigd in een popup in dashboardstijl of 180 seconden (behalve Woordenpret zonder tijdslimiet); geen automatische restitutie. Na bevestigd stoppen sluit de spelpopup direct zonder eindscherm zodra de server een beëindigde sessie bevestigt, ook wanneer de tijd verstrijkt of een ander scherm de sessie intussen voltooit. Bij een normale voltooiing of verlopen tijd blijft het eindscherm beschikbaar. | Gereed: API-regressies; browseracceptatie directe terugkeer open |
| GAME-04 | P0 | Foto-memory: keuze vóór aankoop uit 6, 8 of 10 fotoparen (12, 16 of 20 kaarten). Niveaus met onvoldoende beschikbare Immich-foto's zijn niet te kiezen. De server kiest willekeurige foto's uit de geselecteerde albums, met zo veel mogelijk andere foto's dan in het vorige spel van dat gezinslid. De browser controleert exact die foto's vóór aankoop. Verborgen kaarten blijven op de server; hervatten en aankoopretry behouden het bord. De prijs en sessieduur blijven gelijk. | Geïmplementeerd; regel-, API- en browsertests in Chromium, Firefox en WebKit geslaagd |
| GAME-05 | P0 | Dierenorkest met oplopende reeksen tot zes, visuele aanwijzingen, vier willekeurig gekozen verschillende dieren uit acht (kikker, poes, hond, kuiken, koe, schaap, eend, varken) per nieuwe sessie, behoud van de keuze bij hervatten, één leeg voortgangsvakje per stap van de huidige reeks (gevuld met groen vinkje na een juiste tik, leeg bij fout of volgende ronde), optionele lokaal opgeslagen echte dieropnames, opnieuw tonen en zonder strafpunten na een fout. Een fout toont eerst 2 seconden een duidelijke vervaagde foutoverlay en speelt bij ingeschakeld geluid een kort, onderscheidend foutgeluid. Iedere ronde begint met een 3–2–1-overlay met vervaagde achtergrond die het hele spelvenster zonder binnenranden bedekt. De bediening blijft erboven bereikbaar. Daarna volgt 1,5 seconde rust vóór de reeks. Geluid is met een icoonknop naast Stoppen te schakelen; iedere volgende ronde en een nieuwe poging na een fout krijgen de aftelling; handmatig herhalen binnen een ronde niet. De ruimere popup heeft een muziekicoon bij de titel, extra binnen- en buitenmarge en afstand tussen uitleg en dierenknoppen. De herhaalknop staat midden onderaan en heeft grote ronde pijlen, het korte label Opnieuw en een toegankelijke naam. Op lage, liggende schermen staan de vier dieren naast elkaar. Afronden van het hele spel toont de routinefeestanimatie met de vier gekozen dieren (zie GAME-10 voor de kerstvariant en schermvullende viering); minder beweging toont het rustige eindscherm. | Gereed: bestaande flow Chromium/WebKit; uitbreiding met acht dieren en voortgangsvakjes geïmplementeerd, browser- en fysieke acceptatie van de uitbreiding nog te verifiëren |
| GAME-06 | P0 | Eén willekeurig oplosbaar doolhof met schermpijlen in kruisvorm en toetsenbordbediening. | Gereed: API en Chromium/WebKit-regressies |
| GAME-07 | P0 | Spelregels, aankoop/sessiebeheer en browserrenderers zijn afzonderlijke modules met registries voor uitbreiding. Geen netwerkaanvragen tijdens puntentransacties. | Gereed: code, API- en modulecontrole |
| GAME-08 | P0 | Touchbediening, eindscherm, bij spellen met tijdslimiet alleen laatste 30 seconden aftellen, geluid standaard aan met een dempknop en geen inactiviteitswissel tijdens spelen. | Deels: touchgeometrie en eindschermen getest; aftelling, inactiviteit en fysieke bediening handmatig open |
| GAME-09 | P0 | Splitspalen: keuze 1–20 vóór aankoop; maximaal zes unieke willekeurige getallen links en invulcellen rechts. Een groot cijfertoetsenbord ondersteunt 0–9, wissen, bevestigen en twee cijfers. Juiste antwoorden blijven staan, fouten kunnen zonder strafpunten opnieuw; de bestaande prijs, sessieduur en hervatfunctie blijven gelden. | Geïmplementeerd; browseracceptatie open |
| GAME-10 | P0 | Alle spellen tonen uitsluitend bij voltooiing een schermvullende viering boven beide dashboardpanelen en de spelpopup, met de naam van de speler, eigen spelicoontjes (ook Doolhofavontuur en Foto-memory) en het bestaande voltooiingsgeluid. Kerstmodus vervangt de icoontjes en het geluid door kersticoontjes en de kerstman. Geluid dempen en minder beweging blijven werken. De viering sluit na 4,6 seconden, met Verder of Escape; focus keert terug naar het eindscherm. | Geïmplementeerd; browseracceptatie open |
| GAME-11 | P0 | Zoek de verschillen: kies vóór aankoop 5, 7 of 10 verschillen; achttien lokale kinderillustraties waaronder een eenhoorn met elk vijftien mogelijke afwijkingen. Kies per sessie een willekeurig thema dat afwijkt van het vorige en een willekeurige detailcombinatie. Toon gelijk grote plaatjes naast elkaar (onder elkaar op zeer smalle staande schermen), zonder onbedoelde pixelverschuivingen of zwarte stroken bij afwijkingen; tik op beide plaatjes, markeer juiste vondsten in beide, vul zichtbare voortgangsvakjes, geef korte foutfeedback zonder strafpunten, bied maximaal drie hints en toon gemiste verschillen bij tijdsverloop. Server valideert zetten en bewaart bord, voortgang, hints en eindtijd; bestaande prijs-, hervat- en vieringsregels gelden. | Geïmplementeerd; regel-, API- en Node-tests en Chromium-browseracceptatie geslaagd |
| GAME-12 | P0 | Woordenpret voor groep 2 en 3: vier niveaus (beginklank, rijm, ontbrekende letter/klankgroep, woord maken), tien willekeurige unieke opdrachten per sessie, minstens honderd herkenbare pictogrammen, kleine letters en lettercombinaties als tegels, gesproken opdrachten en herhaal-/luisterknoppen, visuele sterren, hint na twee fouten, geen tijdsdruk of strafpunten. Server bewaart voortgang en vorige woordkeuze; de bestaande prijs-, hervat-, stop- en vieringsregels gelden. Nederlandse WAV-bestanden worden bij de imagebouw lokaal voorbereid; woorden en instructies gebruiken het meegeleverde Marleen-stempakket; de 14 beginklanken worden uit diezelfde opnames geknipt, op hoorbaar volume gebracht en tweemaal uitgesproken met een pauze. | Geïmplementeerd; fysieke audio-, browser- en containeracceptatie open |
| GAME-13 | P0 | Spelvensters, spelkeuzes, eindschermen en de stopbevestiging passen in de onderste helft van het scherm. Het dashboard blijft erboven vervaagd. Inhoud kan binnen het venster scrollen. De viering vult het scherm volgens GAME-10. | Chromium geslaagd; Firefox, WebKit en fysieke bediening open |
