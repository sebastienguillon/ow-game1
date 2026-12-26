# Credits for the assets

Everything in this table is in the public domain (CC0): free to use, change and sell, without any obligation.
Naming the authors is a courtesy.

| What | Where in the game | Source |
|---|---|---|
| Bodies, skins, hair and clothes | `assets/people/` | MakeHuman system assets, through the MPFB add-on for Blender (makehumancommunity.org) |
| Standing, talking, sitting, jumping, falling | `assets/people/` | Universal Animation Library, by Quaternius (quaternius.com) |
| Brick, plaster, concrete, paving, gravel, asphalt | `assets/surfaces/` | Poly Haven (polyhaven.com): textures by Jenelle van Heerden, Sergej Majboroda, Charlotte Baglioni, Dario Barresi, Rob Tuytel and Amal Kumar |
| Grass | `assets/surfaces/` | ambientCG (ambientcg.com): "Grass005", by Lennart Demes |
| Sky | `assets/surfaces/sky.exr` | Poly Haven: "Kloofendal 48d Partly Cloudy (Pure Sky)", by Greg Zaal and Jarod Guest |

## The map of Paris

`assets/paris/` is made from public survey data under the French **Licence Ouverte / Open Licence 2.0** (Etalab). It may be
used, changed and sold, but **the sources must be named wherever the game is published**, with the date of the data:

- **IGN** (geoservices.ign.fr): BD TOPO (buildings, streets, railway tracks, water, borders of the arrondissements) and LiDAR HD (heights of the ground and the roofs),
  downloaded in December 2026.
- **Ville de Paris** (opendata.paris.fr): the street survey PCRS (curbs, facades, walls, steps, trees) of all 20 districts, state of
  30 November 2026, downloaded in December 2026.
- **Direction générale des Finances publiques** (data.economie.gouv.fr): FANTOIR, the register of streets, state of April 2023. It tells which
  streets were named after 1984; only the resulting lists of names are used.

The data was reworked for this game: it shows an imagined 1984 and is no accurate map. Neither source endorses the game.
Keep out data under the ODbL, such as OpenStreetMap: its terms would extend to our own map files. Most other files on opendata.paris.fr
are under the ODbL too, the one of the arrondissements for example. Look at the licence of each before using it.

The former traffic layout and flagstaffs on Place de la République follow the [historical study by Apur](https://50ans.apur.org/data/b4s3_home/fiche/102/05_place_republique_e89a3.pdf#page=11).
The [City of Paris history of Square Louis XIII](https://www.paris.fr/lieux/square-louis-xiii-36) describes the 1976 garden layout.
The [tower's history](https://www.tourmontparnasse56.com/fr/histoire/) informed the roof of Tour Montparnasse.
The [Jardin Atlantique](https://www.paris.fr/lieux/jardin-atlantique-1775) above the station opened in 1994 and is omitted.
The [city's account of Place du Panthéon](https://www.paris.fr/pages/place-du-pantheon-travaux-en-cours-6071/) describes the square before pedestrianisation.
The dimensions of [Pont d'Austerlitz](https://fr.wikipedia.org/wiki/Pont_d%27Austerlitz) informed the roadway and sidewalks.
Architectural references include the [Opéra national de Paris](https://www.operadeparis.fr/apropos/theatres-et-ateliers/palais-garnier),
the [Cité de l’architecture on Gare du Nord](https://www.citedelarchitecture.fr/fr/collection/les-incontournables/la-gare-du-nord-un-chef-doeuvre-de-modernite-architecturale)
and the [City of Paris on Parc Monceau](https://www.paris.fr/lieux/parc-monceau-1804).
The game retains the [former name of Pont Eugène-Varlin](https://mairie10.paris.fr/pages/les-passerelles-du-canal-saint-martin-porteront-les-noms-de-grandes-comediennes-20731)
and omits the modern [rooftop garden above the tracks at Gare de l’Est](https://www.paris.fr/lieux/jardin-marielle-franco-19534).

The front of Gare Saint-Lazare was drawn from photographs on Wikimedia Commons, which are not part of the game, and from the survey's plan
and heights. The City's register of street names (opendata.paris.fr, under the ODbL) was consulted for when streets were named. No data from it is in the game or its tools,
only the resulting short lists of 1984 names in `tools/paris/street_things.py`.

On Montmartre, references include the [basilica’s description of its façade](https://www.sacre-coeur-montmartre.com/decouvrir/patrimoine-et-art-sacre/lentree-et-sa-facade/),
the Musée Carnavalet’s view of [Le Radet](https://www.parismuseescollections.paris.fr/fr/musee-carnavalet/oeuvres/le-moulin-le-radet-ancien-moulin-de-la-galette-a-montmartre-montmartre-0)
and the City’s accounts of the [cemetery and Pont Caulaincourt](https://www.paris.fr/lieux/cimetiere-de-montmartre-5061),
[Square des Batignolles](https://www.paris.fr/pages/sept-choses-a-savoir-sur-le-square-des-batignolles-23593)
and the [later redevelopment at Clichy-Batignolles](https://www.paris.fr/pages/clichy-batignolles-17e-2379/).
The [RATP history of line 2](https://www.ratp.fr/decouvrir/patrimoine/histoire-metro-ligne-2) informed the elevated railway.
The landmarks in the east (the column and the old station at the Bastille, the Gare de Lyon, the locks, the Rotonde de la Villette, the bridges of the Buttes-Chaumont,
the churches) were drawn from the survey's plans and the heights of the laser scan.
Those of the south were drawn in the same way. There, the [French heritage register](https://pop.culture.gouv.fr/notice/merimee/PA00086568) described Notre-Dame de Bercy, and the
[City of Paris](https://www.paris.fr/lieux/parc-georges-brassens-1805) and [Paris ZigZag](https://www.pariszigzag.fr/insolite/lieux-insolites/les-vestiges-des-anciens-marches-aux-chevaux-parisiens/)
the Parc Georges-Brassens and the horse market in Rue Brancion.

## Made for this game, and fonts

The shop and street names in `assets/surfaces/signs.png`, `signs_paris.png` and `assets/paris/names.png` are drawn with
fonts from Google Fonts, under the SIL Open Font License: Abril Fatface, Alfa Slab One, Bebas Neue, Fjalla One, Limelight, Lobster, Oleo Script, Oswald, Playfair Display SC
and Righteous. The license allows this use. The fonts themselves are not part of the game.

The names on the cars are set in Inter, which comes with Blender (SIL Open Font License). The makers' emblems are drawn for this game in `tools/blender/badges.py`,
by eye from photos; nothing of the photos is in the game. The names and emblems of the cars are trademarks of their makers, who have nothing to do with this game.

Made for this game, by the scripts in `tools/blender/`: walking and running, the cars, the trees and their leaves, the
street furniture, and the wooden siding, roof shingles and corrugated steel. By `tools/paris/surfaces.py`: limestone, zinc,
slate, cobbles and granite.

## Sounds

Most sounds in `assets/sounds/` are generated by the scripts in `tools/audio/`. Only the voices, footsteps, sparrows and pigeons are cut from
recordings (`tools/audio/recorded.py`), all of them in the public domain or CC0:

| What | Files | Source |
|---|---|---|
| Voices: what guests say, cries, the murmur of the terraces | `talk_*`, `cry_*`, `murmur_*` | LibriVox (librivox.org), read and acted by volunteers: *Pièces en un acte et monologues*, collections [1](https://archive.org/details/collection_piecesen1acteetmonologues_001_0911_librivox), [2](https://archive.org/details/collection_piecesunactemonologues_002_2103_librivox) and [3](https://archive.org/details/collectionpiecesenunactemonologues003_2412_librivox), and Molière's [*George Dandin*](https://archive.org/details/george_dandin_2002_librivox) and [*Les Précieuses ridicules*](https://archive.org/details/precieusesridicules_1012_librivox) |
| Steps on stone (the heel) and gravel | `step_sole*`, `step_gravel*` | USC Cinema and Sunset Editorial sound effects, [Red Library: Footsteps 4](https://archive.org/details/Red_Library_Footsteps_4) (Internet Archive), CC0 |
| Sliding tires | `skid` | USC Cinema and Sunset Editorial sound effects, [Red Library: Cars 1](https://archive.org/details/Red_Library_Cars_1) (Internet Archive), CC0 |
| Steps on stone (the sole) and grass | `step_sole*`, `step_soft*`, `step_grass*` | [Fantozzi's Footsteps](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone) (OpenGameArt), CC0 |
| Sparrows | `sparrow*` | Wikimedia Commons: [a single bird, by Joseph Sardin](https://commons.wikimedia.org/wiki/File:Joseph_Sardin_-_Passer_domesticus_tschilp_call.oga), [calls](https://commons.wikimedia.org/wiki/File:House_Sparrow.ogg), [at a nest](https://commons.wikimedia.org/wiki/File:Passer_domesticus.ogg) |
| Pigeons | `pigeon*` | Wikimedia Commons: [a wood pigeon](https://commons.wikimedia.org/wiki/File:Ringeltaube_(ruft).ogg) |

The bells are generated, with the overtones measured in a [CC0 recording of Notre-Dame's great bell](https://commons.wikimedia.org/wiki/File:ND_G1_Emmanuel.ogg).

For the cars, a few recordings on Wikimedia Commons were measured to get the balance of low and high notes right; none of them is part of the game. The two that
helped most are from the project Work With Sounds / Technical Museum of Slovenia (CC BY 4.0):
[a small French flat twin](https://commons.wikimedia.org/wiki/File:WWS_CITROEN2CV6Charlestonengine.ogg) and
[a German 1.2-litre four](https://commons.wikimedia.org/wiki/File:WWS_CarPrinzNSU1200Cengine.ogg).
