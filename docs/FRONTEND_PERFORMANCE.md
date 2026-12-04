# Verbeterplan voor het Android-wandscherm

## Herbeoordeling na de eerste optimalisaties — 4 december 2026

Beoordeeld is de lokale werkboom op basis van `f967f25`, inclusief de nog ongepubliceerde wijzigingen in de agenda, datumformatters en het behoud van HA-frame en foto. Onderstaande volgorde is het actuele plan. De eerdere analyse en implementatie staan verderop als meetgeschiedenis.

### Nieuwe metingen

| Proef op de huidige werkboom | Resultaat | Betekenis |
|---|---|---|
| Weekagenda met 100 tijdgebonden afspraken, allemaal in beeld | 1,95 ms voor `calendarShell()`, 5,8 ms voor `render()` inclusief afgedwongen layout | DOM-opbouw, koppelen van bediening en layout tellen mee bij een echte weekwissel. |
| Dezelfde week plus 900 afspraken buiten de week | 12,9 ms voor de HTML, 16,7 ms inclusief layout, dezelfde 717 elementen onder `#app` | De extra tijd ontstaat vooral vóór het tekenen. De selectie in `eventsFor()` berekent per zichtbare dag opnieuw de lokale datums van alle afspraken. |
| Weekopvraag via `dashboard.state()` op tijdelijke SQLite-database met 210 toekomstige routine-uitvoeringen | Mediaan 179 ms met huidig schema, circa 6,2 ms met twee experimentele indexen. De volledige antwoorden waren gelijk. | Bij het beschermen van uitvoeringen zoekt de planner herhaaldelijk naar bijbehorende historie en punten. Het queryplan veranderde voor beide controles van een tabelscan naar een zoekactie via de index. |
| Opnieuw dezelfde Immich-tab kiezen terwijl een diavoorstelling speelt | Bij een interval van 1 seconde bleef na 1,7 seconde de eerste foto staan. | `navigate()` wist de timer. De nieuwe optimalisatie behoudt het foto-element en slaat het opnieuw starten van de timer over. Dit vraagt een kleine correctie. |

De browserproef gebruikte desktop-Chromium 156 op 1920 × 1080, de echte modules en CSS, één opwarming en 30 metingen per situatie. Beide datasets bevatten dezelfde 100 zichtbare afspraken en lege overige lijsten. De tijden omvatten geen netwerk, GPU-presentatie of aanraking. Voor de diaproef zijn twee fictieve afbeeldingen gebruikt en is na het laden van de eerste foto opnieuw naar dezelfde tab genavigeerd.

De databaseproef gebruikte een week in de toekomst, tien dagelijkse routines van tien stappen voor drie personen en elk 5.000 niet-gerelateerde historie- en puntenregels. Per variant is na opwarming de mediaan van tien serviceaanroepen gemeten. Zowel oproepen als indexexperiment liepen uitsluitend op een tijdelijke database. Het compacte JSON-antwoord was in dit scenario 108.041 bytes. De meting omvat het samenstellen van het Python-antwoord en het sluiten van de transactie. HTTP, JSON-codering en de werkelijke NAS-latentie vallen buiten die tijd. De versnelling hangt af van de omvang van de historie en van het aantal toekomstige uitvoeringen.

### Aanbevolen uitvoeringsvolgorde

1. **Herstel eerst het doorspelen van de diavoorstelling.** Laat de fotomodule het stoppen en starten van de timer beheren. Test opnieuw tikken op Immich, pauzeren en hervatten, verlaten van de tab en intrekken van een album tijdens een download. Klaar wanneer precies één timer de volgende toegestane foto toont en een gewone poll de wachttijd intact laat.
2. **Voeg de twee gemeten SQLite-indexen toe.** Begin bij `history(kind, entity_id)` en `point_transactions(related_id)`. Voeg ze via de bestaande schema-initialisatie ook aan bestaande installaties toe. Herhaal de proef op dag- en weekbereik, controleer eerste opstart met bestaande data, mutatiekosten, ongewijzigde snapshots en heropende routines. De eerdere proef gaf al gelijke weekantwoorden. Behoud transacties en deduplicatie. [Planner](../app/services/planner.py) · [Schema](../app/db.py)
3. **Selecteer de afspraken voor de zichtbare periode één keer.** Bereken de lokale start en exclusieve eindgrens per afspraak eenmaal per agendaopbouw en verdeel de geselecteerde afspraken over de zichtbare dagen. Herhaal de twee browserscenario's en vergelijk de gegenereerde kaarten en de volledige rendertijd. Dek meerdaagse afspraken, einde om middernacht, tijdzonewissels, zomertijd, gezinsfilters en volgorde bij overlap af. [Agenda](../app/static/js/calendar.js)
4. **Voorkom onnodige en dubbele renders rond polling.** Een gewone poll die tijdens een lopend verzoek binnenkomt zet nu al `pendingRefresh`. Daardoor kan een identiek antwoord alsnog een volledige render veroorzaken. Houd uitgestelde UI-updates bij invoer apart van een overgeslagen poll. Werk vervolgens per zichtbaar onderdeel bij. De agenda toont ook een boodschappenvoorbeeld en taakteller, dus ververs die bij relevante wijzigingen met behoud van de tijdlijn. Bij Beloningen maakt `calendarShell()` het overzicht al aan en bouwt `shell.js` het onmiddellijk opnieuw op. Render het één keer. Meet DOM-vervangingen bij ongewijzigde polling, wijziging op een tweede client en terugkeer naar de agenda. Controleer focus, scrollpositie, geforceerde vervolgverzoeken, oude antwoorden en de twee-seconden-synchronisatie. Geef een datumtik meteen zichtbare laadfeedback als de opvraag nog loopt. [Verversing en navigatie](../app/static/js/shell.js)
5. **Verlaag terugkerend werk tijdens stilstand.** De secondewijzer vergt een update per seconde. Datumlabels, minuutmarkering, eerstvolgende afspraak en routinekeuze kunnen op hun eigen tijdgrens of bij nieuwe gegevens worden bijgewerkt. Ook in kindmodus wordt momenteel een nieuwe tijdformatter gebruikt. Controleer de overgang naar een volgende afspraak, handmatig gekozen routine, middernacht en terugkeer uit de achtergrond. Meet per minuut hoeveel tekst- en DOM-wijzigingen optreden. [Timers](../app/static/js/app.js) · [Kindmodus](../app/static/js/child-mode.js)
6. **Kies verdere wijzigingen op basis van het resterende knelpunt.** Als ongewijzigde polls nog veel kosten, meet dan eerst afzonderlijk plannerwerk, antwoordgrootte per onderdeel, HTTP-tijd en JSON-verwerking. Bij een gewone weekpoll roept de server dagmaterialisatie zeven keer aan en schrijft `catch_up()` ook actuele cursors opnieuw. Begin met overbodig werk binnen één verzoek. Een kleiner of voorwaardelijk state-antwoord heeft pas zin met correcte invalidatie bij dagovergang, wijziging van integratierechten en verlopen spelsessies. Bij haperend scrollen vergelijk eerst dezelfde beweging met en zonder kaartvervaging. Bij fotopieken meet het decoderen van de zes Memory-previews. Deze twee apparaatkosten zijn nog ongekwantificeerd. [Dashboardopvraag](../app/services/dashboard.py) · [Spellen](../app/static/js/games/index.js)

De eerste drie wijzigingen kunnen volledig met lokale regressies en vergelijkende metingen worden ontwikkeld. Voor de latere praktijktest volstaat als eerste terugkoppeling welke handeling op het bijgewerkte scherm nog traag aanvoelt. De formele acceptatie voor tikfeedback, wisselingen, frames en 72-uursstabiliteit blijft open voor de gekozen fullscreenopstelling met cameradetectie en HA-activering. [Meetprocedure](TESTING.md#frontendprestaties-op-android-touchscreens)

## Oorspronkelijke analyse vóór de eerste optimalisaties

Analyse van 4 december 2026 op commit `f967f25`. Begin met de weekagenda. De berekening daarvan kost al merkbaar tijd voordat de browser het eerste element tekent. Onderzoek daarnaast de haperingen tijdens stilstand en scrollen afzonderlijk. Die kunnen optreden zonder dat iemand een nieuwe week opent.

### Gedrag bij de eerste analyse

| Eis | Bevinding | Gevolg voor de meting |
|---|---|---|
| PERF-01 · tikfeedback binnen 200 ms bij 95% van de tikken | In [shell.js](../app/static/js/shell.js) zetten datum- en weergaveknoppen de selectie en wachten ze op `refresh(true)` voor de nieuwe weergave. Bij afvinken wordt de knop direct uitgeschakeld. De viering volgt op de mutatierespons en de gegevens worden daarna opnieuw opgehaald. | Meet vanaf de tik tot de eerste **zichtbare** reactie en afzonderlijk tot de bevestigde wijziging. Een uitgeschakelde knop in de DOM geeft op zichzelf geen tijdstip van zichtbare feedback. |
| PERF-02 · lokale navigatie binnen 500 ms bij 95% van de wisselingen | [calendar.js](../app/static/js/calendar.js) doorloopt alle afspraken tweemaal per zichtbare dag, voor de hele-dagrij en de tijdlijn. Bij tijdgebonden afspraken worden begin en einde telkens opnieuw naar de ingestelde tijdzone omgerekend. Ook de gewone datum- en tijdlabels maken nieuwe formatters. Daarna vervangt `render()` de inhoud van `#app`, koppelt de bediening opnieuw en leest de agendabreedte uit. | De proef hieronder toont de kosten van HTML opbouwen. Meet op het scherm ook het plaatsen in de DOM, layout en tekenen. |
| PERF-03 · bij 95% van de frames hoogstens 33,3 ms tijdens beweging | Elke seconde werkt [app.js](../app/static/js/app.js) de klok bij. Daarbij formatteert de kop opnieuw de datum, filtert en sorteert hij afspraken en schrijft hij labels, ook op andere tabs. De zichtbare pagina haalt bovendien elke 1,5 s de volledige state op. De sticky kop, agenda-items en dialogen gebruiken [achtergrondvervaging](../app/static/style.css). | Vergelijk een stilstaande week met scrollen tijdens een kloktik, een ongewijzigde poll en een poll met één wijziging. Controleer in de trace of JavaScript, layout of tekenen de hapering veroorzaakt. |
| PERF-04 · 72 uur stabiel | [photos.js](../app/static/js/photos.js) begrenst de cache op de huidige preview plus maximaal vijf volgende, breekt oude verzoeken af en geeft object-URL’s vrij. Foto-memory decodeert vóór aankoop maximaal zes previews parallel en sluit elke geslaagde bitmap. [Spellen](../app/static/js/games/index.js) hebben een eigen sessiecontrole per seconde en hergebruiken het bord bij gelijke sessieversie. | Een begrensd aantal foto's zegt nog niets over de piek in bytes of het geheugen na uren. Meet browserproces én herstarts, naast JS-heap en DOM-aantallen. |

**Waarom een wijziging op een ander tabblad merkbaar kan zijn.** Bij een gewone, ongewijzigde poll slaat de frontend de grote render normaal over. Wel bouwt de server bij elk verzoek de [samengestelde state](../app/services/dashboard.py) op, met onder meer materialisatie van de gekozen dagen, alle ingelezen afspraken, transacties en fotolijst. De browser parseert deze als JSON en serialiseert hem opnieuw voor vergelijking. Verandert bijvoorbeeld één boodschap op een telefoon, dan kan de actieve weekagenda volledig opnieuw worden opgebouwd. Op de HA-tab kan zelfs het iframe worden vervangen en op de fototab kunnen het beeldelement en de diatimer opnieuw beginnen. Bij terugkeer naar een zichtbare pagina vraagt de bestaande code een geforceerde verversing. Dat maakt ontwaken via de deurbel een belangrijk testgeval.

## Lokale proef met 100 afspraken

Headless desktop-Chromium 156.0.8078.4 op macOS, zonder CPU-vertraging. De proef riep de werkelijke `agendaView()` aan voor de week van 2 november 2026 in Europe/Amsterdam, met 100 fictieve afspraken gelijkmatig verspreid over zeven dagen, elk van 10.00 tot 11.00 UTC. Taken, routines, boodschappen en profielen waren leeg. Eén opwarmronde per variant, daarna tien opbouwen per variant in afwisselende volgorde. Alleen in het testvenster hergebruikte de tweede variant een formatter met dezelfde locale en opties.

| HTML voor dezelfde week | Huidige implementatie | Tijdelijk experiment |
|---|---:|---:|
| Verschillende combinaties van locale en opties | 6 | 6 |
| Nieuwe formatters per opbouw na opwarmen | 3.223 | 0 |
| Mediane tijd voor `agendaView()` | 72,5 ms | 3,1 ms |

De HTML was in alle opbouwen identiek. De proef mat uitsluitend JavaScript met fictieve afspraken. GPU, touch, DOM, WebView, camera, netwerk en server vielen buiten de meting. De besparing van circa 69 ms geldt voor deze desktopproef. Alle vier de prestatiedoelen staan voor het fysieke scherm nog open.

### Oorspronkelijke volgorde van uitvoering

1. **Leg de nulmeting op de iiyama vast en pak de agendaberekening als eerste aan.** Volg de [fysieke meetprocedure](TESTING.md#frontendprestaties-op-android-touchscreens) met dezelfde dataset voor en na de wijziging. Hergebruik de kleine vaste set datumformatters per locale, tijdzone en opties. Bereken per afspraak eenmaal de lokale grenzen en verdeel de afspraken binnen één render over dagkolommen. Controleer hele-dagafspraken met exclusieve einddatum, meerdaagse afspraken, zomer-/wintertijd, gezinsfilters en wisseling van tijdzone. Vergelijk opbouwtijd én p95 van tik tot zichtbare feedback en wisseling tot bedienbare week.
2. **Beperk verversing tot het zichtbare onderdeel dat is veranderd.** Begin bij de HA- en fototab. Houd het iframe bij dezelfde bestemming vast en behoud de foto en diatimer zolang selectie, toestemming en weergave dit toelaten. Neem daarna de kalender en kop mee. Splits de secondeweergave van datum, eerstvolgende afspraak en minuutmarkering. Geef datum- en profielknoppen direct zichtbare selectie- of laadfeedback. Toon succesvolle opslag na bevestiging. Toets met een tweede client die een boodschap wijzigt tijdens scrollen, typen, een spel en een HA-sessie. Behoud scrollpositie, focus, albumintrekking, het verwerpen van verouderde antwoorden en de bestaande synchronisatie binnen twee seconden.
3. **Kies de volgende optimalisatie op grond van de apparaatprofielen.** Bij dure paint/compositing eerst dezelfde scrollbeweging vergelijken met en zonder decoratieve blur op kop en agendakaarten. Behoud de herkenbare speloverlays en voltooiingsfeedback. Bij pieken rond foto's eerst previewafmetingen, downloadgelijktijdigheid en decodegeheugen meten. Beperk zo nodig gelijktijdige downloads/decodes binnen het bestaande vooruitlaadvenster. Bij lange API-wachttijd eerst afzonderlijk responstijd, payloadgrootte, parseertijd en vergelijkingskosten meten voor dag en week. Pas daarna beslissen over kleinere antwoorden of wijzigingsversies. Behoud het bestaande 1,5-seconde-interval, dagmaterialisatie en correcte verversing na een mutatie.
4. **Accepteer de uiteindelijke fullscreenopstelling onder de werkelijke belasting.** Vergelijk dezelfde acties met cameradetectie uit en aan om de extra belasting te bepalen. Gebruik voor acceptatie detectie aan, de gekozen camera en de echte kioskconfiguratie. Activeer het scherm apart via beweging en via HA zonder beweging, ook na langere inactiviteit. Controleer fullscreen, eerste bedienbare frame, open invoer, spelvoortgang en iframe na ontwaken. Draai daarna de 72-uurscyclus uit het testplan, meet de interacties opnieuw en rapporteer p95 per scenario, uurmetingen van geheugen, vastlopers en herstarts. Het fysieke resultaat bepaalt welke eisen kunnen worden afgetekend.

## Eerste implementatie — 4 december 2026

Datumformatters worden nu begrensd hergebruikt. De weekagenda selecteert
per dag eenmaal de afspraken voor de hele-dagrij en tijdlijn. De kop bepaalt
de volgende afspraak zonder een gesorteerde kopie van de afsprakenlijst.
Verversen behoudt het HA-frame en de fotoweergave bij gelijke eigen gegevens.

De eerdere desktopproef met 100 afspraken is herhaald met de gewijzigde code.
De mediane HTML-opbouwtijd was 2,1 ms, tegenover 72,5 ms vóór de wijziging.
Het verschil betreft uitsluitend HTML-generatie op desktop-Chromium. De fysieke
meetdoelen blijven open. Verdere aanpassingen aan CSS, payloads en renderwerk
voor de kalender kunnen op basis van de apparaatervaring worden beoordeeld.

## Tweede implementatie — 4 december 2026

De diatimer loopt door bij opnieuw kiezen van de Immich-tab. De twee
SQLite-indexen worden bij initialisatie ook aan bestaande databases toegevoegd.
De agenda verdeelt afspraken eenmaal per opbouw over de zichtbare dagen.
Overlappende ongewijzigde polls veroorzaken geen extra render meer en het
beloningenoverzicht wordt eenmaal opgebouwd.

Dezelfde desktopproef gaf met 1.000 afspraken 6,8 ms mediane render inclusief
layout tegenover 16,7 ms vóór deze ronde. Met 100 afspraken was dit 4,9 ms
tegenover 5,8 ms. De tijdelijke databaseproef gebruikt nu de nieuwe indexen en
geeft circa 7,8 ms voor de weekopvraag met 210 toekomstige routine-uitvoeringen.
Fysieke Android-acceptatie blijft open.
