# Ontwikkelen, committen en publiceren

Deze werkwijze geldt voor de ene lokale checkout op de ontwikkellaptop. Zij vervangt
oudere instructies die een handmatige releasetag of altijd een lokale browserrun
voorschrijven. De pipeline heet **Controle en release** (`release.yml`).

## Begin van een opdracht

1. Voer `.venv/bin/python tools/dev_preflight.py` uit. Controleer branch, SHA,
   bestaande wijzigingen en de Git-schrijfmogelijkheid. Dit is een indicatie;
   authenticatie en remote schrijfrechten zijn pas bij GitHub te bevestigen.
2. Gebruik de bestaande lokale checkout en behoud de wijzigingen van de gebruiker.
   Werk voor een afzonderlijke CI-proef op `codex/<onderwerp>` vanaf de bedoelde
   basis. Geen versie verhogen voor een normale ontwikkelopdracht.
3. Test op het laagst nuttige niveau. Draai bij de eerste benodigde browserproef
   `.venv/bin/python tools/dev_preflight.py --browser` (één Chromium-start en
   een tijdelijke lokale poort, zonder dashboarddata). Bij een infrastructuurblokkade
   niet blijven proberen met verschillende browsers, profielen of poorten.
   Gebruik `./tools/test-local --no-browser` en verplaats browseracceptatie naar CI.
   Gebruik voor een lokaal beschikbare browser de gerichte tests uit TESTING.md.

## Eén vaste Git-route

- **Primair:** lokaal Git in deze checkout. Stage alleen de afgesproken bestanden,
  commit bij een expliciet commit- of publicatieverzoek en push de afgesproken
  branch. `codex/<onderwerp>` is een testbranch, `main` is de geïntegreerde versie.
  Gebruik geen force-push, `reset --hard` of brede staging bij onverwachte edits.
- **Fallback:** als `.git` alleen-lezen is of Git-authenticatie ontbreekt, gebruik
  de bestaande GitHub-koppeling voor een expliciet geautoriseerde branch/commit.
  Controleer de remote basis-SHA en inhoud, maak één commit met uitsluitend de
  bedoelde wijzigingen (ook binaire assets en verwijderingen), en verifieer de
  resulterende branch/SHA en CI-run. Gebruik geen losse API-commits per bestand
  en geen directe wijziging aan `main` als de lokale checkout daardoor uiteenloopt.
  Bij geen geschikte schrijfmogelijkheid: geef één concreet terminalcommando
  voor de gebruiker, niet een reeks ad-hoc handelingen.
- Een remote commit maakt de lokale Git-index niet automatisch schoon. Wanneer
  de lokale rechten weer beschikbaar zijn: fetch, vergelijk de lokale edits met
  de remote commit en synchroniseer alleen als de inhoud overeenkomt; gebruik
  een fast-forward of een expliciet gekozen checkout. Behoud afwijkende lokale
  edits. Sla geen tweede commit met dezelfde wijzigingen op en overschrijf niets.
- Een commit is niet automatisch een push; een push is niet automatisch een
  publicatie. Rapporteer welke van de drie daadwerkelijk is uitgevoerd.

De projectbestanden kunnen geen Codex-sandboxrechten veranderen. Geef waar de
ontwikkelomgeving het ondersteunt een beperkte Git-/browsergoedkeuring, niet
standaard volledige systeemtoegang. De fallback is geen manier om het lokale
rechtenbeleid te omzeilen; het gebruikt afzonderlijk geautoriseerde GitHub-rechten.

## Automatische controles

| Ref / gebeurtenis | Controles | Publicatie |
|---|---|---|
| `codex/<onderwerp>` | Backend, lint/opmaak, container, Chromium smoke + relevante functies (bij gedeelde/onbekende wijzigingen volledig Chromium) | Nee |
| `main`, gewone push | Dezelfde controles op de geïntegreerde commit | Nee |
| PR van fork/andere branch | Dezelfde read-only controles op de PR-mergecommit | Nee |
| `release/vX.Y.Z` | Backend, lint/opmaak, container, volledige Chromium/Firefox/WebKit-matrix | Alleen bij groen en geldige promotie |
| `main`, directe versieverhoging (compatibiliteit) | Volledige releasecontroles | Alleen bij groen |
| Handmatige start `release.yml` zonder versie | Volledige controles | Nee |

`tools/ci_plan.py` selecteert de scope aan de hand van de diff met main (of de
PR-basis). Een nieuwe commit op een ontwikkelbranch test dus nog steeds de hele
featurewijziging. Bij gedeelde CSS, API, testhelpers en onbekende wijzigingen
wordt niet gegokt welke tests veilig overgeslagen kunnen worden. De smoke-tests
blijven inbegrepen. `Browseracceptatie` kan daarnaast expliciet een selectie
uitvoeren zonder code- of containerchecks, bijvoorbeeld:

```sh
gh workflow run browser-tests.yml --ref codex/foto-memory -f 'selection=smoke or test_games'
```

Een branchpush heeft één orchestrerende pipeline; `checks.yml` en
`browser-tests.yml` zijn herbruikbare jobs. Een rechtstreekse handmatige
Browseracceptatie blijft onafhankelijk. De eigen codex/release-branch wordt bij
het openen van een PR niet nogmaals gecontroleerd; na een normale merge volgt
wel een controle van de geïntegreerde SHA.

## Publicatie op verzoek

1. Controleer de basis en de afgesproken wijzigingen, inclusief eventuele eerder
   nog niet geïntegreerde wijzigingen. Maak `release/vX.Y.Z` vanaf de actuele
   main plus de bedoelde code. Verhoog via `.venv/bin/python tools/release_version.py patch`
   (`minor`, `major` of een expliciete `X.Y.Z` zijn ook mogelijk). `app/version.py`
   is de bron; de tool houdt het Docker-label gelijk en weigert verlaging/mismatch.
   Gebruik geen tagpush. Een push naar `release/vX.Y.Z` is een expliciet
   publicatieverzoek, dus gebruik `codex/` voor een proef zonder publicatie.
2. Commit/push de kandidaat. GitHub voert de complete controles op de kandidaat-SHA
   éénmaal uit. Zolang een test faalt, wordt er geen tag of image gepubliceerd en
   verandert main niet. Repareer op dezelfde branch met hetzelfde versienummer.
3. Bij een groen resultaat controleert de publicatiejob nogmaals de branch-tip,
   main, versie en reeds bestaande tags. Alleen de geteste commit mag main
   fast-forwarden; als main inmiddels is gewijzigd, integreer de recente main
   en test opnieuw. De promotie en Git-tag gebeuren atomair, zonder force-push.
   De ingebouwde GitHub Actions-token is bedoeld voor die promotie en tag; de
   normale push-workflow wordt daardoor niet opnieuw gestart. Als het repository-
   of branchbeleid de promotie weigert, blijft de publicatie geblokkeerd.
4. Publicatie bouwt `linux/amd64` en `linux/arm64` met herbruikbare buildcache.
   De versietag en `latest` moeten dezelfde registrydigest en beide platformen
   bevatten. De workflow toont de jobstatussen en bewaart `release-verification`
   (`release.json`: versie, commit, image, digest, platformen en runlink). Gebruik
   de GitHub Actions-run als bewijs; controleer bij twijfel tags rechtstreeks.
5. Rapporteer **geïmplementeerd**, **CI geverifieerd**, **gepubliceerd** en
   **gedeployed op de NAS** afzonderlijk. Wacht bij een publicatieverzoek op de
   uitkomst of meld de exacte lopende run; 'push geslaagd' is geen releasebewijs.
   Portainer-installatie blijft een aparte actie.

## Herstel

- Testfout: bekijk de gefaalde job en trace. Repareer de app óf testopzet op de
  kandidaat, afhankelijk van de oorzaak; hergebruik de versie zolang geen tag
  is aangemaakt. Niet verzwakken/skippen uitsluitend om groen te krijgen.
- Tijdelijke CI-fout: herstart alleen de mislukte jobs van dezelfde commit indien
  passend. Bij een nieuwe inhoudelijke wijziging is een nieuwe run vereist.
- Tag al aanwezig maar imagepublicatie gefaald: herstel dezelfde geteste commit
  (herstart de publish-job of dispatch met de juiste versie en ref). Controleer
  beide registrytags en eventuele nieuwere tags. Repareer broncode niet achter
  een bestaande tag; daarvoor pas is een nieuwe versie nodig.
- Oudere runs kunnen `latest` niet terugzetten wanneer een nieuwere releasetag of
  hogere versie op main bestaat. Publicatiejobs zijn geserialiseerd. Maak geen
  andere release kandidaat terwijl de huidige publicatie wordt uitgevoerd;
  controleer bij meerdere wachtende runs welke werkelijk is uitgevoerd.
- Een werkende oude image terugzetten op de NAS gebeurt door de gewenste tag of
  digest te pinnen, niet door `latest` te verplaatsen. Zie DOCKER_HUB.md.

## Rapportage voor de retrospective

Meet bij de volgende tien aangevraagde releases: eerste kandidaat in één keer
gepubliceerd, handmatige Git-stappen, tijd tot eerste relevante browserfout,
release-doorlooptijd en aanwezigheid van de verificatie-artifact. Houd defecten,
flaky tests en infrastructuurproblemen apart bij in de verificatie of issue.
