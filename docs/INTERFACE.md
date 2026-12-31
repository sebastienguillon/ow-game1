# The interface: Paris, 1984

What the player reads on the screen looks like something from the Paris of 1984, and it is in French. The owner chose both on 2026-12-29.

**The rule.** What you see while you play comes from the street. Menus are a Minitel. The map is printed paper. To travel at once is a métro ticket. Four things, and no fifth style.

| Step | What | State |
|---|---|---|
| 1 | **The map and the minimap: a printed plan.** Buff houses, white streets, squares of 500 m, folds, the way as a line in red felt-tip. All texts in French | done, 2026-12-29 |
| 2 | **While driving: things from the street.** The street's name as an enamel plate, the next turn as a direction sign that points the way, a round speedometer. The time ("13 h 34"), the car's name, a new arrondissement and what a key does ("F : monter") are plain text | done, 2026-12-29 |
| 3 | **Menus: the Minitel.** Pause, settings and the search in 40 × 25 characters and eight shades of grey, the chosen line in black on white. The search is the electronic directory | done, 2026-12-29 |
| 4 | **Loading and teleporting: a yellow métro ticket** instead of a black screen, stamped with the time and the destination. Its brown stripe fills up meanwhile | done, 2026-12-29 |
| later | **A speedometer of its own for each car** (see below) | an idea the owner loves |

In the game:

![The plate, the sign, the time and the speedometer](screenshots/98-driving-signs.jpg)

![The Minitel: pause, settings and directory](screenshots/99-minitel.jpg)

![The métro ticket: the city loads, and the end of a jump](screenshots/100-metro-ticket.jpg)

The mock-ups that were approved (their texts are still in English, and the game's are French):

![Driving, the Minitel and the ticket](screenshots/97-interface-proposal.jpg)

## A speedometer of its own for each car

For later. The round dial of step 2 (`Speedometer`) looks the same in every car, only its scale fits the car's top speed. The real ones were as different as the cars, and some of them are famous.
It would be drawn like the rest of the interface (no model, no cost for the traffic), with a kind and a few numbers in the preset: the shape, the top of the scale, the colours of dial and needle, km/h or mph.

Written from memory, to be checked against a photo of the dashboard of the right year and trim before anything is drawn:

| Car | What is said to be special |
|---|---|
| Citroën CX | no needle: the numbers stand on a drum that turns behind a magnifying glass, one for the speed and one for the engine |
| Citroën GS, BX | a turning drum as well, but not in all years and trims |
| Citroën 2CV | a very small dial |
| Fiat 500 L | the wide instrument of the 850 instead of the round one of the plain 500 |
| Volkswagen Coccinelle | a single large dial, with the fuel gauge in it |
| Porsche 911 | five round dials side by side, the largest in the middle for the engine speed |
| Lincoln | a long strip, in miles per hour |
| Rolls-Royce, Aston Martin, Ferrari | round dials with chrome rings; the Ferrari and the Aston Martin turn a needle for the engine as well |
| Buses, lorries, the fire engine | a tachograph: a large dial with the time in it |

Cars that share a dashboard can share a dial. Start with the CX: everybody who has sat in one remembers it.

## More ideas

The list is open: add yours.

- The arrondissements as large pale numbers on the plan, and the métro stations with an M.
- The list of the search with the square of each street, as in the index of a street plan: "Rivoli (rue de), 1er, 4e, K 17".
- The map opens like paper: it unfolds along its three folds in a quarter of a second.
- Small arrows for one-way streets, close by.
- Sounds: paper for the map, the beep and the modem of the Minitel, the ticket machine that takes the ticket in and spits it out again.
- The help (F1) and the statistics (F3) are still plain text on the picture. The help could be the page *Guide* of the Minitel.
- The Eiffel Tower on the first page lit up at night, and the windows of the houses going on and off.

## How the things from the street work

- `Enamel` (`scripts/ui/enamel.gd`) has their colours, typefaces and boxes. `StreetPlate`, `DirectionSign` and `Speedometer` draw themselves. `Hud` puts them in their places.
- **Nothing is drawn anew in a frame unless what it says has changed.** The needle only turns, and the strokes of the dial are a shader (`dial.gdshader`). In a car, all of it takes 0.19 ms of script and drawing per frame instead of the 0.32 ms of the plain texts before
  (without the minimap, on the NUC with an Intel UHD), 0.04 ms more to hand it to the graphics card and 0.05 ms more there.
- The plate always has the same size, and the sign does not change its width with the distance: whatever moves in the corner of the eye while one drives is a nuisance.
- A sign that pointed to the right 1.2 km before the turn looked as if one had to turn at once. On French roads a square board announces the junction and the arrow stands at it: `AT_JUNCTION` (250 m).
- What is too long for a sign becomes smaller first, then shorter as on the road (Av., Bd, Pl., Fg, Mal). Ten names of 6,346 still end in dots. On the plate they all fit in two rows.
- In the suburbs the plate names no arrondissement, as in the real streets there. In a place without a street it shows the name of the arrondissement.
- Enamel and sheet metal get darker at night (`Enamel.NIGHT`), and the numbers of the dial are lit in a pale green.
- In the air the dial shows the height as well, below "km/h". Its scale goes up to 320 there, whatever the car, and a small arrow outside of it stands at the speed that is set with the mouse wheel, as on the instrument of a plane.
- The speedometer has no face and no ring, only strokes, numbers and the needle with a dark edge around them: the owner found the black dial too much in the way, but did not want it smaller. Smoked glass and clear glass with a fine ring were the other two
  proposals. Whoever draws the dials of single cars (above) starts from there: what makes one special must show in its scale, its numbers and its needle, not in a dark face.
- The countdown of the drive at dawn (`RendezVous`) stands below the time, in the same letters: "9:59", and red with a plus when it is too late. The line at the top that names an arrondissement also tells how it ended (`Hud.announce`). Nothing else says that there
  is such a drive (the owner's wish, 2026-12-30: an Easter egg).
- A message ("Pas de place ici") goes to `Hud.tell`, never to the label with the car's name.
- What lies over the street should hide little of it. At first a new arrondissement was a blue enamel panel of two rows and the car's name a number plate up to 550 px wide: the owner had both replaced
  by a line of text. The name on the dial itself, where real instruments carry that of their maker, was tried too: with room for letters of 13 px only, nobody can read it while driving.
  What a key does ("F : monter"), all messages and the note of F12 were black letters on a white board with a black edge until 2026-12-31: the owner wants them all as plain text (`Hud.outlined`).
- The time was a clock with cards that fell over, until the same day: too much of a gimmick for the owner. Now it is text, and the wink is how it is written, "13 h 34" and not "13:34". Green dashboard digits and a small round car clock were the other proposals.

## How the Minitel works

- `Minitel` (`scripts/ui/minitel.gd`) is the case and the screen: 25 rows of 40 characters of 8 × 10 dots, each with two of eight shades. A page writes characters into cells, and one shader draws them all (`minitel.gdshader`), with the lines of the tube
  and a little glow. Letters of twice the width and height, white on black or black on white, blinking, and blocks of 2 × 3 for pictures: that is all the real one had, too.
- `tools/minitel.py` draws the characters and the roofs of Paris, by hand, dot by dot. So there is no font of anybody else in it.
- A page arrives row by row in 0.3 s. At 1,200 baud, as then, it would take 8 s. Nothing waits for it: keys work at once.
- Its keys keep their names of then, with the key of today beside them: *Envoi* (Enter), *Sommaire* (Esc in the settings), *Retour* (Esc in the directory), *Suite* (Page Down). One can click them.
- The volume shows its bar in white on the chosen line as well: in black on white one can't tell what is full.
- **What is known about the real one.** Rows 0 to 24, the first one for messages of the terminal itself, and the names of the keys (Envoi, Retour, Répétition, Guide, Annulation, Sommaire, Correction, Suite, Connexion/Fin) come from the PTT's
  specification of 1982. In 1984 one dialled 11 for the directory. **No "3615" in the game:** that number came in 1985 or 1986, before one dialled 615 91 77.
  From memory: the C in the top row for "connected", and that capitals had no accents. Ours have them, because the names of places need them.

## How the métro ticket works

- Two second-class tickets lie on black, one with its back up, because the brown stripe of the real ones is on the back and the text on the front. The mock-up had both on one side.
- `tools/ticket.py` draws them, and the same picture once more for the engine (`boot.png`, the boot splash in `project.godot`). So the tickets are there from about the first second, long before a script runs, and nobody sees the change to `MetroTicket`,
  which then stamps the time and the destination and fills the stripe.
- The stripe tells the truth: `MetroTicket.next` in `Game._ready` and `Game.teleport` says how far each step fills it, by how long the steps take on the NUC, and `MetroTicket.tell` moves it within the long ones.
- When it is full, the turnstile prints its slanted bars. A jump shows the ticket for at least 0.7 s: less is a yellow flash.
- The destination is a landmark within 80 m of the place one chose, or else the street, or else the arrondissement. Below stand the arrondissement and how far one travels.
- **What is known about the real one.** Yellow since October 1973, 63 × 30 mm. A photo that its author dates to 1982 ([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ticket_metro_1982_ticket_chic_RATP.jpg)) shows the mark of the RATP, "U - U",
  "SECTION URBAINE", "c 2", "RER METRO AUTOBUS" and a number of four digits, in violet, with the bars of the turnstile. The French Wikipedia has "Section Urbaine" only from 1992: the photo says otherwise. The mock-up's "À conserver jusqu'à la sortie" is on none
  of the photos, so it was left out. Our number 0317 is invented: what it stood for is unknown. Real turnstiles stamped no destination, of course.

## Writing French

- Say *vous* to the player. Avoid forms that need to know whether the player is a man or a woman: "Arrivée", not "Vous êtes arrivé".
- A comma in decimal numbers ("3,0 km"), a space before `:` `?` and `!`, and the curved apostrophe (’). `MinitelMenu` makes the space before a colon in an explanation one that never ends a row.
- Keys have French names (`Controls.key_name`): Maj, Échap, Entrée, Espace, Origine.
- What is typed into the directory is understood without accents, and the English words still work ("spawn", "van", "fire truck").
- **English on purpose:** the strip and the `.json` of a debug screenshot (AI agents read them, and the notes quote their words), the log, and the invented city, whose streets and shops have English names.

## How the printed plan works

- `Paper` (`scripts/ui/paper.gd`) has the colours of everything printed and the two typefaces (Barlow Semi Condensed, in `assets/fonts/`).
- The plan is baked in the dark colours that it had on the screen. `printed` in `minimap.gdshader` turns each of them into an ink, and a mixture of two into the mixture of their inks. So another colour needs no bake.
  A new kind of ground in the plan needs a new line in both tables there (`BAKED` and `INKS`).
- The squares and the folds are fixed to the city, only the margin stays in place. The sheet is folded into quarters across and once in the middle. At first the folds stood still on the screen while the plan
  moved under them, which no paper does (the owner noticed). A larger area changes the letters and numbers of the squares, so don't write them down anywhere.
- At night the paper is darker: on the dashboard (`Paper.DASHBOARD`) more than under the lamp one reads the map with (`Paper.LAMP`).
