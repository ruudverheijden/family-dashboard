# Dierenorkest: geluidsbronnen

Het spel speelt onderstaande bestanden lokaal af vanuit
`app/static/audio/orchestra/`. Tijdens het spelen wordt geen externe audiowebsite
benaderd. De oorspronkelijke vier bronopnames zijn op 2 november 2026 op hun Freesound-pagina
gecontroleerd als **CC0 1.0**: <https://creativecommons.org/publicdomain/zero/1.0/>.
De bronvermelding hieronder blijft bij de bestanden bewaard.

| Bestand | Opname en maker | Bronpagina |
|---|---|---|
| `frog.wav` | Frog.ogg — egomassive; gebaseerd op R01-47-Frog Ribbits van Craig Smith, eveneens CC0 | [Freesound 536759](https://freesound.org/people/egomassive/sounds/536759/) |
| `cat.wav` | Cat Meowing — qubodup; bewerking van cat meow II van tuberatanka, CC0 | [Freesound 813113](https://freesound.org/people/qubodup/sounds/813113/) |
| `dog.wav` | Single Dog Bark — kwahmah_02 | [Freesound 277058](https://freesound.org/people/kwahmah_02/sounds/277058/) |
| `chick.wav` | Chick chirping — jsbarrett; opname van een drie weken oud kuiken | [Freesound 200331](https://freesound.org/people/jsbarrett/sounds/200331/) |

Vier aanvullende opnames, op 25 december 2026 gecontroleerd als CC0 1.0:

| Bestand | Opname en maker | Bronpagina |
|---|---|---|
| `cow.wav` | Moo 3 - Moo Moo the Cow — manofham | [Freesound 700380](https://freesound.org/people/manofham/sounds/700380/) |
| `sheep.wav` | bah bala oveja/baa bleat sheep.WAV — SergioJbs | [Freesound 669872](https://freesound.org/people/SergioJbs/sounds/669872/) |
| `duck.wav` | single quack from a duck — Mikes-MultiMedia; uit ducks1.wav van squashy555, eveneens CC0 | [Freesound 418509](https://freesound.org/people/Mikes-MultiMedia/sounds/418509/) |
| `pig.wav` | oink.wav — krzpia | [Freesound 510974](https://freesound.org/people/krzpia/sounds/510974/) |

De aanvullende bestanden komen uit de reeds ingekorte CC0-opnames in
[ReadTheStupidText — bronvermelding](https://github.com/elinsoft-ltd/ReadTheStupidText/blob/main/STORE.md#dino-animal-recordings-slice-255),
onder `src/Dino/DinoReader.App/Resources/Raw/animal-sounds/`. Ze zijn
geconverteerd vanuit AAC naar hetzelfde WAV-formaat als de oorspronkelijke
vier bestanden (mono, 22.050 Hz, 16-bit PCM), met dezelfde pieknormalisatie
en fades. Om binnen 800 ms te blijven, is de koe versneld met factor 1,72,
schaap en eend met 1,18, zonder toonhoogteverandering. Duur: koe 0,731 s,
schaap 0,716 s, eend 0,707 s en varken 0,592 s.

Gedownloade openbare HQ-previews van de oorspronkelijke vier dieren:

- <https://cdn.freesound.org/previews/536/536759_1415754-hq.mp3>
- <https://cdn.freesound.org/previews/813/813113_71257-hq.mp3>
- <https://cdn.freesound.org/previews/277/277058_4486188-hq.mp3>
- <https://cdn.freesound.org/previews/200/200331_3159560-hq.mp3>

Bewerking: mono, 22.050 Hz, 16-bit PCM WAV; piekniveau genormaliseerd tot
0,60, met een korte fade-in van 5 ms en fade-out van 20 ms. Van het kuiken is
uitsluitend 2,15–2,80 seconden gebruikt. De andere drie opnames zijn volledig
behouden. Duur: kikker 0,574 s, poes 0,599 s, hond 0,389 s, kuiken 0,650 s.
Elke opname past daardoor binnen één aanwijzing van 800 ms.

`error.wav` is voor dit project gemaakt: twee zachte aflopende sinustonen,
330 en 220 Hz, samen 0,4 seconde. Het is duidelijk verschillend van de
opgenomen dierengeluiden. Het bevat geen materiaal van derden.

Geluid staat standaard aan. De geluidsknop schakelt zowel de dieren als het foutgeluid. Uitzetten, stoppen
en het aflopen van een sessie stoppen ook een nog klinkend bestand. Als afspelen
wordt geweigerd of mislukt, blijft het spel met visuele aanwijzingen bruikbaar
en verschijnt een melding.
