# Period details: what would make the streets look more like 1984

Started on 2026-12-29 (commit `cf74f832`). The buildings and the cars say 1984. These are the small things between them that would say it too.

**This list is open.** Whoever works on one of these is meant to come back with more: something seen in a photo or a film of the time, something the game would need next to it, something missing here that a Parisian
would notice at once. Add it to the table where it belongs, with "idea" as its state and a word on where it comes from. Nobody has to ask before adding an idea, only before building something large.

The owner's word on it (2026-12-29): the ideas are all good, **yellow headlights** are the best quick win (done the same day), and **prices in francs** must come, although the game shows hardly any prices yet.

## How to work on it

- **Checked?** says whether the fact has a source (listed at the end). "Memory" means that nobody has looked it up. Find a dated photo or a text before building it, and put the source at the end.
- **State**: idea, in work (with the branch), done (with the commit). Keep the lines that are done: they tell the next one what is there.
- One finished piece per commit. Most of these are small and don't need each other.
- The rules of [CLAUDE.md](../CLAUDE.md) hold here too: no node per thing, one MultiMesh per kind, nothing that grows with the map, models from scripts, CC0 or Licence Ouverte only. Measure what can cost frame time.
- Whatever stands on a sidewalk must leave room for people, cars that park and doors. Changing the finished map needs a bake or a script of its own like `phones.py`; what `ParisDetail` adds near the player does not.
- **Real brands are fine** on adverts, posters, petrol pumps, kiosks and the like (the owner's decision, 2026-12-29): those that one saw in the Paris of 1984. Draw them, as the badges of the cars are drawn: no photo or scan goes into the game
  unless its licence allows it. The names over the shops stay trades, as CLAUDE.md says.
- **No political posters** (the owner's decision, 2026-12-29): no parties, elections, politicians or slogans, not even invented ones.

## Start here

| | Idea | Why first | Where to start | State |
|---|---|---|---|---|
| 1 | **Yellow headlights** | Compulsory in France from 1936 to 1993. All cars, every night | `YELLOW` in `shaders/car.gdshaderinc`, `HEADLIGHTS` in `scripts/game.gd` ([picture](screenshots/94-yellow-headlights.jpg)). By day the bulbs only tint the lamp, seen from in front | done 2026-12-29, `feat/yellow-headlights` |
| 2 | **TV aerials** on the roofs | The skyline of every photo of the time | Chimney pots stand at `data["pots"]` in `scripts/paris/paris_detail.gd`: an aerial beside some of them needs no bake. They are thin, so watch how they flicker from afar | idea |
| 3 | **Signs of tabacs and pharmacies**: the red "carotte", the green cross | Two shops one looks for in every street | The shops are there (`ParisNames.SHOPS`), only the signs that stick out from the wall are missing | idea |
| 4 | **A number plate for each car** | All cars of a kind wear the same number. The 2CV and the Renault 17 still have the kit's 7KR 4127, which is no French number (the Lincoln has it too, where a foreign one can be right) | `number_plate` in `tools/blender/carkit.py`, `PLATE_TEXT` in the car's script. Different numbers need characters drawn by the shader. Most end in 75, some in 92, 93, 94, 78 | idea |

The largest piece, the entrances of the métro, is done.

## Prices in francs

Where the game could show a price:

| Place | What it says | State |
|---|---|---|
| Petrol pumps | Super, ordinaire and gazole per litre. The best place of all: large figures, seen from the car. First site built: the 1984 Total corner station at 1 rue Pajol / Place de la Chapelle (*Tchao Pantin*, `tools/paris/pajol_station.py`) | done (first station, `feat/tchao-pantin-station`) |
| Board before a café (`menu` in `tools/paris/street_things.py`) | It stands there already, with strokes instead of writing: the dish of the day and its price | idea |
| Café windows | The list of prices, at the counter and at a table (two prices for the same coffee) | idea |
| Greengrocers, butchers, fishmongers, bakeries | Slates with a price per kilo stuck between the goods, prices painted on the pane | idea |
| Restaurants, hotels | "Menu à … F" by the door; the price of a room | idea |
| Shop windows | "SOLDES", price tags on shoes, hi-fi and records | idea |
| Newspaper kiosks | The price on the front page and on the posters of magazines | idea |
| Cinemas | At the ticket office, with the cheaper Monday (memory) | idea |
| Parking meters, toilet cabins | Which coins they take. (The grey telephones in the booths have slots for 20 centimes, ½, 1 and 5 F, as in photos of them; what a call cost is still to be looked up) | idea |
| Cars for sale | A price written on the windscreen, a phone number of seven digits | idea |
| Taxis | The taximeter on the dashboard, once somebody can ride along | idea |
| The game itself | Money, once there is any, counts in francs | idea |

Rules:

- Written as in France at the time: `5,65 F`, with a comma and one F behind it. Never €, never a point. Round sums as `45 F`.
- All prices come from **one table in the code**, so that two signs never disagree, and each has a source in the table below.
- Lettering on a sign is a picture or a mesh of its own: see how `signs_paris.png` is made before starting a second way.

What things cost. Only the lines with a source may be used as they are:

| What | Price | Checked? |
|---|---|---|
| Super, per litre | 4.96 F in December 1983, 5.26 F annual average in 1984, 5.65 F on 1 December 1984 | yes [1][23] |
| Ordinaire, per litre | 4.93 F annual average in 1984 (4.66 F in January to 5.25 F in December 1984) | yes [23], read through a search engine |
| Gazole (diesel), per litre | 3.94 F annual average in 1984 (3.74 F in January to 4.13 F in October–December 1984; INSEE annual tables cite 3.88 F) | yes [23], read through a search engine |
| Coffee at the counter | 2.62 F on average in France in 1984 (2.85 F in 1985); dearer in Paris and at a table | yes [2], not for Paris; read through a search engine, because the site was out of reach |
| Toilet cabin | 1 F | yes [3] |
| Letter, 20 g | A stamp of 2.10 F came out on 1 July 1984, after one of 2.00 F | partly [4]: the stamps, not the rate |
| Baguette | About 1.67 F in 1980 | partly [5]: 1984 is missing |
| Vignette (yearly car tax) of a 9 CV | 320 F in 1980, 580 F in 1990 | partly [6]: 1984 is missing, and the source is weak |
| Métro ticket, second class, from a carnet of ten | 2.46 F on average in 1984 (2.28 F in 1983, 2.63 F in 1985). With the weekly card a trip came to 1.68 F | yes [22] |
| Newspaper, cinema, Gauloises, beer, dish of the day, parking, taxi, fine for parking | to be looked up | no |

Good places to look: INSEE's yearly averages as collected by stats.fourastie-sauvy.org (its certificate had expired on 2026-12-29), front pages of 1984 for newspapers, dated photos of petrol stations and café windows, INA's films.

## In the street

| Idea | What to know | Checked? | State |
|---|---|---|---|
| Telephone booths | About 3,900 of the PTT's aluminium ones of 1975, and a car can knock them over (`phones.py`, `PhoneBooths`). France had 167,000 in 1983; there is no figure for Paris | yes [17], most places are guesses | done (`t3/phone-booths`) |
| Somebody in the booth | On the phone, with the door held open by a foot in summer, and somebody waiting outside with a coin in the hand. Until then all booths are empty | memory | idea |
| Yellow pages and white ones | The directories hung in the booths, often torn. In the post offices they lay on desks | memory | idea |
| Yellow post boxes | On walls and on posts, PTT and not La Poste. Yellow since the 1960s. `phones.py` of the telephone booths knows where the post offices and métro stations are: a good start | partly [7] | idea |
| Bus stops | Shelters by Decaux, and posts with the head called "tête de vache". The game has buses, but no stops. Later, buses could halt there | partly [8] | idea |
| Entrances of the métro | Some 600 stairs, listed in `tools/paris/metro_entrances.txt`: Guimard's with their red lamps where they stood in 1984, the Nord-Sud's, the stone balustrades, the masts of Val d'Osne and Dervaux, the yellow M of the 1970s. One walks down to a closed gate. Still missing: maps of the lines beside them, and the lifts and shelters on the platforms of the elevated lines | Guimard's: yes, the others from the survey and photos | done |
| Petrol pumps on the sidewalk | One or two pumps before a small garage, right at the curb. Room for a car to stop at. Prices! | memory | idea |
| Parking meters | One per space, in the centre. In Paris since 6 October 1971; ticket machines replaced them little by little | yes [9] | idea |
| Toilet cabins (Sanisette) | The first opened on 10 November 1981, more until 1986 | yes [3] | idea |
| The last vespasienne | Boulevard Arago 86, by the wall of the Santé prison. It still stands | yes [10] | idea |
| Parked mopeds | Solex, blue Mobylette, Peugeot 103, chained to a railing or in a row. Riding ones are another, larger matter | memory | idea |
| Carpet in the gutter | A roll of old carpet that steers the water, which runs along the curb in the morning. Hardly any triangles | memory | idea |
| Dustbins at the door | Early in the morning only | memory | idea |
| Street sweepers | Green clothes, green plastic brooms shaped like twigs | memory | idea |
| Studs of old crossings | Metal studs instead of stripes on some small streets | memory | idea |

## On walls and roofs

| Idea | What to know | Checked? | State |
|---|---|---|---|
| Painted adverts on bare gables | Faded, two storeys high: aperitifs, soap, paint, the real ones of the time. The game has many large bare walls. `ParisPosters` shows how to place a picture | memory | idea |
| "DÉFENSE D'AFFICHER, LOI DU 29 JUILLET 1881" | Stencilled on the walls of schools and offices | memory | idea |
| "GAZ À TOUS LES ÉTAGES" | Small blue enamel plates beside the doors | memory | idea |
| Posters of June 1984 | The European football championship, whose final was played at the Parc des Princes, which is on the map. No election posters, see above | memory | idea |
| Columns and kiosks with something to read | Both stand in the game with patches of colour. Films, plays, magazines and front pages of 1984, without politics | | idea |
| Cinema fronts | Painted film titles, metres high, on the boulevards and the Champs-Élysées | memory | idea |
| Shops of the time | A horse butcher with a gilded head, VIDÉO-CLUB, RADIO-TÉLÉ, CRÉMERIE, VINS ET CHARBONS, BAINS-DOUCHES. A new name takes the place of an old one in `ParisNames.SHOPS` (see CLAUDE.md) | memory | idea |

## People

`docs/PEOPLE_DISTRIBUTION.md` leaves out bags and uniforms so far: most of these need them.

| Idea | What to know | Checked? | State |
|---|---|---|---|
| Things in their hands | Baguette under the arm, string bag, folded newspaper, cigarette, shopping trolley | memory | idea |
| Walkman | Headphones with orange foam | memory | idea |
| Breakdancers | With a ghetto blaster at the Trocadéro and the Halles. *H.I.P. H.O.P.* began on TF1 on 14 January 1984. Music of our own | yes [11] | idea |
| Policemen in képis | Worn until 15 November 1985, when the flat cap came: a policeman in a képi dates the street by himself. White gloves and a baton at crossings (memory) | yes [12] | idea |
| "Pervenches" | Traffic wardens in periwinkle blue, who leave tickets on windscreens | partly [13] | idea |
| Conscripts on leave | In uniform, with a bag, around the Gare de l'Est | memory | idea |
| The motocrotte | A motorcycle that vacuums up after dogs, officially the Caninette, from 1982. It could be driven | yes [14] | idea |

## Cars

| Idea | What to know | Checked? | State |
|---|---|---|---|
| White headlights on foreign cars | Visitors kept theirs. A few cars with a German, British or Belgian plate and white lamps would make the yellow of all others stand out. Needs the plates first; the state of the lamps already goes to the shader for each car (`look.a`) | memory | idea |
| Yellow fog lamps | Two under the front bumper of the sporty cars. The Renault 5 GT Turbo has square ones in photos, but it is of 1985: look for a car of the game that had them | memory | idea |
| Sidelights in lit streets | Many drove through town at night with their small lamps only. A rule of 12 October 1979 wanted dipped headlights instead: find out what held in 1984. The game would lose much of its yellow, so perhaps a car here and there | partly [18] | idea |
| Vignette, the sticker of the yearly car tax | A paper hexagon of 55 × 64 mm behind the lower corner of the windscreen, on the passenger's side. That of 1984 is violet with a dark green 84, black print and a brown back; it held from 1 December 1983 to 30 November 1984. The letter at the top says how much was paid: A to F for cars up to 5 years old, from 4 CV to 17 and more, H to N for older ones, G for whoever paid nothing. Taxis and buses paid no tax: that taxis wore a G and buses no sticker is a guess, and nothing was found about the cars of the police, the PTT and the fire brigade, which have none here. `tools/vignette.py` says which car has which letter, and why | yes [19], the fiscal power of some cars is worked out from their engines | done (`t3/vignette`) |
| Last year's vignette beside it | Some people left the old ones on the glass, in a row or half scraped off. Each year had a colour of its own: look them up first | memory | idea |
| Tickets under the wiper | A slip of paper on a car at a meter that has run out. Goes with the pervenches | memory | idea |
| "90" disc | On the back of a new driver's car, for one year. The A came later | yes [15] | idea |
| On the rear shelf | A nodding dog, a cushion, a straw hat | memory | idea |
| On the roof | A rack with luggage, a ladder, a mattress | memory | idea |
| Stickers | F ovals, a petrol brand's, a holiday resort's | memory | idea |
| Car radio | "Radios libres" with invented stations, jingles and music of our own | memory | idea, large |

## Too late or too early

What one would like to add, and what would be wrong:

| Not in 1984 | Since |
|---|---|
| The hand "Touche pas à mon pote" | 1985 |
| Booths for phone cards everywhere | Only about a thousand were on trial between 1983 and 1985 [17]. Coins, then |
| Pont Neuf wrapped in cloth | 1985 |
| Buren's columns | 1986 |
| The pyramid of the Louvre | 1989 |
| Policemen in flat caps | 15 November 1985 [12] |
| The "A" for new drivers | 1994, after the "90" [15] |
| White headlights on French cars | 1 January 1993 [16] |
| The green insurance slip on windscreens | 1 July 1986 [20] |
| Stickers of the technical inspection on windscreens | 1992, when the inspection began [21] |
| Adverts for 3615 services on Minitel | The service only began in 1984, the adverts came later (memory) |

## Sources

1. Super: [Larousse, Journal de l'année 1985](https://www.larousse.fr/archives/journaux_annee/1985/47/secteur_primaire)
2. Coffee: [INSEE's prices collected by Fourastié and Sauvy, table 1616](https://stats.fourastie-sauvy.org/include/php/prd2pdf.php?prd=1616)
3. Toilet cabins: [Ville de Paris](https://www.paris.fr/pages/les-toilettes-publiques-a-paris-27216)
4. Stamps: [bulletin of July 1984](https://www.wikitimbres.fr/public/stamps/pdf/POSTE-1984-28.pdf), [of 1983](https://www.wikitimbres.fr/public/stamps/pdf/POSTE-1983-27.pdf)
5. Baguette: [Le Tribunal du Net](https://www.letribunaldunet.fr/insolite/baguette-evolution-consommation-pain-prix.html)
6. Vignette: [BYmyCAR](https://www.bymycar.fr/webzine/en-quelle-annee-la-vignette-automobile-a-t-elle-ete-supprimee/), [Caradisiac](https://www.caradisiac.com/route-de-nuit-2001-la-premiere-annee-sans-vignette-192998.htm)
7. Post boxes: [Comité pour l'histoire de La Poste](https://comitehistoire.laposte.fr/wp-content/uploads/2024/04/CHP-Dossier-Documentaire-La-boite-aux-lettres.pdf). Sources differ on the year they turned yellow
8. Bus stops: [a "tête de vache" at auction](https://gazette-drouot.com/en/lots/25696763), [parts of a stop](https://www.transbus.org/dossiers/arrets.html). What stood in Paris in 1984 is still to be found
9. Parking meters: [L'argus](https://www.largus.fr/actualite-automobile/paris-les-parcmetres-ont-50-ans-10720392.html)
10. Vespasienne: [Paris ZigZag](https://www.pariszigzag.fr/insolite/histoire-insolite-paris/vespasienne-derniere/)
11. *H.I.P. H.O.P.*: [INA](https://fresques.ina.fr/danses-sans-visa-en/fiche-media/Dasavi00001/hip-hop-programme-aired-on-4th-march-1984.html), [Wikipedia](https://en.wikipedia.org/wiki/H.I.P._H.O.P.); dancers at the Trocadéro and the Halles: [a report for the ministry of culture](https://www.culture.gouv.fr/Media/Thematiques/Patrimoine-ethnologique/Files/Rapports-de-recherche/2002/Ethno_Shapiro_2002_424.pdf)
12. Képi: [Wikipédia, after Le Monde of 19 November 1985](https://fr.wikipedia.org/wiki/K%C3%A9pi)
13. Pervenches: [France with Véro](https://francewithvero.com/blog/la-pervenche/)
14. Motocrotte: [Wikipedia](https://en.wikipedia.org/wiki/Motocrotte)
15. "90" and "A": [digiSchool](https://www.digischool.fr/articles/auto/permis-conduire/histoire-autocollant-a/)
16. Headlights: [Meilleurtaux](https://www.meilleurtaux.com/comparateur-assurance/assurance-auto/actualites/2025-avril/histoire-phares-jaunes-anciennes-voitures-francaises.html), [an answer in the Assemblée nationale](https://www.assemblee-nationale.fr/dyn/9/questions/QANR5L9QE58886.pdf)
17. Telephone booths: [Wikipédia](https://fr.wikipedia.org/wiki/Cabine_t%C3%A9l%C3%A9phonique) (how many, the cards), [publiphonie.fr](https://www.publiphonie.fr/page-562eb6cc814ce.html) (photos of the PTT)
18. Lights in town: [Assemblée nationale, sitting of 7 December 1979](https://archives.assemblee-nationale.fr/6/cri/1979-1980-ordinaire1/103.pdf), seen as an extract in a search engine only.
19. Vignette of 1984: [a scan of one](https://commons.wikimedia.org/wiki/File:Vignette-auto.jpg), [the table of colours and letters of a maker of copies](https://www.repro-vignette-auto.com/vignettes-auto-1973-2001/),
    [collectors on Caradisiac](https://forum-auto.caradisiac.com/topic/373466-le-topic-des-vignettistes/), [Wikipédia](https://fr.wikipedia.org/wiki/Vignette_automobile_en_France) (the dates, the ages), [taxis paid nothing: question 38154 of 1980](https://archives.assemblee-nationale.fr/6/qst/6-qst-1980-11-17.pdf),
    [the free G](https://bofip-archives.impots.gouv.fr/export/pdf/359814), [fiscal powers of 1983 and 1984](https://www.paruvendu.fr/fiches-techniques-auto/). Many on sale today are pink with blue figures: faded in the sun, it seems
20. Insurance slip: decree 85-879 of 22 August 1985, [in the Code des assurances](https://www.legifrance.gouv.fr/codes/id/LEGIARTI000006812179/1997-06-01), seen as an extract in a search engine only. [APRIL](https://www.april.fr/assurance-auto/guide/certificat-assurance-auto) says September 1986
21. Technical inspection: [L'argus](https://www.largus.fr/actualite-automobile/30-ans-du-controle-technique-les-evolutions-passees-et-celles-a-venir-10649403.html), seen as an extract in a search engine only
22. Métro ticket: [yearly average prices collected at stats.fourastie-sauvy.org](https://stats.fourastie-sauvy.org/include/php/prd2pdf.php?prd=1734) (series 1734; per trip with the weekly card: 1732)
23. Ordinaire, super and gazole (1984): historical retail fuel series of the DGEC / SDES ([statistiques.developpement-durable.gouv.fr](https://www.statistiques.developpement-durable.gouv.fr/)) as compiled on [carbu.fr](https://carbu.fr/) (annual averages: 5.26 F super, 4.93 F ordinaire, 3.94 F gazole; December 1984: ~5.25 F ordinaire, 4.13 F gazole), seen through a search engine only.
