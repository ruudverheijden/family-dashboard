# Samen · lokaal gezinsdashboard

Een rustige, Nederlandstalige plek voor agenda, taken, routines, boodschappen en herinneringen. Zelf te hosten, zonder abonnement, NAS-afhankelijkheid of externe frontenddiensten.

**Versie 0.6.0 voegt slimme herinneringen voor taken en routines toe en verbetert de fotowand, agenda, kindmodus en spelbediening.** De lokale gezinsplanner is bruikbaar. De eigenaar heeft de agenda-integratie, Home Assistant en Immich handmatig gevalideerd; specifieke randgevallen en technische P0-acceptatie staan nog open. Zie [verificatie en beperkingen](docs/VERIFICATION.md) en het [requirements- en TODO-overzicht](docs/REQUIREMENTS.md).

![Samen gezinsdashboard](docs/screenshot.png)

## Wat werkt

- Vaste hoofdnavigatie: Kalender, Spelletjes, Home Assistant, Immich en Boodschappen. Eén gedeelde datumselectie boven de gezinsplanner voor agenda, taken, routines en beloningen. Nederlandse datums, maandag als weekstart, 24-uursklok en instelbare tijdzone.
- De vaste datumweergave toont een analoge klok met cijfers 1–12 en de eerstvolgende agenda-afspraak.
- Gezinsleden met naam, kleur en emoji-avatar; gezamenlijke agenda en persoonlijke profielen voor kindmodus, spellen en beloningen.
- Beheerbare headerbranding: pas titel en subtitel aan en upload een gezinsfoto als logo.
- Dag- en weekagenda toont lokale taakuitvoeringen op hun geplande dagen, met voltooiing direct vanuit de agenda. CalDAV is optioneel voor privéafspraken; de gezinsplanner werkt ook zonder gekoppelde agenda.
- CalDAV-accountbeheer, agenda-ontdekking, selectie en gezinskoppeling. Alleen-lezen privéafspraken met herhalingen, uitzonderingen en tijdzones.
- Taken met beschrijving, datum, icoon, punten per uitvoering, dag/weekherhaling en individuele of gezamenlijke uitvoering.
- Routines met geordende stappen, personen, weekdagen en een optioneel tijdvenster. Punten worden één keer toegekend als alle stappen af zijn; elke ingeplande kalenderdag heeft per persoon een eigen uitvoering die onafgevinkt begint. Op niet-ingeplande weekdagen is er geen uitvoering. Voortgang en afvinktijdstippen blijven server-side bewaard; blader met de datumknoppen terug om de voortgang van eerdere dagen te zien. Gemiste stappen blijven op hun eigen dag open.
- Kindmodus voor een gedeeld scherm: persoonlijke taken, routinevoortgang en beloningen van vandaag met grote bediening. Mijn dag toont taken en routines met een compacte begroeting en de volledige datum. Beloningen en het gezamenlijke spaardoel staan in het tabblad Beloningen; spelletjes in het tabblad Spelletjes. Bij een nieuwe dag (ook na sluimerstand) verschijnen automatisch de taken en routines van vandaag in de ingestelde tijdzone; eerdere voortgang blijft op de oorspronkelijke datum bewaard. De ouderweergave schuift mee als die op vandaag stond; een bewust gekozen andere datum blijft geselecteerd. De kindmodus verbergt ouderbeheer, maar is geen beveiligingsgrens.
- Gedeelde boodschappen met hoeveelheid, notitie, bewerken, afvinken, herstellen en opruimen.
- Automatische verversing elke 1,5 seconde; versienummers voorkomen stil overschrijven. Dubbele verzoeken worden herkend.
- Beveiligd beheer, server-side integratiegeheimen, historie, SQLite-back-up en healthcheck.
- Puntensaldi en herleidbare transacties per gezinslid, beheerbare beloningen, aanvragen met gereserveerde punten en oudergoedkeuring. Ouders kunnen het saldo per gezinslid corrigeren; een reden is optioneel en gereserveerde punten blijven beschermd. Een voltooiing ongedaan maken boekt de bijbehorende punten terug.
- Home Assistant-dashboard rechtstreeks ingesloten vanuit het zelfgekozen HA-dashboardpad. Immich-fotolijst uit geselecteerde albums, pauze/vorige/volgende, voorladen, begrensde servercache en schermspecifieke voorkeuren.
- Vaste dashboardindeling met Immich of Home Assistant boven Kalender of Spelletjes.

Beloningsaanvragen zijn zichtbaar voor het gezin; de persoonskeuze bepaalt voor wie de aanvraag wordt gedaan. De kindmodus vereenvoudigt de bediening maar biedt geen toegangsbeveiliging. Alleen een beheerder kan de beloningscatalogus beheren en aanvragen goedkeuren. Recepten en maaltijdplanning zijn niet opgenomen.

## Slimme herinneringen

Open **Taken** of **Routines** en maak een taak of routine aan of bewerk een bestaande.
Vink **Slimme herinnering** aan. Kies bijvoorbeeld voor ‘Naar school vertrekken’
08:15, 10 minuten vooraf en een laatste waarschuwing van 3 minuten.
Kies de schooldagen bij de taak of routine en druk op **Opslaan**. Om 08:05 verschijnt
één aftelklok op elk geopend dashboard zolang er nog iemand moet afronden.
De herinnering volgt de actuele planning en heeft een eigen tijdstip, ook bij routines
zonder tijdvenster. Vink de optie uit en sla op om de herinnering te verwijderen.
Losse herinneringen uit de eerdere ontwikkelversie zijn inactief. Stel ze opnieuw in bij de gewenste taak of routine.

Laat het dashboard open en het apparaat wakker. Tik na het laden op het scherm
om browsergeluid mogelijk te maken. Controleer het volume met **Geluid testen**.
Bij de start om 08:05, de laatste waarschuwing om 08:12 en op nul om 08:15 klinken tonen.
De klok wordt oranje bij de waarschuwing. Kies hiervoor minder minuten dan de voorlooptijd
of vul 0 in om de waarschuwing over te slaan. De klok blijft
na afloop nog 30 seconden zichtbaar. **Stop voor nu** stopt alle zichtbare
aftelklokken in dit tabblad voor deze keer. Een gesloten of slapende browser
ontvangt geen pushmeldingen.

## Handmatige timers

Open **Timer** in de onderste menubalk (ook beschikbaar in kindmodus). Kies
Doeltimer of Gewone timer en 2, 3, 5, 10 of 15 minuten. Met de plus-
en minknop kun je de duur aanpassen van 1 tot 180 minuten. Je kunt eventueel
nul, één of meerdere kinderen selecteren via hun profielfoto. De doeltimer
vinkt standaard alle kinderen aan, ook in kindmodus. Bij de gewone timer
is in kindmodus het actieve kind voorgeselecteerd. Er is geen naamveld of
geluidsinstelling.

De timer opent schermvullend. Met **Minimaliseren** blijft de klok in de
menubalk aftellen; tik op de klok om hem weer groot te tonen. Pauzeren,
hervatten, een extra minuut toevoegen en stoppen zijn mogelijk. Bij een
doeltimer wordt de klok rood in de laatste minuut. Tik op de profielfoto
van ieder kind dat klaar is; zodra iedereen klaar is, stopt de timer. Bij ingestelde punten volgt
eerst een beoordeling; na bevestiging van succes verschijnt een vrolijke smiley. Zonder gekozen kinderen blijft **Klaar!** beschikbaar.
De gewone timer houdt zijn normale kleur en toont bij afloop een neutrale
klok. De doeltimer waarschuwt met geluid bij één minuut en tien seconden
resterend. Het startsignaal en de waarschuwingen klinken luider. Als de tijd
om is, spelen beide timers het geluid van een voltooide routine, inclusief
de kerstvariant in kerstmodus. De eindmelding blijft
staan totdat je die sluit.

Alleen bij een doeltimer met geselecteerde kinderen kun je 0–10 punten
per kind instellen (standaard 0). Bij behalen verdient het kind dit aantal
punten; bij niet behalen worden hetzelfde aantal punten afgetrokken.
Samen vraagt per kind of het doel behaald is, ook als iedereen eerder klaar
is en er punten zijn ingesteld. Voordat je bevestigt, zie je de exacte
plus- en minpunten per kind en de totalen. Beide boekingen vereisen een
geldige beheersessie; anders vraagt Samen om het beheerwachtwoord. Een
tijdelijk via de timer geopende beheersessie wordt na de poging weer gesloten.
Bij onvoldoende saldo is de aftrek beperkt tot beschikbare, niet-gereserveerde
punten. De puntenhistorie vermeldt **Doeltimer – doel behaald** of
**Doeltimer – doel niet behaald**.
Stoppen of verlengen veroorzaakt geen puntenwijziging. Later beoordelen
bewaart de beslissing; bij onzekere netwerkuitkomsten kan exact dezelfde
boeking veilig opnieuw worden bevestigd. Een al vóór de update gestarte
minpuntentimer behoudt zijn oorspronkelijke regels.

Er is één actieve handmatige timer per browsertabblad. Herladen van dat
tabblad behoudt de resterende tijd, maar toont de lopende timer geminimaliseerd.
Er vindt geen synchronisatie tussen apparaten plaats. De timer is geen pushmelding: als het apparaat slaapt
kan geluid pas bij hervatting optreden. Het browser- en apparaatvolume en
het autoplaybeleid blijven van toepassing (tik opnieuw na herladen indien nodig).
Dit staat los van geplande taak- en routineherinneringen.

## Installeren via Docker Hub

De kant-en-klare image staat op [Docker Hub: ruudv/family-dashboard](https://hub.docker.com/r/ruudv/family-dashboard).
Je hoeft de broncode niet te downloaden of zelf te bouwen.

Compose gebruikt standaard `ruudv/family-dashboard:latest`. De image ondersteunt
**Linux amd64 (Intel/AMD 64-bit)**, waaronder de Synology DS918+, en **Linux arm64**.
Zet `DASHBOARD_IMAGE=ruudv/family-dashboard:0.6.0` om een versie vast te zetten.

### Docker Compose

Benodigd: een Docker-host met Docker Compose v2. Maak een lege installatiemap en
sla onderstaande configuratie op als `compose.yaml`:

```yaml
services:
  storage-init:
    image: ${DASHBOARD_IMAGE:-ruudv/family-dashboard:latest}
    user: "0:0"
    command:
      - python
      - -c
      - |
        import os, stat
        def fail(error):
            raise error
        for directory in ("/data", "/cache"):
            for _, _, files, parent in os.fwalk(directory, follow_symlinks=False, onerror=fail):
                os.fchown(parent, 10001, 10001)
                os.fchmod(parent, 0o700)
                for name in files:
                    if not stat.S_ISREG(os.stat(name, dir_fd=parent, follow_symlinks=False).st_mode):
                        continue
                    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
                    try:
                        info = os.fstat(fd)
                        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                            raise RuntimeError("Opslag bevat een onveilig bestand of hardlink")
                        os.fchown(fd, 10001, 10001)
                        os.fchmod(fd, 0o600)
                    finally:
                        os.close(fd)
    volumes: &storage
      - ${DATA_VOLUME:-family-data}:/data
      - ${CACHE_VOLUME:-family-cache}:/cache
    network_mode: none
    read_only: true
    cap_drop: [ALL]
    cap_add: [CHOWN, FOWNER, DAC_OVERRIDE]
    security_opt:
      - no-new-privileges:true
    healthcheck:
      disable: true
    restart: "no"
  dashboard:
    image: ${DASHBOARD_IMAGE:-ruudv/family-dashboard:latest}
    depends_on:
      storage-init:
        condition: service_completed_successfully
    ports:
      - "${PORT:-8080}:8080"
    environment:
      ADMIN_PASSWORD: ${ADMIN_PASSWORD:?Stel ADMIN_PASSWORD in via .env}
      TZ: ${TZ:-Europe/Amsterdam}
      COOKIE_SECURE: ${COOKIE_SECURE:-false}
      CACHE_MB: ${CACHE_MB:-128}
      DATA_DIR: /data
      CACHE_DIR: /cache
    volumes: *storage
    restart: unless-stopped
    init: true
    read_only: true
    tmpfs:
      - /tmp:size=32m
    cap_drop: [ALL]
    security_opt:
      - no-new-privileges:true
volumes:
  family-data:
  family-cache:
```

Maak daarnaast een bestand `.env` met een eigen, uniek beheerwachtwoord:

```dotenv
ADMIN_PASSWORD=kies-hier-een-eigen-uniek-wachtwoord
PORT=8080
TZ=Europe/Amsterdam
COOKIE_SECURE=false
CACHE_MB=128
```

Start vanuit die map:

```sh
docker compose pull
docker compose up -d
docker compose ps
```

Open `http://<serveradres>:8080`, open beheer en meld je aan met je gekozen
wachtwoord. Voeg daarna je gezinsleden toe. Een nieuwe installatie start leeg;
CalDAV, Home Assistant en Immich zijn optioneel.

### Portainer / Synology

Kies in de Docker-omgeving van Portainer **Stacks → Add stack → Web editor**,
geef de stack bijvoorbeeld de naam `family-dashboard` en plak dezelfde YAML.
Voeg onder **Environment variables** de waarden uit het bovenstaande
`.env`-voorbeeld toe, met je eigen `ADMIN_PASSWORD`. Je kunt hiervoor ook
**Load variables from .env file** gebruiken. Klik daarna op **Deploy the stack**.

De benoemde volumes worden door Docker aangemaakt; handmatig mappen maken op de
NAS is voor deze configuratie niet nodig. Bij een private Docker Hub-repository
moet je eerst Docker Hub met je account toevoegen aan de registries in Portainer.
Voor installatie door anderen zonder account moet de image-repository publiek zijn.

Voor Portainer en de opdrachtregel gebruik je hetzelfde [compose.yaml](compose.yaml).
Er is geen apart Portainer-bestand nodig. Standaard gebruikt het Docker-volumes.
Wil je eigen hostmappen, stel dan in Portainer **beide** variabelen in op absolute
paden van de Docker-host:

```dotenv
DATA_VOLUME=/srv/family-dashboard/data
CACHE_VOLUME=/srv/family-dashboard/cache
```

Dit zijn generieke voorbeelden: vervang ze door je eigen bestaande opslagpaden.
Stel `PORT` in op de poort waarop je bestaande installatie bereikbaar is.
**Bij overstappen van een oudere Portainer-configuratie:** behoud dezelfde stacknaam,
zet de bestaande `source` van `/data` in `DATA_VOLUME`, die van `/cache` in
`CACHE_VOLUME`, en behoud `PORT` en `ADMIN_PASSWORD`. De oude `STORAGE_ROOT`-variabele
wordt niet meer gebruikt. Zonder de padvariabelen gebruikt Compose de standaardvolumes;
je bestaande gegevens worden dan niet automatisch meegenomen.

Gebruik aparte lokale mappen voor deze applicatie. Bij de korte volumesyntax kan
Docker een ontbrekende hostmap automatisch aanmaken; controleer de paden dus vóór
deployment om een onbedoelde lege installatie te voorkomen. Eigen paden en geheimen
horen uitsluitend in je lokale `.env` of Portainer, niet in de gedeelde YAML.

### Waarom een tijdelijke opslagcontainer?

De service `storage-init` bereidt bij deployment beide opslagmappen inclusief
submappen en gewone bestanden voor: UID/GID 10001, maprechten 0700 en bestandsrechten
0600. Dit voorkomt de SQLite-opstartfout bij lege hostmappen die van een andere
gebruiker zijn, zonder handmatig `chown` uit te voeren. Hiervoor draait alleen
de korte voorbereidingsservice als root, met uitsluitend `CHOWN`, `FOWNER` en `DAC_OVERRIDE`, zonder
netwerk of beheerwachtwoord. Het dashboard wacht op een geslaagde voorbereiding en
blijft als gewone gebruiker draaien, zonder extra capabilities.
`storage-init` met status **Exited (0)** is normaal; de container blijft zichtbaar
als gestopte service. Hij is tijdelijk actief en wordt niet automatisch verwijderd.
Alleen `dashboard` blijft actief.

We houden deze werkende oplossing aan om de extra rechten buiten de webappcontainer
te houden en dezelfde bestaande image te kunnen gebruiken. Het is een bewuste afweging:
de Compose-configuratie krijgt één service en een opstartafhankelijkheid erbij.
Een opstartscript binnen de image is ook mogelijk, maar is voor deze installatie niet
nodig. Dit is geen verplicht Docker-patroon en de hulpservice is geen databaseserver.

Er hoeft geen database klaar te staan: het dashboard maakt `family.db` met het schema
en lege begininstellingen zelf aan. Bestaande databasebestanden worden niet vervangen.
Ook een teruggezette database en eventuele SQLite-nevenbestanden krijgen de juiste
eigenaar en rechten. De inhoud blijft ongewijzigd. Stop het dashboard voordat je een
consistente databaseback-up terugzet en laat daarna `storage-init` opnieuw uitvoeren
door de stack te deployen. Zie [Back-up en herstel](#back-up-en-herstel).

De voorbereiding volgt geen symbolische links en slaat speciale bestanden over.
Hardlinks naar gewone bestanden worden geweigerd, zodat een eigenaarswijziging niet
via een gedeelde inode buiten de opslag doorwerkt. `DAC_OVERRIDE` is alleen tijdens
de voorbereiding nodig om ook afgeschermde submappen en teruggezette bestanden te
kunnen openen. Gebruik daarom uitsluitend eigen opslagmappen voor deze applicatie.
Als het bestandssysteem eigenaarswijzigingen weigert (bijvoorbeeld door NAS-ACL's of
een netwerkshare), faalt de voorbereiding en start het dashboard niet. Controleer
dan de logs van `storage-init` en de NAS-rechten; SQLite hoort op lokale NAS-opslag.
Deze opstartafhankelijkheid vereist Docker Compose / Portainer Docker Standalone,
niet Docker Swarm.

### Opslag, bestaande instellingen en updates

`/data` bevat de SQLite-database met gezinsgegevens, gezamenlijke instellingen en
integratiegeheimen. `/cache` bevat vervangbare foto's. Beide staan in volumes en
blijven bij containervervanging behouden. Gebruik **geen** `docker compose down -v`:
dat verwijdert de volumes.

Een bestaande configuratie verhuis je via een consistente databaseback-up,
plus je eigen omgevingsvariabelen. Volg [Back-up en herstel](#back-up-en-herstel);
kopieer geen live databasebestand. Browservoorkeuren onder **Dit scherm**
worden bij een nieuw adres opnieuw ingesteld. Bij herstel is
`family-backup.db` de naam van je back-upbestand, niet de naam van de actieve database.

Maak vóór een update een back-up en voer `docker compose pull` en
`docker compose up -d` uit. Gebruik je een vaste versietag, wijzig die dan eerst
naar de gewenste versie. Kies in Portainer **Update the stack** en laat Portainer
de image opnieuw ophalen.
Behoud dezelfde stacknaam en volumes. Herlaad na de update het dashboard op
apparaten waar het nog openstaat. Gewijzigde frontendbestanden krijgen een
nieuw adres, zodat de browser de bijbehorende navigatie en opmaak ophaalt.

Gebruik deze versie op een vertrouwd thuisnetwerk en stel geen publieke
router-port-forward in. Stel `COOKIE_SECURE=true` in als je uitsluitend HTTPS gebruikt.
Zie [Configuratie](#configuratie) voor eigen opslagpaden en schrijfrechten.

## Zelf bouwen met Docker Compose

Benodigd: Docker Engine met Compose v2. Met de Dockerfile kun je zelf voor Linux amd64 of arm64 bouwen. De Docker Hub-image voor 0.3.0 ondersteunt amd64 en arm64. Beide builds en containerstart zijn lokaal op een Mac gecontroleerd, amd64 via emulatie. Uitvoering op een fysieke NAS is nog niet geverifieerd. Er zijn geen Node-, Python- of NAS-ontwikkeltools op de Docker-host nodig.

1. Clone [de GitHub-repository](https://github.com/ruudverheijden/family-dashboard) of kopieer deze projectmap naar de server.
2. Kopieer `.env.example` naar `.env`. Vervang `ADMIN_PASSWORD` door een eigen wachtwoord. Pas eventueel `PORT` aan.
3. Start in de projectmap:

   ```sh
   BUILDX_GIT_INFO=false docker build -t family-dashboard:local .
   DASHBOARD_IMAGE=family-dashboard:local docker compose up -d --pull never
   docker compose ps
   ```

4. Open `http://<serveradres>:8080` in een browser (of de ingestelde poort). Open de beheerknop rechtsboven, meld je aan en voeg gezinsleden toe. De app start leeg: geen fictief gezin en geen voorbeeldafspraken in je echte database.

De standaardpoort luistert op de netwerkinterfaces van de Docker-host. Beperk inkomend verkeer met de hostfirewall tot je vertrouwde thuisnetwerk en stel geen router-port-forward of andere publieke toegang in. Gebruik deze versie alleen op een vertrouwd thuisnetwerk. Een internetverbinding is alleen nodig voor installatie/updates of wanneer de gekozen integraties extern draaien. Lokale taken, routines en boodschappen werken zonder internet zolang de server bereikbaar is.

## Configuratie

| Instelling | Plaats | Betekenis |
|---|---|---|
| `ADMIN_PASSWORD` | `.env` | Beheerwachtwoord; wijzigen vereist containerherstart |
| `DASHBOARD_IMAGE` | `.env` / Portainer | Image voor beide services; standaard `ruudv/family-dashboard:latest` |
| `DATA_VOLUME`, `CACHE_VOLUME` | `.env` / Portainer | Optionele absolute hostpaden; standaard benoemde Docker-volumes |
| `PORT` | `.env` | Gepubliceerde poort; standaard 8080 |
| `TZ` | `.env` | Containertijdzone; standaard Europe/Amsterdam |
| Tijdzone | Beheer → Dashboard | Functionele agenda-/uitvoeringstijdzone, standaard Europe/Amsterdam |
| Logo en teksten | Beheer → Dashboard | Titel, subtitel en gezinsfoto voor de header; foto’s worden verkleind in SQLite opgeslagen |
| `COOKIE_SECURE` | `.env` | `true` bij uitsluitend HTTPS; standaard `false` voor lokaal HTTP |
| `CACHE_MB` | `.env` | Bovengrens vervangbare fotocache; standaard 128 MB |
| CalDAV, Contacten, HA en Immich | Beheer → Koppelingen | Gezamenlijke instellingen, persistent in SQLite |
| Donkere modus, kerstmodus en fotoweergave | Beheer → Dit scherm | Alleen deze browser, in localStorage |

De volumes `family-data` en `family-cache` bevatten respectievelijk database/configuratie en vervangbare foto’s. Compose geeft ze een projectprefix. Voor eigen opslagpaden kunnen de volumemounts worden gewijzigd; de container draait als UID/GID 10001 en moet daar kunnen schrijven. Gebruik een lokale schijf voor SQLite, geen databasebestand op SMB/NFS.

Open **Beheerinstellingen** via het tandwiel. **Gezin** is de startpagina. Onder
**Punten en beloningen** staan openstaande aanvragen bovenaan, gevolgd door
beloningen, het gezamenlijke spaardoel en spelprijzen. Met **Opslaan** bewaar je
de wijzigingen op de huidige pagina. Kies **Terug naar dashboard** om verder te
gaan op dezelfde plek, of **Vergrendelen** om ook de beheersessie te beëindigen.
Beheer heeft een eigen adres onder `/beheer`. Bewaar een link naar het gewenste
onderdeel als bladwijzer. Bij het openen van de link vraagt Samen zo nodig het
beheerwachtwoord en opent daarna het gekozen onderdeel.

### Optionele privéagenda via CalDAV

Een CalDAV-koppeling is niet nodig voor de gezinsplanner: taken en routines worden lokaal beheerd en verschijnen vanzelf op hun geplande datum in het agendaoverzicht. Voeg alleen een CalDAV-account toe als je ook privéafspraken uit een externe agenda wilt zien.

Open **Beheer → Koppelingen → Agenda → Account toevoegen**, vul een CalDAV-serveradres, gebruikersnaam en wachtwoord in en kies **Agenda’s ophalen**. Selecteer agenda’s, wijs een gezinslid toe en sla op. Meerdere accounts zijn mogelijk. Bij hetzelfde serveradres behoudt een leeg wachtwoord het bestaande geheim. Vul bij wijziging van het CalDAV-serveradres opnieuw het wachtwoord in; verwijderen van het account verwijdert ook de gekoppelde lokale agenda’s.

Synchronisatie gebeurt bij het starten en daarna elke drie minuten (plus looptijd), of met **Nu synchroniseren**. Ook die knop respecteert voor CalDAV de minimumafstand van drie minuten tussen synchronisatiestarts. De app vervangt de lokale kopie pas nadat alle geselecteerde agenda’s van dat account succesvol zijn opgehaald. Wijzigingen en verwijderingen worden zo zonder extra kopieën verwerkt. Bij fouten blijft de vorige kopie staan en worden fout en laatste succesmoment getoond. Het venster loopt van 90 dagen terug tot ongeveer één jaar vooruit. Agenda’s daarbuiten worden niet geladen.

Afspraken worden niet lokaal aangemaakt of gewijzigd; CalDAV blijft de bron. Raadpleeg de [python-caldav zoekdocumentatie](https://caldav.readthedocs.io/stable/caldav/collection.html) voor het gebruikte protocolpad. De gebruikte bibliotheek verwerkt herhalingen lokaal met `recurring-ical-events`.

### Verjaardagen uit contacten

Open **Beheer → Koppelingen → Contacten**. Voeg zoveel Infomaniak/CardDAV- en
Google-accounts toe als nodig (maximaal 30). Alle toegankelijke adresboeken
van ieder CardDAV-account en alle opgeslagen Google-contacten worden gelezen.
Gebruik een rechtstreeks CardDAV-adresboekadres als je één specifieke lijst
wilt koppelen. Contacten zonder geldige geboortedatum worden overgeslagen.

**Infomaniak**

Volg de [synchronisatiehandleiding van Infomaniak](https://www.infomaniak.com/nl/support/faq/1544/).
Gebruik het serveradres `https://sync.infomaniak.com`, de daar getoonde
gebruikersidentificatie (bijvoorbeeld AB12345) en een app-wachtwoord.

**Google Contacts**

Google gebruikt OAuth 2.0 met de People API. De installatie
gebruikt een eigen OAuth-client; een gewoon Google- of app-wachtwoord volstaat
hier niet. Eenmalige configuratie per Google Cloud-project:

1. Maak een project in de [Google Cloud Console](https://console.cloud.google.com/)
   en schakel de **People API** in.
2. Configureer het OAuth-toestemmingsscherm en de scope
   `https://www.googleapis.com/auth/contacts.readonly`. Voeg zo nodig je account
   toe als testgebruiker. Voor een blijvende koppeling moet de OAuth-app buiten
   de testmodus staan; refresh tokens van externe apps in testmodus kunnen na
   zeven dagen verlopen. Google kan aanvullende verificatie of toestemming tonen.
3. Maak een OAuth-client van het type **Web application**, met als toegestane
   redirect-URI `https://developers.google.com/oauthplayground`.
4. Open de [OAuth 2.0 Playground](https://developers.google.com/oauthplayground/),
   open het tandwiel en kies **Use your own OAuth credentials**. Gebruik jouw
   client-ID en clientgeheim. Kies de bovenstaande alleen-lezen contactenscope,
   autoriseer met het gewenste Google-account en wissel de code in voor tokens.
5. Plak het client-ID, clientgeheim en **refresh token** in Samen bij
   **Google Contacts toevoegen**. Gebruik voor een tweede Google-account een
   afzonderlijke autorisatie. Bewaar geheimen uitsluitend in beheer.

Zie [Google People API](https://developers.google.com/people/api/rest/v1/people.connections/list/)
en [OAuth 2.0](https://developers.google.com/identity/protocols/oauth2) voor de
providervereisten. Samen haalt automatisch nieuwe access tokens op. Bij
verlopen of ingetrokken toestemming kun je het refresh token vernieuwen.

Sla de instellingen op en synchroniseer. Synchronisatie loopt vervolgens
ongeveer iedere zes uur; druk op **Nu synchroniseren** voor een directe
verversing. Iedere accountverversing publiceert atomair. Bij een verbindingsfout
blijven eerder opgehaalde verjaardagen beschikbaar. Bij verwijderen of wijzigen
van toegangsgegevens wordt de oude contactkopie ingetrokken.

Per contact bewaart Samen lokaal alleen naam, geboortedatum en technische
identificatie/afhandelingsinformatie. Dubbele namen met dezelfde dag en maand
worden samengevoegd (hoofdletterongevoelig), met voorkeur voor een bekend
geboortejaar. Bij gelijknamige personen met dezelfde verjaardag kan dit een
dubbele match opleveren. Contacten kun je in beheer individueel uitsluiten.

Verjaardagen staan in de rij **Hele dag** van de agenda. De melding verschijnt
standaard om 07.00 uur in de ingestelde tijdzone. Afhandelen geldt voor het hele
gezin en alle schermen; de afspraak blijft in de agenda staan. Gemiste meldingen
vanaf de eerste succesvolle synchronisatie blijven zichtbaar tot afhandeling.
Een nieuw kalenderjaar heeft een nieuwe melding. Op 29 februari geboren personen
worden in niet-schrikkeljaren op 28 februari getoond. Agenda, melding, tijdstip
en leeftijd zijn afzonderlijk instelbaar. Foto's en telefoonnummers worden niet
opgeslagen en Samen verstuurt geen felicitaties.

Volledige back-ups bevatten de contactkopie en OAuth-/CardDAV-geheimen.
Testkopieën bevatten deze gegevens niet, ook niet met de agenda-optie.
Na herstel van een volledige back-up blijven contacten gepauzeerd tot je de
koppelingen hervat.

### Samen sparen

Open **Beheer → Punten en beloningen → Spaardoel beheren** en kies een titel, pictogram en het aantal sterren dat jullie nodig hebben. Er kan één doel tegelijk openstaan. Kinderen zien de gezamenlijke voortgang op het tabblad **Beloningen** en kiezen zelf hoeveel beschikbare sterren ze bijdragen. Gereserveerde sterren blijven beschikbaar voor de bijbehorende beloningsaanvraag.

Bij een vergissing kan de beheerder een bijdrage terugboeken. Annuleren geeft alle nog ingelegde sterren terug. Als het doel is bereikt kan een ouder het afronden. Daarmee zijn de bijgedragen sterren besteed en komt er ruimte voor een nieuw doel. Eerdere doelen staan onder **Spaardoel beheren**. Bijdragen volgen, net als het besteden van sterren aan spelletjes, het gekozen kinderprofiel op het gedeelde scherm.

### Weer

Open **Beheer → Dashboard → Weer**, vink **Weer naast de klok tonen** aan en sla op. Amsterdam is de standaardlocatie. Zoek en selecteer desgewenst eerst een andere plaats. Bij uitval van de zoekdienst gebruikt Samen een lokale lijst met Nederlandse steden. Staat je plaats daar niet bij, kies dan **Locatie handmatig invoeren**, vul de naam en decimale coördinaten in en klik op **Locatie gebruiken** voordat je opslaat. Alle schermen gebruiken die plaats. Tik op het weersymbool naast de klok voor de verwachting per uur en per dag.

De server heeft uitgaande HTTPS-toegang nodig tot `geocoding-api.open-meteo.com` voor het zoeken en tot `api.open-meteo.com` voor de verwachting. Bij zoeken gaat de ingevoerde plaatsnaam naar Open-Meteo. Voor de verwachting stuurt de server de geselecteerde coördinaten en tijdzone. De server deelt de verwachting 15 minuten tussen de schermen. Bij uitval toont hij de laatst bekende verwachting maximaal drie uur na de geslaagde ophaling, met een melding. Daarna toont hij dat het weer tijdelijk niet beschikbaar is. Na een serverherstart wordt de verwachting opnieuw opgehaald.

### Dashboard en kindmodus

Samen opent met Immich boven en de Kalender onder. De horizontale tabs in de bovenbalk wisselen
tussen **Immich** en **Home Assistant**. Op smalle schermen tonen ze alleen hun pictogrammen. De vaste navigatie onderaan wisselt
tussen **Kalender**, **Spelletjes** en **Boodschappen**. Onder Kalender staan
**Agenda**, **Taken**, **Routines** en **Beloningen**.

Tik naast de mediatabs op **Vergroten** om Immich of Home Assistant de ruimte tussen de
menubalken te geven. De bovenste tabs blijven werken. Zoomgebaren met twee vingers zijn geblokkeerd zodat beide menubalken in beeld blijven. Je kunt gewoon met één vinger scrollen. Kies **Sluiten** of gebruik
een knop in de onderbalk om terug te keren naar de schermverdeling. Esc werkt ook wanneer
de focus in Samen staat. Hetzelfde Home Assistant-frame en dezelfde
diavoorstelling blijven actief. De gekozen
kalenderdatum en de scrollpositie blijven bewaard. Zonder
opgeslagen voorkeur opent de agenda op een smal scherm in dagweergave, op een
breder scherm in portretstand met drie dagen en in landschap met een week.

Versleep de scheiding tussen beide panelen met een vinger of muis. Met de focus
op de scheiding verstellen de pijltjestoetsen de hoogte. Standaard krijgt het
bovenpaneel 40% van de ruimte tussen de menubalken. De browser onthoudt de
verhouding per schermoriëntatie. Via **Beheer → Dit scherm** kun je die waarden
aanpassen, herstellen of vergrendelen. Beheer staat rechtsboven.

Daar stel je ook in of het bovenpaneel na inactiviteit naar Immich wisselt.
De timer volgt de bediening in het bovenpaneel. Bij een vergroot bovenpaneel of
focus in het HA-frame blijft het gekozen paneel staan.

Tik linksonder in de menubalk op een kinderprofiel voor Kindmodus. In het onderste paneel staan
**Mijn dag** en **Spelletjes**. Bovenin blijven Immich en Home Assistant beschikbaar.
Tik linksonder op het kruisje **Kindmodus sluiten**
om terug te gaan naar de eerdere gezinsweergave. Afgevinkte taken en
routinestappen zijn in Kindmodus vergrendeld. Voor een correctie kun je Kindmodus
sluiten en de taak of stap in de gezinsweergave heropenen.

### Kerstmodus

Onder **Beheer → Dit scherm → Kerstmodus** kies je **Uit**, **Automatisch**
of **Aan**. Standaard staat deze op Automatisch, actief van 6 december tot en met
6 januari in de ingestelde tijdzone. De keuze wordt per browser bewaard.
Op brede schermen krijgt het logo een getekende kerstmuts en verschijnt rechts
een besneeuwde dennentak met besjes. Bij het openen van het dashboard of het
inschakelen van de kerstmodus dwarrelen er ongeveer acht seconden sneeuwvlokken.
De ondertitel telt af naar kerst. Op 25 en 26 december verschijnt een kerstgroet.
Vanaf 27 december tot en met 6 januari verschijnt “Kerstsfeer in huis”.
Die ondertitel verschijnt ook bij handmatig inschakelen buiten december.
In de agenda krijgen 24, 25 en 26 december een ster, dennenboom en belletjes.

In Kindmodus hangt iedere voltooide routinestap een bal in de boom. Na de
laatste stap verschijnt de piek. Heropenen vanuit de gezinsweergave verwijdert de bijbehorende bal;
herladen toont de opgeslagen voortgang. Nieuwe ballen wiebelen kort. Bij verminderde beweging staan de boom en de
dennentak stil. De gesloten Foto-memorykaarten krijgen een getekende
cadeauverpakking met een rood lint.

Bij het afronden van de laatste routinestap in Kindmodus verschijnen
kersticoontjes en klinkt de kerstman met ‘ho ho ho’. De opname is
[Santa Claus, Oh Oh Oh #1](https://bigsoundbank.com/santa-claus-oh-oh-oh-1-s2074.html)
van Joseph Sardin (CC0), lokaal meegeleverd als MP3.

### Home Assistant

Open **Beheer → Koppelingen → Home Assistant**. Klik na het opslaan op **Dashboard testen** om het
ingestelde dashboard op dit scherm te openen. Zie je een inlogscherm of blijft
de voorvertoning leeg, dan kun je Home Assistant ook in een nieuw tabblad
openen. Met **Wat zie je?** leg je je waarneming vast voor dit browsertabblad.
Dat resultaat vervalt bij herladen of bij wijziging van het dashboardadres. De tab Home Assistant in de bovenbalk toont je dashboard rechtstreeks in het bovenpaneel van Samen. Kies **Vergroten** voor de ruimte tussen de menubalken. De app haalt geen HA-entiteiten op en rendert ze niet zelf; je maakt en beheert de inhoud en bediening volledig in Home Assistant.

1. Open **Beheer → Home Assistant-dashboard**.
2. Vul het HA-serveradres in, bijvoorbeeld `http://homeassistant.local:8123` (zonder `/api` of dashboardpad).
3. Stel het dashboardpad in. Standaard is dit `/lovelace/0`; voor een eigen dashboard gebruik je het pad uit Home Assistant, bijvoorbeeld `/dashboard-gezinsdashboard/overzicht`.
4. Sla de instellingen op en open de tab **Home Assistant**.

Je browser moet het ingestelde HA-adres kunnen bereiken en zo nodig al bij Home Assistant zijn aangemeld. De browser- en HA-configuratie moeten het insluiten van het HA-dashboard toestaan. Gebruik op niet-vertrouwde netwerken HTTPS voor zowel Samen als Home Assistant.

Krijg je in Firefox de melding dat Home Assistant niet in een andere website mag worden ingesloten? Dan weigert de HA-server dit via `X-Frame-Options`; Samen kan die beveiligingsheader niet omzeilen. In Home Assistant 2026.8 en nieuwer kun je dit aanpassen via **Instellingen → Systeem → Netwerk → HTTP-server**: schakel **Send X-Frame-Options** uit en bevestig de herstart. In oudere versies voeg je aan `configuration.yaml` toe:

```yaml
http:
  use_x_frame_options: false
```

Herstart Home Assistant daarna. Gebruik dit alleen op een vertrouwd netwerk: uitschakelen vermindert bescherming tegen clickjacking. Als Home Assistant achter een reverse proxy staat, controleer dan ook of die niet zelf `X-Frame-Options` of een beperkende CSP `frame-ancestors`-header toevoegt.

### Immich

Open **Beheer → Koppelingen → Immich** en vul het basisadres **zonder `/api`** en een beperkte lees-API-sleutel met **`album.read`, `asset.read` en `asset.view`** in. Voer bij wijziging van het Immich-serveradres de API-sleutel opnieuw in. Kies **Albums ophalen**, selecteer expliciet de gewenste albums en sla op. Zonder selectie worden geen foto’s getoond. Oudere Immich-versies leveren foto's bij de albuminformatie; bij nieuwere versies haalt het dashboard alle pagina's op via `/api/search/metadata`, gefilterd op het geselecteerde album. Voor previews gebruikt het dashboard [asset previews](https://api.immich.app/endpoints/assets/viewAsset).

De backend vraagt previewafbeeldingen op (geen originele bestanden), bewaart maximaal de ingestelde cacheomvang en verwijdert cachebestanden zodra foto’s uit de toegestane selectie verdwijnen. De albums worden elke drie minuten vernieuwd. Als albumrechten niet gecontroleerd kunnen worden, stopt de fotolijst en wordt de cache geleegd. Afbeeldingen worden niet blijvend in de browsercache opgeslagen. De bronalbums en foto’s worden nooit gewijzigd. De diavoorstellingsbediening ligt over de foto. Met **Vergroten** toont Immich een fotowand op een egaal zwarte achtergrond die de volledige ruimte tussen beide menubalken vult. Standaard wisselen drie of vier foto’s elkaar om de tien seconden af. De foto’s verschijnen als losse klassieke fotoafdrukken, met een wit kader, lichte schaduw en een kleine willekeurige rotatie. Ook brede panoramafoto’s en staande foto’s behouden hun originele beeldverhouding. Bij de dynamische indeling verspringen foto’s of rijen subtiel waar extra ruimte beschikbaar is. Als Immich een opnamedatum of locatie (plaats en land) kent, verschijnt die in een grijs, handgeschreven onderschrift op de witte onderrand. Het ontbrekende deel wordt weggelaten. In **Beheer → Dit scherm → Fotowand in vergrootstand** stel je het aantal foto’s, de wisseltijd, de dynamische indeling en animaties in. In de normale bovenpaneelweergave wordt één foto getoond.

Onder **Beheer → Dit scherm** kun je een inactiviteitstimer aanzetten. Standaard is deze uit. Open formulieren, niet-opgeslagen boodschappen en het routinescherm verhinderen automatisch wisselen. Aanrakingen in de geïntegreerde HA-weergave tellen mee als activiteit.

## Uitvoeringen, conflicten en historie

Sjablonen en uitvoeringen zijn aparte records. Een achtergrondtaak maakt verlopen uitvoeringen aan tot vandaag (inhaalperiode maximaal twee jaar); niets wordt automatisch voltooid. Een gekozen datum maakt ook de bijbehorende uitvoeringen aan. Elke uitvoering bevat een snapshot van het sjabloon. Bij routines volgen toekomstige uitvoeringen zonder vinkjes, afvinkhistorie of puntenboekingen de actuele naam, stappen, personen, dagen en tijdvensters, ook als je die dagen al eerder hebt bekeken. Een oude geopende kaart moet eerst de nieuwe planning ophalen voordat je daarop verder kunt afvinken. Uitvoeringen van vandaag en eerdere dagen, en elke uitvoering met voortgang of afvinkhistorie, behouden hun snapshot. Ook na heropenen blijft die historie beschermd. Geannuleerde toekomstige uitvoeringen zonder voortgang verdwijnen uit de planning; hun opslagrecord blijft behouden. Bestaande taakuitvoeringen behouden hun snapshot bij bewerken en archiveren. In het takenoverzicht worden wel de actuele titel, het pictogram, de beschrijving en punten van het sjabloon getoond, zodat een bewerkte taak direct herkenbaar is.

Het routineoverzicht toont uitsluitend routines voor de geselecteerde dag. Een lege dag
biedt een knop naar de eerstvolgende ingeplande routinedag voor het gezin,
wanneer die bestaat. **Routines beheren** toont de volledige planning met personen,
weekdagen, startdatum en tijdvensters; daar kun je routines bewerken of archiveren.

De weekagenda loopt van maandag tot en met zondag. Routines verschijnen vanaf
hun ingestelde startdatum op de gekozen weekdagen. Op zondag staan de komende
dagen dus in **Volgende week**, of kies **3 dagen** om vandaag en de twee volgende
dagen te zien. Teruggaan van Routines naar Agenda laadt direct het volledige
zichtbare bereik.

In de agenda staan routines met tijdvenster tussen de afspraken, met een eigen
routinepictogram en omlijning. Routines zonder tijdvenster staan boven het rooster.
Schakel bij het maken of bewerken **Tijdvenster gebruiken** uit voor een routine
zonder vaste tijd. Het leegmaken van beide tijdvelden schakelt dit ook uit. De kaarten tonen personen en voortgang; afgeronde routines blijven zichtbaar
als **Klaar**. Open een kaart om de stappen in een paneel af te vinken of te heropenen.
Dat gebruikt dezelfde dagelijkse voortgang als het routineoverzicht en de kindmodus.
Bij een kaart op een andere dag verandert ook de gedeelde datumselectie. Sluiten of
Escape brengt je terug naar de agenda. Een opslagfout wordt in het paneel getoond.

Een routinevenster is een aanwijzing, geen blokkering: je kunt een stap later alsnog afvinken. Vensters over middernacht worden in deze versie niet ondersteund. Niet-afgeronde taken blijven op hun eigen datum zichtbaar; er is nog geen apart overzicht voor alle achterstallige taken.

Wijzigingen gebruiken versienummers. Bij een conflict wordt de wijziging afgewezen en de nieuwste staat opgehaald. Formulierinvoer blijft staan; sluit het formulier en open het item opnieuw voordat je de wijziging opnieuw toepast. Gelijktijdig dezelfde taak voltooien levert één statuswijziging en één historie-item op. Identieke opnieuw verstuurde verzoeken met hetzelfde verzoeknummer worden niet opnieuw uitgevoerd.

Bij verbindingsverlies wordt geen succesvolle opslag gemeld. Er is geen offline wachtrij. Een verlopen beheersessie kan opnieuw worden geopend; bestaande integratiegeheimen komen niet naar de browser terug.

## Back-up en herstel

Samen maakt automatisch een volledige SQLite-dagkopie in `DATA_DIR/backups`
(in Docker `/data/backups`). Vanaf 03.00 uur in de ingestelde dashboardtijdzone
wordt één kopie per kalenderdag gemaakt, bijvoorbeeld
`samen-2026-12-09-v0.5.0.db`. Een lege back-upmap krijgt bij de eerste start meteen
een kopie. Bij een herstart na 03.00 uur wordt een ontbrekende dagkopie alsnog
gemaakt. Tijdens stilstand kunnen geen kopieën worden gemaakt.
De app bewaart vandaag en de voorgaande 13 kalenderdagen en ruimt oudere eigen
dagkopieën en herstelkopieën automatisch op. Andere bestanden blijven behouden.
Een mislukte poging wordt iedere minuut opnieuw geprobeerd en is zichtbaar in Beheer.

Open **Beheer → Back-up en herstel** om dagkopieën te downloaden, een herstel
voor te bereiden of een export te maken. Kies uit twee onversleutelde varianten.

- **Zonder integraties en geheimen** bevat gezinsleden,
  taken, routines, voortgang, boodschappen, puntenboekingen, spaardoelen,
  beloningen, aanvragen, spelprijzen en taak-/routine-/profielhistorie.
  Gezinsfoto, integratie-instellingen, weerlocatie, fotoverwijzingen,
  spelsessies, technische synchronisatiestatus en verzoekcache worden weggelaten.
  Profielfoto’s worden standaard weggelaten. Vink **Profielfoto’s meenemen**
  aan om de foto’s van de profielknoppen mee te nemen. Opgeslagen agenda-afspraken
  kunnen optioneel als offline momentopname mee.
  De namen en vrije teksten blijven echte privégegevens.
- **Volledige database** bevat alle SQLite-gegevens, inclusief integratiegeheimen
  en afbeeldingen in de database. De handmatige export ruimt ongebruikte
  SQLite-ruimte op in de kopie. `.env`, `ADMIN_PASSWORD`, Compose-instellingen
  en de losse Immich-fotocache vallen buiten de database. Bewaar voor herstel
  van een installatie ook je eigen omgevings- en Compose-configuratie.

Open **Een back-up herstellen**. Kies een beschikbare kopie of selecteer een
SQLite-bestand van maximaal 100 MiB met schema 3 of 4. De server schrijft de upload
naar tijdelijke privéopslag en ruimt die na afloop op. Stel bij gebruik van een
reverse proxy de uploadlimiet voor `/api/admin/backups/inspect` en
`/api/admin/backups/import` minstens even hoog in. De app controleert schema en
integriteit en toont eerst de inhoud in aantallen. Kies daarna **Huidige
database vervangen** en bevestig met **Back-up terugzetten**. Alle bestaande
gegevens en instellingen worden vervangen. Vooraf maakt Samen een volledige
`voor-import-…-v….db`-herstelkopie in dezelfde back-upmap. Tijdens het terugzetten
wachten andere verzoeken en achtergrondtaken. SQLite activeert de vervanging
in één transactie. Een ongeldige import wijzigt de actieve database niet.

Na import moet je opnieuw inloggen met het beheerwachtwoord van de doelinstallatie.
Integraties blijven gepauzeerd, ook na herstart. Klik in Beheer op **Koppelingen
hervatten** om de geïmporteerde instellingen weer te gebruiken. Instellingen
opslaan is tot die tijd geblokkeerd. Een testkopie heeft lege koppelingen.
Via **Herstellen voorbereiden** kun je ook een dag- of herstelkopie selecteren.

Alle bestanden zijn **onversleuteld**. De server gebruikt mappen met rechten
0700 en bestanden met rechten 0600. Downloads krijgen geen browsercache.
Bewaar downloads buiten Git en gesynchroniseerde projectmappen. De dagkopieën
staan op hetzelfde datavolume als de actieve database. Voor verlies van dat
volume is een download of NAS-back-up naar andere opslag nodig.

Het bestaande CLI-commando blijft beschikbaar voor een consistente handmatige
kopie vanuit de container. Gebruik een nieuwe naam per kopie.

```sh
docker compose exec dashboard python -m app.backup /tmp/family-backup.db
```

Herstel naar een lege installatie, vanuit de projectmap:

```sh
docker compose stop dashboard
docker compose run --rm --no-deps --user root \
  --cap-add DAC_OVERRIDE --cap-add CHOWN --cap-add FOWNER \
  -v "$(pwd)/backups:/restore:ro" dashboard \
  python -c "import pathlib,shutil,os; p=pathlib.Path('/data/family.db'); assert not p.exists(), 'Doel is niet leeg'; shutil.copyfile('/restore/family-backup.db',p); os.chown(p,10001,10001); os.chmod(p,0o600)"
docker compose up -d
```

Gebruik voor herstel een leeg datavolume. Behoud de oude installatie tot je de nieuwe hebt gecontroleerd. Controleer daarna gezinsleden, boodschappen, routinevoortgang en integraties. De applicatietest herstelt de back-up naar een lege map en verifieert gegevens én integratieconfiguratie. De Docker-volumeprocedure moet nog op een draaiende Docker-host worden uitgevoerd.

Alleen deze korte herstelopdracht krijgt extra bestandsrechten om een privéback-up
te lezen, naar de afgeschermde datamap te kopiëren en UID/GID 10001 in te stellen.
Het dashboard zelf behoudt zijn gewone gebruiker en verwijderde capabilities.


## Updates en ontwikkeling

Bij een installatie vanuit broncode: maak eerst een back-up. Vervang de broncode door de gewenste versie, bouw opnieuw met `BUILDX_GIT_INFO=false docker build -t family-dashboard:local .` en start met `DASHBOARD_IMAGE=family-dashboard:local docker compose up -d --pull never`. Zet voor latere beheeropdrachten ook `DASHBOARD_IMAGE=family-dashboard:local` in je lokale `.env`. Normale containervervanging behoudt de volumes. **`docker compose down -v` verwijdert gegevens** en hoort niet bij een update.

Databaseschema: versie 4 via `PRAGMA user_version`; schema 3 krijgt automatisch tabellen voor verjaardagen en afhandeling. Bestaande versie-1- en versie-2-databases krijgen bij starten automatisch ontbrekende tabellen voor punten, beloningsaanvragen, spelprijzen en spelsessies. De applicatie weigert een database met een nieuwere schemaversie. Downgraden na migraties gebeurt door herstel van een versiepassende back-up. Dependencyversies zijn vastgelegd in `requirements.txt`; de Python-basisimage is een onderhoudstag, nog niet op digest vastgezet.

### Lokaal starten

Maak een virtuele Python-omgeving aan en installeer de dependencies als dat
nog niet is gebeurd. Start daarna het dashboard vanuit de projectmap.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./tools/start-local
```

Open [het lokale dashboard](http://127.0.0.1:8765). Eén Uvicorn-proces serveert
de frontend, alle API's en de achtergrondtaken via hetzelfde app-entrypoint
als de NAS-container. Home Assistant opent in een iframe vanuit de browser.
De server haalt Immich en live weergegevens op. Voor een test van de
Linux-container gebruik je de Docker Compose-opstelling hierboven.

Geeft een eerder geopend adres onder `/beheer` na verversen de melding
`{"detail":"Not Found"}`, open dan het dashboardadres zonder `/beheer`.
Start de lokale server opnieuw na wijzigingen aan de Python-routes,
zodat rechtstreekse beheerlinks beschikbaar zijn.

Krijg je **Not Found** bij het importeren van een back-up, controleer dan de
versie op [de lokale healthcheck](http://localhost:8765/api/health). Herstel
via Beheer is beschikbaar vanaf 0.5.0. Stop een oudere lokale server in de
terminal waar die draait en voer vanuit de huidige projectmap opnieuw
`./tools/start-local` uit.

Het dashboard gebruikt standaard de submappen `data` en `cache` onder
`~/Library/Application Support/Family Dashboard/Testkopie`.
Het standaardwachtwoord is `admin`.
Gebruik indien nodig `DATA_DIR`, `CACHE_DIR`, `ADMIN_PASSWORD` of `LOCAL_PORT`
om deze opstelling aan te passen. Stel de koppelingen in via **Beheer**.
De server moet Open-Meteo via HTTPS kunnen bereiken om live weer te tonen.
Voor dagelijkse controle draait `./tools/test-local` de Python- en JavaScript-tests,
opmaakchecks en 20 Chromium-gevallen met fictieve gegevens. Gebruik
`--browser-only` voor alleen die browsercontrole, `--chrome` voor lokaal
geïnstalleerde Chrome of `--full-browser` voor alle regressies in de gekozen browser.

De lokale live acceptatie gebruikt echte integraties en aparte opslag. Voer
`./tools/test-local --live-only` uit om de privétestdiensten en accounts te maken
en de live proeven te draaien.
Je kunt die afzonderlijk voorbereiden met `.venv/bin/python tools/prepare_live.py --start`.
Wachtwoorden en tokens blijven in `.local-test/`, uitgesloten van Git en
Docker-builds.
Met `--container` wordt ook het dashboard uit de huidige broncode gebouwd en
via de productie-Compose-opstelling getest. Zie [de testinstructies](docs/TESTING.md#uitgevoerde-implementatie-van-de-lokale-testomgeving).

De uitgebreide Playwright-acceptatietests, browsermatrix en koppeling aan de oorspronkelijke requirements staan in [docs/TESTING.md](docs/TESTING.md). Deze tests draaien met afzonderlijke tijdelijke gegevens.

Voor ontwikkelchecks installeer je `.venv/bin/pip install -r requirements-dev.txt` en voer je `.venv/bin/ruff check .` uit. JavaScript-opmaak wordt gecontroleerd met `npm ci --ignore-scripts` en `npm run format:check`; Node/npm zijn alleen ontwikkelhulpmiddelen. De projectbrede Definition of Done staat in [AGENTS.md](AGENTS.md); de PR-template bevat dezelfde verificatiechecklist.

Gebruik **één Uvicorn-worker**: de beheersessies, integratiescheduler en foto-toelatingslijst zijn proceslokaal. De frontend gebruikt gewone HTML/CSS en native JavaScript-modules zonder bundler of npm-build. De moduleverdeling en onderhoudsafspraken staan in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). De GitHub Actions-workflow voert applicatietests, Ruff, JavaScript-syntaxcontrole en containerbuilds voor beide architecturen uit, plus een healthcheck op amd64.

## Publieke distributie

Code, voorbeeldconfiguratie en tests bevatten uitsluitend generieke of fictieve gegevens. `.env`, database, cache en back-ups staan in `.gitignore` en `.dockerignore`. De broncode staat op [GitHub](https://github.com/ruudverheijden/family-dashboard) en de gebouwde amd64- en arm64-image op [Docker Hub](https://hub.docker.com/r/ruudv/family-dashboard). De projectlicentie is **PolyForm Noncommercial 1.0.0**. Activeer vóór publicatie private vulnerability reporting. Zie [SECURITY.md](SECURITY.md).

### Publiceren via GitHub Actions

Gebruik de [ontwikkel- en releasewerkwijze](docs/DEVELOPMENT.md). Verhoog de
versie vanuit `app/version.py` met `.venv/bin/python tools/release_version.py patch`
(of `minor`/`major`/een versienummer); de tool synchroniseert het Docker-label.
Push een expliciete `release/vX.Y.Z`-releasekandidaat. De
[workflow](.github/workflows/release.yml) test die commit volledig, promoveert
bij groen de kandidaat naar `main`, maakt de Git-tag en publiceert `X.Y.Z` en
`latest` naar Docker Hub. Herstel een falende kandidaat vóór tagging op dezelfde
branch en met dezelfde versie. Gewone pushes naar `main` zonder versieverhoging
publiceren niet; een directe versieverhoging op `main` blijft compatibel.
De [handmatige API-start](docs/DOCKER_HUB.md#release-starten-en-herstellen-via-de-api)
is een herstelroute, geen handmatige tagpush.

### Handmatig bouwen

Voor een Docker Hub-release bouw je opnieuw vanuit de huidige broncode. De Docker-context
sluit ook geneste Python-cachebestanden uit: die kunnen lokale gebruikersnamen en paden
bevatten. Gebruik onderstaande opdracht om daarnaast de automatische Git-bronmetadata
(waaronder de repository-URL met accountnaam) weg te laten:

```sh
BUILDX_GIT_INFO=false docker build --pull -t family-dashboard:release .
```

De Dockerfile gebruikt Python 3.12 op Alpine 3.23 met musl en installeert beschikbare
Alpine-updates plus minimaal `zlib 1.3.2-r1`. Daarmee is CVE-2026-85091 verholpen;
glibc (CVE-2026-84243) is niet aanwezig. Bestaande gepubliceerde images worden hierdoor
niet bijgewerkt: bouw en publiceer een nieuwe versietag en vervang daarna de container
met behoud van de volumes. De eerder gepubliceerde tag `0.1.0` bevat deze wijziging niet; gebruik `0.3.0`.
Zie [containerverificatie](docs/VERIFICATION.md) voor de uitgevoerde scans en tests.

Versie `0.2.1` werkt daarnaast `python-dotenv` bij naar `1.2.2` voor
CVE-2026-28684. De build gebruikt `pip 26.2.2` en verwijdert pip na installatie
uit de runtime, inclusief de daarin gebundelde dependencies. Tag `0.2.0` bevat die
dependencyfixes nog niet. De volledige scan meldt nog CVE-2025-60876 in BusyBox wget;
Alpine heeft daarvoor nog geen als opgelost gemarkeerde pakketversie. De applicatie
roept wget niet aan. Zie de verificatie voor de volledige scanresultaten.

Voor CVE-2026-128089 (Denial of Service bij het verwerken van DNS-zonebestanden)
is `dnspython` in `requirements.txt` bijgewerkt naar `2.9.2`. Dit is een Python-dependency
van CalDAV, geen Alpine-pakket. Bouw en publiceer een nieuwe image en vervang de
bestaande container om de fix toe te passen; controleer de nieuwe image met Docker Scout.

Tag daarna dit nieuwe image met je Docker Hub-repository en versienummer. Publiceer geen
eerder gebouwd image of export van een draaiende container met gezinsgegevens. De naam van
je Docker Hub-account/repository blijft zichtbaar bij publicatie. Git-commits bevatten
afzonderlijk de auteursnaam en het e-mailadres; bepaal vóór openbare bronpublicatie of je
die wilt delen. De uitgevoerde controle en grenzen staan in
[docs/PRIVACY_AUDIT.md](docs/PRIVACY_AUDIT.md).


## Licentie

Samen wordt aangeboden onder de [PolyForm Noncommercial License 1.0.0](LICENSE) (SPDX: `PolyForm-Noncommercial-1.0.0`). De officiële licentietekst is ongewijzigd opgenomen en wordt ook in de container meegeleverd.

- Niet-commercieel gebruiken, aanpassen en delen is toegestaan onder de licentievoorwaarden, bijvoorbeeld voor een persoonlijk gezinsdashboard of hobbyproject.
- Commercieel gebruik wordt door deze licentie niet toegestaan; daarvoor is een afzonderlijke toestemming van de rechthebbende nodig.
- De licentie staat gebruik door de daarin genoemde organisaties, waaronder onderwijsinstellingen, liefdadigheidsorganisaties en overheidsinstellingen, expliciet toe ongeacht hun financieringsbron.
- Bij verspreiding moeten de licentievoorwaarden of hun URL en eventuele `Required Notice:`-vermeldingen behouden blijven.

De broncode is daarmee beschikbaar voor niet-commercieel gebruik; dit is geen onbeperkte open-sourcelicentie. De volledige [officiële voorwaarden](https://polyformproject.org/licenses/noncommercial/1.0.0) zijn leidend. Afhankelijkheden en andere componenten van derden behouden hun eigen licenties; deze projectlicentie wijzigt die niet.


## Spelletjes als puntenbeloning

Het eigen hoofdtabblad **Spelletjes** bevat Foto-memory, Dierenorkest,
Doolhofavontuur, Splitspalen, Zoek de verschillen en Woordenpret. Ook vanuit de kindmodus is er een knop naar de spelletjes.
Kies een gezinslid en tik op **Speel voor … punten**. Een aankoop schrijft de
punten direct af; er is geen aparte oudergoedkeuring. Punten die al voor een
gewone beloningsaanvraag gereserveerd zijn, kunnen niet worden uitgegeven.

Spelvensters, spelkeuzes en de stopbevestiging staan in de onderste helft van
het scherm. Het dashboard erboven blijft vaag zichtbaar. Op lage schermen kun
je binnen het venster scrollen. De viering na voltooiing vult het hele scherm.

Kies onder **Beheer → Punten en beloningen → Spelprijzen** een spel om de
prijs aan te passen (1–100.000 punten, standaard 5). Klik daarna op **Opslaan**. De prijs van een reeds gekochte sessie verandert niet.

- **Foto-memory:** kies vóór aankoop Makkelijk (6 paren, 12 kaarten), Normaal
  (8 paren, 16 kaarten) of Moeilijk (10 paren, 20 kaarten). De server kiest
  willekeurig foto's uit alle via Beheer geselecteerde Immich-albums, bij
  voorkeur foto's die dat gezinslid in het vorige Memory-spel niet had.
  Zijn er onvoldoende nieuwe foto's, dan worden alleen de benodigde
  paren hergebruikt. Een niveau is alleen beschikbaar als er genoeg foto's zijn.
  De browser controleert vóór aankoop of de gekozen foto's laden; bij een
  laadfout wordt niet gekocht. Foto's blijven onder de bestaande
  Immich-toegangscontrole vallen; er is geen aparte kopie of cache.
  Prijs, sessieduur en hervatten zijn gelijk voor alle niveaus.
- **Dierenorkest:** tik steeds een langere dierenreeks na, tot een reeks van 6.
  Bij ieder nieuw spel worden vier verschillende dieren willekeurig gekozen uit
  kikker, poes, hond, kuiken, koe, schaap, eend en varken. Dezelfde vier blijven
  gedurende het hele spel zichtbaar. Naast het aantal aangeklikte dieren toont
  één vakje per stap de voortgang: een juiste tik vult een vakje met een groen
  vinkje. Bij een nieuwe ronde of fout zijn de vakjes weer leeg.
  Bij een fout verschijnt 2 seconden een vervaagde **Oeps**-overlay met een kort
  foutgeluid. Daarna volgen de aftelling en dezelfde reeks opnieuw, zonder
  strafpunten. De visuele aanwijzingen werken zonder geluid. Iedere ronde begint met een **3–2–1**-overlay
  met vervaagde achtergrond, gevolgd door 1,5 seconde rust voordat het eerste
  dier verschijnt. De icoonknop
  Geluid staat standaard aan. **Geluid uit/aan** bovenin naast **Stoppen**
  schakelt zowel echte dieropnames
  als het foutgeluid. De opnames zijn lokaal opgeslagen, dus tijdens het spelen
  is geen externe geluidsdienst nodig. Zie [geluidsbronnen en licenties](docs/ORCHESTRA_AUDIO.md).
  De ruimere spelpopup heeft een 🎶-icoon bij de titel en extra ruimte tussen
  uitleg en dierenknoppen. De grote ronde pijlen bij **Opnieuw**, midden
  onderaan, herhalen de aanwijzingen. Na alle zes
  reeksen volgt dezelfde feestanimatie als bij routines, met de vier gekozen
  dieren als vliegende icoontjes (buiten de kerstmodus). Herlaad het dashboard
  in Fully Kiosk na een update zodat de nieuwe dierenselectie zichtbaar is.
- **Doolhofavontuur:** breng de muis naar de kaas in één willekeurig doolhof,
  met de grote schermpijlen in kruisvorm of de pijltjestoetsen.
- **Splitspalen:** kies vóór aankoop een totaal van 1 t/m 20. Vul rechts in de
  splitspaal het ontbrekende getal in met de cijfers 0–9, ⌫ om te wissen en het
  vinkje om te controleren. Ook antwoorden met twee cijfers zijn mogelijk.
  Er zijn maximaal zes unieke rijen; fouten kun je zonder straf opnieuw proberen.
- **Zoek de verschillen:** kies vóór aankoop 5, 7 of 10 verschillen. Vergelijk
  twee gelijk grote illustraties en tik een verschil in een van beide plaatjes
  aan. Een groene cirkel verschijnt in beide plaatjes en vult één vakje met
  een vinkje. Een fout kost geen extra punten. Je hebt drie hints per spel.
  Achttien lokaal meegeleverde kinderillustraties (waaronder een eenhoorn,
  een vossenbakkerij en een robotwerkplaats) hebben elk vijftien mogelijke
  afwijkingen. Elke nieuwe ronde kiest een ander thema dan je vorige spel
  en een willekeurige combinatie van details. Op zeer smalle staande schermen
  staan de plaatjes onder elkaar. Bij het verlopen van de tijd zie je de
  gemiste verschillen in oranje. Herladen behoudt de afbeelding, gevonden
  verschillen, resterende hints en eindtijd.
- **Woordenpret (spraak: elevenlabs.io):** kies uit beginklanken en rijmen (groep 2), de ontbrekende
  letter of klankgroep en een woord maken (groep 3). Los tien willekeurige
  opdrachten op met 118 herkenbare pictogrammen. De letters worden klein
  getoond; lettercombinaties zoals aa, oe, ie, ui en eu zijn één tegel.
  De luidspreker herhaalt de opdracht en bij de plaatjes kun je de naam
  afzonderlijk beluisteren. Twee verkeerde keuzes geven een visuele hint,
  zonder strafpunten. De sterren vullen zich per juiste opdracht. De sessie
  heeft geen tijdslimiet en blijft bij herladen beschikbaar. Een nieuw spel
  gebruikt zo veel mogelijk andere woorden. De Docker-image gebruikt de meegeleverde
  lokale Nederlandse WAV-opnames van Marleen (Speech generated with elevenlabs.io; uitsluitend niet-commercieel gebruik).
  De 14 beginklanken worden uit diezelfde Marleen-opnames geknipt, op hoorbaar
  volume gebracht en tweemaal afgespeeld met een korte pauze. Zo blijft de
  klank centraal staan in plaats van de alfabetnaam. Zonder geïmporteerd
  stempakket genereert de build alle opnames met eSpeak NG als terugval.
  Voor een lokale checkout maak je de bestanden met
  `python -m app.games.word_audio`. Zonder de WAV-bestanden gebruikt de browser
  indien beschikbaar een lokale Nederlandse stem voor woorden en instructies.

  Voor het opnieuw maken van het stempakket importeert de beheerder de twee
  oorspronkelijke Marleen-MP3's eenmalig met
  ffmpeg in PATH: `python -m app.games.word_audio --import-marleen MASTER.mp3 BEGIN.mp3`.
  Dit splitst de opnames op de vastgelegde woordgrenzen en bewaart de 122
  WAV-bestanden in `app/games/marleen_audio/` (opnemen in Git na controle van
  de gebruiksrechten) plus een lokale afspeelkopie. De import vereist geen
  ElevenLabs-API-sleutel; de opdracht gebruikt geen netwerk. De catalogus en
  tijdcodes staan in `app/games/word_catalog.py` en `app/games/marleen_alignment.json`.

Bij het voltooien van elk spel verschijnt een **schermvullende feestanimatie**
met de naam van de speler en spelgebonden vliegende icoontjes. In de kerstmodus
zijn dit kerstmannen, kerstbomen, cadeaus, bellen, sneeuwvlokken en sterren;
het voltooiingsgeluid wordt het kerstman-geluid. Geluid uit dempt ook de viering.
Na 4,6 seconden, via **Verder** of Escape verschijnt het normale einde van het
spel. Bij de apparaatvoorkeur voor minder beweging verschijnt alleen dat rustige
scherm, zonder feestanimatie.

Elke sessie eindigt bij het speldoel, bij bevestigd stoppen of na maximaal
3 minuten (Woordenpret heeft geen tijdslimiet). Bij **Stoppen** kies je in een popup voor **Verder spelen** of
**Ja, stoppen**. Na bevestiging door de server sluit de spelpopup direct en
keer je terug naar het dashboard. Bij spellen met een tijdslimiet verschijnt de laatste 30 seconden een aftelling. Stoppen geeft geen
punten terug. Per gezinslid is één lopende sessie toegestaan; een ander gezinslid
kan op een ander scherm zijn eigen spel spelen. Herladen of een ander scherm
opent via **Verder spelen** dezelfde voortgang en eindtijd. Bij spellen met een tijdslimiet loopt de tijd door
wanneer je het spel verlaat of de browser sluit. Een serverherstart bewaart de
sessie en verlengt die tijd niet. Tijdens een open spelsessie schakelt de
inactiviteitsfunctie niet naar de fotolijst.

Bij verbindingsverlies kun je dezelfde zet of aankoop opnieuw proberen; het
verzoeknummer voorkomt dubbele afschrijving of dubbele zetten. Controleer na
herladen eerst **Verder spelen**. Als Immich tijdens het spelen uitvalt of een
album ingetrokken wordt, blijven die foto's ontoegankelijk; controleer de
albumselectie en verbinding. Een beheerder kan zo nodig via de bestaande
puntencorrectie compenseren.
