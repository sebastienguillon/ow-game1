# Credits for the assets

Everything in this table is in the public domain (CC0): free to use, change and sell, without any obligation.
Naming the authors is a courtesy.

| What | Where in the game | Source |
|---|---|---|
| Bodies, skins, most of the hair, casual clothes | `assets/people/` | MakeHuman system assets, through the MPFB add-on for Blender (makehumancommunity.org) |
| Suits, sweater, wool trousers, full skirt, bobs with and without a fringe, flat shoes | `assets/people/` | MakeHuman community: MRT (Margaret Toigo) |
| Dress, polo shirt, glasses | `assets/people/` | MakeHuman community: AEthelraed_Unraed, Namuhekam, spamrakuen |
| Standing, talking, sitting, jumping, falling | `assets/people/` | Universal Animation Library, by Quaternius (quaternius.com) |
| Statues on squares, fronts and tombs | `assets/paris/` (from `tools/paris/figures.npz` and `liberty.npz`) | Bodies, their shapes and their skeleton: MakeHuman (github.com/makehumancommunity/makehuman, `data/`). Horses and lions: Poly Haven, "Horse Statue 01" by Rico Cilliers and "Lion Head" by Tina. Poses, clothes, wings and the other animals are made by `tools/paris/sculptor.py`, the Statue of Liberty by `liberty_figure.py` (head, hands and feet: the same body) |
| Brick, plaster, concrete, paving, gravel, asphalt | `assets/surfaces/` | Poly Haven (polyhaven.com): textures by Jenelle van Heerden, Sergej Majboroda, Charlotte Baglioni, Dario Barresi, Rob Tuytel and Amal Kumar |
| Grass | `assets/surfaces/` | ambientCG (ambientcg.com): "Grass005", by Lennart Demes |
| Sky | `assets/surfaces/sky.exr` | Poly Haven: "Kloofendal 48d Partly Cloudy (Pure Sky)", by Greg Zaal and Jarod Guest |

## The map of Paris

`assets/paris/` is made from public survey data under the French **Licence Ouverte / Open Licence 2.0** (Etalab). It may be
used, changed and sold, but **the sources must be named wherever the game is published**, with the date of the data:

- **IGN** (geoservices.ign.fr): BD TOPO (buildings, streets, railway tracks, water, borders of the arrondissements and towns) and LiDAR HD (heights of the ground and the roofs),
  downloaded in December 2026. For the zoo of Vincennes also the aerial photos of 16 April 1983 (data.geopf.fr): its paths, enclosures, rocks, houses and trees were measured in them.
  Its aerial photos of 1950 to 1980 and of 2000 to 2015 (data.geopf.fr) showed which buildings without a date are younger than 1984; they were only looked at.
- **Île-de-France Mobilités** (data.iledefrance-mobilites.fr): the lines of the métro and their stations, downloaded on 30 December 2026. They say where the trains run between the pieces in the open air.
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

The other famous buildings, statues, fountains, tombs and bridges in [LANDMARKS.md](LANDMARKS.md) were drawn from the survey's plans, the heights of the laser scan and photographs, most of them on Wikimedia Commons. The photographs were only looked at:
none of them, and nothing cut out of them, is part of the game. The statues are free versions in the same pose, with invented faces.

The fire station at 28 rue Blanche was drawn from the survey's plan, the heights of the laser scan and photographs from 1905 to 2022, which are not part of the game: those of
[its restoration in 2011](https://www.atelier-ap.com/caserne-blanche), a [postcard in the Musée Carnavalet](https://www.parismuseescollections.paris.fr/fr/musee-carnavalet/oeuvres/paris-caserne-des-pompiers-rue-blanche),
and pictures that firemen took there from 1962 to 1984. The other nine (Champerret, Chaligny, Colombier, Dauphine, Masséna, Montmartre, Port-Royal, Rousseau, Sévigné) were drawn the same way,
after photographs, postcards, engravings and plans from 1885 to 2026. None of those pictures are part of the game.

On Montmartre, references include the [basilica’s description of its façade](https://www.sacre-coeur-montmartre.com/decouvrir/patrimoine-et-art-sacre/lentree-et-sa-facade/),
the Musée Carnavalet’s view of [Le Radet](https://www.parismuseescollections.paris.fr/fr/musee-carnavalet/oeuvres/le-moulin-le-radet-ancien-moulin-de-la-galette-a-montmartre-montmartre-0)
and the City’s accounts of the [cemetery and Pont Caulaincourt](https://www.paris.fr/lieux/cimetiere-de-montmartre-5061),
[Square des Batignolles](https://www.paris.fr/pages/sept-choses-a-savoir-sur-le-square-des-batignolles-23593)
and the [later redevelopment at Clichy-Batignolles](https://www.paris.fr/pages/clichy-batignolles-17e-2379/).
The trains of line 6 (`tools/blender/mp73.py`) and its stations were drawn after photographs, most of them on Wikimedia Commons, the published sizes of the MP 73 and a plan of the stations of 1906. The posters on the platforms are drawn by `tools/station_signs.py`. None of those pictures is part of the game.
The [RATP history of line 2](https://www.ratp.fr/decouvrir/patrimoine/histoire-metro-ligne-2) informed the elevated railway.
The landmarks in the east (the column and the old station at the Bastille, the Gare de Lyon, the locks, the Rotonde de la Villette, the bridges of the Buttes-Chaumont,
the churches) were drawn from the survey's plans and the heights of the laser scan.
Those of the south were drawn in the same way. There, the [French heritage register](https://pop.culture.gouv.fr/notice/merimee/PA00086568) described Notre-Dame de Bercy, and the
[City of Paris](https://www.paris.fr/lieux/parc-georges-brassens-1805) and [Paris ZigZag](https://www.pariszigzag.fr/insolite/lieux-insolites/les-vestiges-des-anciens-marches-aux-chevaux-parisiens/)
the Parc Georges-Brassens and the horse market in Rue Brancion.
Those of the west were drawn from the survey's plans and the heights of the laser scan. The IGN's map 1:25,000 of 1979 and its aerial photos of about 1968 showed what stood there before the
streets were rebuilt: they were only looked at, and nothing of them is in the game.
Those of the north and the east, and the halls and tracks of the goods stations there, were drawn in the same way from the same sources.
So were those of the southern edge, with the works and the marshalling yard of Ivry.
The zoo of Vincennes was torn down after 2008 and rebuilt, so today's survey doesn't have it. It was measured in the IGN's aerial photos of 1983, taken from several places along the flight, which also give the heights
(within about half a metre). Pictures from the ground and an aerial view of 1934 showed what the rocks and the entrance looked like. They were only looked at, and nothing of them is in the game.
Its animals (`assets/animals/`) are made for this game by the scripts in `tools/animals/`. Their proportions were read off photos, and nothing of those is in the game. Which kinds the zoo had in 1984 comes from
[Universalis](https://www.universalis.fr/encyclopedie/parc-zoologique-de-paris-zoo-de-vincennes/2-les-animaux-et-leur-gestion/), [About Zoos](https://aboutzoos.info/blog/1074-parc-zoologique-de-paris-zoo) and, for the panda Yen-Yen,
[Giant Panda Global](https://www.giantpandaglobal.com/en/news/yen-yen-li-li-a-goodwill-gift-for-georges-pompidou-in-1973-2012-01-05). None of them says who lived in which enclosure.

## Made for this game, and fonts

The shop and street names in `assets/surfaces/signs.png`, `signs_paris.png` and `assets/paris/names.png` are drawn with
fonts from Google Fonts, under the SIL Open Font License: Abril Fatface, Alfa Slab One, Bebas Neue, Fjalla One, Limelight, Lobster, Oleo Script, Oswald, Playfair Display SC
and Righteous. The license allows this use. The fonts themselves are not part of the game, except Fjalla One (see below).

The letters of the map, the direction signs, the clock and the speedometer are Barlow Semi Condensed by The Barlow Project Authors, those of the street plate above the minimap Fjalla One by The Fjalla Project Authors.
Both come from Google Fonts too, are under the SIL Open Font License, and are part of the game (`assets/fonts/`, with their license in `OFL.txt`).

The names on famous buildings (`tools/paris/lettering.py`) are outlines of Archivo Black, Besley, Cinzel, Jost, Niconne, Norican, Pacifico and Playfair Display SC, from Google Fonts under the SIL Open Font License.
They were picked by eye after photos: no logo is traced. The fonts themselves are not part of the game.

The livery of the SOS Dépannage van (`assets/vehicles/livery_sos.png`) is drawn for this game by `tools/livery_sos.py`, after five stills of a film that are not part of it.
Its letters are set in TeX Gyre Heros (GUST Font License). The font itself is not part of the game.

The poster on the hoarding at 34 avenue Montaigne (`assets/posters/sos_detresse_amitie.webp`) is a picture supplied by the owner of the project, after the one in the film
"Le Père Noël est une ordure" (1982). It is under no free license: whoever publishes the game must clear its rights first, or take it out. Size, frame, lamp and hoarding follow the film.

The vignettes on the windscreens (`assets/vehicles/vignette.png`) are drawn for this game by `tools/vignette.py`, after a scan of one of 1984 that is not part of it.
They are set in TeX Gyre Heros, Termes and Adventor (GUST Font License). The fonts themselves are not part of the game.

The telephone booths and their signs (`assets/street/phone_booth.png`, made by `tools/phone_booth.py`) are drawn for this game after photos and a leaflet of the PTT; nothing of those is in the game. The letters are made of strokes, without a font.
Their places come from BD TOPO (IGN, Licence Ouverte) and from what films and dated pictures show, never from OpenStreetMap (`tools/paris/phones.py`).

The names on the cars are set in Inter, which comes with Blender (SIL Open Font License). The makers' emblems are drawn for this game in `tools/blender/badges.py`,
by eye from photos; nothing of the photos is in the game. The names and emblems of the cars are trademarks of their makers, who have nothing to do with this game.

Made for this game, by the scripts in `tools/blender/`: walking and running, the cars, the trees and their leaves, the
street furniture, and the wooden siding, roof shingles and corrugated steel. By `tools/paris/surfaces.py`: limestone, zinc,
slate, cobbles and granite.

## Sounds

The scripts in `tools/audio/` make all sounds in `assets/sounds/`. The voices, footsteps, sparrows, pigeons and most sounds of the cars are cut from
recordings (`recorded.py`, `engines.py`), all of them in the public domain or CC0; the others are generated:

| What | Files | Source |
|---|---|---|
| Voices: what guests say, cries, the murmur of the terraces | `talk_*`, `cry_*`, `murmur_*` | LibriVox (librivox.org), read and acted by volunteers: *Pièces en un acte et monologues*, collections [1](https://archive.org/details/collection_piecesen1acteetmonologues_001_0911_librivox), [2](https://archive.org/details/collection_piecesunactemonologues_002_2103_librivox) and [3](https://archive.org/details/collectionpiecesenunactemonologues003_2412_librivox), and Molière's [*George Dandin*](https://archive.org/details/george_dandin_2002_librivox) and [*Les Précieuses ridicules*](https://archive.org/details/precieusesridicules_1012_librivox) |
| Steps on stone (the heel) and gravel | `step_sole*`, `step_gravel*` | USC Cinema and Sunset Editorial sound effects, [Red Library: Footsteps 4](https://archive.org/details/Red_Library_Footsteps_4) (Internet Archive), CC0 |
| Sliding tires | `skid` | USC Cinema and Sunset Editorial sound effects, [Red Library: Cars 1](https://archive.org/details/Red_Library_Cars_1) (Internet Archive), CC0 |
| Crashes, some doors, the gear lever | `crash*`, `hit*`, `door_light`, `door_rolltop`, `shift*` | USC Cinema and Sunset Editorial sound effects, [SSE Library: Vehicles](https://archive.org/details/SSE_Library_VEHICLES) (Internet Archive), CC0 |
| A telephone booth that a car runs into | `shatter*` | USC Cinema and Sunset Editorial sound effects, [Red Library: Crashes](https://archive.org/details/Red_Library_Crashes) (Internet Archive), CC0 |
| Engines, and the other sounds of cars | see below | Freesound, CC0 |
| Steps on stone (the sole) and grass | `step_sole*`, `step_soft*`, `step_grass*` | [Fantozzi's Footsteps](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone) (OpenGameArt), CC0 |
| Sparrows | `sparrow*` | Wikimedia Commons: [a single bird, by Joseph Sardin](https://commons.wikimedia.org/wiki/File:Joseph_Sardin_-_Passer_domesticus_tschilp_call.oga), [calls](https://commons.wikimedia.org/wiki/File:House_Sparrow.ogg), [at a nest](https://commons.wikimedia.org/wiki/File:Passer_domesticus.ogg) |
| Pigeons | `pigeon*` | Wikimedia Commons: [a wood pigeon](https://commons.wikimedia.org/wiki/File:Ringeltaube_(ruft).ogg) |

The recordings of cars from Freesound, all CC0 (`https://freesound.org/s/<number>/`):

| Used for | Recording | By |
|---|---|---|
| `cleon_*`, and the treble of `small4_*`, `coupe_*` and `twincam_*` | Renault 19 with the 1.4 Cléon engine (141240, 141245) | lovretta |
| `small4_*`, `twincam_*`, and high speeds of other fours | Ford Escort of 1985 (141267, 141269, 141459) | escortmarius |
| `xc4_*`, and the idle and treble of `tourer4_*` | Peugeot 404 of 1964 (647562) | Sadiquecat |
| `tourer4_*`, `coupe_*`, and lower speeds of `twincam_*` | MGB of 1974 (488956) | sv650nut |
| `rolltop_*` | Citroën 2CV (395840 and 273898), BMW R 1150 GS (23219) | svenne2000, beskhu, Noizemaker |
| `twin500_*` | Fiat 500 of 1971 (648365), BMW F 800 GS (641223) | martian, AlexanderChe |
| `flat4_*`, `vw4_*`, and the idle of `boxer4_*` | Volkswagen Beetles (365174, 832224) | marfisa, Chmuche |
| `boxer4_*`, and high speeds of `vw4_*` | an Alfa Romeo pulling away (124917) | lollosound |
| `flat6_*` | Porsche 911 (55727) | mharo |
| `diesel4_*`, `starter_diesel` | Mercedes 190 D (173011), and a Volkswagen New Beetle TDI (448217) for the engine under load | ninebilly, Evilmikie |
| `inline6_*`, `starter_six`, and the idle of `flat6_*` | BMW 320 of 1988 (173005), a race car with a six by General Motors (185151) | ninebilly, Ears68 |
| `flatv8_*` | Ferrari 360 Spider (241083), an Italian sports car in Dubai (457560); at low speed also the MGB (488956) and the Peugeot 404 (647562), one for each row of cylinders | PritzProductions, florianreichelt, sv650nut, Sadiquecat |
| `v12_*` | Lamborghini Murciélago LP 670-4 at a dealer's (112075); at high speed the Italian sports car in Dubai (457560) | cheesepuff, florianreichelt |
| `colombo_*` | BMW 320 of 1988 (173005) and a race car with a six by General Motors (185151), one for each row of cylinders; the treble from the Lamborghini (112075) and the Italian sports car in Dubai (457560) | ninebilly, Ears68, cheesepuff, florianreichelt |
| `velvet12_*` | the same four recordings as `colombo_*`, hushed | ninebilly, Ears68, cheesepuff, florianreichelt |
| `starter_exotic` | Jaguar XJ that does not start (628334) | Urkki69 |
| `v8sport_*`, high speeds of `landau_*` and `hush8_*` | Ford Mustang GT500 (205503, 205507, 205511), Jaguar XK (113204), V8 Supercar (339137) | VacekH, victormalloy, FFKoenigsegg20012017 |
| `landau_*`, `hush8_*`, `starter_landau` | Chevrolet Caprice (391671), Cadillac Eldorado of 1978 (873856) | romanholtwick, inspire153 |
| `bus_*`, `door_bus` | Rides in an Ikarus in Warsaw (733916) and in a bus in Omsk (146974), an old bus pulling away in Oaxaca (831721) | MaciekKubera, Zabuhailo, pnwheeler |
| `starter_bus` | Ford LTL 9000, a truck of the 1980s (435656) | YellowJacketStudios |
| `starter_small`, `starter_coupe` | BMW 320 (57939) | joanfelipsound |
| `starter_rolltop` | Volkswagen Beetle of 1970 (579213) | bowlingballout |
| `door_open`, `door_coupe`, `door_german` | Porsche 911 (630562) | mincedbeats |
| `door_landau`, and the thud in `hit*` and `crash*` | an old station wagon (450766) | kyles |
| `door_van` | Ford Transit (819037) | Sadiquecat |
| `horn_rolltop`, `horn_small`, `horn_coupe` | Peugeot 206 (576986), a horn (349922), a double horn (705723) | shoryzow, DeVern, mudflea2 |
| `horn_german`, `horn_italian` | Mercedes S 63 (505322), Alfa Romeo MiTo (457425) | marcelweiss, boedie |
| `horn_van`, `horn_landau` | horns (885371, 719428) | ForBrighterWorld24, BaggoNotes |
| `horn_firemen` | a fire engine passing in Paris (139324) | Mxsmanic |

The métro, from Freesound as well, all CC0:

| Used for | Recording | By |
|---|---|---|
| `metro_gears`, `metro_roll` | a train of Santiago's metro arrives and leaves (271494): built after those of Paris, on rubber tyres too | C0RP53 |
| `metro_gears_steel`, `metro_roll_steel` | two trains of line 7 on wheels of steel, at the platform of Jussieu (120228) | mromero |
| `metro_buzzer`, `metro_shut` | the doors of a métro in Paris close (510932) | wlabarron |
| `metro_air` | a métro arrives at a platform in Paris (656616) | ValentinPetiteau |

The railway and its stations, all CC0:

| Used for | Recording | By |
|---|---|---|
| `rail_roll` | [a train arrives at a station](https://bigsoundbank.com/train-in-station-1-s2723.html) (BigSoundBank 2723): only the wheels on the joints, without its motors | Joseph Sardin |
| `rail_fans` | [an electric train stands at a platform](https://bigsoundbank.com/train-in-station-4-s2726.html) (BigSoundBank 2726) | Joseph Sardin |
| `rail_hall` | [the hall of the Gare Saint-Lazare](https://bigsoundbank.com/soundscape-at-st-lazare-station-s3029.html) (BigSoundBank 3029) | Joseph Sardin |
| `rail_whistle` | [a whistle](https://bigsoundbank.com/plastic-whistle-s1017.html) (BigSoundBank 1017) | Joseph Sardin |
| `rail_flaps` | [a split-flap display](https://freesound.org/people/ngruber/sounds/261244/) (Freesound 261244), many times over | ngruber |

The horns are not cut but put together from the overtones measured in these recordings.

The bells are generated, with the overtones measured in a [CC0 recording of Notre-Dame's great bell](https://commons.wikimedia.org/wiki/File:ND_G1_Emmanuel.ogg).
