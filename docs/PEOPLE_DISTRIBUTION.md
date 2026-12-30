# Who walks where

How the people in the street, on the terraces and at the wheel are chosen. The clothes are in [`wardrobe.gd`](../scripts/characters/wardrobe.gd),
the places in [`people_distribution.gd`](../scripts/characters/people_distribution.gd), the models in [`person.py`](../tools/blender/person.py).

## 1. How it works

- **16 models** come with grey cloth and grey hair. A **look** dyes them: the cloth above, the cloth below, the hair and the skin. There are over 120 looks.
- Every look has a **kind** (`chic`, `office`, `everyday`, `worker`, `youth`, `elder`, `tourist`) and an **origin** (`europe`, `maghreb`, `africa`, `asia`:
  where somebody's family comes from, whatever their passport; the Antilles count with `africa`).
- Every place has a **profile**. It says how common each kind is and how many of a hundred people have each origin. `PLACES` lists special places as circles;
  towards their edge they mix with their surroundings. Everything else follows the arrondissement (`ARRONDISSEMENTS`).
- The share of a look = share of its origin × share of its sex (`MEN`) × share of its kind among the looks of that origin and sex × its weight among them.
  So the origins come out exactly as they stand in the profile, however many looks there are.
- People keep their look for as long as they are shown. Nobody appears beside somebody dressed the same, and nobody sits next to one. Drivers follow their car: suits in a Mercedes or a Rolls-Royce, work clothes in vans and buses.

| Profile | Where | What one sees |
|---|---|---|
| `bourgeois` | 6e, 7e, 8e, 16e, Plaine Monceau, Neuilly, Île Saint-Louis | Suits, navy blazers, skirt suits, pearls; well-dressed elderly people |
| `business` | 1er, 2e, Opéra, Saint-Lazare, Champs-Élysées, Montparnasse, Gare de Lyon | Office workers |
| `middle` | 3e, 4e, 5e, 9e, 12e, 14e, 15e, 17e, Issy, Vincennes | Everyday clothes, employees |
| `popular` | 10e, 11e, 13e, 18e, 19e, 20e, the Épinettes | Everyday and work clothes |
| `suburb` | Everything beyond the city, but Neuilly, Issy and Vincennes | One in three in work clothes |
| `students` | Sorbonne, Jussieu, Cité universitaire | Jeans and sweaters |
| `halles` | Les Halles, Beaubourg | The young of the whole region, some all in black |
| `sights` | Eiffel Tower, Louvre, Notre-Dame, Sacré-Cœur, Pigalle... | Every other one is a tourist; many are Japanese |
| `faubourg` | Sentier, Porte Saint-Denis, Temple | Workshops and wholesalers |
| `goutte_dor` | Barbès, Goutte d'Or, La Chapelle | A third have roots in the Maghreb |
| `belleville` | Belleville | Maghreb, Africa and South-East Asia |
| `choisy` | Between the avenues d'Ivry and de Choisy | A third have roots in South-East Asia |

## 2. What is known about 1984

From the census of 1982:

- Paris had 2,176,243 inhabitants, 361,572 of them foreigners: 16.6%. In the Goutte d'Or it was 34.2%.
- About 53,000 Algerians, 29,000 Tunisians, 24,000 Moroccans, 53,000 Portuguese and 35,000 Spaniards. So nationals of the Maghreb alone were 5% of the city.
- In all of mainland France lived 278,000 people from the Antilles, Guyana and their children, many of them around Paris.

**Estimated**, because the census asks for nationality and not for looks:

- `africa`: 3 to 4 people of 100 in the whole city, 1.5 in the west. No count of Black Parisians exists. The estimate puts together nationals of African countries and people from the Antilles.
- `asia`: 2 of 100, with most of those who had fled Indochina since 1975 in the 13e.
- All profiles between those anchors, the kinds and the shares of men.

Weighted with the residents of each arrondissement, the table gives about 89% Europe, 6% Maghreb, 3% Africa and the Antilles and 2% Asia (a test in the group `distribution` watches it).
Before, every fifth person was each of five models: 40% Black and 20% Asian, everywhere.

Where the classes lived follows Clerval: the bourgeoisie in the west (16e, 7e, 8e, 6e, south of the 17e), workers and immigrants in the north and the east.

What people wore: skirts below the knee, wide shoulders, tweed, polo shirts, straight jeans, all black among the fashionable. The "bleu de travail" was still common in the street, and men of
sixty and more wore a flat cap. No leggings, no crop tops, no sportswear in the street.

**Left out so far:** children, headscarves and djellabas, coats and rain clothes (it is always a mild day), bags, uniforms.

### Sources

- Apur, *La population étrangère à Paris* (2002): <https://www.apur.org/sites/default/files/documents/4P7.pdf>
- Insee Île-de-France, on the quarter of the Goutte d'Or: <https://insee.fr/fr/statistiques/fichier/1290618/alap376.pdf>
- People born in the overseas departments: <https://questions.assemblee-nationale.fr/dyn/12/questions/QANR5L12QE103625.pdf>
- A. Clerval on the social geography of Paris: <https://journals.openedition.org/cybergeo/23231>
- Larousse, the fashion of 1984: <https://www.larousse.fr/archives/journaux_annee/1985/179/tendances>

## 3. Changing it

- **A new look:** a line in `Wardrobe.LOOKS`, at most 8 per model (`SLOTS`, as many as `person_far.gdshader` has room for). Colours are written as the eye sees them in the sun.
  Keep the first look of `man_jacket`: it is the player's.
- **A new place:** a line in `PeopleDistribution.PLACES`, small circles before large ones. x and z as on the map (`ParisMap`).
- **A new model:** an entry in `PEOPLE` of `person.py`, its name in `Person.PEOPLE`, looks in `Wardrobe`. Each model costs two draw calls more in view, video memory for its pictures and a little of the start.
  Give the garments their pieces in `GARMENTS`, so that the dyes find them. Only CC0, and look into the files themselves: some packs say CC0 where the file says AGPL.
- Then look at all of them: `tests/line_up.gd` draws every look, `--light` the light copies, which must have the same colours, `--far` those for more than 50 m away.
