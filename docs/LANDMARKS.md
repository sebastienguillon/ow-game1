# The famous buildings of Paris: what stands, and how well it is known

As of 2026-12-30. Every famous building, monument, bridge and church of the game's Paris has a model of its own. Until that day this file was a list of work; now it is the register: what stands where, what was drawn
after photographs and what was invented, and what was left out on purpose.

The places were collected from the models that `to_build()` in `tools/paris/bake.py` puts on the map, the names in IGN's register (7,755 inside the map), and a comparison of both by their ground plans.

## How to read it

**(x, z)** are the game's coordinates (`--view=x,y,z,yaw,pitch,fov`, or the F12 strip), measured on the photo from above. A name `like_this` is the model's name in `to_build()` and in `raw/landmarks/`; `grep` finds its script in
`tools/paris/`, and the docstring there tells who built it and when.

A line under a section's title is a place that is good: right shape, height, bays, columns and materials. A place that still needs work gets a line in a table of its section instead:

`| priority | name | x, z | now | what is missing | minutes |`

**Priority**: A everyone knows it, or it rules a large square; B Parisians know it, or it shows from a main street; C completes the map.
**Now**: `close` (right shape, but a simple front), `part`, `crude`, `house` (an ordinary house), `blocks` (an ordinary house with plain blocks for its towers), `empty` or `fault`.
**Minutes**: working time for Claude Code, from looking for photos to the last picture. A parish church took 6 to 10, a town hall or a theatre 10 to 15, a palace 20 to 40, a small chapel 2 to 4.

## Totals

<!-- totals -->
| | Good now | Models | Lines to do | A | B | C | Together |
|---|---:|---:|---:|---:|---:|---:|---:|
| Large churches | 98 | 98 | 0 | – | – | – | – |
| Smaller churches and chapels | 70 | 141 | 0 | – | – | – | – |
| Protestant churches, synagogues and others | 21 | 21 | 0 | – | – | – | – |
| Monuments, statues and fountains | 109 | 161 | 0 | – | – | – | – |
| Bridges | 14 | 67 | 0 | – | – | – | – |
| Palaces, museums, schools, hospitals | 105 | 169 | 0 | – | – | – | – |
| Town halls | 25 | 33 | 0 | – | – | – | – |
| Theatres and cinemas | 18 | 31 | 0 | – | – | – | – |
| Department stores, hotels, banks, cafes | 18 | 34 | 0 | – | – | – | – |
| Buildings of the 20th century | 50 | 147 | 0 | – | – | – | – |
| Stations, sport, industry, markets | 29 | 44 | 0 | – | – | – | – |
| **All** | 557 | 946 | 0 | – | – | – | – |
<!-- /totals -->

## What is invented

The courtyard in *Le Marginal* (`CanalYard`, 2430, -5383) is placed off rue Louis Girard in Aubervilliers.
The exact filming address is unknown. The departure shots show the cobbles, red workshop, outside stair,
loading ramp, covered dock and flats. The backs of the buildings, roofs, workshop interior and connection
to the street are estimates. The yard uses the existing paving beside the canal and loads with its chunk.

Photographs from the street were found for nearly everything that one sees from a street. Backs, courts and undersides are mostly from the photo from above, the laser scan and common sense. These are guesses beyond that; whoever finds a better picture is welcome:

- **Churches**: the front and porch of Notre-Dame-du-Perpétuel-Secours, the front of Sainte-Hélène, the sides of Notre-Dame-de-Grâce de Passy, the other doors of La Salette, the back of Saint-Éloi, the colour of Notre-Dame-de-Fatima's roof, Saint-Marcel's walls
  below the slates, the frescoes of Saint-Louis de Vincennes, the tips of some slender spires (the laser scan misses them), the backs of the Protestant churches. Saint-Jacques of Montrouge follows a model of its architect and one picture from the air. Saint-Marcel stands without its tower of 1993.
- **Small chapels**: 44 of the 71 follow photographs or pictures taken from the street (`street.py`). Of the others the outlines and heights are measured, and fronts and materials invented (`chapels_small.py` says which): they stand in courts and gardens where no picture was found.
- **Towers**: their heights are those of the laser scan, and nearly all fronts follow photographs or pictures taken from the street. Invented after their neighbours are Borrego, Belleville, Compans, Villette, Quatre-Chemins, two of Levallois, two of Boulogne, Pyrénées, Lacretelle,
  the crescent of Malakoff and the low blocks of Grenelle (`tower_blocks.py`). On the Front de Seine (`front_de_seine.py`) it is not known what stood in the place of the Tour Cristal (1990): the slab simply goes on there. Which name belongs to which of its towers is known of few only.
- La Défense (`defense.py`): the fronts of all towers but Fiat, Ariane, GAN and Manhattan are only like those of their years, and so are the glass under the vault of the CNIT and the front of Esso. The tower of the UAP has the outline of the one that took its place in 2011.
  What stood in 1984 where six newer towers stand today (`LATER` there) is a guess: low halls.
- **Ministries and state banks**: several fronts, and everything behind them. See "Left out" about the sites that the survey hides.
- **The ministry's offices on the Quai Branly** (`barracks.py`, `branly.py`): where each house stands, how high it is, its roof and the windows towards the south and the west are measured in the photo of 1983 from the Eiffel Tower (Fortepan 50004) and in the IGN's aerial photos of 1950 to 1980.
  Invented are the colours, the fronts towards the river and in the east, the doors, the railing with its gates, and what the narrow courts are laid out with.
- **Halls and shops**: details of the Grand Rex and the Folies Bergère, the Coupole's front of 1984, the backs and roofs of the houses beside the Moulin Rouge, the Drugstore, the rotunda of the Musée Guimet, the glass houses of the Palais-Royal's galleries, the fronts of the arcades Colbert, Panoramas and Jouffroy towards their
  streets, the front of the Sofitel at the Porte de Sèvres (torn down in 2013), the warehouse on the Quai d'Austerlitz, the sides of the Marché Beauvau.
- **Colours of 1984**: the Bataclan wears its bright ones, though it was painted over for a while. The Piscine Molitor is as it was before its years of ruin, without the storeys of 2014.
- **Statues**: who is who in the groups of the Arc de Triomphe, the Opéra and the war memorials: the figures come from a set of some 60 (`sculptures.py`) and only the gesture is right. Most busts of the parks, the exact spots of the tombs of Montmartre and of many small tombs, the inner court of the
  Mémorial de la Déportation, the street wall of the Mémorial de la Shoah.
- **The Statue of Liberty at the Pont de Grenelle** (`liberty.py`, `liberty_figure.py`): her shape, her folds and her pedestal are measured in photos. For 1984 the gilding of her flame and her rays is left out, and the marble plaque of 1986:
  a photo of 1983 shows her without, and with dark letters on her tablet (gilded today). Guessed are the low block around the pedestal, which may be younger, and the top of her head.
- **The ways down to the Île aux Cygnes** (`island.py`, in no list because the bake knows nothing of them): the stairs at the Pont de Bir-Hakeim with their balustrades and the curved walls of the terrace, and at the Pont de Grenelle the footbridge,
  the stairs on both sides and the low terrace with its lawns. Outlines, steps and heights are those of the street survey, the looks those of photos. Guessed are the pier of the footbridge, how thick its deck is, how deep the walls reach and the railings of the stairs.
  Left out are today's handrail in the middle of the stairs at Bir-Hakeim, the street plates there, and the lamps and benches of the terrace.
- **Cité universitaire**: the backs, and the fronts of the houses of Tunisia and Lebanon. The two halls at the foot of the Fondation Avicenne.
- **The Louvre**: the way La Fayette looks in the Cour Napoléon (he stood there until the works for the pyramid) and the paths and beds of its two round gardens, read from aerial photos of 1965 to 1980. The arches for people on foot at the two gates stand open day and night. The doors beside the four ways into the Cour Carrée and their vaults: photos show them, but no measured drawing, so their inside is plain and what lies behind the side doors is dark. The front on Rue de Rivoli east of the
  Pavillon de Marengo follows an engraving of 1756 and photos of today.
- **Hôpital Lariboisière**: the fronts of the wing behind the wards, the sheds and the wall on Boulevard de la Chapelle. They made way for the new hospital of the 2020s, and only aerial photos from 1950 to 2005 show where they stood.
- **Total petrol station, 1 rue Pajol / Place de la Chapelle** (`pajol_station.py`): replaces the post-2005 CROUS Pajol student residence (`227996552`). Its corner lot, low service wings, open drive-through forecourt, and canopy footprint follow IGN aerial photos of 1950 to 1980; the translucent glass-block office (*carreaux de verre*), mechanical fuel pumps, garage bay doors, and 1982 TOTAL fascia and price totem (verified December 1984 franc prices from `docs/PERIOD_DETAILS.md`) follow *Tchao Pantin* (1983) and contemporary French urban Total stations.

## Names on the buildings

They are the real ones, as they stood there in 1984 (the owner's decision, 2026-12-30). What is cut in stone or stands on a theatre, a town hall or a station follows photographs. For stores, hotels, banks and cafes the name is right for that year,
but the letters are not always:

- **Seen in a photo of those years**: the Samaritaine (September 1985: letters on the roof, a second line on the front, dark blue boards with a yellow script), the hotel Concorde La Fayette with the yellow tubes "10e anniversaire" (it opened in 1974, so they hung there in 1984, though the photo's title says 1989) and the
  Palais des Congrès, the Grand Hôtel (1984), the Moulin Rouge with the cinema Paramount Montmartre beside it (1979, 1980 and 1983), the Closerie des Lilas (1983: white script on the canvas at the west end of the terrace; its other letters follow later photos),
  the Hilton (1981: on the end wall towards the Eiffel Tower), and the Total petrol station at 1 rue Pajol / Place de la Chapelle (*Tchao Pantin*, 1983: red TOTAL capitals with 1982 tri-color bands and December 1984 franc prices).
- **Old and still there**, so also in 1984: BAZAR DE L'HOTEL DE VILLE on the frieze of its rotunda, the Printemps' mosaics, F. POTIN in relief on Boulevard de Sébastopol, the mosaics THÉ and LUNCHS in Rue de Rennes under Tati's gingham (Tati since 1978), the Comptoir d'escompte's gilded frieze
  (the bank in it was the BNP), LVTETIA, CERAMIC HOTEL.
- **The name of that year in letters from photos of other years**: the Galeries Lafayette, the Société Générale (1920s), the Claridge (the hotel had closed around 1977, its letters stayed), the Ritz, the Café de la Paix, the Flore, the Deux Magots, Lipp, the Coupole, Maxim's, Fouquet's. The Bon Marché was "Au Bon Marché" until 1989.
- **The name of that year in invented letters**: the Lido, the Drugstore and Citroën on the Champs-Élysées, the Crédit Lyonnais, the George V, the Plaza Athénée, the Meurice (on its green blinds, as in photos of 2006 and 2009), and the hotels Novotel (Bagnolet), PLM Saint-Jacques and Sofitel (Porte de Sèvres).
  Dated photos of these places were looked for on 2026-12-30: none shows the sign.
  The Sheraton at Montparnasse was the Montparnasse Park Hotel from 1982 to 1986.
- **Without a name**: the Crillon, which wears none towards the square, and the Hôtel Nikko: a view from the Eiffel Tower of 1981 shows none on that side, and no other picture was found.

The photos and the notes lie in the research folder under `Places/Names of 1984`. The tool is `tools/paris/lettering.py`.

## Faults to repair

None known. The dam below the Pont d'Asnières and the Pont Maréchal Juin was the last of them.

## Places: Large churches

- Notre-Dame `notre_dame` (298, 164)
- Sainte-Chapelle `sainte_chapelle` (-58, -105)
- Sacré-Cœur `sacre_coeur` (-177, -3596)
- La Madeleine `madeleine` (-1552, -1749)
- Saint-Sulpice `sulpice` (-810, 377)
- Saint-Eustache `eustache` (-43, -994)
- Saint-Germain-des-Prés `germain` (-836, 46)
- Saint-Germain-l'Auxerrois `auxerrois` (-324, -563)
- Saint-Séverin `severin` (-10, 263)
- Saint-Étienne-du-Mont `etienne` (156, 881)
- Val-de-Grâce, the church `val_de_grace` (-298, 1544)
- Chapel of the Sorbonne `sorbonne` (-198, 666)
- Chapel of the Salpêtrière `salpetriere` (1329, 1735)
- Tour Saint-Jacques `jacques` (230, -393)
- Sainte-Trinité `trinite` (-1041, -2557)
- Saint-Augustin `augustin` (-1957, -2441)
- Saint-Vincent-de-Paul `vincent_paul` (469, -2726)
- Saint-Philippe-du-Roule `philippe` (-2570, -2133)
- Saint-Pierre-de-Chaillot `pierre_chaillot` (-3453, -1503)
- American Cathedral `american` (-3304, -1481)
- Sainte-Odile `odile` (-3846, -3659)
- Saint-Jean de Montmartre `jean_montmartre` (-553, -3314)
- Saint-Jacques-Saint-Christophe de la Villette `christophe_villette` (2518, -3850)
- Saint-Ambroise `ambroise` (2224, -745)
- Notre-Dame-de-la-Croix `croix` (3068, -1550)
- Saint-Jean-Baptiste de Belleville `belleville` (3210, -2333)
- Saint-Joseph-des-Nations `joseph` (2034, -1598)
- Saint-Pierre de Montrouge `montrouge` (-1401, 2837)
- Sainte-Anne de la Butte-aux-Cailles `anne` (286, 3150)
- Notre-Dame de la Gare `gare` (1629, 2753)
- Saint-Lambert de Vaugirard `lambert` (-3503, 1617)
- Notre-Dame de Clignancourt `clignancourt` (-23, -4302)
- Saint-Germain de Charonne `charonne` (4275, -640)
- Notre-Dame d'Auteuil `auteuil` (-5606, 761)
- Saint-Esprit `esprit` (3780, 1843)
- Sacré-Cœur de Gentilly `gentilly` (-733, 4250)
- Sainte-Chapelle de Vincennes `vincennes_chapel` (6644, 1396)
- Grande Mosquée `mosquee` (668, 1382)
- Sainte-Marie des Batignolles `marie_batignolles` (-2022, -3614)
- Saint-Pierre du Gros-Caillou `gros_caillou` (-2979, -603)
- Saint-Gervais `gervais` (653, -113)
- Saint-Paul-Saint-Louis `paul_louis` (1144, -9)
- Sainte-Clotilde `clotilde` (-1952, -445)
- Saint-Roch `roch` (-957, -1222)
- Saint-Nicolas-du-Chardonnet `nicolas` (328, 592)
- Saint-Julien-le-Pauvre `julien` (93, 268)
- Saint-Nicolas-des-Champs `nicolas_champs` (629, -1219)
- Saint-Martin-des-Champs, priory church `martin_champs` (666, -1285)
- Saint-Merri `merri` (375, -511)
- Saint-Laurent `laurent` (932, -2258)
- Saint-Louis-en-l'Île `louis_ile` (858, 360)
- Saint-Leu-Saint-Gilles `leu` (319, -937)
- Saint-Médard `medard` (324, 1620)
- Saint-Pierre de Montmartre `pierre_montmartre` (-247, -3586)
- Saint-François-Xavier `xavier` (-2382, 402)
- Sainte-Jeanne-d'Arc `jeanne_arc` (1107, -4109)
- Notre-Dame-de-Lorette `lorette` (-486, -2449)
- Saint-Michel des Batignolles `michel_batignolles` (-1526, -3861)
- Saint-Antoine-de-Padoue `antoine_padoue` (-3804, 2714)
- Saint-Christophe de Javel `christophe` (-4888, 1043)
- Saint-Eugène `eugene` (114, -2097)
- Notre-Dame-des-Victoires `victoires` (-346, -1375)
- Saint-Pierre de Neuilly `pierre_neuilly` (-5434, -3361)
- Notre-Dame du Perpétuel Secours `perpetuel` (3030, -786)
- Saint-Bernard de la Chapelle `bernard` (702, -3509)
- Notre-Dame-des-Champs `nd_champs` (-1382, 1209)
- Notre-Dame de Grâce de Passy `grace_passy` (-4798, -257)
- Saint-Ferdinand des Ternes `ferdinand` (-4013, -2723)
- Sainte-Marguerite `marguerite` (2610, 189)
- Saint-Léon `leon` (-3614, 362)
- Saint-Honoré-d'Eylau, new church `honore_nouvelle` (-4346, -1589)
- Saint-Denys du Saint-Sacrement `denys_sacrement` (1428, -602)
- Saint-Thomas-d'Aquin `thomas_aquin` (-1332, -229)
- Notre-Dame du Travail `travail` (-2128, 2036)
- Saint-Jacques du Haut-Pas `haut_pas` (-359, 1197)
- Saint-Jean-Baptiste de Grenelle `baptiste_grenelle` (-3915, 1212)
- Notre-Dame des Blancs-Manteaux `blancs_manteaux` (884, -495)
- Sainte-Élisabeth `elisabeth` (1088, -1289)
- Saint-Éloi `eloi` (3138, 1110)
- Notre-Dame du Rosaire `rosaire` (-2805, 2777)
- Notre-Dame de l'Assomption de Passy `assomption_passy` (-5819, -181)
- Saint-Gabriel `gabriel` (4418, 676)
- Saint-Ignace `ignace` (-1437, 417)
- Saint-Hippolyte `hippolyte` (1231, 3689)
- Notre-Dame de Fatima `fatima` (4195, -2726)
- Notre-Dame de la Salette `salette` (-3353, 2278)
- Saint-Antoine des Quinze-Vingts `quinze_vingts` (2044, 645)
- Saint-Georges de la Villette `georges` (2147, -2765)
- Notre-Dame de Bonne-Nouvelle `bonne_nouvelle` (315, -1676)
- Saint-Vincent-de-Paul de Clichy `clichy` (-3048, -5525)
- Saint-Justin, Levallois `justin` (-4055, -4478)
- Saint-Jean-Baptiste de Neuilly `baptiste_neuilly` (-6089, -3425)
- Saint-Jacques, Montrouge `jacques_montrouge` (-1897, 4021)
- Notre-Dame de Saint-Mandé `saint_mande` (5208, 1699)
- Saint-Pierre de Charenton `pierre_charenton` (5063, 3686)
- Sainte-Famille, Le Pré-Saint-Gervais `famille` (4203, -3474)
- Notre-Dame de Pontmain, Bagnolet `pontmain` (5446, -589)
- Pagoda of the Bois de Vincennes `pagoda` (5079, 2928)

## Places: Smaller churches and chapels

- Notre-Dame de l'Assomption, Rue Saint-Honoré `assomption` (-1479, -1462)
- Saint-Louis-d'Antin and Lycée Condorcet's front `condorcet` (-1287, -2246)
- Saint-Joseph des Carmes `carmes` (-1143, 650)
- Chapelle expiatoire `expiatoire` (-1652, -2157)
- Saint-Alexandre-Nevsky, Russian cathedral `nevsky` (-3193, -2602)
- Saint-Étienne, Greek cathedral `grec` (-3457, -1383)
- Saint-Jean-Baptiste, Armenian cathedral `armen` (-2838, -1285)
- Saint-François-de-Sales, old and new church `sales_old` (-2979, -3365), `sales_new` (-2966, -3415)
- Saint-Charles de Monceau `monceau` (-2402, -3166)
- Saint-Honoré-d'Eylau, old church, Place Victor-Hugo `eylau` (-4468, -1675)
- Saint-Marcel, Boulevard de l'Hôpital `marcel_hopital` (966, 1894)
- Saint-Martin des Champs, Rue Albert-Thomas `thomas` (1269, -1724)
- Saint-Joseph-Artisan `artisan` (1632, -2984)
- Saint-Dominique `dominique` (-817, 2484)
- Sainte-Geneviève des Grandes-Carrières `genevieve_carrieres` (-828, -4500)
- Sainte-Hélène `helene` (-221, -4683)
- Saint-Joseph des Épinettes `epinettes` (-1820, -4371)
- Saint-André de l'Europe `andre` (-1439, -3020)
- Saint-Jean-Bosco `bosco` (3824, -56)
- Cœur-Eucharistique de Jésus `coeur` (4457, -1442)
- Saints-Cyrille-et-Méthode `cyrille` (4331, -622)
- Sainte-Jeanne de Chantal, Porte de Saint-Cloud `chantal` (-6596, 1684)
- Chapelle de la Médaille miraculeuse, Rue du Bac `medaille` (-1681, 393)
- Chapel of the Missions étrangères `missions` (-1683, 274)
- Chapel of the Laennec hospital `laennec` (-1767, 486)
- Notre-Dame de la Compassion, Porte Maillot `compassion` (-4568, -3045)
- Notre-Dame de Consolation, Rue Jean-Goujon `consolation` (-2908, -1258)
- Crematorium of Père-Lachaise `columbarium` (3687, -857)
- Chapel of Père-Lachaise `chapelle_lachaise` (3459, -729)
- Saint-Louis, Vincennes `louis_vincennes` (5372, 756)
- Notre-Dame du Liban `liban` (-44, 1164)
- Saint-Éphrem `ephrem` (131, 679)
- Saints-Archanges, Rue Jean-de-Beauvais `archanges` (98, 551)
- Saint-François d'Assise, Rue de Mouzaïa `francois_assise` (3376, -2837)
- Notre-Dame des Otages `otages` (4220, -2167)
- Immaculée-Conception `immaculee` (4223, 997)
- Bon-Pasteur `bon_pasteur` (3384, -193)
- Saint-Jean-Baptiste de la Salle `jb_salle` (-2482, 1442)
- Sainte-Rosalie `rosalie` (250, 2699)
- Saint-Albert-le-Grand `albert_grand` (-301, 2946)
- Sainte-Claire, Porte de Pantin `claire` (3653, -3791)
- Notre-Dame des Foyers `foyers` (1784, -3594)
- Notre-Dame du Bon Conseil `bon_conseil` (330, -4517)
- Notre-Dame de l'Assomption des Buttes-Chaumont `assomption_buttes` (2421, -3256)
- Port-Royal, abbey church `port_royal` (-551, 1742)
- Chapel of the hospital Tenon `tenon` (4123, -1266)
- Chapel of the hospital Saint-Louis `stlouis_chapel` (1504, -2179)
- Chapel of the Apprentis d'Auteuil `auteuil_apprentis` (-5481, 279)
- Notre-Dame du Saint-Sacrement `sacrement` (-4826, -878)
- Spanish church, Rue de la Pompe `espagnole` (-5156, -926)
- Sainte-Croix, Armenian Catholic cathedral `croix_armen` (1091, -724)
- Saint-Vladimir-le-Grand, Ukrainian cathedral `vladimir` (-1112, -44)
- Saint-Serge `serge` (2822, -3197)
- Trois-Saints-Docteurs, Rue Pétel `docteurs` (-3413, 1459)
- Saint-Irénée, Boulevard Auguste-Blanqui `irenee` (-54, 2556)
- Abbey Sainte-Marie, Rue de la Source `source` (-5656, 296)
- Grande Chapelle of the seminary, Issy `issy_chapelle` (-5025, 3194)
- Saint-Étienne, Issy `issy_etienne` (-5119, 3468)
- Saint-Rémy, Vanves `vanves` (-4423, 3674)
- Notre-Dame, Malakoff `malakoff` (-3002, 3782)
- Saint-Saturnin, Gentilly `gentilly_saturnin` (378, 4337)
- Saint-Pierre-Saint-Paul, Ivry `ivry_esperance` (1875, 4079)
- Sainte-Agnès, Maisons-Alfort `agnes` (5502, 4359)
- Saints-Anges-Gardiens, Saint-Maurice `anges` (8068, 4365)
- Saint-Germain, Pantin `pantin_germain` (4957, -4230)
- Saint-Leu-Saint-Gilles, Bagnolet `bagnolet` (5491, -1729)
- Notre-Dame du Rosaire, Les Lilas `lilas_rosaire` (5049, -2746)
- Sainte-Bernadette, Levallois `bernadette` (-4919, -4479)
- Saint-Jacques and Bienheureuse-Isabelle, Neuilly `isabelle` (-6927, -2548), `jacques_neuilly` (-5590, -4164)
- The small chapels of convents, hospitals and schools `claude_bernard_chapel` (-6541, 1382), `bon_secours_armees` (-1375, 951), `janson_chapel` (-4768, -1179), `belleville_low` (2480, -2057), `bon_secours_plantes` (-1992, 3004), `valmy` (4111, 3016), `bonne_delivrance` (-6030, -3986), `paix_soult` (3764, 1166), `anges_vaugirard` (-1644, 896), `lys_blomet` (-2728, 1192), `grace_fondary` (-4011, 618), `charles_simon` (4546, 73), `joseph_cluny` (-587, 2138), `louis_alfort` (4987, 4451), `marc_malakoff` (-3945, 4429), `paul_plaisance` (-1743, 3345), `pierre_paul_tissandier` (1504, -5006), `pierre_stsulpice` (-1094, 1027), `remi_vingts` (1890, 361), `sauveur_issy` (-4996, 2834), `yves_foyer` (-969, 3209), `bernadette_auteuil` (-5660, 674), `velankany` (4906, 939), `jeanne_reille` (-507, 3213), `conflans_chapel` (4357, 3713), `jesus_enfant` (-2013, -520), `boucicaut_chapel` (-4546, 1416), `vincent_hopital` (-788, 1848), `chardon_lagache` (-5636, 859), `joseph_hopital` (-2516, 2725), `france_malakoff` (-3921, 3988), `blomet_chapel` (-3665, 1611), `dominicaines_charles` (-3594, 1805), `loriettes` (5433, -1856), `auxiliatrices` (-1904, 860), `jean_dieu` (-3798, 1630), `christ_mediateur` (-5291, 111), `clos_sacre` (-4634, 4480), `corpus_christi` (-3197, -2221), `marie_reparatrice` (-6110, 931), `visitation` (-749, 1756), `grace_hospital` (-288, 1482), `coreenne` (-898, 1667), `charite_malar` (-2947, -514), `lalique` (-1419, 1165), `assomption_violet` (-3943, 885), `annonciation_honore` (-3053, -2427), `francois_rose` (-1170, 3131), `martyrium` (-389, -3291), `benoit_priory` (-243, -3678), `adventiste_neuilly` (-4942, -3678), `armenienne_issy` (-5775, 3540), `roumaine_ribera` (-5617, 229), `auxiliatrice_clichy` (-2291, -5215), `nazareth_lecourbe` (-4579, 1974), `coptes` (3530, -1836), `pauvres_issy` (-5740, 2984), `benoit_issy` (-4769, 2808), `bruno_issy` (-6120, 3909), `francois_vanves` (-3757, 3309), `deux_moulins` (1077, 2626), `joseph_raymond` (-2700, 4415), `sava` (340, -4362), `seraphin` (-3043, 1288), `genevieve_auteuil` (-6210, 1381), `reine_levallois` (-3777, -4905), `mariavite` (222, -1919), `presentation` (-3840, 2453), `evangelique_issy` (-6030, 3602), `croix_thouin` (209, 1050)

## Places: Protestant churches, synagogues and others

- Oratoire du Louvre `oratoire` (-424, -804)
- Great synagogue, Rue de la Victoire `synagogue` (-672, -2355)
- Temple du Marais, Rue Saint-Antoine `temple_marais` (1494, 140)
- Temple de Pentemont `pentemont` (-1754, -239)
- Les Billettes, church and cloister `billettes` (690, -388)
- American Church, Quai d'Orsay `american_quay` (-2850, -877)
- Temple de la Rédemption, Rue Chauchat `redemption` (-408, -2149)
- Synagogue of Rue Pavée (Guimard) `pavee` (1091, -156)
- Synagogue of Rue des Tournelles `tournelles` (1543, -84)
- Synagogue of Rue de Nazareth `nazareth` (1044, -1378)
- Synagogue of Rue Buffault `buffault` (-220, -2410)
- Temple du Saint-Esprit, Rue Roquépine `roquepine` (-1886, -2103)
- Temple de l'Annonciation, Rue Cortambert `annonciation` (-4787, -870)
- Temple de l'Étoile `temple_etoile` (-4293, -2532)
- Temple des Batignolles `temple_batignolles` (-1670, -3178)
- Temple de Belleville `temple_belleville` (2664, -2002)
- Swedish church, Rue Médéric `swedish` (-3112, -2947)
- Church of Christ, Scientist, Boulevard Saint-Jacques `scientist` (-602, 2367)
- Adventist church, Boulevard de l'Hôpital `adventist` (799, 2235)
- Antoinist temple, Rue Vergniaud `antoinist` (-64, 3008)
- Synagogue Copernic `copernic` (-4169, -1687)

## Places: Monuments, statues and fountains

- Arc de Triomphe `arc` (-3708, -2181)
- Tour Eiffel `eiffel` (-3762, -456)
- Panthéon `pantheon` (10, 917)
- Arc du Carrousel (-942, -818)
- Porte Saint-Denis `denis` (517, -1702)
- Porte Saint-Martin `martin` (734, -1628)
- Colonne Vendôme `vendome` (-1191, -1458)
- Colonne de Juillet, Place de la Bastille `july` (1709, 157)
- Obelisk, fountains and town statues, Place de la Concorde `concorde` (-1802, -1241)
- Two columns and pavilions of the Barrière du Trône `column_north` (3860, 710)
- Two pavilions of the Barrière d'Enfer, Place Denfert-Rochereau `denfert` (-1005, 2283)
- Rotonde de la Villette `villette` (1765, -3212)
- Rotonde and colonnade, Parc Monceau `rotonde` (-2671, -2892)
- Arènes de Lutèce `lutece` (501, 1063)
- Fontaine Saint-Sulpice `fountain` (-924, 391)
- Fontaine aux Lions de Nubie, La Villette `lions` (3438, -3877)
- Temple de la Sibylle, Buttes-Chaumont `sibylle` (2755, -2939)
- Monument à la République, Place de la République `republique` (1332, -1441)
- Triomphe de la République, Place de la Nation `nation` (3668, 704)
- Lion de Belfort, Place Denfert-Rochereau `lion` (-1000, 2229)
- Statue de la Liberté, Pont de Grenelle `liberty` (-4858, 450)
- Louis XIV on horseback, Place des Victoires `louis14` (-332, -1259)
- Henri IV on horseback, Pont Neuf `henri` (-354, -302)
- Louis XIII on horseback, Place des Vosges `place_des_vosges` (1448, -118)
- Jeanne d'Arc, Place des Pyramides `jeanne` (-992, -1056)
- Monument au maréchal Moncey, Place de Clichy `moncey` (-1323, -3244)
- Fontaine Saint-Michel `saint_michel` (-158, 140)
- Fontaine du Palmier, Place du Châtelet `palmier` (109, -338)
- Fontaine des Innocents `innocents` (167, -687)
- Fontaine des Quatre-Parties-du-Monde, Observatoire `quatre_parties` (-674, 1480)
- Fontaine Médicis, Luxembourg `medicis` (-487, 707)
- Fontaine Stravinsky, beside Beaubourg `stravinsky` (419, -557)
- Fontaines de Varsovie, Trocadéro `varsovie` (-4095, -785)
- Chevaux de Marly, Champs-Élysées `marly_north` (-1944, -1356), `marly_south` (-1965, -1306)
- Charlemagne, before Notre-Dame `charlemagne` (170, 145)
- Maréchal Foch, Trocadéro `foch` (-4286, -973)
- Balzac by Rodin, Carrefour Vavin `balzac` (-1211, 1338)
- Danton, Carrefour de l'Odéon `danton` (-493, 239)
- Guimard's métro entrances, and all others (`MM.ENTRANCES` in `metro_entrances.py`, no models of their own, the two large roofs have) `metro_abbesses` (-500, -3336), `metro_dauphine` (-5007, -1961)
- Étienne Marcel, Hôtel de Ville garden `marcel` (462, -132)
- Georges Clemenceau, Champs-Élysées `clemenceau` (-2298, -1401)
- Maréchal Joffre, École militaire `joffre` (-3159, 145)
- Albert Ier, Cours la Reine `albert` (-2012, -1147)
- George Washington, Place d'Iéna `washington` (-3800, -1177)
- Simón Bolívar, Cours la Reine `bolivar` (-2311, -1137)
- Maréchal Ney, Carrefour de l'Observatoire `ney` (-709, 1596)
- Galliéni, Fayolle and Mangin, Place Vauban `gallieni` (-2501, 62), `fayolle` (-2405, 71), `mangin` (-2442, 430)
- Vauban, Boulevard de La Tour-Maubourg `vauban` (-2585, -409)
- Admiral de Grasse, Trocadéro `grasse` (-4260, -658)
- Memorial to those shot at the cascade, Bois de Boulogne `fusilles_cascade` (-7440, -867)
- Général Leclerc, Porte d'Orléans `leclerc` (-1563, 3697)
- Diderot, Boulevard Saint-Germain `diderot` (-840, 106)
- Montaigne and Auguste Comte, Quartier latin `montaigne` (-132, 502), `comte` (-280, 629)
- Beaumarchais, Rue Saint-Antoine `beaumarchais` (1561, 112)
- Balzac by Falguière, Avenue de Friedland `balzac_friedland` (-3191, -2277)
- Alexandre Dumas father and son, Sarah Bernhardt, Place du Général-Catroux `dumas` (-2638, -3200), `dumas_fils` (-2507, -3107), `sarah` (-2536, -3096)
- Alphand, Avenue Foch `alphand` (-4083, -2179)
- Pasteur, Place de Breteuil `pasteur` (-2517, 776)
- Jeanne d'Arc, Place Saint-Augustin `jeanne_augustin` (-1916, -2352)
- La France renaissante, Pont de Bir-Hakeim `france` (-4253, -184)
- Le Zouave, Pont de l'Alma `zouave` (-3205, -1066)
- Sainte Geneviève, Pont de la Tournelle `genevieve` (695, 471)
- Athéna, Porte Dorée `athena` (4538, 2191)
- Fontaine de la Vierge, behind Notre-Dame `vierge` (405, 212)
- Fontaine Molière `moliere` (-664, -1236)
- Fontaine des Quatre-Saisons, Rue de Grenelle `saisons` (-1521, -39)
- Fontaine Louvois `louvois` (-592, -1508)
- Fontaines of the Rond-Point des Champs-Élysées `rondpoint` (-2615, -1629)
- Fontaines of Place André-Malraux `malraux` (-786, -1032)
- Fontaine aux Lions, Place Félix-Éboué `eboue` (3653, 1680)
- Fontaine, Place Victor-Hugo `hugo` (-4423, -1731)
- Place Saint-Georges, monument to Gavarni `gavarni` (-585, -2669)
- Monument aux Morts, Père-Lachaise `aux_morts` (3380, -692)
- Famous tombs of Père-Lachaise, Montmartre and Montparnasse (Pierre Larousse among them) `mur_federes` (3983, -554), `tomb_thiers` (3465, -715), `cone_beaujour` (3496, -940), `abelard` (3384, -502), `casimir_perier` (3512, -592), `demidoff` (3605, -541), `victimes_revolutions` (3381, -987), `tombs_gate` (3333, -654), `tombs_chopin` (3496, -604), `tombs_poets` (3431, -892), `tombs_hill` (3603, -726), `tombs_marshals` (3677, -482), `tomb_wilde` (3844, -797), `tomb_proust` (3613, -930), `camps` (3932, -544), `tombs_montmartre` (-1085, -3658), `tombs_montparnasse` (-1450, 1802), `moulin_charite` (-1567, 1833)
- Mur des Fédérés `mur_federes` (3983, -554)
- Mémorial de la Déportation, Île de la Cité `deportation` (478, 305)
- Mémorial de la Shoah, Rue Geoffroy-l'Asnier `shoah` (751, -50)
- Statues of the Luxembourg garden `lux_queens_west` (-711, 850), `lux_queens_east` (-572, 857), `lux_parterre` (-642, 862), `lux_east` (-496, 790), `lux_west` (-837, 713), `lux_south_west` (-858, 1010)
- Statues of the Tuileries and the Carrousel `tui_gate` (-1681, -1142), `tui_basin` (-1509, -1154), `tui_pools` (-1309, -997), `tui_round` (-1207, -948), `tui_east` (-1132, -914), `carrousel_statues` (-998, -852)
- Tour Jean-sans-Peur `jean_sans_peur` (172, -1091)
- Garibaldi, Place Cambronne `garibaldi` (-3230, 645)
- Benjamin Franklin `franklin` (-4353, -847)
- Mickiewicz, Cours Albert-Ier `mickiewicz` (-2991, -1124)
- Francis Garnier, Port-Royal `garnier` (-679, 1574)
- Jeanne d'Arc, Boulevard Saint-Marcel `jeanne_marcel` (807, 1800)
- Philippe Pinel, Salpêtrière `pinel` (1225, 1561)
- Berlioz `berlioz` (-1142, -3207)
- Léon Serpollet, Place Saint-Ferdinand `serpollet` (-4212, -2652)
- Daubenton, Jardin d'Acclimatation `daubenton` (-5984, -2772)
- Barye, Pont de Sully `barye` (1011, 495)
- Steinlen, Place Constantin-Pecqueur `steinlen` (-582, -3899)
- Monuments of the Parc Monceau `naumachie` (-2544, -2881)
- Fontaine Cuvier, Rue Linné `cuvier` (665, 1167)
- Fontaine de Mars, Rue Saint-Dominique `mars` (-3183, -463)
- Fontaine Gaillon `gaillon` (-832, -1627)
- Fontaine du Fellah, Rue de Sèvres `fellah` (-1812, 628)
- Mire de l'Observatoire, Parc Montsouris `mire` (-680, 3720)
- Travailleurs municipaux, Père-Lachaise `victimes_revolutions` (3381, -987)
- Pavillon des Indes, Courbevoie `pavillon_indes` (-5649, -5062)
- Temple de Reuilly, Bois de Vincennes `temple_reuilly` (5106, 2756)
- War memorials of the suburbs, about 12 `wm_montrouge` (-2021, 4124), `wm_saintmande` (5290, 1281), `wm_levallois` (-4172, -5321), `wm_lilas` (4860, -3078), `wm_gentilly` (151, 4350), `wm_kremlin` (818, 4551), `wm_vincennes` (6845, 1096), `wm_neuilly` (-5187, -3031), `wm_clichy` (-3107, -4734), `wm_pantin` (5157, -3430), `wm_pre` (4501, -3479), `wm_malakoff` (-3287, 3837), `wm_vanves` (-4085, 3582), `wm_issy` (-5362, 3194), `wm_clichy_wall` (-2381, -5482)
- The four lion fountains of the Place des Vosges `vosges_fountain_nw` (1428, -151), `vosges_fountain_ne` (1480, -138), `vosges_fountain_sw` (1415, -100), `vosges_fountain_se` (1466, -86)
- Hittorff's fountains, the eight towns and the columns of the Place de la Concorde `concorde_fountains` (-1802, -1241), `concorde_towns` (-1802, -1241), `concorde_columns` (-1802, -1241)
- The gilded figures of the Palais de Chaillot `golden_figures` (-4228, -917)
- La Fayette and Washington, Place des États-Unis `fayette_washington` (-3860, -1576)
- La Fayette, Cour Napoléon of the Louvre `fayette_louvre` (-797, -762)
- Rochambeau, Place Rochambeau `rochambeau` (-3594, -1349)
- The writers of the Parc Monceau `writers` (-2750, -2800)
- Louis XIII on horseback, Place des Vosges `louis13` (1447, -119)

## Places: Bridges

- Pont de la Concorde `bridge_concorde` (-1916, -1012)
- Pont Alexandre III `alexandre` (-2360, -1045)
- Pont Neuf `bridge_neuf` (-364, -236), `bridge_neuf_2` (-285, -375)
- Pont de Bir-Hakeim `bridge_bir_hakeim` (-4272, -174)
- Pont des Arts `bridge_arts` (-602, -451)
- Pont d'Iéna `bridge_iena` (-3939, -630)
- Pont du Carrousel `bridge_carrousel` (-943, -552)
- Pont Royal `bridge_royal` (-1162, -642)
- Pont au Change and Pont Saint-Michel `bridge_au_change` (71, -248), `bridge_saint_michel` (-89, 40)
- Pont Marie `bridge_marie` (847, 187)
- Pont Mirabeau `bridge_mirabeau` (-5156, 827)
- Pont de l'Alma `bridge_alma` (-3226, -1028)
- The other bridges of the Seine `bridge_alexandre_iii` (-2360, -1046), `bridge_louis_philippe` (628, 73), `bridge_tournelle` (703, 430), `bridge_austerlitz` (1473, 1070), `bridge_bercy` (2117, 1841), `bridge_tolbiac` (2561, 2416), `bridge_national` (2995, 2971), `bridge_petit_pont_cardinal` (81, 129), `bridge_invalides` (-2592, -1036), `bridge_sully` (887, 527), `bridge_sully_2` (1085, 437), `bridge_notre_dame` (205, -188), `bridge_arcole` (350, -114), `bridge_au_double` (191, 206), `bridge_saint_louis` (507, 192), `bridge_archeveche` (418, 327), `bridge_foot_debilly` (-3583, -936), `bridge_foot_leopold_sedar` (-1545, -830), `bridge_grenelle_cadets_de` (-4820, 430), `bridge_garigliano` (-5698, 1632), `bridge_issy_les_moulineaux` (-6357, 2631), `bridge_courbevoie` (-5873, -4668), `bridge_marechal_juin` (-5726, -4442), `bridge_levallois` (-5002, -5175), `bridge_asnieres` (-4140, -5565), `bridge_conflans_aval` (3860, 3790), `bridge_conflans_amont` (3973, 3854), `bridge_ivry` (4688, 4474), `bridge_charenton` (5392, 4220), `bridge_foot_d_ivry` (4439, 4157), `bridge_foot_de_charenton` (4478, 4083), `bridge_foot_d_alfortville` (4918, 4276)
- The bridges of the canals `bridge_morland` (1473, 827), `bridge_voi_mazas` (1426, 871), `bridge_maria_casares` (1474, -2555), `bridge_helene_duc` (1349, -2061), `bridge_bernadette_lafont` (1468, -1816), `bridge_foot_arletty` (1345, -2074), `bridge_foot_michele_morgan` (1299, -2154), `bridge_foot_emmanuelle_riva` (1420, -1915), `bridge_foot_maria_schneider` (1474, -1810), `bridge_foot_jane_birkin` (1530, -1694), `bridge_foot_jim_morrison` (1560, 596), `bridge_maria_pacome` (1616, -2805), `bridge_r_de_crimee` (2493, -3751), `bridge_r_de_l` (2749, -3938), `bridge_foot_de_la` (2172, -3514), `bridge_foot_de_crimee` (2502, -3757), `bridge_boulevard_macdonald` (2698, -4924), `bridge_av_corentin_cariou` (2825, -4605), `bridge_boulevard_macdonald_l_ourcq` (3560, -4553), `bridge_avenue_du_general` (4084, -4582), `bridge_delizy` (4720, -4488)

## Places: Palaces, museums, schools, hospitals

- Louvre and Tuileries wings `louvre` (-727, -737)
- Opéra Garnier `opera` (-1019, -1962)
- Conciergerie, Palais de Justice `justice` (-99, -152)
- Institut de France `institut` (-624, -289)
- Palais du Luxembourg `luxembourg` (-635, 659)
- Palais-Royal `royal` (-618, -1042)
- Palais de l'Élysée `elysee` (-2133, -1784)
- Dôme des Invalides `dome` (-2442, -87)
- École militaire `ecole` (-3036, 191)
- Observatoire `observatoire` (-700, 1994)
- Palais Brongniart (Bourse) `bourse` (-313, -1636)
- Bourse de commerce `exchange` (-213, -932)
- Mairie du 1er with its bell tower `town_hall` (-322, -620)
- Mairie du 19e `mairie_19` (2671, -3152)
- Grand Palais `grand_palais` (-2466, -1324)
- Petit Palais `petit_palais` (-2256, -1305)
- Orsay `orsay` (-1407, -620)
- Château de Vincennes `castle` (6606, 1333)
- Bagatelle `bagatelle` (-7215, -1987)
- Moulin Rouge `moulin_rouge` (-945, -3345)
- Moulin Radet `radet` (-609, -3668)
- Windmill of Longchamp `moulin` (-8105, -1111)
- Fire stations: Blanche and nine more
- Hôtel de Ville `city_hall` (488, -215)
- Hôtel des Invalides `invalides` (-2431, -250)
- Sorbonne `sorbonne_halls` (-180, 630)
- Palais Bourbon, court and south front `bourbon` (-1979, -884)
- Hôtel de la Marine and Hôtel de Crillon, Place de la Concorde `marine` (-1657, -1403), `crillon` (-1762, -1455)
- Place Vendôme, all fronts `place_vendome` (-1191, -1459)
- Place des Vosges, 36 pavilions `place_des_vosges` (1448, -118)
- Rue de Rivoli, the arcades `rivoli_1` (-1480, -1260), `rivoli_2` (-1480, -1260), `rivoli_3` (-1480, -1260), `rivoli_4` (-1480, -1260), `rivoli_5` (-1480, -1260), `rivoli_6` (-1480, -1260), `rivoli_7` (-1480, -1260), `rivoli_8` (-1480, -1260), `rivoli_9` (-1480, -1260), `rivoli_10` (-1480, -1260), `rivoli_11` (-1480, -1260), `castiglione_west` (-1298, -1302), `castiglione_east` (-1298, -1302)
- Tribunal de commerce `commerce` (62, -142)
- Moulin de la Galette (Blute-fin) `blutefin` (-668, -3699)
- Place Dauphine and the two houses on the Pont Neuf `dauphine_north` (-243, -230), `dauphine_south` (-243, -230)
- Place des Victoires, fronts `place_des_victoires` (-322, -1265)
- Palais Royal: Comédie-Française `comedie` (-700, -1019)
- Val-de-Grâce, abbey `abbey` (-316, 1621)
- Hôtel de la Monnaie `monnaie` (-486, -260)
- Hôtel-Dieu and Préfecture de police `hoteldieu` (216, 74), `prefpolice` (121, -1)
- Hôtel de Matignon `matignon` (-1853, -50)
- Ministry of Foreign Affairs, Quai d'Orsay `quaidorsay` (-2170, -905)
- Hôtel de Lassay `lassay` (-2058, -882)
- Hôtel de Brienne and the ministry of defence `brienne` (-1982, -599), `defense` (-1813, -653)
- Hôtel Beauvau, ministry of the Interior `beauvau` (-2110, -1955)
- Banque de France `banque` (-495, -1045)
- Cour des comptes `comptes` (-1458, -1418)
- Caisse des dépôts `cdc` (-1267, -595)
- Hôtel de Salm (Légion d'honneur) `salm` (-1556, -727)
- Hôtel de Soubise and Hôtel de Rohan `soubise` (868, -566), `rohan` (1076, -611)
- Hôtel Carnavalet `carnavalet` (1213, -286)
- Hôtel Salé `sale` (1214, -588)
- Hôtel de Sens `sens` (951, 130)
- Hôtel de Sully `sully` (1312, 17)
- Hôtels d'Aumont, de Beauvais, de Saint-Aignan, de Guénégaud `aumont` (885, -46), `beauvais` (924, -102), `aignan` (684, -750), `guenegaud` (948, -760)
- Hôtel Lambert and Hôtel de Lauzun `hotel_lambert` (1020, 355), `lauzun` (970, 313)
- Hôtel de Cluny and the Roman baths `cluny` (-137, 441)
- Hôtel Biron (Musée Rodin) `biron` (-2204, -105)
- Bibliothèque nationale, Rue de Richelieu `richelieu` (-463, -1479)
- Bibliothèque and Pavillon de l'Arsenal `arsenal` (1297, 468), `pavarsenal` (1212, 428)
- Conservatoire des arts et métiers `artsmetiers` (672, -1438)
- Collège de France `college` (-14, 621)
- Faculté de droit and Mairie du 5e, Place du Panthéon `droit` (-53, 838), `mairie5` (-95, 959)
- Bibliothèque Sainte-Geneviève `bsg` (-7, 832)
- École des Beaux-Arts `beauxarts` (-900, -259), `malaquais` (-825, -384)
- École de médecine and Cordeliers `medecine` (-390, 338), `cordeliers` (-328, 446)
- Lycée Henri-IV and Tour Clovis `henri4` (76, 992)
- Lycée Louis-le-Grand `louislegrand` (-129, 714)
- École des Mines `mines` (-507, 1026)
- Institut d'art et d'archéologie `art` (-728, 1166)
- Galliera `galliera` (-3595, -1253)
- Orangerie and Jeu de Paume `orangerie` (-1688, -1057), `jeupaume` (-1571, -1263)
- Musée Guimet `guimet` (-3798, -1244)
- Musée Jacquemart-André `jacquemart` (-2546, -2336)
- Musées Camondo and Cernuschi `camondo` (-2404, -2728), `cernuschi` (-2426, -2822)
- Jardin des Plantes: the great gallery `evolution` (784, 1363)
- Jardin des Plantes: palaeontology and mineralogy `paleonto` (1289, 1245), `mineralogie` (862, 1405)
- Jardin des Plantes: glasshouses `serres_plantes` (871, 1265)
- Salpêtrière, the fronts `salpetriere` (1329, 1735), `salp_front` (1380, 1658)
- Hôpital Saint-Louis, the square of 1607 `stlouis` (1449, -2108)
- Hôpital Lariboisière `lariboisiere` (479, -3070)
- Prison de la Santé `sante` (-466, 2283)
- Couvent des Récollets `recollets` (1114, -2371)
- Manufacture des Gobelins `gobelins` (493, 2172)
- Halle Saint-Pierre `hallepierre` (-71, -3340)
- Caserne Vérines, Place de la République `verines` (1314, -1537)
- Caserne des Célestins and Caserne Babylone `celestins` (1269, 371), `babylone` (-2044, 310)
- Quinze-Vingts `quinzevingts` (1930, 376)
- Château de la Muette (OCDE) `muette` (-5630, -816)
- Imprimerie nationale `imprimerie` (-4770, 1026)
- Musée de la Chasse and the gate of Clisson's quarter `guenegaud` (948, -760)
- Séminaire Saint-Sulpice `seminaire` (-923, 443)
- Château d'eau de Montmartre `chateau_deau` (-462, -3621)
- Moulin de la Charité, Montparnasse cemetery `moulin_charite` (-1567, 1833)
- Moulin de la Tour, Ivry `moulin_ivry` (1996, 4077)
- Château de Longchamp `longchamp_chateau` (-7943, -1192), `longchamp_tour` (-7976, -1219)
- Château de Conflans `conflans_gate` (4187, 3592), `conflans_chapel` (4357, 3713)
- Séminaire d'Issy `issy_seminaire` (-5072, 3211)
- Caserne Monge `monge` (397, 1304)
- Cité universitaire: Deutsch-de-la-Meurthe `cite_deutsch` (-834, 3820), `cite_entree` (-568, 3811)
- Cité universitaire: the national houses and the common ones `cite_lyon` (-717, 3838), `cite_college_east` (-770, 3786), `cite_college_west` (-860, 3754), `cite_canada` (-694, 3767), `cite_argentine` (-625, 3792), `cite_tunisie` (-954, 3676), `cite_paye` (-971, 3743), `cite_grece` (-1032, 3746), `cite_cuba` (-1126, 3687), `cite_asie` (-1183, 3690), `cite_hollande` (-1142, 3610), `cite_provinces` (-1065, 3686), `cite_usa` (-482, 3840), `cite_mexique` (-497, 3904), `cite_franco` (-402, 3958), `cite_belgique` (-411, 3902), `cite_espagne` (-381, 3992), `cite_suede` (-329, 3993), `cite_danemark` (-274, 3993), `cite_norvege` (-296, 4028), `cite_agro` (-346, 3910), `cite_japon` (-319, 3938), `cite_italie` (-296, 3891), `cite_iaa` (-254, 3956), `cite_inde` (-242, 3977), `cite_maroc` (-191, 3916), `cite_portugal` (-232, 4136), `cite_allemagne` (-768, 4053), `cite_cambodge` (-722, 4090), `cite_metiers` (-957, 4068), `cite_liban` (-574, 4101), `suisse` (-247, 4088), `bresil` (-194, 4074)
- Bastille quarter: Lycée Charlemagne and the wall of Philippe Auguste `philippe_auguste` (1082, 83)
- Château d'Anet's gate, École des Beaux-Arts `anet` (-840, -309)
- The court of the Palais Bourbon `bourbon_court` (-1998, -790)
- Hôtel de Bretonvilliers `bretonvilliers` (963, 405)
- Water tower of Montmartre `water_tower` (-266, -3677)

## Places: Town halls

- Mairie du 10e `mairie10` (870, -1941)
- Mairie du 14e `mairie14` (-1403, 2380)
- Mairie du 13e `mairie13` (688, 2467)
- Mairie du 12e `mairie12` (3117, 1511)
- Mairie du 18e `mairie18` (-56, -4216)
- Mairie du 20e `mairie20` (3909, -1152)
- Mairie du 3e `mairie3` (1173, -1073)
- Mairie du 4e `mairie4` (719, -175)
- Mairie du 6e `mairie6` (-971, 413)
- Mairie du 11e `mairie11` (2476, -432)
- Mairie du 15e `mairie15` (-3362, 1461)
- Mairie du 16e `mairie16` (-5073, -1092)
- Mairie du 9e, Hôtel d'Augny `mairie9` (-337, -2025)
- Mairie du 7e `mairie7` (-1919, -297)
- Mairie de Montrouge `beffroi` (-1937, 3904), `mairie_montrouge` (-1902, 3948)
- Mairie du Pré-Saint-Gervais and Mairie des Lilas `mairie_pre` (4218, -3134), `lilas` (5154, -2740)
- Mairie de Neuilly `neuilly` (-5534, -3424)
- Mairie de Pantin `pantin` (4098, -4680)
- Mairie de Levallois `mairie_levallois` (-4206, -4311)
- Mairie d'Ivry `ivry` (3014, 4737)
- Mairie d'Issy `issy` (-5301, 3287)
- Mairie du 8e `mairie8` (-2042, -2612)
- Mairie du 17e `mairie17` (-1705, -3378)
- Mairies de Clichy, Vanves, Malakoff, Gentilly, Kremlin-Bicêtre `mairie_clichy` (-2965, -5398), `mairie_vanves` (-4164, 3639), `mairie_malakoff` (-3267, 3702), `mairie_gentilly` (141, 4337), `mairie_kremlin` (774, 4682)
- Mairies de Saint-Mandé, Charenton (Pavillon d'Antoine de Navarre), Bagnolet `mairie_saintmande` (5362, 1289), `mairie_charenton` (5133, 3908), `mairie_bagnolet` (5235, -1542)

## Places: Theatres and cinemas

- Théâtre du Châtelet and Théâtre de la Ville `chatelet` (33, -372), `theatre_ville` (166, -314)
- Odéon `odeon` (-525, 540)
- Opéra-Comique `favart` (-569, -1863)
- Grand Rex `rex` (142, -1777)
- Olympia, Folies Bergère `olympia` (-1268, -1756), `folies` (-52, -2183)
- Cirque d'Hiver `cirque` (1597, -975)
- Théâtre des Champs-Élysées `tce` (-3117, -1268)
- Théâtres de la Porte-Saint-Martin and de la Renaissance `portemartin` (821, -1604), `renaissance` (788, -1612)
- Théâtre du Gymnase, Variétés, Antoine `gymnase` (235, -1808), `varietes` (-254, -1895), `antoine` (701, -1790)
- Marigny, Rond-Point, Espace Cardin `marigny` (-2319, -1594), `glace` (-2523, -1486), `cardin` (-1973, -1468)
- Gaîté-Lyrique `gaite` (582, -1372)
- Élysée-Montmartre, Trianon, Cigale `elysee_montmartre` (-142, -3171), `trianon` (-176, -3161), `cigale` (-386, -3101)
- Bataclan `bataclan` (1848, -947)
- Atelier, Bouffes du Nord, Théâtre du Palais-Royal `atelier` (-227, -3216), `bouffes` (979, -3300), `palroyal` (-584, -1321)
- Mogador, Casino de Paris, Athénée `mogador` (-1052, -2336), `casino` (-1135, -2669), `athenee` (-1204, -1964)
- Salle Pleyel `pleyel` (-3268, -2530)
- La Pagode, cinema, Rue de Babylone `pagode` (-2172, 297)
- Drouot `drouot` (-436, -2097)

## Places: Department stores, hotels, banks, cafes

- Galeries Lafayette `lafayette` (-1043, -2126)
- Le Printemps `printemps_west` (-1258, -2184), `printemps_east` (-1258, -2184)
- La Samaritaine `samaritaine` (-248, -508)
- Grand Hôtel and Café de la Paix, Place de l'Opéra `grand_hotel` (-930, -1790), `opera_north_east` (-930, -1790), `opera_east` (-930, -1790), `opera_south_east` (-930, -1790), `opera_south` (-930, -1790), `opera_south_west` (-930, -1790)
- The cafes: Deux Magots, Flore, Lipp, La Coupole, Closerie des Lilas, Maxim's, Fouquet's `magots` (-940, 25), `flore` (-973, 25), `lipp` (-983, 64), `coupole` (-1314, 1334), `closerie` (-734, 1588)
- Le Bon Marché `bonmarche` (-1556, 418)
- BHV `bhv` (531, -309)
- Hôtel Lutetia `lutetia` (-1372, 366)
- Crédit lyonnais, Boulevard des Italiens `lyonnais` (-658, -1872)
- Comptoir d'escompte, Rue Bergère `escompte` (48, -1983)
- Société générale, Boulevard Haussmann `generale` (-1010, -2069)
- Hôtel des Postes, Rue du Louvre `postes` (-207, -1130)
- Félix Potin, Rue de Rennes `potin_rennes` (-1514, 979)
- Félix Potin, Boulevard de Sébastopol `potin_sebasto` (478, -1306)
- Hotels: Ritz, Meurice, George-V, Plaza `ritz` (-1224, -1521), `rivoli_4` (-1295, -1199), `george5` (-3286, -1624), `plaza` (-3030, -1335)
- Arcades: Passages Vivienne, Colbert, des Panoramas, Jouffroy `vivienne` (-456, -1311), `colbert` (-488, -1321), `panoramas` (-270, -1899), `jouffroy` (-272, -1936)
- Siège of the SNCF, Rue Saint-Lazare `lyon_railway` (-1228, -2398)
- Maxim's, Rue Royale `maxims` (-1718, -1445)

## Places: Buildings of the 20th century

- Tour Montparnasse `montparnasse` (-1762, 1357)
- Maison de la Radio `radio` (-4957, 173)
- Centre Pompidou `pompidou` (489, -672)
- Forum des Halles `forum` (95, -826)
- Front de Seine: its towers, the Hôtel Nikko and François Stahly's chimney `seine` (-4540, 603), `seine_north` (-4475, 461), `seine_south` (-4779, 716), `tour_totem` (-4556, 434), `hotel_nikko` (-4563, 494), `tour_beaugrenelle` (-4604, 688), `seine_chimney` (-4388, 397), `later_cristal` (-4724, 622)
- Palais des Congrès `congres` (-4527, -2834)
- Palais de Chaillot `chaillot` (-4210, -899)
- Palais de Tokyo `tokyo` (-3568, -1123)
- UNESCO `unesco` (-2912, 554)
- Siège du PCF, Place du Colonel-Fabien `fabien` (1903, -2586)
- Porte Dorée, colonial museum `doree` (4648, 2170)
- Maison internationale of the Cité universitaire `internationale` (-613, 3917)
- Fondation Avicenne `avicenne` (-824, 4068)
- Tour Télégraphe, water tower `telegraphe` (3953, -2124)
- Bercy, Palais omnisports `omnisports` (2386, 1782)
- La Villette: science museum, Géode, Grande Halle, Zénith `science` (3131, -4557)
- Chimneys of Ivry `smokestack_north` (3070, 3537)
- Flats with a street through them, Avenue Edison `edison` (848, 2728)
- Champs-Élysées: Lido, Publicis, Citroën, Figaro, Claridge `lido` (-3276, -2008), `drugstore` (-3565, -2068), `citroen` (-2782, -1765), `claridge` (-3007, -1876), `fouquets` (-3250, -1918)
- Jussieu, the campus and its tower `jussieu` (836, 835)
- Palais d'Iéna (Perret) `iena` (-3907, -1092)
- Tour Super-Italie `superitalie` (946, 3624)
- Tour Albert, Rue Croulebarbe `tour_albert` (370, 2420)
- Les Olympiades `olympiades` (1440, 3290)
- Orgues de Flandre `flandre` (2090, -3920)
- Les Mercuriales, Bagnolet `mercuriales` (5100, -1410)
- Italie 2 and the towers around Place d'Italie `galaxie` (720, 2860)
- Préfecture, Boulevard Morland `morland` (1251, 554)
- The ministry's offices on the Quai Branly, where the museum is today `barracks` (-3540, -740)
- Hôtel PLM Saint-Jacques `plm` (-446, 2527)
- Hôtels Hilton, Sheraton, Sofitel `hilton` (-3893, -167), `sheraton` (-1850, 1750), `sofitel` (-5030, 2410)
- Palais des Sports and Parc des Expositions `palaissports` (-4391, 2373), `expo` (-4300, 2435)
- Université Dauphine `dauphine` (-5290, -1790)
- Soviet embassy, Boulevard Lannes `russie` (-5531, -1364)
- Australian embassy `australie` (-4059, -119)
- Pavillon suisse and Maison du Brésil (Le Corbusier) `suisse` (-247, 4088), `bresil` (-194, 4074)
- Cité de refuge (Le Corbusier) `refuge` (2231, 3110)
- Villa La Roche and Rue Mallet-Stevens `laroche` (-5896, 236), `mallet` (-5852, -107)
- Castel Béranger, Rue La Fontaine `beranger` (-5222, 186)
- Immeuble Lavirotte, Avenue Rapp `lavirotte` (-3294, -548)
- Céramic Hôtel, Avenue de Wagram `ceramic` (-3526, -2511)
- Hôtel Guimard and Hôtel Mezzara `guimard` (-5832, 473), `mezzara` (-5506, 378)
- Perret's house, Rue Franklin `perret` (-4396, -715)
- Maison de verre `verre` (-1301, 46)
- Piscine Molitor `molitor` (-6785, 968)
- Piscine de la Butte-aux-Cailles, Rue des Amiraux `cailles` (454, 3009), `amiraux` (422, -4449)
- The towers of 1960 to 1984, with those that make room for what is newer `towers_massena` (1225, 3800), `towers_ivry` (1500, 3680), `towers_cheops` (1500, 2330), `towers_dunois` (1420, 2390), `towers_nationale` (1260, 2650), `towers_chateau` (845, 2722), `tower_clisson` (1347, 3045), `towers_glaciere` (188, 2381), `tower_tolbiac` (207, 3722), `tower_choisy` (932, 3359), `tower_italie` (767, 3763), `towers_vitruve` (4590, -483), `tower_vitruve` (4621, -320), `towers_fetes` (3605, -2576), `towers_compans` (3490, -2630), `tower_belleville` (3811, -1813), `tower_borrego` (4337, -2133), `towers_sabliere` (1017, -4813), `tower_boucry` (1288, -4456), `tower_tristan` (1096, -4511), `tower_paris_seine` (2382, -3790), `tower_riquet` (2354, -4175), `tower_jaures` (2847, -3477), `towers_michelet_w` (2170, -4560), `towers_michelet_e` (2355, -4540), `tower_villette` (3115, -5224), `towers_quatre_chemins` (2965, -5411), `tower_mars` (-4351, 256), `tower_evasion` (-4300, 340), `tower_panorama` (-4404, 274), `blocks_grenelle` (-4322, 360), `tower_bagnolet` (5169, -954), `hotel_bagnolet` (5184, -1053), `towers_procession` (-2583, 2150), `towers_alleray` (-2450, 2349), `tower_falguiere` (-2712, 1866), `towers_vaugirard` (-2336, 1700), `towers_vanves` (-2634, 2965), `tower_lacretelle` (-3845, 2332), `tower_mirabeau` (-4893, 815), `tower_convention` (-5086, 1053), `tower_maine` (-1806, 1674), `tower_levallois` (-3524, -4306), `towers_levallois` (-3602, -4147), `towers_boulogne` (-6340, 4100), `crescent_boulogne` (-6359, 3988), `tower_charenton` (4580, 3950), `towers_rapee` (1820, 1100), `towers_gamma` (1950, 1240), `towers_charolais` (2875, 955), `tower_essor` (3919, -4134), `blocks_essor` (3946, -4100), `tower_cambronne` (-2870, 1033), `crescent_malakoff` (-2870, 3640), `tower_pyrenees` (3897, -115), `hospital_bichat` (-932, -5020), `later_sequana` (-5665, 2289), `later_ivry` (2897, 3104), `later_duo` (2662, 3282), `later_clichy` (-2033, -5028), `later_orion` (5118, 29), `later_plaza` (-3578, -4108)
- CNIT, La Défense `cnit` (-7780, -4330)
- La Défense, the slab of Esso and the towers of the first two generations `defense_corolles` (-7310, -4160), `defense_vosges` (-7234, -4272), `defense_reflets` (-7203, -4073), `defense_manhattan` (-7109, -3999), `defense_gan` (-7003, -3894), `defense_uap` (-6871, -3882), `defense_nobel` (-6888, -3690), `defense_neptune` (-6697, -3957), `defense_pyramide` (-7554, -3982), `defense_ariane` (-7458, -3945), `defense_franklin` (-7694, -3913), `defense_boieldieu` (-7808, -3941), `defense_fiat` (-7586, -4298), `defense_villon` (-7612, -3782), `defense_2000` (-7352, -3825), `defense_eve` (-7050, -3747), `defense_alsace` (-7046, -4073), `towers_charras` (-6863, -4525), `defense_esso` (-7419, -4110)
- Total petrol station, 1 rue Pajol / Place de la Chapelle (*Tchao Pantin*) `pajol_station` (1092, -3398)

## Places: Stations, sport, industry, markets

- Gare du Nord `gare_du_nord` (715, -2939)
- Gare de l'Est `gare_de_l_est` (1006, -2472)
- Gare Saint-Lazare `gare_saint_lazare` (-1508, -2509)
- Gare de Lyon `gare_de_lyon` (2100, 1130). One can go in: halls, sheds and platforms of 1984 are in `tools/paris/gare_de_lyon.py`. Invented there: the ticket windows, and the painting above them, because the real one is still protected
- Gare d'Austerlitz `austerlitz` (1471, 1428)
- Gare Montparnasse `montparnasse_station` (-1885, 1487)
- Gare de la Bastille `vincennes` (1796, 305)
- Viaduc de Daumesnil `daumesnil_0` (1850, 509)
- Bridge of the Rue de Crimée `crimee` (2493, -3751)
- Parc des Princes `princes` (-6820, 1389)
- Roland-Garros `central` (-7093, 743)
- Racecourses of Longchamp, Auteuil, Vincennes `longchamp` (-8378, -763)
- Greenhouses of Auteuil `serres` (-6821, 821)
- Dam of Suresnes `dam_south` (-8065, -1865)
- Lost quarters: Bercy's wine cellars, Citroën, Levallois, goods yards, gasworks, 30 in all `petit_bercy` (2651, 2083)
- the great rock of the zoo of Vincennes `rocher` (5395, 2340)
- the zoo of 1934 around it `zoo_gate`, `zoo_west`, `zoo_north`, `zoo_horseshoe`, `zoo_lawn`, `zoo_middle`, `zoo_east`, `zoo_south`, `zoo_south_east` (5200, 2450)
- Carreau du Temple, Marché Saint-Quentin `temple` (1241, -1102), `saint_quentin` (693, -2489)
- Marchés Secrétan, Beauvau, de la Chapelle `secretan` (2068, -2956), `aligre` (2354, 629), `olive` (1170, -4050)
- Grands Moulins de Paris, Halle aux farines `moulins` (2613, 2715), `farines` (2672, 2783)
- Usine Sudac `sudac` (2839, 2990)
- Halle Freyssinet `freyssinet` (1811, 2235)
- Les Frigos `frigos` (2402, 2588)
- Magasins généraux, Quai d'Austerlitz `docks` (1776, 1519)
- Réservoir de Montsouris `montsouris` (-898, 3360)
- Gare de Passy-la-Muette and Gare de l'Avenue-Foch `passy_station` (-5388, -460), `foch_station` (-5142, -1866)
- Pumping station of Auteuil `auteuil_works` (-5365, 895), `auteuil_waterworks` (-5355, 843)
- Stands of Jean-Bouin and small stadiums `jean_bouin` (-6851, 1145)
- Stands of the racecourses `auteuil_stands` (-6660, 150), `vincennes_stand` (7730, 3760)

## Left out

- **Protected sites**: the survey blurs the Hôtel de Matignon, the Ministry of the Interior, the Banque de France, the Préfecture de police, the Prison de la Santé and the Fort Neuf de Vincennes on purpose. What is there comes from public photographs of the street fronts only.
  The Fort Neuf and the Fort de Vanves are the register's plain buildings. The Palais de l'Alma (-3355, -817) is blurred too, and a lawn lies there. Please leave it at that.
- **Ordinary houses that hold something**: the Scots Kirk and St Michael's, the Coptic chapel in the 18e. They stay ordinary houses.
- **No photograph found**: the chapel of Notre-Dame d'Espérance before 1997. One picture is enough to build it.
- **Later than 1984**: Lyautey (1985), and what the table below names.
- **Beyond the map**: the village church of Ivry, Saint-Jean-Baptiste du Plateau, the war memorials of Montreuil, Aubervilliers, Ivry, Courbevoie and Puteaux.
- **Later churches**: Sainte-Croix d'Ivry-Port (2005), Notre-Dame-d'Espérance (1997), Notre-Dame-Réconciliatrice, the Chinese Baptist church.

## Later than 1984: left out on purpose

The game is set in 1984, so none of these stands there. Only for the case that the owner ever wants a Paris of today. The places are approximate.

| | Year | x, z | Min |
|---|---|---|---:|
| Pyramide du Louvre | 1989 | -730, -734 | 15 |
| Opéra Bastille | 1989 | 1801, 243 | 25 |
| Institut du monde arabe | 1987 | 836, 624 | 20 |
| Bibliothèque François-Mitterrand | 1995 | 2180, 2336 | 25 |
| Ministry of Finance, Bercy | 1989 | 2421, 1593 | 20 |
| Cité de la musique | 1995 | 3358, -3771 | 20 |
| Philharmonie | 2015 | 3566, -4114 | 30 |
| Musée du quai Branly | 2006 | -3533, -748 | 25 |
| Fondation Louis-Vuitton | 2014 | -6026, -2516 | 35 |
| Fondation Cartier | 1994 | -1016, 1887 | 10 |
| Tribunal de Paris | 2018 | -2538, -4598 | 20 |
| Tours Duo | 2021 | 2705, 2885 | 15 |
| Canopée des Halles | 2016 | -18, -840 | 25 |
| Russian cathedral Sainte-Trinité, Quai Branly | 2016 | -3290, -868 | 15 |
| Notre-Dame de l'Arche d'Alliance | 1998 | -2787, 1227 | 8 |
| Cinémathèque, Bercy (American Center) | 1994 | 2675, 1940 | 12 |
| Stade Charléty | 1994 | 23, 3964 | 15 |
| Stade Jean-Bouin, new | 2013 | -6845, 1190 | 10 |
| Hôpital européen Georges-Pompidou | 2000 | -5316, 1705 | 15 |
| Hôpital Robert-Debré | 1988 | 4068, -2698 | 15 |
| Docks, Cité de la mode | 2010 | 1761, 1532 | 12 |
| Passerelle Léopold-Sédar-Senghor | 1999 | -1536, -841 | 8 |
| Passerelle Simone-de-Beauvoir | 2006 | 2417, 2149 | 10 |
| Pont Charles-de-Gaulle | 1996 | 1638, 1353 | 6 |
| Colonnes de Buren, Palais-Royal | 1986 | -632, -1034 | 8 |
| Flamme de la Liberté, Pont de l'Alma | 1989 | -3280, -1112 | 5 |
| Statues of de Gaulle, Churchill, La Fayette, Jefferson | 1985 to 2006 | -2391, -1238 | 30 |
| Centaure by César, Carrefour de la Croix-Rouge | 1985 | -1201, 318 | 10 |

## Keeping this list

When a place is made, add its line to its section, and run `python tools/landmark_list.py`: it counts anew (`--check` only compares). A place that needs work goes into a table there (see "How to read it").

Then give it its French name of 1984 in the table of `tools/monument_names.py` and run that, or the GPS doesn't find it (`--check` says which one has no line).
