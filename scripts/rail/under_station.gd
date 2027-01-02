class_name UnderStation
## The stations below the ground, from the stairs in the sidewalk down to the platforms: corridors, a hall with its ticket office and gates, stairs, and the vault with the two platforms.
## What they looked like in 1984 is in the research folder (Metro/Stations below ground of line 6).
##
## Where the rooms and corridors lie comes from rails.bin: tools/paris/stations.py plans them, clear of all that is down there. `Layout` is what comes out of that, in the city, when the map is opened (`open`).
## RailTunnel has all of it built on worker threads when the player comes near (`draw_ways`, `draw_platforms`). Nothing of it is in the chunks but the open gate at the foot of the stairs (`open_gates`).
## Lengths count along RailPen's axes, x towards the end where the hall is.

const EDGE := RailStation.EDGE
const INSIDE := RailStation.INSIDE
const LEVEL := RailStation.LEVEL
const SPRING := 3.46                      ## Of a station's vault: here its walls end,
const CROWN := 5.55                       ## and this is its middle.
const VAULT := 16                         ## Pieces of it.
const GATE_HIGH := 2.2                    ## The opening at the foot of the stairs from the street (metro_entrances.py).
const STAIRS_AT := 5.75                   ## The middle of the door at the end of a platform.
const HIGH := 2.62                        ## Of a room.
const FOOT := 0.6                         ## So high above the foot of the stairs the side walls of their shaft begin at its other end (share of the whole height; stations.py has it, too).
const STRIP := Vector2(4.45, 3.62)        ## The tubes hang over the edge of the platform: how far from the middle of the line, and how high.
const SEATS: Array[float] = [-2.0, -1.0, 0.0, 1.0, 2.0]
const FOOTPATH := 24.0                    ## The next one may be so far from the stairs in the street (m).
const CORNERS := {"4 Denfert-Rochereau 0": Vector3(-1082.5, 0.0, 2336.6)}       ## On the way from the footpath to these stairs one passes here, or it leads through the corner of a house: line, station, number of the stairs.
## Which end of the footpath to use. At Châtelet the nearer one leads across another stairwell. At Billancourt it leads into a court behind a house.
const FOOTPATHS := {
	"4 Châtelet 1": Vector3(43.13, 0.0, -527.24),
	"9 Billancourt 0": Vector3(-8045.7, 0.0, 2466.4), "9 Marcel Sembat 0": Vector3(-7546.0, 0.0, 2272.6), "9 Pont de Sèvres 0": Vector3(-8501.7, 0.0, 2667.4),
}
const OFFICE := 2.35                      ## A door in the wall at the end may be no closer to the wall with the ticket office (m).
const LAMPS := 4.5                        ## From one lamp of a corridor to the next (m).
const POSTERS := 5.2                      ## The same for posters.
const LIGHT := Color(1.0, 0.96, 0.84)

## Walls of a room: at its end with the larger x and with the smaller one, on its left and on its right. The room called "hall" has the gates: one comes from the street on the side of its FAR end and leaves on that of its NEAR end.
enum { FAR, NEAR, LEFT, RIGHT }
enum { STREET = -1, PLATFORM = -2, LINE = -3 }      ## Where a way can end but at a room (Plan.row in stations.py). LINE: in a room of the station that another line has there.

## What the platforms looked like in 1984 (the notes in the research folder say how one knows). `wall`, `vault`, `ends` (and `front`, the end with the ways in, if that is another): colour and part of
## under.gdshader. `mouth`: the stairs down to the platforms. `lamps`: the casing of the tubes, `strip`: half its width and its height. `seats`: the colour of the shells, or `slats`: of wood.
## `crown`: the heights of SPRING and CROWN where the street lies lower. `beams`: no vault but a level ceiling of iron (in the colour `iron`) and brick at this height, where a station lies right below the street. `frame`: around the posters.
## The French Wikipedia says of each station when it was changed. A name with the number of a line before it holds for that line only.
## `between`: a wall with large arches between the two tracks, or with openings that have rounded corners (how high above the rails, and the radius of the corners).
## `bars`: which colour stands between sheets of metal (BARS in under.gdshader). `cases`: lit showcases with copies from the museum instead of posters (Louvre).
## `shades`: the colours of walls that change from one end to the other, in the order of the stations (Boulogne-Pont de Saint-Cloud, 1981).
## `ledge`: the tiled bench along the walls that Andreu and Motte put below them. `cream`: tiles of that colour on the risers of the stairs and the edge of the platforms.
const LOOKS := {
	"Charles de Gaulle-Étoile": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_RED},
	"Kléber": {"wall": [Color(0.46, 0.39, 0.27), UnderSkin.UPRIGHT], "strip": Vector2(0.20, 0.10), "seats": SHELL_BLUE},
	"Boissière": {"seats": SHELL_GREEN},
	"Trocadéro": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Pasteur": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Montparnasse-Bienvenüe": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Edgar Quinet": {"seats": SHELL_RED},
	"Raspail": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Denfert-Rochereau": {"vault": WHITE, "ends": BROWN, "mouth": BROWN, "ledge": BROWN, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Place d'Italie": {"vault": WHITE, "ends": BLUE, "front": WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"Bercy": {"vault": WHITE, "slats": true, "crown": Vector2(3.30, 4.42)},
	"Dugommier": {"cream": Color(0.56, 0.49, 0.34), "seats": SHELL_GREEN},
	"Daumesnil": {"mouth": RED, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"Picpus": {"seats": SHELL_BLUE},
	"Nation": {"wall": [Color(0.44, 0.19, 0.06), UnderSkin.MOUTON], "strip": BAND, "lamps": ORANGE, "seats": Color(0.55, 0.55, 0.52)},
	# Line 2. Four of its stations were clad in sheet metal in the 1960s, the quick way to make them look new, and still wore it.
	"Porte Dauphine": {"wall": CREAM, "vault": CREAM, "mouth": CREAM, "slats": true},
	"Victor Hugo": {"vault": WHITE, "seats": SHELL_RED},
	"Ternes": METAL, "Courcelles": METAL, "Blanche": METAL, "Anvers": METAL,
	"Monceau": {"vault": WHITE, "seats": SHELL_GREEN},
	"Villiers": {"vault": WHITE},
	"Rome": {"beams": 4.62, "seats": SHELL_RED},
	"Place de Clichy": {"vault": WHITE, "ends": BLUE, "mouth": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"Pigalle": METAL,
	"Colonel Fabien": {"vault": WHITE, "seats": SHELL_BLUE},
	"Belleville": {"vault": WHITE, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Couronnes": {"vault": WHITE, "seats": SHELL_RED},
	"Ménilmontant": {"vault": WHITE, "seats": SHELL_BLUE},
	"Père Lachaise": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": LEVEL_WHITE, "ends": AMBER, "front": LEVEL_WHITE, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Philippe Auguste": {"seats": SHELL_BLUE},
	"Alexandre Dumas": {"vault": WHITE, "seats": SHELL_YELLOW},
	"Avron": {"vault": WHITE, "seats": SHELL_BLUE},
	"2 Nation": {"wall": ORANGES, "beams": 4.62, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	# Line 5. The coloured lamps and benches are Andreu's and Motte's, of 1974 to 1984. In truth its platform at the Place d'Italie lies between the tracks, and Porte de Pantin has three of them.
	"5 Place d'Italie": {"vault": WHITE, "ends": YELLOW, "front": WHITE, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Campo-Formio": {"vault": WHITE, "seats": SHELL_ORANGE},
	"Saint-Marcel": {"vault": WHITE, "crown": Vector2(SPRING, 5.00), "seats": SHELL_GREEN},
	"Bastille": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Bréguet-Sabin": {"wall": LEVEL_WHITE, "beams": 4.62, "ends": YELLOW, "front": LEVEL_WHITE, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Richard-Lenoir": {"wall": LEVEL_WHITE, "beams": 4.62, "ends": MOSS, "front": LEVEL_WHITE, "ledge": MOSS, "strip": CASE, "lamps": Color(0.035, 0.15, 0.05), "seats": SHELL_GREEN},
	"Oberkampf": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"République": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Jacques Bonsergent": {"vault": WHITE, "seats": SHELL_BLUE},
	"Gare de l'Est": {"vault": WHITE, "seats": SHELL_RED},
	"Gare du Nord": {"vault": WHITE, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"5 Stalingrad": {"vault": WHITE, "ends": BLUE, "front": WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"5 Jaurès": {"vault": WHITE, "seats": SHELL_GREEN},
	"Laumière": {"vault": WHITE, "ends": MOSS, "front": WHITE, "ledge": MOSS, "strip": CASE, "lamps": Color(0.035, 0.15, 0.05), "seats": SHELL_GREEN},
	"Ourcq": {"vault": WHITE, "seats": SHELL_RED},
	"Porte de Pantin": {"vault": WHITE, "seats": SHELL_ORANGE},
	"Hoche": {"vault": WHITE, "cream": Color(0.56, 0.49, 0.34), "frame": Color(0.115, 0.052, 0.025, 0.5), "seats": SHELL_BLUE},
	"Église de Pantin": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": LEVEL_WHITE, "ends": AMBER, "front": LEVEL_WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	# Line 3. Four of its stations lie right below the street, under beams in the colour of their lamps. Gallieni and Porte de Bagnolet are of 1971. "Ouï-dire", which dressed two of them later, is not there yet.
	"Pont de Levallois": {"vault": WHITE, "seats": SHELL_RED},
	"Anatole France": {"vault": WHITE, "cream": Color(0.56, 0.49, 0.34), "frame": HONEY, "seats": SHELL_YELLOW},
	"Louise Michel": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": LEVEL_WHITE, "ends": RED, "front": LEVEL_WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"Porte de Champerret": {"vault": WHITE, "seats": SHELL_YELLOW},
	"Pereire": {"vault": WHITE, "seats": SHELL_BLUE},
	"Wagram": METAL,
	"Malesherbes": {"slats": true},
	"3 Villiers": METAL,
	"Europe": {"vault": WHITE, "slats": true},
	"Saint-Lazare": {"wall": LEVEL_WHITE, "beams": 4.62, "ends": SAGE, "front": LEVEL_WHITE, "ledge": SAGE, "strip": CASE, "lamps": Color(0.17, 0.21, 0.17), "seats": Color(0.27, 0.275, 0.265)},
	"Havre-Caumartin": {"wall": LEVEL_WHITE, "beams": 4.62, "iron": Color(0.52, 0.24, 0.03, 0.6), "ends": YELLOW, "front": LEVEL_WHITE, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Opéra": {"wall": LEVEL_WHITE, "beams": 4.62, "iron": Color(0.13, 0.014, 0.020, 0.6), "ends": BORDEAUX, "front": LEVEL_WHITE, "ledge": BORDEAUX, "strip": CASE, "lamps": Color(0.14, 0.013, 0.021), "seats": Color(0.085, 0.022, 0.135)},
	"Quatre-Septembre": {"wall": LEVEL_WHITE, "ends": OLIVE, "front": LEVEL_WHITE, "ledge": OLIVE, "strip": CASE, "lamps": Color(0.155, 0.145, 0.030), "seats": Color(0.155, 0.145, 0.030)},
	"Bourse": METAL,
	"Sentier": METAL,
	"Réaumur-Sébastopol": {"vault": WHITE, "seats": SHELL_ORANGE},
	"Arts et Métiers": METAL,
	"Temple": METAL,
	"3 République": METAL,
	"Parmentier": METAL,
	"Saint-Maur": {"vault": WHITE, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"3 Père Lachaise": {"wall": [Color(0.70, 0.695, 0.65), UnderSkin.UPRIGHT], "beams": 4.62, "iron": Color(0.55, 0.33, 0.02, 0.6), "ends": YELLOW, "front": LEVEL_WHITE, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Gambetta": {"strip": BAND, "seats": SHELL_ORANGE},
	"Porte de Bagnolet": {"wall": BEIGE, "vault": [Color(0.17, 0.155, 0.13), UnderSkin.PAINT], "mouth": BEIGE, "strip": BAND, "seats": SHELL_RED},
	"Gallieni": {"wall": BEIGE, "crown": Vector2(4.50, 4.50), "mouth": BEIGE, "strip": BAND, "seats": SHELL_YELLOW},
	# Line 3bis. The honey-coloured frames are of the 1920s.
	"3bis Gambetta": {"vault": WHITE, "seats": SHELL_YELLOW},
	"Pelleport": {"vault": WHITE, "cream": Color(0.56, 0.49, 0.34), "frame": HONEY, "slats": true},
	"Saint-Fargeau": {"vault": WHITE, "cream": Color(0.56, 0.49, 0.34), "frame": HONEY, "slats": true},
	"Porte des Lilas": {"cream": Color(0.56, 0.49, 0.34), "frame": HONEY, "seats": SHELL_GREEN},
	# Line 9, of 1922 to 1937: honey-coloured frames all along it. Its long stations and those in two halves are ordinary ones here, and the vault of the Porte de Montreuil, the widest of all, too.
	"Pont de Sèvres": {"vault": WHITE, "ledge": MOSS, "strip": CASE, "lamps": Color(0.035, 0.15, 0.05), "seats": SHELL_GREEN},
	"Billancourt": {"vault": WHITE, "mouth": YELLOW, "frame": HONEY, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Marcel Sembat": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Porte de Saint-Cloud": {"vault": WHITE},
	"Exelmans": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Michel-Ange-Molitor": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"Michel-Ange-Auteuil": {"vault": WHITE, "frame": HONEY, "mouth": BROWN, "ledge": BROWN, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Jasmin": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Ranelagh": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"La Muette": {"wall": [Color(0.55, 0.52, 0.41), UnderSkin.SHEETS], "beams": 4.62, "ends": WHITE, "slats": true, "frame": Color(0.42, 0.29, 0.09, 0.8)},
	"Rue de la Pompe": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"9 Trocadéro": {"vault": WHITE, "mouth": MOSS, "ends": MOSS, "front": WHITE, "ledge": MOSS, "strip": CASE, "lamps": Color(0.035, 0.15, 0.05), "seats": SHELL_GREEN},
	"Iéna": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Alma-Marceau": {"vault": WHITE, "mouth": BLUE, "frame": HONEY, "ends": BLUE, "front": WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"Franklin D. Roosevelt": {"wall": [Color(0.40, 0.25, 0.075), UnderSkin.SHEETS], "ends": WHITE, "frame": Color(0.44, 0.30, 0.09, 0.85), "strip": BAND, "seats": Color(0.55, 0.55, 0.52)},
	"Saint-Philippe du Roule": {"vault": WHITE, "mouth": AMBER, "frame": HONEY, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Miromesnil": {"wall": CREAM_UPRIGHT, "mouth": CREAM_UPRIGHT, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_BLUE},
	"Saint-Augustin": {"vault": WHITE, "frame": HONEY, "seats": SHELL_ORANGE},
	"9 Havre-Caumartin": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Chaussée d'Antin": {"vault": WHITE, "ledge": BROWN, "seats": SHELL_BLUE},
	"Richelieu-Drouot": {"vault": WHITE, "mouth": AMBER, "frame": HONEY, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Rue Montmartre": {"wall": [Color(0.70, 0.695, 0.65), UnderSkin.UPRIGHT], "crown": Vector2(4.50, 4.50), "ends": MOSS, "front": LEVEL_WHITE, "ledge": MOSS, "strip": CASE, "lamps": Color(0.035, 0.15, 0.05), "seats": SHELL_GREEN},
	"Bonne Nouvelle": {"vault": WHITE, "frame": HONEY, "seats": SHELL_ORANGE},
	"Strasbourg-Saint-Denis": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"9 République": {"vault": WHITE, "ends": YELLOW, "front": WHITE, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"9 Oberkampf": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Saint-Ambroise": {"vault": WHITE, "frame": HONEY, "slats": true},
	"Voltaire": {"vault": WHITE, "frame": HONEY, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Charonne": {"vault": WHITE, "frame": HONEY, "seats": SHELL_YELLOW},
	"Boulets-Montreuil": {"vault": WHITE, "strip": BAND, "seats": SHELL_YELLOW},
	"9 Nation": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Buzenval": {"vault": WHITE, "seats": SHELL_BLUE},
	"Maraîchers": {"strip": BAND, "seats": SHELL_GREEN},
	"Porte de Montreuil": {"vault": WHITE, "frame": PALE, "seats": SHELL_ORANGE},
	"Robespierre": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Croix de Chavaux": {"vault": WHITE, "frame": HONEY, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Mairie de Montreuil": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": LEVEL_WHITE, "ledge": LEVEL_WHITE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	# Line 12, of the Nord-Sud company (1910): its tiles draw a double line around a field of the vault over each bay, in brown, or in green where one changes and at the ends, and give the name in white on blue. In 1959 and 1960 the walls of nearly all its
	# stations went behind sheets of metal, and only Porte de la Chapelle and Solférino have never lost their tiles. Most were clad until about 2005; seven had been dressed anew before 1984.
	"Porte de la Chapelle": {"vault": NORD_GREEN, "frame": GREEN_TILES, "nord": GREEN_TILES, "seats": SHELL_ORANGE},
	"Marx Dormoy": CLAD_BROWN,
	"12 Marcadet-Poissonniers": CLAD_GREEN,
	"Jules Joffrin": CLAD_BROWN,
	"Lamarck-Caulaincourt": CLAD_BROWN,
	"Abbesses": {"wall": PANELS, "ends": WHITE, "slats": true, "frame": GILT, "vault": NORD_BROWN, "crown": Vector2(SPRING, 5.10)},
	"12 Pigalle": {"vault": WHITE, "mouth": BROWN, "ledge": BROWN, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Saint-Georges": CLAD_BROWN,
	"Notre-Dame-de-Lorette": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": BLUE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"Trinité": CLAD_BROWN,
	"12 Saint-Lazare": {"wall": BLUES, "strip": BAND, "seats": SHELL_ORANGE},
	"12 Madeleine": {"vault": WHITE, "ends": RED, "front": WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"12 Concorde": CLAD_GREEN,
	"Chambre des Députés": CLAD_BROWN,
	"Solférino": {"vault": NORD_BROWN, "frame": BROWN_TILES, "nord": BROWN_TILES, "seats": SHELL_GREEN},
	"Rue du Bac": {"mouth": BROWN, "ledge": BROWN, "strip": CASE, "lamps": Color(0.33, 0.090, 0.014), "seats": SHELL_ORANGE},
	"12 Sèvres-Babylone": CLAD_GREEN,
	"Rennes": {"vault": WHITE, "slats": true},
	"Notre-Dame-des-Champs": CLAD_BROWN,
	"12 Montparnasse-Bienvenüe": CLAD_GREEN,
	"Falguière": CLAD_BROWN,
	"12 Pasteur": {"vault": NORD_GREEN, "frame": GREEN_TILES, "nord": GREEN_TILES, "ends": AMBER, "front": WHITE, "ledge": WHITE, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Volontaires": CLAD_BROWN,
	"Vaugirard": CLAD_BROWN,
	"Convention": CLAD_BROWN,
	"Porte de Versailles": {"vault": NORD_GREEN, "frame": GREEN_TILES, "nord": GREEN_TILES, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Corentin Celton": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Mairie d'Issy": {"vault": WHITE, "frame": HONEY, "seats": SHELL_YELLOW},
	# Line 7bis. On its ring only one of the two platforms is in use, and the other lies in the dark. In truth Louis Blanc, Place des Fêtes and Pré-Saint-Gervais have a single one between two tracks.
	"Louis Blanc": {"vault": WHITE, "seats": SHELL_RED},
	"7bis Jaurès": {"vault": WHITE, "seats": SHELL_GREEN},
	"Bolivar": {"vault": WHITE, "seats": SHELL_BLUE},
	"Buttes-Chaumont": {"vault": WHITE, "between": true, "seats": SHELL_GREEN},
	"Botzaris": {"vault": WHITE, "between": true, "seats": SHELL_YELLOW},
	"Place des Fêtes": {"vault": WHITE, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Pré-Saint-Gervais": {"vault": WHITE, "slats": true},
	"Danube": {"vault": WHITE, "between": true, "seats": SHELL_BLUE},
	# Line 8. Opéra was called "the swimming pool". Those between Richelieu-Drouot and Strasbourg-Saint-Denis have a wall between their tracks, Lourmel and Balard three tracks and Porte de Charenton four: ordinary ones here. École Militaire was the only one clad in sheet metal.
	"Balard": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Lourmel": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Boucicaut": {"vault": WHITE, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Félix Faure": {"vault": WHITE, "frame": HONEY, "slats": true},
	"Commerce": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"8 La Motte-Picquet-Grenelle": {"wall": ORANGES, "crown": Vector2(4.50, 4.50), "strip": BAND, "lamps": ORANGE, "seats": SHELL_RED},
	"École Militaire": {"wall": [Color(0.31, 0.43, 0.36), UnderSkin.SHEETS], "beams": 4.62, "ends": WHITE, "frame": Color(0.42, 0.29, 0.09, 0.8), "seats": SHELL_YELLOW},
	"La Tour-Maubourg": {"vault": WHITE, "seats": SHELL_BLUE},
	"8 Invalides": {"vault": WHITE, "seats": SHELL_RED},
	"8 Concorde": {"wall": LEVEL_WHITE, "beams": 4.62, "vault": [Color(0.55, 0.37, 0.06), UnderSkin.PAINT], "ends": VIOLET, "front": LEVEL_WHITE, "ledge": VIOLET, "strip": CASE, "lamps": Color(0.115, 0.040, 0.165), "seats": Color(0.105, 0.030, 0.150)},
	"8 Madeleine": {"vault": WHITE, "ends": YELLOW, "front": WHITE, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"8 Opéra": {"wall": [Color(0.075, 0.205, 0.43), UnderSkin.FLAT], "vault": [Color(0.016, 0.045, 0.165), UnderSkin.FLAT], "mouth": [Color(0.075, 0.205, 0.43), UnderSkin.FLAT], "strip": BAND, "lamps": Color(0.45, 0.46, 0.46), "seats": Color(0.016, 0.045, 0.185)},
	"8 Richelieu-Drouot": {"vault": WHITE, "frame": HONEY, "ends": BLUE, "front": WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"8 Rue Montmartre": {"wall": LEVEL_WHITE, "crown": Vector2(4.50, 4.50), "ends": RED, "front": LEVEL_WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"8 Bonne Nouvelle": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"8 Strasbourg-Saint-Denis": {"vault": WHITE, "frame": HONEY, "seats": SHELL_ORANGE},
	"8 République": {"vault": WHITE, "ends": YELLOW, "front": WHITE, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Filles du Calvaire": {"vault": WHITE, "frame": HONEY, "seats": SHELL_ORANGE},
	"Saint-Sébastien-Froissart": {"vault": WHITE, "frame": HONEY, "slats": true},
	"Chemin Vert": {"vault": WHITE, "frame": HONEY, "slats": true},
	"8 Bastille": {"vault": WHITE, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Ledru-Rollin": {"vault": WHITE, "frame": HONEY, "mouth": BLUE, "ends": BLUE, "front": WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"Faidherbe-Chaligny": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Reuilly-Diderot": {"vault": WHITE, "ends": BLUE, "front": WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"Montgallet": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"8 Daumesnil": {"vault": WHITE, "frame": HONEY, "mouth": BLUE, "ends": BLUE, "front": WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"Michel Bizot": {"vault": WHITE, "frame": HONEY, "seats": SHELL_YELLOW},
	"Porte Dorée": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Porte de Charenton": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": LEVEL_WHITE, "ends": AMBER, "front": LEVEL_WHITE, "ledge": BROWN, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Liberté": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_RED},
	"Charenton-Écoles": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"Maisons-Alfort-École vétérinaire": {"wall": [Color(0.42, 0.255, 0.075), UnderSkin.UPRIGHT], "vault": LEVEL_WHITE, "crown": Vector2(4.50, 4.50), "mouth": [Color(0.42, 0.255, 0.075), UnderSkin.UPRIGHT], "seats": SHELL_RED},
	# Line 7. Quatre Chemins (1979) is a box of concrete in white stoneware. The coins on the vault of the Pont Neuf and the frescoes at the Chaussée d'Antin came in 1989. Porte de la Villette and Château-Landon lie in two halves, Porte d'Ivry has
	# three tracks. In truth Gare de l'Est and Louis Blanc share platforms with line 5 and with line 7bis.
	"Aubervilliers-Pantin-Quatre Chemins": {"wall": LEVEL_WHITE, "vault": [Color(0.50, 0.49, 0.455), UnderSkin.PAINT], "crown": Vector2(4.50, 4.50), "ends": RED, "front": LEVEL_WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"Porte de la Villette": {"vault": WHITE, "between": true, "ends": RED, "front": WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"Corentin Cariou": {"vault": WHITE, "seats": Color(0.55, 0.55, 0.52)},
	"Crimée": {"vault": WHITE, "seats": SHELL_YELLOW},
	"Riquet": {"vault": WHITE, "ends": RED, "front": WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"7 Stalingrad": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"7 Louis Blanc": {"vault": WHITE, "seats": SHELL_ORANGE},
	"Château-Landon": {"vault": WHITE, "between": true, "seats": SHELL_BLUE},
	"7 Gare de l'Est": {"wall": ORANGES, "vault": [Color(0.060, 0.125, 0.27), UnderSkin.PAINT], "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Poissonnière": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"Cadet": {"vault": WHITE, "seats": SHELL_RED},
	"Le Peletier": {"vault": WHITE, "frame": HONEY, "slats": true},
	"7 Chaussée d'Antin": {"vault": WHITE, "seats": SHELL_RED},
	"7 Opéra": {"wall": [Color(0.075, 0.205, 0.43), UnderSkin.FLAT], "vault": [Color(0.016, 0.045, 0.165), UnderSkin.FLAT], "mouth": [Color(0.075, 0.205, 0.43), UnderSkin.FLAT], "strip": BAND, "lamps": Color(0.45, 0.46, 0.46), "seats": Color(0.016, 0.045, 0.185)},
	"Pyramides": {"vault": WHITE, "frame": HONEY, "slats": true},
	"Palais-Royal": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Pont Neuf": {"vault": WHITE, "frame": HONEY, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Châtelet": {"vault": WHITE, "frame": HONEY, "ends": [Color(0.22, 0.42, 0.19), UnderSkin.FLAT], "front": WHITE, "ledge": [Color(0.22, 0.42, 0.19), UnderSkin.FLAT], "strip": CASE, "lamps": Color(0.20, 0.40, 0.17), "seats": SHELL_GREEN},
	"Pont Marie": {"vault": WHITE, "seats": SHELL_BLUE},
	"Sully-Morland": {"vault": WHITE, "frame": HONEY, "seats": SHELL_YELLOW},
	"Jussieu": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": LEVEL_WHITE, "ends": AMBER, "front": LEVEL_WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Place Monge": {"vault": WHITE, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Censier-Daubenton": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Les Gobelins": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"7 Place d'Italie": {"vault": WHITE, "ends": MOSS, "front": WHITE, "ledge": MOSS, "strip": CASE, "lamps": Color(0.035, 0.15, 0.05), "seats": SHELL_GREEN},
	"Tolbiac": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"Maison Blanche": {"vault": WHITE, "frame": HONEY, "seats": SHELL_YELLOW},
	"Porte d'Italie": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Porte de Choisy": {"vault": WHITE, "frame": HONEY, "slats": true},
	"Porte d'Ivry": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Pierre Curie": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	# Line 13. Its middle, from Miromesnil to the Champs-Élysées, and both ends are boxes of concrete of 1973 to 1980. North of Saint-Lazare it is the Nord-Sud's line B of 1911, and four of its stations there were clad in sheet metal. In truth Invalides and Liège lie in two halves,
	# and La Fourche on two levels. Nothing says which colour the lamps of the Invalides had.
	"Malakoff-Plateau de Vanves": {"wall": LEVEL_WHITE, "vault": BLACK, "crown": Vector2(4.50, 4.50), "ends": BROWN, "front": LEVEL_WHITE, "ledge": [Color(0.27, 0.075, 0.015), UnderSkin.FLAT], "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_ORANGE},
	"Porte de Vanves": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Plaisance": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"Pernety": {"vault": WHITE, "frame": HONEY, "seats": Color(0.55, 0.55, 0.52)},
	"Gaîté": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"13 Montparnasse-Bienvenüe": {"vault": WHITE, "frame": HONEY, "seats": SHELL_YELLOW},
	"Duroc": {"vault": WHITE, "frame": HONEY, "strip": CASE, "lamps": Color(0.33, 0.090, 0.014), "seats": SHELL_RED},
	"Saint-François-Xavier": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Varenne": {"vault": WHITE, "ends": SLATE, "front": WHITE, "mouth": SLATE, "ledge": BROWN, "strip": CASE, "lamps": Color(0.55, 0.55, 0.52), "seats": Color(0.060, 0.098, 0.135)},
	"13 Invalides": {"vault": WHITE, "ends": AMBER, "front": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Champs-Élysées-Clemenceau": {"wall": LEVEL_WHITE, "vault": BLACK, "crown": Vector2(4.50, 4.50), "ends": OCHRE, "front": LEVEL_WHITE, "ledge": OCHRE, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"13 Miromesnil": {"wall": [Color(0.60, 0.56, 0.44), UnderSkin.FLAT], "vault": BLACK, "crown": Vector2(4.50, 4.50), "mouth": [Color(0.60, 0.56, 0.44), UnderSkin.FLAT], "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_BLUE},
	"13 Saint-Lazare": {"wall": BLUES, "strip": BAND, "seats": SHELL_ORANGE},
	"Liège": {"vault": NORD_BROWN, "frame": BROWN_TILES, "nord": BROWN_TILES, "slats": true},
	"13 Place de Clichy": {"vault": NORD_GREEN, "frame": GREEN_TILES, "nord": GREEN_TILES, "seats": SHELL_ORANGE},
	"La Fourche": CLAD_GREEN,
	"Brochant": CLAD_BROWN,
	"Porte de Clichy": {"vault": NORD_GREEN, "frame": GREEN_TILES, "nord": GREEN_TILES, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Mairie de Clichy": {"wall": LEVEL_WHITE, "vault": [Color(0.50, 0.49, 0.455), UnderSkin.PAINT], "crown": Vector2(4.50, 4.50), "ends": RED, "front": LEVEL_WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"Guy Môquet": CLAD_BROWN,
	"Porte de Saint-Ouen": CLAD_GREEN,
	# Line 11 (1935), all of it by the CMP. In truth Châtelet has a third track, and Porte des Lilas too; that one and Télégraphe have a wall between their tracks. Arts et Métiers got its copper in 1994, Goncourt, Rambuteau and Place des Fêtes were changed
	# after 1988: nothing says what those four looked like before, so they have the white tiles and honey-coloured frames of their neighbours here.
	"Mairie des Lilas": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"11 Porte des Lilas": {"vault": WHITE, "between": true, "frame": HONEY, "slats": true},
	"Télégraphe": {"between": true, "frame": HONEY, "seats": SHELL_YELLOW},
	"11 Place des Fêtes": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Jourdain": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Pyrénées": {"frame": PALE, "seats": SHELL_ORANGE},
	"11 Belleville": {"vault": WHITE, "frame": HONEY, "ends": MOSS, "front": WHITE, "ledge": MOSS, "strip": CASE, "lamps": Color(0.035, 0.15, 0.05), "seats": SHELL_GREEN},
	"Goncourt": {"vault": WHITE, "frame": HONEY, "seats": SHELL_YELLOW},
	"11 République": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": RED, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"11 Arts et Métiers": {"vault": WHITE, "frame": HONEY, "slats": true},
	"Rambuteau": {"vault": WHITE, "frame": HONEY, "seats": Color(0.55, 0.55, 0.52)},
	"11 Hôtel de Ville": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"11 Châtelet": {"vault": WHITE, "ends": BLUE, "front": WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	# Line 4 (1908 to 1910), with the longest platforms. Odéon and Denfert got sheets of metal when they were made longer in 1966, Alésia before that. Cité is orange in a photo of 1980, Les Halles was built anew
	# beside its old place in 1977. The colours of the seats are those of the oldest photos in colour (2002 to 2012) at Simplon, Étienne Marcel, Saint-Sulpice and Vavin, and guesses at the others with white tiles. In truth the Porte d'Orléans has a third track, Gare du Nord a high hall at its end, and the two
	# islands of steel at both ends of Cité and Saint-Michel hold the stairs.
	"Porte de Clignancourt": {"vault": WHITE, "seats": SHELL_RED},
	"Simplon": {"vault": WHITE, "seats": SHELL_GREEN},
	"Marcadet-Poissonniers": {"vault": WHITE, "seats": SHELL_GREEN},
	"Château Rouge": {"vault": WHITE, "mouth": RED, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"Barbès-Rochechouart": {"vault": WHITE, "seats": SHELL_ORANGE},
	"4 Gare du Nord": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "ends": AMBER, "front": LEVEL_WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"4 Gare de l'Est": {"vault": WHITE, "ends": PEACH, "ledge": PEACH, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Château d'Eau": {"beams": 4.62, "seats": SHELL_YELLOW},
	"4 Strasbourg-Saint-Denis": {"vault": WHITE, "seats": SHELL_BLUE},
	"4 Réaumur-Sébastopol": {"vault": WHITE, "seats": SHELL_RED},
	"Étienne Marcel": {"vault": WHITE, "seats": SHELL_RED},
	"Les Halles": {"wall": LEVEL_WHITE, "vault": BLACK, "crown": Vector2(4.50, 4.50), "between": Vector2(3.70, 0.70), "ends": LEVEL_WHITE, "front": LEVEL_WHITE, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"4 Châtelet": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "ends": RED, "front": LEVEL_WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"Cité": {"vault": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Saint-Michel": {"vault": WHITE, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Odéon": METAL,
	"Saint-Germain-des-Prés": {"vault": WHITE, "seats": SHELL_BLUE},
	"Saint-Sulpice": {"vault": WHITE, "seats": SHELL_GREEN},
	"Saint-Placide": {"vault": WHITE, "seats": SHELL_RED},
	"4 Montparnasse-Bienvenüe": {"vault": WHITE, "seats": SHELL_RED},
	"Vavin": {"seats": SHELL_GREEN},
	"4 Denfert-Rochereau": METAL,
	"Mouton-Duvernet": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	"Alésia": METAL,
	"Porte d'Orléans": {"beams": 4.62, "seats": SHELL_GREEN},
	# Line 1 (1900, and out to Neuilly and Vincennes in the 1930s). What its page says of each, and photos from before the works of 2007 to 2011: seven wore sheets of metal. Louvre has been a small museum since 1968. Nothing tells what the Étoile,
	# Champs-Élysées-Clemenceau, the Gare de Lyon, Reuilly-Diderot and the Nation looked like: they have white tiles. In truth the platform that one leaves from at Vincennes was white with red lamps, and Porte Maillot and Porte de Vincennes are two halves each.
	"Pont de Neuilly": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Les Sablons": METAL,
	"Porte Maillot": {"vault": WHITE, "seats": SHELL_YELLOW},
	"Argentine": {"wall": PANELS, "ends": WHITE, "slats": true, "frame": GILT, "bars": 2.0},
	"1 Charles de Gaulle-Étoile": {"vault": WHITE, "seats": SHELL_RED},
	"George V": METAL,
	"1 Champs-Élysées-Clemenceau": {"vault": WHITE, "seats": SHELL_GREEN},
	"1 Concorde": {"wall": LEVEL_WHITE, "beams": 4.62, "iron": Color(0.36, 0.030, 0.125, 0.6), "ends": PINK, "front": LEVEL_WHITE, "ledge": PINK, "strip": CASE, "lamps": Color(0.42, 0.035, 0.145), "seats": Color(0.42, 0.030, 0.135)},
	"Tuileries": {"beams": 4.62, "seats": SHELL_BLUE},
	"1 Palais-Royal": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "ends": VIOLET, "front": LEVEL_WHITE, "ledge": VIOLET, "strip": CASE, "lamps": Color(0.115, 0.040, 0.165), "seats": Color(0.105, 0.030, 0.150)},
	"Louvre": {"wall": STONE_SLABS, "vault": BLACK, "ends": STONE_SLABS, "mouth": STONE_SLABS, "cases": true, "lamps": Color(0.035, 0.035, 0.034), "slats": true},
	"1 Châtelet": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "ends": YELLOW, "front": LEVEL_WHITE, "ledge": YELLOW, "strip": CASE, "lamps": Color(0.52, 0.32, 0.02), "seats": SHELL_YELLOW},
	"Hôtel de Ville": {"wall": LEVEL_WHITE, "beams": 4.62, "iron": Color(0.58, 0.58, 0.55, 0.6), "ends": LEVEL_WHITE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_RED},
	"Saint-Paul": METAL,
	"Gare de Lyon": {"beams": 4.62, "seats": SHELL_ORANGE},
	"1 Reuilly-Diderot": {"vault": WHITE, "seats": SHELL_RED},
	"1 Nation": {"vault": WHITE, "seats": SHELL_RED},
	"Porte de Vincennes": {"wall": PANELS, "vault": CREAM, "ends": WHITE, "slats": true, "frame": GILT, "bars": 4.0},
	"Saint-Mandé-Tourelle": {"wall": PANELS, "vault": WHITE, "ends": WHITE, "slats": true, "frame": GILT, "bars": 2.0},
	"Bérault": {"seats": SHELL_GREEN},
	"Château de Vincennes": {"wall": ORANGES, "strip": BAND, "lamps": ORANGE, "seats": SHELL_ORANGE},
	# Line 10, in three pieces of 1913, 1923 to 1939 and 1980. Austerlitz, Jussieu and La Motte-Picquet are Andreu's and Motte's; the walls of Odéon were sprayed pink, until after 1988. In truth La Motte-Picquet lies in two halves, one below the other, the four
	# stations on the way through Auteuil and both at Boulogne have a single platform between two tracks, and the Porte d'Auteuil has its name in brown tiles. The seats of Mirabeau, Chardon-Lagache, Auteuil and the Porte d'Auteuil are guesses, and so are the blue beams of Avenue Émile Zola.
	"10 Gare d'Orléans-Austerlitz": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": LEVEL_WHITE, "ends": RED, "front": LEVEL_WHITE, "ledge": RED, "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": SHELL_RED},
	"10 Jussieu": {"wall": LEVEL_WHITE, "vault": LEVEL_WHITE, "mouth": BLUE, "ends": BLUE, "front": LEVEL_WHITE, "ledge": BLUE, "strip": CASE, "lamps": Color(0.022, 0.075, 0.30), "seats": SHELL_BLUE},
	"Cardinal Lemoine": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"Maubert-Mutualité": {"vault": WHITE, "frame": HONEY, "seats": SHELL_ORANGE},
	"10 Odéon": {"wall": [Color(0.52, 0.255, 0.225), UnderSkin.PAINT], "ends": WHITE, "slats": true, "frame": GILT},
	"Mabillon": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Sèvres-Babylone": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Vaneau": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"10 Duroc": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"Ségur": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"10 La Motte-Picquet-Grenelle": {"vault": WHITE, "frame": HONEY, "ledge": AMBER, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
	"Avenue Émile Zola": {"beams": 4.62, "iron": Color(0.030, 0.070, 0.20, 0.6), "seats": SHELL_BLUE},
	"Charles Michels": {"wall": PANELS, "beams": 4.62, "ends": WHITE, "slats": true, "frame": GILT},
	"Javel-André Citroën": {"vault": WHITE, "seats": SHELL_RED},
	"Mirabeau": {"vault": WHITE, "frame": HONEY, "slats": true},
	"Chardon-Lagache": {"vault": WHITE, "frame": HONEY, "seats": SHELL_GREEN},
	"10 Michel-Ange-Molitor": {"vault": WHITE, "frame": HONEY, "seats": SHELL_BLUE},
	"Église d'Auteuil": {"vault": WHITE, "frame": HONEY, "seats": SHELL_YELLOW},
	"10 Michel-Ange-Auteuil": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Porte d'Auteuil": {"vault": WHITE, "frame": HONEY, "seats": SHELL_RED},
	"Boulogne-Jean Jaurès": {"wall": [Color(0.56, 0.555, 0.52), UnderSkin.UPRIGHT], "vault": BLACK, "crown": Vector2(4.50, 4.50), "ends": [Color(0.14, 0.013, 0.021), UnderSkin.UPRIGHT], "mouth": [Color(0.14, 0.013, 0.021), UnderSkin.UPRIGHT], "strip": CASE, "lamps": Color(0.34, 0.016, 0.010), "seats": Color(0.14, 0.013, 0.021)},
	"Boulogne-Pont de Saint-Cloud": {"wall": [Color(0.60, 0.56, 0.44), UnderSkin.PAINT], "shades": [Color(0.62, 0.60, 0.53), Color(0.60, 0.42, 0.09), Color(0.52, 0.16, 0.018), Color(0.31, 0.020, 0.013), Color(0.12, 0.011, 0.018)], "vault": [Color(0.62, 0.61, 0.56), UnderSkin.PAINT],
		"crown": Vector2(4.50, 4.50), "ends": LEVEL_WHITE, "strip": CASE, "lamps": Color(0.50, 0.12, 0.012), "seats": SHELL_ORANGE},
}
const LIFT := 0.2                         ## So much higher is the edge above the stairs in the street for a head than the ceiling behind it.
const BETWEEN := 0.25                     ## Half as thick is the wall between two tracks. A train passes 0.3 m beside it, so whoever stands on the tracks then must get through it: RailTunnel.give_way.
const PIERS := 12                         ## So many arches it has (more beside a longer platform),
const PIER := 0.80                        ## half as wide are its piers,
const ARCHES := Vector2(2.30, 1.75)       ## and so high above the rails its arches begin, and rise (m).
const USUAL := {"wall": WHITE, "vault": [Color(0.62, 0.61, 0.56), UnderSkin.PAINT], "mouth": WHITE, "lamps": Color(0.40, 0.40, 0.375), "strip": Vector2(0.10, 0.09), "seats": SHELL_ORANGE,
	"crown": Vector2(SPRING, CROWN), "frame": Color(0.10, 0.10, 0.095, 0.7)}
const METAL := {"wall": PANELS, "ends": WHITE, "slats": true, "frame": GILT}      ## The walls behind panels of sheet metal with green bars and golden frames lit from above, as in some sixty stations from 1952 on: a quick way to hide old tiles.
const CLAD_BROWN := {"wall": PANELS, "ends": WHITE, "slats": true, "frame": GILT, "vault": NORD_BROWN}      ## The same where the vault above has the tiles of the Nord-Sud.
const CLAD_GREEN := {"wall": PANELS, "ends": WHITE, "slats": true, "frame": GILT, "vault": NORD_GREEN}
const PANELS := [Color(0.55, 0.52, 0.41), UnderSkin.SHEETS]
const BLUES := [Color(0.050, 0.135, 0.330), UnderSkin.MOUTON]      ## Only at Saint-Lazare: two shades of blue, and white.
const WHITE := [Color(0.70, 0.695, 0.65), UnderSkin.TILE]
const LEVEL_WHITE := [Color(0.70, 0.695, 0.65), UnderSkin.FLAT]
const CREAM := [Color(0.60, 0.51, 0.33), UnderSkin.FLAT]      ## Tried in 1900, before the white tiles with a bevel: Porte Dauphine has kept them.
const ORANGES := [Color(0.50, 0.135, 0.022), UnderSkin.MOUTON]
const BROWN := [Color(0.090, 0.040, 0.021), UnderSkin.FLAT]
const BLUE := [Color(0.026, 0.080, 0.27), UnderSkin.FLAT]
const RED := [Color(0.31, 0.020, 0.013), UnderSkin.FLAT]
const YELLOW := [Color(0.55, 0.33, 0.02), UnderSkin.FLAT]
const MOSS := [Color(0.030, 0.125, 0.045), UnderSkin.FLAT]
const SLATE := [Color(0.085, 0.130, 0.175), UnderSkin.FLAT]
const OCHRE := [Color(0.38, 0.200, 0.035), UnderSkin.FLAT]
const BLACK := [Color(0.030, 0.030, 0.029), UnderSkin.PAINT]
const GILT := Color(0.42, 0.29, 0.09, 0.8)
const AMBER := [Color(0.50, 0.115, 0.010), UnderSkin.FLAT]
const PEACH := [Color(0.62, 0.36, 0.17), UnderSkin.FLAT]
const SAGE := [Color(0.155, 0.195, 0.155), UnderSkin.FLAT]
const BORDEAUX := [Color(0.14, 0.013, 0.021), UnderSkin.FLAT]
const VIOLET := [Color(0.105, 0.035, 0.150), UnderSkin.FLAT]
const PINK := [Color(0.38, 0.030, 0.125), UnderSkin.FLAT]
const STONE_SLABS := [Color(0.44, 0.365, 0.255), UnderSkin.SLABS]      ## Of Burgundy: only at the Louvre.
const OLIVE := [Color(0.150, 0.140, 0.028), UnderSkin.FLAT]
const BEIGE := [Color(0.52, 0.43, 0.29), UnderSkin.UPRIGHT]
const HONEY := Color(0.33, 0.155, 0.035, 0.5)                ## Those that the CMP baked between the wars, with plants on them,
const CREAM_UPRIGHT := [Color(0.60, 0.56, 0.44), UnderSkin.UPRIGHT]
const BROWN_TILES := Color(0.23, 0.068, 0.015, 0.5)
const GREEN_TILES := Color(0.080, 0.120, 0.033, 0.5)
const NORD_BROWN := [BROWN_TILES, UnderSkin.NORD]
const NORD_GREEN := [GREEN_TILES, UnderSkin.NORD]
const PALE := Color(0.62, 0.615, 0.58, 0.35)                 ## Frames of white ceramic.
const ORANGE := Color(0.52, 0.125, 0.014)
const SHELL_RED := Color(0.27, 0.010, 0.008)
const SHELL_ORANGE := Color(0.52, 0.115, 0.010)
const SHELL_BLUE := Color(0.018, 0.060, 0.24)
const SHELL_YELLOW := Color(0.55, 0.33, 0.02)
const SHELL_GREEN := Color(0.030, 0.125, 0.045)
const BAND := Vector2(0.24, 0.10)
const CASE := Vector2(0.15, 0.20)
const ARCH := 0.20                        ## So high rise the arches of brick between two beams of such a ceiling,
const BEAM := 0.34                        ## which are so high (m).
const LEDGE := Vector2(0.42, 0.33)        ## How deep and how high it is.
const POINTED := 2.6                      ## So long before the end of a platform begins what one slides along (m).

const TILES := Color(0.70, 0.695, 0.65)
const CEILING := Color(0.52, 0.51, 0.46)
const EDGE_TINT := Color(0.40, 0.39, 0.35)
const BALLAST := Color(0.115, 0.100, 0.085)
const FRONT := Color(0.085, 0.080, 0.074)
const GREEN := Color(0.055, 0.105, 0.075, 0.6)
const OAK := Color(0.10, 0.055, 0.03, 0.6)
const STEEL := Color(0.33, 0.335, 0.33, 0.7)
const IRON := Color(0.060, 0.066, 0.066, 0.6)
const RAIL := Color(0.075, 0.030, 0.018, 0.6)

static var _layouts := {}                 ## Station number -> Layout, for each line by its name.


class Room:
	var title := ""
	var middle := Vector3.ZERO            ## Of its floor.
	var ahead := Vector3.RIGHT            ## From its NEAR end to its FAR end,
	var left := Vector3.FORWARD           ## to the left of the line,
	var half := Vector2.ZERO              ## and half of its length and of its width.
	var holes := [[], [], [], []]         ## In each wall, for UnderSkin.pierced: they count from its right end as one stands inside before it (FAR, NEAR), or from the NEAR end (LEFT, RIGHT).
	var gates := false
	var high := HIGH

	func at(x: float, y: float, z: float) -> Vector3:
		return middle + ahead * x + left * z + Vector3.UP * y

	func has(p: Vector3, more := 0.0) -> bool:
		var d := p - middle
		return absf(d.dot(ahead)) < half.x + more and absf(d.dot(left)) < half.y + more and d.y > -1.2 and d.y < high - 0.2


## A corridor or a flight of stairs.
class Way:
	var from := []
	var to := []
	var half := 1.5
	var path := PackedVector3Array()      ## The middle of its floor. What is steep in it is stairs.
	var corners := PackedFloat32Array()   ## How far from each point of it the walls meet, at a bend.
	var first := Vector3.LEFT             ## Along the wall that it begins in,
	var last := Vector3.LEFT              ## and the one that it ends in.
	var street := -1                      ## The stairs in the sidewalk that it leads to (RailLine.doors).
	var of: Layout                        ## Only if it leads to the station of another line (`to` is then ["line", room, wall, where along it]): whose it is,
	var other: Layout                     ## and where it leads.


class Layout:
	var line: RailLine
	var station := 0
	var title := ""
	var way := 1.0
	var beside := -1                      ## To these stairs (in the order of `doors`) people walk along the railing.
	var middle := Vector3.ZERO
	var rooms := {}
	var ways: Array[Way] = []
	var ties: Array[Way] = []             ## Those of other lines that end in here (`join`),
	var linked: Array[Layout] = []        ## and the stations that one gets to on foot from this one, whichever line the corridor belongs to.
	var doors: Array[RailLine.Door] = []  ## The stairs in the sidewalks that are open.
	var box := AABB()

	## The station whose stairs one takes from the street: this one, or that of another line where the city has none left for it (Opéra on line 8).
	func host() -> Layout:
		if doors.is_empty():
			for one in linked:
				if not one.doors.is_empty():
					return one
		return self

	## Those that one sees from here through the hall of a linked one: three lines meet at République and at the Nation.
	func beyond() -> Array[Layout]:
		var out: Array[Layout] = []
		for one in linked:
			for other in one.linked:
				if other != self and other not in linked and other not in out:
					out.append(other)
		return out

	## Whether somebody is in one of the rooms or corridors, not on the platforms.
	func holds(p: Vector3, more := 0.4) -> bool:
		if not box.grow(more + 1.0).has_point(p):
			return false
		for r: Room in rooms.values():
			if r.has(p, more):
				return true
		for w in ways:
			for k in w.path.size() - 1:
				var a := w.path[k]
				var on := Geometry3D.get_closest_point_to_segment(p, a, w.path[k + 1])
				if Vector2(p.x - on.x, p.z - on.z).length() < (w.corners[k + 1] if on == w.path[k + 1] else w.half) + more and p.y > on.y - 1.5 and p.y < on.y + 2.4:          # with 3.2 it counted the street above the highest of them
					return true
		return false


static func has(line: RailLine, station: int) -> bool:
	return _layouts.has(line.name) and _layouts[line.name].has(station)


static func layout(line: RailLine, station: int) -> Layout:
	return _layouts[line.name][station]


static func all(line: RailLine) -> Array:
	return _layouts[line.name].values() if _layouts.has(line.name) else []


## Opens the stations of all lines that have a plan. When the map is opened.
static func open_all(lines: Array[RailLine]) -> void:
	# Those of the map before hold each other.
	for those: Dictionary in _layouts.values():
		for out: Layout in those.values():
			out.ties.clear()
			out.linked.clear()
			for w in out.ways:
				w.of = null
				w.other = null
	_layouts.clear()
	for line in lines:
		_open(line)
	for line in lines:
		for out: Layout in all(line):
			for w in out.ways:
				if w.to[0] == "line":
					_join(out, w, lines)


static func _open(line: RailLine) -> void:
	_layouts[line.name] = {}
	var at := 0
	var room := 0
	while at < line.plans.size():
		var out := Layout.new()
		out.line = line
		out.station = int(line.plans[at])
		out.title = line.stations[out.station]
		out.way = line.plans[at + 1]
		out.beside = int(line.plans[at + 2])
		out.middle = line.at(line.station_at[out.station], 0.0)
		var titles := line.rooms.slice(room, room + int(line.plans[at + 3]))
		room += titles.size()
		at = _lay_out(out, titles, int(line.plans[at + 4]), line.plans, at + 5)
		if line.station_open[out.station] == 0:
			_layouts[line.name][out.station] = out
			line.station_open[out.station] = 2


## Opens the wall at the end of a corridor to the station of another line.
static func _join(out: Layout, w: Way, lines: Array[RailLine]) -> void:
	for there: Layout in all(lines[w.to[1]]):
		if there.box.has_point(w.path[-1]):
			w.to = ["line", there.rooms.keys()[w.to[2]], w.to[3], w.to[4]]
			w.of = out
			w.other = there
			_pierce(there.rooms[w.to[1]], w.to[2], w.path[-1], w.path[-1] - w.path[-2], w.half)
			there.ties.append(w)
			if not out.linked.has(there):
				out.linked.append(there)
				there.linked.append(out)
			return
	push_error("The corridor from %s leads nowhere" % out.title)


static func look_of(line: RailLine, station: int) -> Dictionary:
	var out := USUAL.duplicate()
	var title := line.stations[station]
	out.merge(LOOKS.get(line.name + " " + title, LOOKS.get(title, {})), true)
	if out.has("beams"):
		out["crown"] = Vector2(out["beams"], out["beams"])
	if not out.has("ends"):
		out["ends"] = out["wall"]
	if not out.has("front"):
		out["front"] = out["ends"]
	return out


static func pen(line: RailLine, station: int, shift: Vector3) -> RailPen:
	return RailPen.new(line, line.station_at[station], layout(line, station).way, shift)


# --- Where everything lies -----------------------------------------------------------------------

## Reads the rooms and `ways` corridors of a station from the numbers `d`, beginning at `at` (Plan.row in stations.py). Returns where the next one begins.
static func _lay_out(out: Layout, titles: PackedStringArray, ways: int, d: PackedFloat32Array, at: int) -> int:
	for title in titles:
		var r := Room.new()
		r.title = title
		r.gates = title == "hall"
		r.middle = Vector3(d[at], d[at + 1], d[at + 2])
		r.ahead = Vector3(d[at + 3], 0.0, d[at + 4])
		r.left = Vector3(r.ahead.z, 0.0, -r.ahead.x) * out.way
		r.half = Vector2(d[at + 5], d[at + 6])
		r.high = d[at + 7]
		out.rooms[title] = r
		at += 8
	for n in ways:
		var w := Way.new()
		for k in 2:
			var end: Array = []
			match int(d[at]):
				STREET:
					var door := out.line.doors[int(d[at + 1])]
					end = ["street", out.doors.size()]
					w.street = out.doors.size()
					out.doors.append(door)
				PLATFORM:
					end = ["platform", d[at + 1]] if d[at + 2] == 0.0 else ["platform", d[at + 1], d[at + 2]]
				LINE:
					var where := int(d[at + 1])      # line, room, wall
					end = ["line", where / 100, where / 10 % 10, where % 10, d[at + 2]]
				_:
					end = [titles[int(d[at])], int(d[at + 1]), d[at + 2]]
			if k == 0:
				w.from = end
			else:
				w.to = end
			at += 3
		w.half = d[at]
		w.first = Vector3(d[at + 1], 0.0, d[at + 2])
		w.last = Vector3(d[at + 3], 0.0, d[at + 4])
		at += 6
		for k in int(d[at - 1]):
			w.path.append(Vector3(d[at], d[at + 1], d[at + 2]))
			at += 3
		for k in w.path.size():
			var bend := 0.0
			if k > 0 and k < w.path.size() - 1:
				bend = absf(wrapf(_heading(w.path[k], w.path[k + 1]) - _heading(w.path[k - 1], w.path[k]), -PI, PI))
			w.corners.append(w.half / maxf(cos(bend * 0.5), 0.35))
		if out.rooms.has(w.from[0]):
			_pierce(out.rooms[w.from[0]], w.from[1], w.path[0], w.path[1] - w.path[0], w.half)
		if out.rooms.has(w.to[0]):
			_pierce(out.rooms[w.to[0]], w.to[1], w.path[-1], w.path[-1] - w.path[-2], w.half)
		out.ways.append(w)
	out.box = AABB(out.middle, Vector3.ZERO)
	for w in out.ways:
		for q in w.path:
			out.box = out.box.expand(q)
	for r: Room in out.rooms.values():
		for x: float in [-1.0, 1.0]:
			for z: float in [-1.0, 1.0]:
				out.box = out.box.expand(r.at(x * r.half.x, 0.0, z * r.half.y))
	out.box = out.box.grow(3.0)
	return at


static func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(b.x - a.x, b.z - a.z).length()


static func _heading(a: Vector3, b: Vector3) -> float:
	return atan2(b.x - a.x, b.z - a.z)


static func _pierce(r: Room, wall: int, at: Vector3, way: Vector3, half: float) -> void:
	var along := r.left if wall == FAR or wall == NEAR else r.ahead
	var normal := r.ahead if wall == FAR or wall == NEAR else r.left
	var d := (at - r.middle).dot(along)
	way.y = 0.0
	var lean := absf(way.normalized().dot(normal))
	(r.holes[wall] as Array).append([d + (r.half.y if wall == FAR or wall == NEAR else r.half.x), half / maxf(lean, 0.35), 0.0, half, 0.0])


## How high the vault of a station is above the rails. `crown`: of its walls and of its middle.
static func vault_at(z: float, crown := Vector2(SPRING, CROWN)) -> float:
	return crown.x + (crown.y - crown.x) * sqrt(maxf(1.0 - z * z / (INSIDE * INSIDE), 0.0))


static func crown_of(line: RailLine, station: int) -> Vector2:
	return look_of(line, station)["crown"]


## The foot of the Tour Montparnasse reaches 6 m down into the station below it. Lifts whatever of a famous building lies in the vault of a station out of it: `d` is what its file holds.
static func clear(line: RailLine, d: Dictionary) -> void:
	var v: PackedVector3Array = d["v"]
	var origin: Vector3 = d["origin"][0]
	for out: Layout in all(line):
		if v.is_empty() or Vector2(origin.x - out.middle.x, origin.z - out.middle.z).length() > 150.0:
			continue
		var limit := out.middle.y + CROWN + 0.2
		var index: PackedInt32Array = d["i"]
		var p := pen(line, out.station, -origin)
		var a := p.at(-line.half, 0.0, 0.0)
		var b := p.at(line.half, 0.0, 0.0)
		var way := Vector2(b.x - a.x, b.z - a.z).normalized()
		for k in range(0, index.size(), 3):
			if minf(v[index[k]].y, minf(v[index[k + 1]].y, v[index[k + 2]].y)) + origin.y > limit - 0.2:
				continue
			# Along the station and across, roughly: it hardly bends.
			var low := Vector2.INF
			var high := -Vector2.INF
			for j in 3:
				var q := Vector2(v[index[k + j]].x - a.x, v[index[k + j]].z - a.z)
				var on := Vector2(q.dot(way), q.dot(Vector2(-way.y, way.x)))
				low = low.min(on)
				high = high.max(on)
			if high.x > 0.0 and low.x < 2.0 * line.half and high.y > -INSIDE - 1.0 and low.y < INSIDE + 1.0:
				for j in v.size():
					v[j].y = maxf(v[j].y, limit - origin.y)
				d["v"] = v
				break


# --- On foot -------------------------------------------------------------------------------------

## From the street to the end of a platform (`side`: 1 on the left of the line), in the city. The first point lies before the stairs in the sidewalk.
static func way_up(line: RailLine, station: int, side: float, stairs := 0) -> PackedVector3Array:
	var out := layout(line, station)
	var host := out.host()
	var door := host.doors[stairs]
	var path := PackedVector3Array([door.top - door.down * 1.6, door.top + door.down * 0.25, door.foot() - door.down * 1.6])
	for w in host.ways:
		if w.street == stairs:
			path.append_array(_search(host, w, 0, out, side, {}))
	path.append(_before_way(out, side))
	return path


## From one platform of a station to one of the station that another line has there (`Layout.linked`).
static func change(from: Layout, side: float, to: Layout, side_there: float) -> PackedVector3Array:
	for w in from.ways:
		if w.to[0] == "platform" and w.to[1] == side:
			var on := _search(from, w, 1, to, side_there, {})
			if not on.is_empty():
				var path := PackedVector3Array([_before_way(from, side)])
				path.append_array(on)
				path.append(_before_way(to, side_there))
				return path
	return PackedVector3Array()


## Where one stands on a platform before the way that leads up from it.
static func _before_way(out: Layout, side: float) -> Vector3:
	var p := pen(out.line, out.station, Vector3.ZERO)
	for w in out.ways:
		if w.to[0] == "platform" and w.to[1] == side and w.to.size() > 2:
			return p.at(w.to[2], LEVEL, side * (INSIDE - 1.1))
	return p.at(p.line.half - 1.0, LEVEL, side * STAIRS_AT)


## From the nearest footpath to where `way_up` begins, without that point, or nothing if there is no footpath near or a roadway lies in between. The heights are left at 0. Main thread only.
static func street(line: RailLine, station: int, stairs := 0, roads: ParisRoads = null) -> PackedVector3Array:
	var out := PackedVector3Array()
	if roads == null:
		roads = City.paris.roads
	var host := layout(line, station).host()
	var door := host.doors[stairs]
	var to := door.top - door.down * 1.6
	var named := "%s %s %d" % [line.name, line.stations[station], stairs]
	var node := roads.walk_node(FOOTPATHS.get(named, to), FOOTPATH)
	if node < 0:
		return out
	var from := Vector3(roads.walk[node].x, 0.0, roads.walk[node].y)
	out.append(from)
	var corner: Variant = CORNERS.get(named)
	if corner != null:
		from = corner
		out.append(from)
	# Around the railing, if the footpath lies beside the stairs or behind them.
	var left := Vector3(door.down.z, 0.0, -door.down.x)
	var off := from - door.top
	if off.dot(door.down) > -0.6:
		var beside := left * signf(off.dot(left) + 0.001) * (door.half + 1.2)
		if absf(off.dot(left)) < door.half + 1.0:
			out.append(door.top + beside + door.down * off.dot(door.down))
		elif host.beside == stairs:
			# Along the railing: a tree stands in the straight way.
			out.append(door.top + beside + door.down * (off.dot(door.down) - 1.0))
		out.append(door.top + beside - door.down * 1.4)
	var path := out.duplicate()
	path.append(to)
	for k in path.size():
		path[k].y = 0.0
	for k in path.size() - 1:
		for l in roads.lanes_near(path[k], 30.0):
			for n in range(roads.lane_at[l], roads.lane_at[l + 1] - 1):
				var a := roads.lane_points[n]
				var b := roads.lane_points[n + 1]
				var near := Geometry2D.get_closest_points_between_segments(Vector2(path[k].x, path[k].z), Vector2(path[k + 1].x, path[k + 1].z), Vector2(a.x, a.z), Vector2(b.x, b.z))
				if near[0].distance_to(near[1]) < 2.2:
					return PackedVector3Array()
	for k in out.size():
		out[k].y = 0.0
	return out


## The ways that begin (0) or end (1) in a room, those of other lines too: [way, 0 or 1].
static func _ways_at(out: Layout, r: Room) -> Array[Array]:
	var those: Array[Array] = []
	for w in out.ways:
		if w.from[0] == r.title:
			those.append([w, 0])
		elif w.to[0] == r.title:
			those.append([w, 1])
	for w in out.ties:
		if w.to[1] == r.title:
			those.append([w, 1])
	return those


## On from an end of a way (0: where it begins) to a platform of `goal`, or nothing if it leads elsewhere.
static func _search(out: Layout, w: Way, end: int, goal: Layout, side: float, used: Dictionary) -> PackedVector3Array:
	used[w] = true
	var path := w.path.duplicate()
	if end == 1:
		path.reverse()
	var to: Array = w.to if end == 0 else w.from
	if to[0] == "platform":
		return path if out == goal and to[1] == side else PackedVector3Array()
	if to[0] == "street":
		return PackedVector3Array()
	var on := w.other if to[0] == "line" else (w.of if w.of != null else out)
	var r: Room = on.rooms[to[1] if to[0] == "line" else to[0]]
	for next in _ways_at(on, r):
		if used.has(next[0]):
			continue
		var rest := _search(on, next[0], next[1], goal, side, used)
		if rest.is_empty():
			continue
		# Not along the wall from one door to the other.
		path.append(path[-1] + (r.middle - path[-1]) * (0.9 / maxf(path[-1].distance_to(r.middle), 0.9)))
		var a := (path[-1] - r.middle).dot(r.ahead)
		var b := (rest[0] - r.middle).dot(r.ahead)
		if r.gates and a * b < 0.0:
			var z := 0.0
			var best := INF
			for g in gaps(r):
				var off := absf(g - (path[-1] - r.middle).dot(r.left)) + absf(g - (rest[0] - r.middle).dot(r.left))
				if off < best:
					best = off
					z = g
			path.append(r.at(signf(a), 0.0, z))
			path.append(r.at(-signf(a), 0.0, z))
		path.append(rest[0] + (r.middle - rest[0]) * (0.9 / maxf(rest[0].distance_to(r.middle), 0.9)))
		path.append_array(rest)
		return path
	used.erase(w)
	return PackedVector3Array()


## Where the boxes stand between which one goes through the gates of a hall (z),
static func posts(r: Room) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var count := maxi(floori(2.0 * r.half.y / 1.24), 2)
	for k in count + 1:
		out.append(lerpf(-r.half.y, r.half.y, float(k) / count))
	return out


## and the gaps between them.
static func gaps(r: Room) -> PackedFloat32Array:
	var those := posts(r)
	var out := PackedFloat32Array()
	for k in those.size() - 1:
		out.append((those[k] + those[k + 1]) * 0.5)
	return out


# --- What a worker thread draws ------------------------------------------------------------------

## The rooms and corridors of a station. `things` gets the shader of the signs. `lights`: where the lamps hang, for the people below them.
static func draw_ways(out: Layout, origin: Vector3, skin: UnderSkin, things: MeshBuilder) -> void:
	for r: Room in out.rooms.values():
		_draw_room(out, r, origin, skin, things)
	for w in out.ways:
		_draw_way(out, w, origin, skin, things)


static func _draw_room(out: Layout, r: Room, origin: Vector3, skin: UnderSkin, things: MeshBuilder) -> void:
	var p := FlatPen.new(r.middle, r.ahead, -origin, out.way)
	var a := r.half.x
	var b := r.half.y
	var tubes := PackedVector2Array()
	for x in _evenly(a, 3.6):
		for z in _evenly(b, 4.2):
			tubes.append(Vector2(x, z))
	skin.lamps.clear()
	for t in tubes:
		skin.lamps.append(p.at(t.x, r.high - 0.3, t.y))
	skin.strong = 1.9
	var c := [p.at(-a, 0.0, -b), p.at(a, 0.0, -b), p.at(a, 0.0, b), p.at(-a, 0.0, b)]
	var up := Vector3.UP * r.high
	skin.both(c[0], c[1], c[2], c[3], Vector3.UP, UnderSkin.FLOOR_TINT, UnderSkin.ASPHALT, UnderSkin._plan(c[0], c[1], c[2], c[3]))
	skin.both(c[0] + up, c[1] + up, c[2] + up, c[3] + up, Vector3.DOWN, CEILING, UnderSkin.PAINT, UnderSkin._plan(c[0], c[1], c[2], c[3]))
	var top := func(_t: float) -> float: return r.high
	skin.pierced(c[1], r.left, 2.0 * b, top, -r.ahead, r.holes[FAR], TILES, UnderSkin.TILE)
	skin.pierced(c[0], r.left, 2.0 * b, top, r.ahead, r.holes[NEAR], TILES, UnderSkin.TILE)
	skin.pierced(c[3], r.ahead, 2.0 * a, top, -r.left, r.holes[LEFT], TILES, UnderSkin.TILE)
	skin.pierced(c[0], r.ahead, 2.0 * a, top, r.left, r.holes[RIGHT], TILES, UnderSkin.TILE)
	# A corridor whose vault is higher than this ceiling ends at a lintel.
	for wall in 4:
		var normal := [r.ahead, -r.ahead, r.left, -r.left][wall] as Vector3
		var along := r.left if wall == FAR or wall == NEAR else r.ahead
		var from := (c[1] if wall == FAR else (c[3] if wall == LEFT else c[0])) as Vector3
		for h: Array in r.holes[wall]:
			if UnderSkin.arch(0.0, h[3]) > r.high:
				for k in 16:
					var u := lerpf(-1.0, 1.0, k / 16.0)
					var w := lerpf(-1.0, 1.0, (k + 1) / 16.0)
					var over := Vector2(UnderSkin.arch(u * h[3], h[3]), UnderSkin.arch(w * h[3], h[3]))
					if maxf(over.x, over.y) > r.high:
						skin._upright(from, along, h[0] + u * h[1], h[0] + w * h[1], Vector2(r.high, r.high), Vector2(maxf(over.x, r.high), maxf(over.y, r.high)), normal, TILES, UnderSkin.TILE)
	var plain := Vector2(RailStation.PLAIN, 0.0)
	# Iron beams carry the street.
	for x in _evenly(a, 1.8):
		p.box(things, 1.0, x - 0.07, x + 0.07, -b, b, r.high - 0.16, r.high, Color(0.34, 0.33, 0.29, 0.55), plain, RailPen.BELOW | RailPen.ENDS)
	for t in tubes:
		RailStation._tube(p, things, t.x, r.high - 0.27, t.y, false)
	if r.gates:
		_draw_gates(out, r, p, skin, things)
	else:
		for wall: int in [NEAR, FAR, LEFT, RIGHT]:
			if _is_free(r, wall, 0.0, 1.9):
				_on_wall(p, r, things, wall, "plan " + out.line.name, 0.0, 1.62, 3.6, 0.226)
				break
	# What lies behind each hole.
	for one in _ways_at(out, r):
		var w: Way = one[0]
		var k: int = one[1]
		var end: Array = [w.from, w.to][k]
		var other: Array = [w.to, w.from][k]
		var wall: int = end[2] if end[0] == "line" else end[1]
		var title := "SORTIE"
		if w.other != null:
			title = "%s change" % (w.other if k == 0 else w.of).line.name
		elif other[0] == "platform":
			title = RailStation._bound_for(pen(out.line, out.station, Vector3.ZERO), other[1])
		elif other[0] != "street" and (r.gates or k == 0):
			title = "ACCÈS AUX QUAIS"
		var to := _way_in(r, wall, w.path[0 if k == 0 else -1])
		var over := minf(UnderSkin.arch(0.0, w.half), r.high)
		if title == "SORTIE":
			_on_wall(p, r, things, wall, title, to, minf(over + 0.17, r.high - 0.14), 0.80, 0.194)
		else:
			var wide := 1.75 if other[0] == "platform" or w.other != null else 1.25
			_on_wall(p, r, things, wall, title, to, minf(over + 0.20, r.high - 0.18), wide, 0.30 if wide < 1.5 else 0.32)


## Where along a wall of a room a place is, from its middle.
static func _way_in(r: Room, wall: int, at: Vector3) -> float:
	return (at - r.middle).dot(r.left if wall == FAR or wall == NEAR else r.ahead)


## Whether a piece of a wall has no opening in it, `half` metres to each side.
static func _is_free(r: Room, wall: int, at: float, half: float) -> bool:
	var long := r.half.y if wall == FAR or wall == NEAR else r.half.x
	for h: Array in r.holes[wall]:
		if absf(h[0] - long - at) < h[1] + half:
			return false
	return absf(at) + half < long


static func _on_wall(p: FlatPen, r: Room, things: MeshBuilder, wall: int, title: String, to: float, y: float, wide: float, high: float) -> void:
	match wall:
		FAR:
			p.sign_at(things, title, r.half.x - 0.03, y, to, wide, high, Vector2(-1.0, 0.0), 0.9, RailStation.SIGN)
		NEAR:
			p.sign_at(things, title, -r.half.x + 0.03, y, to, wide, high, Vector2(1.0, 0.0), 0.9, RailStation.SIGN)
		LEFT:
			p.sign_at(things, title, to, y, r.half.y - 0.03, wide, high, Vector2(0.0, -1.0), 0.9, RailStation.SIGN)
		RIGHT:
			p.sign_at(things, title, to, y, -r.half.y + 0.03, wide, high, Vector2(0.0, 1.0), 0.9, RailStation.SIGN)


## Evenly spread over 2 * half, about `apart` from one to the next.
static func _evenly(half: float, apart: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var count := maxi(roundi(2.0 * half / apart), 1)
	for k in count:
		out.append(-half + 2.0 * half * (k + 0.5) / count)
	return out


static func _draw_gates(out: Layout, r: Room, p: FlatPen, skin: UnderSkin, things: MeshBuilder) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var b := r.half.y
	var solid := MeshBuilder.new()
	var those := posts(r)
	for k in those.size():
		var z := those[k]
		var end := k == 0 or k == those.size() - 1
		if not end:
			p.box(things, 1.0, -0.62, 0.62, z - 0.11, z + 0.11, 0.0, 0.98, STEEL, plain, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
			p.box(things, 1.0, -0.63, 0.63, z - 0.12, z + 0.12, 0.80, 0.88, Color(0.42, 0.18, 0.02, 0.7), plain, RailPen.SIDES | RailPen.ENDS)
			p.box(things, 1.0, 0.40, 0.52, z - 0.05, z + 0.05, 0.98, 1.03, Color(0.42, 0.18, 0.02, 0.7), plain, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
			p.pointed(solid, 0.0, z, 0.64, 0.12, false, 0.0, 1.5, STEEL, plain)
	# The ticket office, on the street's side of the gates: against a side wall that has no door near it, or against the one at the end. `has_office` in stations.py leaves room for one or the other.
	var office := p
	var side := 0.0
	var from := 1.5
	var to := r.half.x - 0.5
	var deep := b - 1.75
	var best := -INF
	for s: float in [-1.0, 1.0]:
		var wall := LEFT if s > 0.0 else RIGHT
		if _is_free(r, wall, (from + to) * 0.5, (to - from) * 0.5):
			var off := 0.0
			for h: Array in r.holes[FAR]:
				off = maxf(off, s * (h[0] - b) + h[1])
			if -off > best and off < b - OFFICE:
				best = -off
				side = s
	if side == 0.0:
		# Drawn along the wall at the end: x is the way to the left there.
		office = FlatPen.new(r.middle, r.left, p.shift, -out.way)
		side = 1.0
		from = -2.3
		to = 2.3
		deep = r.half.x - 1.75
	var back := deep + 1.75
	office.box(things, side, from, to, deep, back, 0.0, 1.02, GREEN, plain, RailPen.SIDES | RailPen.ENDS)
	office.box(things, side, from, to, deep, back, 1.95, minf(2.40, r.high - 0.02), GREEN, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	office.box(things, side, from, to, deep + 0.05, back, 1.02, 1.95, Color(0.05, 0.058, 0.055, 0.9), plain, RailPen.SIDES | RailPen.ENDS)
	office.box(things, side, from - 0.02, to + 0.02, deep - 0.22, deep + 0.02, 0.98, 1.03, OAK, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	for q: float in [0.27, 0.73]:
		var x := lerpf(from, to, q)
		for e: float in [-0.62, 0.62]:
			office.box(things, side, x + e - 0.03, x + e + 0.03, deep + 0.02, deep + 0.07, 1.02, 1.95, GREEN, plain, RailPen.SIDES | RailPen.ENDS)
		office.quad(things, Vector3(x - 0.55, 1.10, side * (deep + 0.04)), Vector3(x + 0.55, 1.10, side * (deep + 0.04)), Vector3(x + 0.55, 1.86, side * (deep + 0.04)), Vector3(x - 0.55, 1.86, side * (deep + 0.04)),
			Vector3(0.0, 0.0, -side), Color(0.34, 0.33, 0.24, 1.0), plain)
		# The ticket machine behind the pane.
		office.box(things, side, x - 0.16, x + 0.16, deep + 0.030, deep + 0.036, 1.10, 1.42, Color(0.10, 0.10, 0.10, 0.8), plain, RailPen.NEAR)
	office.sign_at(things, "GUICHET", (from + to) * 0.5, 2.175, side * (deep - 0.012), 1.3, 0.315, Vector2(0.0, -side), 0.9, RailStation.SIGN)
	office.box(solid, side, from, to, deep - 0.1, back, 0.0, r.high, GREEN, plain, RailPen.SIDES | RailPen.ENDS)
	solid.add_to_hits(skin.hits)
	# The plan of the line hangs on a wall across from the office, and posters where there is room.
	var plan := false
	for wall: int in [RIGHT, LEFT]:
		var s := 1.0 if wall == LEFT else -1.0
		if not plan and (office != p or s != side) and _is_free(r, wall, r.half.x * 0.5, 1.9):
			_on_wall(p, r, things, wall, "plan " + out.line.name, r.half.x * 0.5, 1.62, 3.6, 0.226)
			plan = true
		if _is_free(r, wall, -r.half.x * 0.5, 1.3):
			_poster(p, things, -r.half.x * 0.5, s * b, 2.4, (hash(out.title) + int(s)) % StationSigns.POSTERS, 1.36)


## On a wall along x: in a frame.
static func _poster(p: RailPen, things: MeshBuilder, x: float, z: float, wide: float, which: int, y: float) -> void:
	var side := signf(z)
	var high := wide * 0.7027
	p.box(things, side, x - wide * 0.5 - 0.06, x + wide * 0.5 + 0.06, absf(z) - 0.035, absf(z), y - high * 0.5 - 0.06, y + high * 0.5 + 0.06, Color(0.10, 0.10, 0.095, 0.7), Vector2(RailStation.PLAIN, 0.0),
		RailPen.TOP | RailPen.BELOW | RailPen.ENDS | RailPen.NEAR)
	p.sign_at(things, "poster_%d" % posmod(which, StationSigns.POSTERS), x, y, side * (absf(z) - 0.040), wide, high, Vector2(0.0, -side), 0.85, RailStation.PAPER)


static func _draw_way(out: Layout, w: Way, origin: Vector3, skin: UnderSkin, things: MeshBuilder) -> void:
	var path := PackedVector3Array()
	for q in w.path:
		path.append(q - origin)
	if w.to[0] == "platform":
		# A little through the wall there: the plan knows the place to some millimetres only, and one saw the gap (Exelmans).
		path[-1] += (path[-1] - path[-2]).normalized() * 0.005
	var far := 0.0
	var poster := out.ways.find(w) * 2 + hash(out.title) % 8
	skin.lamps.clear()
	skin.strong = 2.5
	var top := UnderSkin.arch(0.0, w.half)
	for k in path.size() - 1:
		var long := _flat(path[k], path[k + 1])
		if long < 1.6:
			continue
		var along := path[k + 1] - path[k]
		var tilt := along.y / long
		var p := FlatPen.new(path[k], along, Vector3.ZERO)
		var count := maxi(roundi(long / LAMPS), 1)
		for j in count:
			var x := long * (j + 0.5) / count
			skin.lamps.append(p.at(x, tilt * x + top - 0.25, 0.0))
			if absf(tilt) < 0.1:
				RailStation._tube(p, things, x, tilt * x + top - 0.17, 0.0, false)
			else:
				_slanted_tube(p, things, x, tilt, top - 0.17)
		if absf(tilt) > 0.1:
			# Handrails.
			for side: float in [-1.0, 1.0]:
				var z := side * (w.half - 0.08)
				p.slant(things, 1.0, -0.1, long + 0.1, z - 0.022, z + 0.022, 0.86 - tilt * 0.1, 0.90 - tilt * 0.1, tilt * long + 0.86 + tilt * 0.1, tilt * long + 0.90 + tilt * 0.1, RAIL, Vector2(RailStation.PLAIN, 0.0),
					RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
				for j in range(0, ceili(long / 1.6)):
					var x := minf(0.4 + j * 1.6, long)
					p.box(things, side, x - 0.012, x + 0.012, w.half - 0.09, w.half, tilt * x + 0.83, tilt * x + 0.86, IRON, Vector2(RailStation.PLAIN, 0.0), RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
		elif long > 6.0:
			var those := floori((long - 1.5) / POSTERS)
			for j in those:
				var x := long * (j + 0.5) / those
				_poster(p, things, x, (1.0 if j % 2 == 0 else -1.0) * w.half, 1.62, poster, 1.14)
				poster += 3
		far += long
	var look := look_of(out.line, out.station)
	var finish: Array = look["mouth"] if w.to[0] == "platform" else WHITE
	skin.risers = look.get("cream", UnderSkin.STEP_TINT * 0.62)
	skin.corridor(path, w.half, w.first, w.last, finish[0], finish[1])
	skin.risers = UnderSkin.STEP_TINT * 0.62
	if w.street >= 0:
		# The back of the wall at the foot of the stairs, around its opening.
		var d := out.doors[w.street]
		var low := path[0]
		# Where the corridor comes at a slant, its mouth is wider than itself (UnderSkin.corridor). Without that a strip of up to 0.2 m beside the gate was open, at the République for one.
		var ahead := Vector3(path[1].x - low.x, 0.0, path[1].z - low.z).normalized()
		var wider := 1.0 / maxf(absf(w.first.dot(Vector3(ahead.z, 0.0, -ahead.x))), 0.35)
		for side: float in [-1.0, 1.0]:
			_beside_gate(skin, low, w.first * side, d, w.half, wider)
		_beside_gate(skin, low, Vector3.ZERO, d, w.half, wider)


static func _slanted_tube(p: RailPen, things: MeshBuilder, x: float, tilt: float, y: float) -> void:
	p.slant(things, 1.0, x - 0.66, x + 0.66, -0.07, 0.07, tilt * (x - 0.66) + y, tilt * (x - 0.66) + y + 0.07, tilt * (x + 0.66) + y, tilt * (x + 0.66) + y + 0.07, Color(0.45, 0.45, 0.42, 0.6), Vector2(RailStation.PLAIN, 0.0),
		RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	p.slant(things, 1.0, x - 0.62, x + 0.62, -0.06, 0.06, tilt * (x - 0.62) + y - 0.03, tilt * (x - 0.62) + y, tilt * (x + 0.62) + y - 0.03, tilt * (x + 0.62) + y, Color.WHITE, Vector2(RailStation.GLOW, 0.0),
		RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)


## `along`: to one side of the opening, or ZERO for what is above it. `wider`: so many times as wide as the corridor is its mouth.
static func _beside_gate(skin: UnderSkin, foot: Vector3, along: Vector3, d: RailLine.Door, half: float, wider: float) -> void:
	var hint := d.down
	var cuts := PackedFloat32Array()
	var from := d.gate if along != Vector3.ZERO else -d.gate
	# A little into the walls and the vault, which has corners: with its edge on the true curve there were slits above each gate.
	const INTO := 0.05
	var to := half * wider + INTO if along != Vector3.ZERO else d.gate
	var way := along if along != Vector3.ZERO else Vector3(d.down.z, 0.0, -d.down.x)
	for k in 7:
		cuts.append(lerpf(from, to, k / 6.0))
	for k in 6:
		var a := cuts[k]
		var b := cuts[k + 1]
		var low := 0.0 if along != Vector3.ZERO else GATE_HIGH
		var ya := maxf(UnderSkin.arch(clampf(a / wider, -half, half), half) + INTO, low)
		var yb := maxf(UnderSkin.arch(clampf(b / wider, -half, half), half) + INTO, low)
		skin.both(foot + way * a + Vector3.UP * low, foot + way * b + Vector3.UP * low, foot + way * b + Vector3.UP * yb, foot + way * a + Vector3.UP * ya, hint, TILES, UnderSkin.TILE,
			PackedVector2Array([Vector2(a, low), Vector2(b, low), Vector2(b, yb), Vector2(a, ya)]))


## The vault of a station with its platforms, tracks and end walls. `tube`: what the tunnels at both ends look like in cross-section.
static func draw_platforms(line: RailLine, station: int, origin: Vector3, skin: UnderSkin, things: MeshBuilder) -> void:
	var title := line.stations[station]
	var out := layout(line, station) if has(line, station) else null
	var way := out.way if out != null else 1.0
	var p := RailPen.new(line, line.station_at[station], way, -origin)
	var look := look_of(line, station)
	skin.lamps.clear()
	for k in line.bays * 2:
		for side: float in in_use(line, station):
			skin.lamps.append(p.at(-line.half + (k + 0.5) * RailStation.BAY * 0.5, STRIP.y - 0.05, side * STRIP.x))
	skin.strong = 1.75
	skin.bars = look.get("bars", 0.0)
	var crown: Vector2 = look["crown"]
	var shape := PackedVector2Array([Vector2(INSIDE, LEVEL + UnderSkin.PLINTH), Vector2(INSIDE, crown.x)])
	var looks := PackedVector2Array([Vector2(-1.0, 0.0), Vector2(-1.0, 0.0)])
	for k in range(1, VAULT + 1):
		var angle := PI * k / VAULT
		shape.append(Vector2(INSIDE * cos(angle), crown.x + (crown.y - crown.x) * sin(angle)))
		looks.append(-Vector2(cos(angle) * (crown.y - crown.x), sin(angle) * INSIDE).normalized())
	shape.append(Vector2(-INSIDE, LEVEL + UnderSkin.PLINTH))
	looks.append(Vector2(1.0, 0.0))
	var steps := line.bays * 2
	# The walls, the vault, and each strip of the platforms.
	var left_out := [_side_doors(p, out, 1.0, steps, look, skin, things), _side_doors(p, out, -1.0, steps, look, skin, things)]
	_wall(p, skin, steps, shape.slice(0, 2), looks.slice(0, 2), look, left_out[0])
	if look.has("beams"):
		_ceiling(p, skin, steps, look, things)
	else:
		_sweep(p, skin, steps, shape.slice(1, VAULT + 2), looks.slice(1, VAULT + 2), look["vault"][0], look["vault"][1])
	_wall(p, skin, steps, shape.slice(VAULT + 1), looks.slice(VAULT + 1), look, left_out[1])
	var up := PackedVector2Array([Vector2(0.0, 1.0), Vector2(0.0, 1.0)])
	for side: float in [-1.0, 1.0]:
		var towards := PackedVector2Array([Vector2(-side, 0.0), Vector2(-side, 0.0)])
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * INSIDE, LEVEL), Vector2(side * INSIDE, LEVEL + UnderSkin.PLINTH)]), towards, look.get("nord", UnderSkin.PLINTH_TINT), UnderSkin.PLAIN, left_out[0 if side > 0.0 else 1])
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * (EDGE + 0.42), LEVEL), Vector2(side * 5.4, LEVEL), Vector2(side * INSIDE, LEVEL)]), PackedVector2Array([up[0], up[0], up[0]]), UnderSkin.FLOOR_TINT, UnderSkin.ASPHALT)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * EDGE, LEVEL), Vector2(side * (EDGE + 0.42), LEVEL)]), up, EDGE_TINT, UnderSkin.ASPHALT)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * EDGE, LEVEL - 0.20), Vector2(side * EDGE, LEVEL)]), towards, look.get("cream", EDGE_TINT), UnderSkin.PLAIN)
		if look.has("ledge"):
			var wood: Array = look["ledge"]
			var gone: PackedInt32Array = left_out[0 if side > 0.0 else 1]
			_sweep(p, skin, steps, PackedVector2Array([Vector2(side * INSIDE, LEVEL + LEDGE.y), Vector2(side * (INSIDE - LEDGE.x), LEVEL + LEDGE.y)]), up, wood[0], wood[1], gone)
			_sweep(p, skin, steps, PackedVector2Array([Vector2(side * (INSIDE - LEDGE.x), LEVEL + LEDGE.y), Vector2(side * (INSIDE - LEDGE.x), LEVEL)]), towards, wood[0], wood[1], gone)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * (EDGE + 0.10), RailBed.TOP), Vector2(side * (EDGE + 0.10), LEVEL - 0.20)]), towards, FRONT, UnderSkin.PLAIN)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * EDGE, LEVEL - 0.20), Vector2(side * (EDGE + 0.10), LEVEL - 0.20)]), PackedVector2Array([-up[0], -up[0]]), FRONT, UnderSkin.PLAIN)
		# Its ends stick out from the wall of the tunnel by the width of a hand or two, and stopped a car dead that came a little too wide around the bend (Place d'Italie). For the physics they are pointed: one slides along.
		for end: float in [-1.0, 1.0]:
			var at := end * line.half
			var tip := at + end * POINTED
			skin.wall(p.at(tip, RailBed.TOP, side * RailCut.HALF), p.at(at, RailBed.TOP, side * EDGE), p.at(at, LEVEL, side * EDGE), p.at(tip, LEVEL, side * RailCut.HALF), p.at(at, 0.0, -side) - p.at(at, 0.0, side))
	_sweep(p, skin, steps, PackedVector2Array([Vector2(EDGE + 0.1, RailBed.TOP), Vector2(0.0, RailBed.TOP), Vector2(-EDGE - 0.1, RailBed.TOP)]), PackedVector2Array([up[0], up[0], up[0]]), BALLAST, UnderSkin.STONES)
	for bar in line.bars:
		_beam(p, skin, bar[0], bar[1], bar[2], bar[3], Color(0.10, 0.07, 0.055) if bar[4] > 0.0 else RailBed.STEEL)
	_draw_ends(p, out, look, skin, things)
	for k in line.bays:
		for side: float in in_use(line, station):
			_furnish(p, k, side, title, look, _is_door(out, k, side), things)


## The sides of a station where trains stop: 1 on the left of the line, -1 on its right.
static func in_use(line: RailLine, station: int) -> Array[float]:
	var out: Array[float] = []
	for side: float in [-1.0, 1.0]:
		if line.serves(RailStation.direction_at(line, side), station):
			out.append(side)
	return out


## The wall between the two tracks. Returns what of it is solid, for it stands by itself.
static func draw_between(line: RailLine, station: int, origin: Vector3, skin: UnderSkin) -> PackedVector3Array:
	var look := look_of(line, station)
	if not look.has("between"):
		return PackedVector3Array()
	const ROUND := 12
	var before := skin.hits.size()
	var p := RailPen.new(line, line.station_at[station], 1.0, -origin)
	var tint: Color = look["wall"][0]
	var part: int = look["wall"][1]
	var top := vault_at(BETWEEN, look["crown"]) + 0.02
	var piers := roundi(PIERS * line.half / RailStation.LONG)
	var one := 2.0 * line.half / piers
	var half := one * 0.5 - PIER
	var square: Vector2 = look["between"] if look["between"] is Vector2 else Vector2.ZERO
	for k in piers:
		var m := -line.half + (k + 0.5) * one
		# How far along, and how high the wall begins there.
		var line_ := PackedVector2Array([Vector2(m - one * 0.5, RailBed.TOP), Vector2(m - half, RailBed.TOP)])
		for j in ROUND + 1:
			if square == Vector2.ZERO:
				line_.append(Vector2(m - half * cos(PI * j / ROUND), ARCHES.x + ARCHES.y * sin(PI * j / ROUND)))
			else:
				var first := j <= ROUND / 2
				var turn := PI * (float(j) / ROUND if first else 0.5 + 0.5 * (j - ROUND / 2 - 1) / (ROUND / 2 - 1.0))
				line_.append(Vector2(m + (half - square.y) * (-1.0 if first else 1.0) - square.y * cos(turn), square.x + square.y * (sin(turn) - 1.0)))
		line_.append(Vector2(m + half, RailBed.TOP))
		line_.append(Vector2(m + one * 0.5, RailBed.TOP))
		for j in line_.size() - 1:
			var a := line_[j]
			var b := line_[j + 1]
			var ahead := p.at(m + 1.0, 0.0, 0.0) - p.at(m - 1.0, 0.0, 0.0)
			if b.x - a.x > 0.001:
				for side: float in [-1.0, 1.0]:
					var z := side * BETWEEN
					skin.both(p.at(a.x, a.y, z), p.at(b.x, b.y, z), p.at(b.x, top, z), p.at(a.x, top, z), p.at(m, 0.0, side) - p.at(m, 0.0, 0.0), tint, part,
						PackedVector2Array([Vector2(a.x + line.half, a.y), Vector2(b.x + line.half, b.y), Vector2(b.x + line.half, top), Vector2(a.x + line.half, top)]))
			if j > 0 and j < line_.size() - 2:
				# The inner side of the arch looks into it.
				var into := ahead.normalized() * (m - (a.x + b.x) * 0.5) + Vector3.UP * (RailBed.TOP - (a.y + b.y) * 0.5 if j > 1 and j < line_.size() - 3 else 0.0)
				var on := a.distance_to(b)
				skin.both(p.at(a.x, a.y, -BETWEEN), p.at(b.x, b.y, -BETWEEN), p.at(b.x, b.y, BETWEEN), p.at(a.x, a.y, BETWEEN), into, tint, UnderSkin.PLAIN,
					PackedVector2Array([Vector2(0.0, 0.0), Vector2(on, 0.0), Vector2(on, 2.0 * BETWEEN), Vector2(0.0, 2.0 * BETWEEN)]))
	# Where it ends, towards the tunnels.
	for end: float in [-1.0, 1.0]:
		var foot := RailBed.TOP
		skin.both(p.at(end * line.half, foot, -BETWEEN), p.at(end * line.half, foot, BETWEEN), p.at(end * line.half, top, BETWEEN), p.at(end * line.half, top, -BETWEEN), p.at(end * (line.half + 1.0), 0.0, 0.0) - p.at(end * line.half, 0.0, 0.0), tint, part,
			PackedVector2Array([Vector2(0.0, foot), Vector2(2.0 * BETWEEN, foot), Vector2(2.0 * BETWEEN, top), Vector2(0.0, top)]))
	var out := skin.hits.slice(before)
	skin.hits.resize(before)
	return out


## The ceiling of a station right below the street: beams of iron from wall to wall, and low arches of painted brick from one to the next.
static func _ceiling(p: RailPen, skin: UnderSkin, steps: int, look: Dictionary, things: MeshBuilder) -> void:
	const PARTS := 5
	const ACROSS: Array[float] = [-INSIDE, -5.4, -3.4, -1.2, 1.2, 3.4, 5.4, INSIDE]
	var high: float = look["beams"]
	var long := 2.0 * p.line.half / steps
	for j in steps:
		var from := -p.line.half + j * long
		var at := PackedVector3Array()
		var normals := PackedVector3Array()
		var uv := PackedVector2Array()
		var ahead := (p.at(from + long, 0.0, 0.0) - p.at(from, 0.0, 0.0)).normalized()
		for k in PARTS + 1:
			var u := float(k) / PARTS
			for z in ACROSS:
				# Straight from beam to beam, as the walls are: in a bend there was a slit of 2 cm between them (La Muette).
				at.append(p.at(from, high, z).lerp(p.at(from + long, high, z), u) + Vector3.UP * ARCH * sin(PI * u))
				normals.append((ahead * cos(PI * u) * ARCH * PI / long + Vector3.DOWN).normalized())
				uv.append(Vector2(from + p.line.half + u * long, z))
		skin.sheet(at, normals, uv, ACROSS.size(), look["vault"][0], look["vault"][1])
		skin.wall(at[0], at[ACROSS.size() - 1], at[-1], at[-ACROSS.size()], Vector3.DOWN)
		# What the arches leave open of the walls and the beams, which are of two rails with a web between them.
		for side: float in [-1.0, 1.0]:
			for k in PARTS:
				var a := at[k * ACROSS.size() + (0 if side < 0.0 else ACROSS.size() - 1)]
				var b := at[(k + 1) * ACROSS.size() + (0 if side < 0.0 else ACROSS.size() - 1)]
				skin.patch(Vector3(a.x, at[0].y, a.z), Vector3(b.x, at[0].y, b.z), b, a, p.at(from, 0.0, 0.0) - p.at(from, 0.0, side), look["wall"][0], look["wall"][1],
					PackedVector2Array([Vector2(from + p.line.half + long * k / PARTS, high), Vector2(from + p.line.half + long * (k + 1) / PARTS, high), Vector2(from + p.line.half + long * (k + 1) / PARTS, b.y), Vector2(from + p.line.half + long * k / PARTS, a.y)]))
			if j > 0:
				var silver: Color = look.get("iron", Color(0.36, 0.365, 0.35, 0.62))
				var plain := Vector2(RailStation.PLAIN, 0.0)
				p.box(things, side, from - 0.13, from + 0.13, 0.0, INSIDE, high - BEAM, high - BEAM + 0.03, silver, plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
				p.box(things, side, from - 0.015, from + 0.015, 0.0, INSIDE, high - BEAM + 0.03, high + 0.03, silver.darkened(0.25), plain, RailPen.ENDS)


## Whether there is a door in the side wall within a bay of the platforms, or close to it.
static func _is_door(out: Layout, k: int, side: float) -> bool:
	if out != null:
		var m := -out.line.half + (k + 0.5) * RailStation.BAY
		for w in out.ways:
			if w.to[0] == "platform" and w.to.size() > 2 and w.to[1] == side and absf(w.to[2] - m) < w.half + 1.7:
				return true
	return false


## A bay of a platform: a strip of tubes over the edge, plates with the name, posters and seats along the wall, and boards that say where the trains go.
static func _furnish(p: RailPen, k: int, side: float, title: String, look: Dictionary, door: bool, things: MeshBuilder) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var m := -p.line.half + (k + 0.5) * RailStation.BAY
	var half := RailStation.BAY * 0.5
	var z := STRIP.x
	var y := STRIP.y
	var casing: Color = look["lamps"]
	casing.a = 0.7
	var strip: Vector2 = look["strip"]
	p.box(things, side, m - half, m + half, z - strip.x, z + strip.x, y, y + strip.y, casing, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | (RailPen.ENDS if k == 0 or k == p.line.bays - 1 else 0))
	for x: float in [-1.0, 1.0]:
		p.box(things, side, m + x - 0.76, m + x + 0.76, z - 0.05, z + 0.05, y - 0.035, y - 0.001, Color.WHITE, Vector2(RailStation.GLOW, 0.0), RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	p.box(things, side, m - 0.012, m + 0.012, z - 0.012, z + 0.012, y + strip.y, vault_at(z, look["crown"]) + 0.02, IRON, plain, RailPen.SIDES | RailPen.ENDS)
	if door:
		pass
	elif (k + 1) % 3 == 0:
		if look.has("nord"):
			p.box(things, side, m - 1.46, m + 1.46, INSIDE - 0.03, INSIDE, 2.60, 3.34, look["nord"], plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
			p.sign_at(things, "nord " + title, m, 2.97, side * (INSIDE - 0.032), 2.92, 0.74, Vector2(0.0, -side), 0.85, RailStation.SIGN)
		else:
			p.box(things, side, m - 1.29, m + 1.29, INSIDE - 0.05, INSIDE - 0.012, 2.62, 3.10, IRON, plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
			p.sign_at(things, title, m, 2.86, side * (INSIDE - 0.052), 2.55, 0.466, Vector2(0.0, -side), 0.85, RailStation.SIGN)
		if look.has("slats"):
			RailStation._bench(p, things, side, m)
		else:
			for q in SEATS:
				_seat(p, things, side, m + q * 0.60, look["seats"])
		if not look.has("slats") and not look.has("ledge"):
			p.box(things, side, m - 1.5, m + 1.5, INSIDE - 0.42, INSIDE - 0.34, LEVEL + 0.30, LEVEL + 0.36, IRON, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
			for x: float in [-1.15, 1.15]:
				p.box(things, side, m + x - 0.03, m + x + 0.03, INSIDE - 0.41, INSIDE - 0.35, LEVEL, LEVEL + 0.30, IRON, plain, RailPen.SIDES | RailPen.ENDS)
	elif look.has("cases"):
		if k > 0 and k < p.line.bays - 1:
			_showcase(p, things, side, m, k * 2 + int(side > 0.0))
	elif k > 0 and k < p.line.bays - 1:
		var which := posmod(k * 5 + (3 if side > 0.0 else 0) + hash(title) % 8, StationSigns.POSTERS)
		p.box(things, side, m - 1.56, m + 1.56, INSIDE - 0.045, INSIDE, 1.18, 3.38, look["frame"], plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS | RailPen.NEAR)
		p.sign_at(things, "poster_%d" % which, m, 2.28, side * (INSIDE - 0.05), 2.96, 2.08, Vector2(0.0, -side), 0.85, RailStation.PAPER)
	if k == 5 or k == p.line.bays - 5:
		for looks: float in [-1.0, 1.0]:
			p.sign_at(things, RailStation._bound_for(p, side), m + looks * 0.03 + 0.8, 3.38, side * 5.6, 1.9, 0.347, Vector2(looks, 0.0), 0.8, RailStation.SIGN)
		p.box(things, side, m + 0.77, m + 0.83, 4.63, 6.57, 3.19, 3.57, IRON, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES)
		for q: float in [4.9, 6.3]:
			p.box(things, side, m + 0.785, m + 0.815, q - 0.012, q + 0.012, 3.57, vault_at(q, look["crown"]) + 0.02, IRON, plain, RailPen.SIDES | RailPen.ENDS)


## Copies from the museum above, in a lit case at eye level or in a niche down to the platform. What stands in them is turned on a lathe, none of it after a real piece.
const VASE: Array[Vector2] = [Vector2(0.055, 0.0), Vector2(0.040, 0.03), Vector2(0.115, 0.15), Vector2(0.145, 0.28), Vector2(0.105, 0.40), Vector2(0.050, 0.47), Vector2(0.070, 0.53)]
const BOWL: Array[Vector2] = [Vector2(0.070, 0.0), Vector2(0.035, 0.05), Vector2(0.130, 0.13), Vector2(0.185, 0.24)]
const HEAD: Array[Vector2] = [Vector2(0.110, 0.0), Vector2(0.110, 0.14), Vector2(0.060, 0.15), Vector2(0.060, 0.21), Vector2(0.095, 0.30), Vector2(0.095, 0.40), Vector2(0.060, 0.48), Vector2(0.0, 0.50)]
const FIGURE: Array[Vector2] = [Vector2(0.23, 0.0), Vector2(0.18, 0.40), Vector2(0.16, 0.70), Vector2(0.20, 0.92), Vector2(0.23, 1.10), Vector2(0.11, 1.18), Vector2(0.065, 1.22), Vector2(0.095, 1.31), Vector2(0.090, 1.42), Vector2(0.05, 1.48), Vector2(0.0, 1.49)]
const MARBLE := Color(0.60, 0.56, 0.47, 0.85)
const CLAY := Color(0.30, 0.095, 0.035, 0.9)
const GRANITE := Color(0.085, 0.080, 0.075, 1.0)

static func _showcase(p: RailPen, things: MeshBuilder, side: float, m: float, which: int) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var tall := which % 4 == 1
	var half := 0.55 if tall else 0.95
	var low := LEVEL + (0.02 if tall else 0.95)
	var high := LEVEL + (2.32 if tall else 2.05)
	var deep := 0.34
	var frame := Color(0.36, 0.30, 0.21, 0.55) if tall else Color(0.020, 0.019, 0.018, 0.5)
	var lit := Color(0.72, 0.62, 0.44, 1.0)
	p.box(things, side, m - half, m + half, INSIDE - 0.02, INSIDE, low, high, lit, plain, RailPen.NEAR)
	for x: float in [-1.0, 1.0]:
		p.box(things, side, m + x * half - 0.045, m + x * half + 0.045, INSIDE - deep, INSIDE, low - 0.05, high + 0.05, frame, plain, RailPen.ALL)
	for y: float in [low - 0.025, high + 0.025]:
		p.box(things, side, m - half, m + half, INSIDE - deep, INSIDE, y - 0.03, y + 0.03, frame, plain, RailPen.TOP | RailPen.BELOW | RailPen.NEAR)
	p.box(things, side, m - half + 0.10, m + half - 0.10, INSIDE - deep + 0.05, INSIDE - deep + 0.09, high - 0.035, high - 0.005, Color.WHITE, Vector2(RailStation.GLOW, 0.0), RailPen.BELOW | RailPen.FAR)
	var z := INSIDE - 0.18
	if tall:
		p.box(things, side, m - 0.26, m + 0.26, INSIDE - 0.32, INSIDE - 0.04, low, low + 0.55, frame.darkened(0.3), plain, RailPen.TOP | RailPen.NEAR | RailPen.ENDS)
		_turned(p, things, side, m, z, low + 0.55, FIGURE, 0.55, GRANITE if which % 8 == 1 else MARBLE)
		return
	var row: Array = [[VASE, CLAY], [BOWL, CLAY], [HEAD, MARBLE], [VASE, GRANITE], [HEAD, GRANITE], [VASE, MARBLE], [BOWL, MARBLE]]
	for k in 3:
		var one: Array = row[(which * 3 + k * 2) % row.size()]
		_turned(p, things, side, m + (k - 1) * 0.58, z, low, one[0], 0.85, one[1])


## Something round, from the radius and the height of each ring. `flat`: how deep it is for its width.
static func _turned(p: RailPen, things: MeshBuilder, side: float, m: float, z: float, y: float, rings: Array[Vector2], flat: float, tint: Color) -> void:
	const PARTS := 10
	for k in rings.size() - 1:
		for i in PARTS:
			var a := TAU * i / PARTS
			var b := TAU * (i + 1) / PARTS
			var c: Array[Vector3] = []
			for q: Vector2 in [Vector2(a, k), Vector2(b, k), Vector2(b, k + 1), Vector2(a, k + 1)]:
				var ring := rings[int(q.y)]
				c.append(Vector3(m + cos(q.x) * ring.x, y + ring.y, side * (z + sin(q.x) * ring.x * flat)))
			p.quad(things, c[0], c[1], c[2], c[3], Vector3(cos((a + b) * 0.5), signf(rings[k].x - rings[k + 1].x) * 0.2, side * sin((a + b) * 0.5)), tint, Vector2(RailStation.PLAIN, 0.0))


## One of Joseph-André Motte's shells, on the beam that carries five of them.
static func _seat(p: RailPen, things: MeshBuilder, side: float, m: float, tint: Color) -> void:
	tint.a = 0.75
	var plain := Vector2(RailStation.PLAIN, 0.0)
	# From the top of the back to the front edge: away from the wall, up from the platform.
	const LINE: Array[Vector2] = [Vector2(0.17, 0.80), Vector2(0.21, 0.60), Vector2(0.29, 0.455), Vector2(0.44, 0.415), Vector2(0.60, 0.425), Vector2(0.655, 0.40)]
	const ACROSS: Array[float] = [-0.255, -0.20, 0.0, 0.20, 0.255]
	const LIFT: Array[float] = [0.075, 0.018, 0.0, 0.018, 0.075]
	for a in LINE.size() - 1:
		var way := (LINE[a + 1] - LINE[a]).normalized()
		var up := Vector2(-way.y, way.x)      # out of the shell, to whoever sits in it
		if up.y < 0.0:
			up = -up
		for b in ACROSS.size() - 1:
			var c: Array[Vector3] = []
			for q: Vector2i in [Vector2i(a, b), Vector2i(a, b + 1), Vector2i(a + 1, b + 1), Vector2i(a + 1, b)]:
				var lift := up * LIFT[q.y] * (0.55 if q.x == 0 or q.x == LINE.size() - 1 else 1.0)
				c.append(Vector3(m + ACROSS[q.y] * (0.90 if q.x == 0 else 1.0), LEVEL + LINE[q.x].y + lift.y, side * (INSIDE - LINE[q.x].x - lift.x)))
			var shade := Color(tint.r, tint.g, tint.b, tint.a * (0.8 + 0.2 * up.y))
			p.quad(things, c[0], c[1], c[2], c[3], Vector3(0.0, up.y, -side * maxf(up.x, 0.05)), shade, plain)
			if b == 0 or b == ACROSS.size() - 2 or a == LINE.size() - 2 or a >= 2:
				p.quad(things, c[0], c[1], c[2], c[3], Vector3(0.0, -up.y, side * maxf(up.x, 0.05)), Color(tint.r, tint.g, tint.b, 0.35), plain)


## Where people sit, for Passengers: as RailStation.seats.
static func seats(line: RailLine, station: int) -> PackedVector3Array:
	var out := PackedVector3Array()
	for k in line.bays:
		if (k + 1) % 3 == 0:
			for side: float in [-1.0, 1.0]:
				if _is_door(layout(line, station), k, side) or not side in in_use(line, station):
					continue
				for q: float in [SEATS[0], SEATS[2], SEATS[4]]:
					out.append(Vector3(-line.half + (k + 0.5) * RailStation.BAY + q * 0.60, side * (INSIDE - 0.44), side))
	return out


## Pieces of the cross-section along both platforms, seen and solid.
static func _sweep(p: RailPen, skin: UnderSkin, steps: int, shape: PackedVector2Array, looks: PackedVector2Array, tint: Color, part: int, but := PackedInt32Array()) -> void:
	if not but.is_empty():
		# In pieces, without those of the numbers in `but`.
		var first := 0
		for k in steps + 1:
			if k == steps or k in but:
				if k > first:
					_sweep_piece(p, skin, steps, first, k, shape, looks, tint, part)
				first = k + 1
		return
	_sweep_piece(p, skin, steps, 0, steps, shape, looks, tint, part)


## A wall beside a platform.
static func _wall(p: RailPen, skin: UnderSkin, steps: int, shape: PackedVector2Array, looks: PackedVector2Array, look: Dictionary, but: PackedInt32Array) -> void:
	if not look.has("shades"):
		_sweep(p, skin, steps, shape, looks, look["wall"][0], look["wall"][1], but)
		return
	for k in steps:
		if k not in but:
			_sweep_piece(p, skin, steps, k, k + 1, shape, looks, _shade(p, look, lerpf(-p.line.half, p.line.half, (k + 0.5) / steps)), look["wall"][1])


## The colour of a wall at x.
static func _shade(p: RailPen, look: Dictionary, x: float) -> Color:
	if not look.has("shades"):
		return look["wall"][0]
	var shades: Array = look["shades"]
	var at := clampf((x * p.way / p.line.half + 1.0) * 0.5, 0.0, 1.0) * (shades.size() - 1)
	var k := mini(int(at), shades.size() - 2)
	return (shades[k] as Color).lerp(shades[k + 1], at - k)


static func _sweep_piece(p: RailPen, skin: UnderSkin, steps: int, first: int, last: int, shape: PackedVector2Array, looks: PackedVector2Array, tint: Color, part: int) -> void:
	var at := PackedVector3Array()
	var normals := PackedVector3Array()
	var uv := PackedVector2Array()
	var rows := PackedFloat32Array([shape[0].y])
	for k in range(1, shape.size()):
		rows.append(rows[-1] + shape[k].distance_to(shape[k - 1]))
	if part == UnderSkin.NORD:
		for k in rows.size():
			rows[k] = minf(rows[k], rows[-1] - rows[k])      # from the nearer wall. The last one is 0 and comes last.
	for j in range(first, last + 1):
		var x := lerpf(-p.line.half, p.line.half, float(j) / steps)
		var left := (p.at(x, 0.0, 1.0) - p.at(x, 0.0, 0.0)).normalized()
		for q in shape.size():
			at.append(p.at(x, shape[q].y, shape[q].x))
			normals.append(left * looks[q].x + Vector3.UP * looks[q].y)
			uv.append(Vector2(x + p.line.half, rows[q]))
	skin.sheet(at, normals, uv, shape.size(), tint, part)
	var wide := shape.size()
	for j in range(0, last - first, 2):
		var on := mini(2, last - first - j) * wide
		for q in wide - 1:
			var a := j * wide + q
			skin.wall(at[a], at[a + on], at[a + on + 1], at[a + 1], normals[a] + normals[a + 1])


## The pieces of a side wall with a door in them, which are straight. Returns their numbers: _sweep leaves these out.
static func _side_doors(p: RailPen, out: Layout, side: float, steps: int, look: Dictionary, skin: UnderSkin, things: MeshBuilder) -> PackedInt32Array:
	var gone := PackedInt32Array()
	if out == null:
		return gone
	for w in out.ways:
		if w.to[0] != "platform" or w.to.size() < 3 or w.to[1] != side:
			continue
		var x: float = w.to[2]
		var one := 2.0 * p.line.half / steps
		var on := w.path[-1] - w.path[-2]
		on.y = 0.0
		var half := w.half / maxf(absf(on.normalized().dot((p.at(x, 0.0, 1.0) - p.at(x, 0.0, 0.0)).normalized())), 0.35)
		var first := floori((x - half - 0.15 + p.line.half) / one)
		var last := ceili((x + half + 0.15 + p.line.half) / one)
		for k in range(first, last):
			gone.append(k)
		var a := p.at(first * one - p.line.half, LEVEL, side * INSIDE)
		var b := p.at(last * one - p.line.half, LEVEL, side * INSIDE)
		var along := (b - a).normalized()
		skin.pierced(a, along, a.distance_to(b), func(_t: float) -> float: return look["crown"].x - LEVEL, p.at(x, 0.0, 0.0) - p.at(x, 0.0, side), [[(p.at(x, LEVEL, side * INSIDE) - a).dot(along), half, 0.0, w.half, 0.0]],
			_shade(p, look, x), look["wall"][1])
		p.sign_at(things, "SORTIE", x, LEVEL + 2.62, side * (INSIDE - 0.04), 1.10, 0.265, Vector2(0.0, -side), 0.9, RailStation.SIGN)
	return gone


static func _beam(p: RailPen, skin: UnderSkin, l: float, r: float, foot: float, top: float, tint: Color) -> void:
	var steps := p.line.bays
	for face: Array in [[Vector2(r, foot), Vector2(r, top), Vector2(1.0, 0.0)], [Vector2(r, top), Vector2(l, top), Vector2(0.0, 1.0)], [Vector2(l, top), Vector2(l, foot), Vector2(-1.0, 0.0)]]:
		var at := PackedVector3Array()
		var normals := PackedVector3Array()
		var uv := PackedVector2Array()
		for j in steps + 1:
			var x := lerpf(-p.line.half, p.line.half, float(j) / steps)
			var left := (p.at(x, 0.0, 1.0) - p.at(x, 0.0, 0.0)).normalized()
			for q: Vector2 in [face[0], face[1]]:
				at.append(p.at(x, q.y, q.x))
				normals.append(left * face[2].x + Vector3.UP * face[2].y)
				uv.append(Vector2(x + p.line.half, q.x + q.y))
		skin.sheet(at, normals, uv, 2, tint, UnderSkin.STEEL)


## The walls at both ends, around the tunnel, with the doors to the stairs in one of them.
static func _draw_ends(p: RailPen, out: Layout, look: Dictionary, skin: UnderSkin, things: MeshBuilder) -> void:
	for end: float in [-1.0, 1.0]:
		var foot := p.at(end * p.line.half, LEVEL, -INSIDE)
		# From corner to corner: taken over 1 m, where a place is known to half a millimetre only, the wall ended up to 3 mm beside its corner (Hoche).
		var left := (p.at(end * p.line.half, LEVEL, INSIDE) - foot).normalized()
		var hint := (p.at(end * (p.line.half - 1.0), 0.0, 0.0) - p.at(end * p.line.half, 0.0, 0.0)).normalized()
		var top := func(t: float) -> float: return vault_at(t - INSIDE, look["crown"]) - LEVEL + 0.15      # a little into the vault, which has corners
		var holes := [[INSIDE, RailCut.HALF, 0.0, 0.0, 0.0]]
		if out != null and end > 0.0:
			for w in out.ways:
				if w.to[0] == "platform" and w.to.size() < 3:
					# As wide as the end of the stairs, which may meet the wall at an angle.
					var on := w.path[-1] - w.path[-2]
					on.y = 0.0
					holes.append([INSIDE + w.to[1] * STAIRS_AT, w.half / maxf(absf(on.normalized().dot(Vector3(left.z, 0.0, -left.x).normalized())), 0.35), 0.0, w.half, 0.0])
		# The tunnel's opening has a vault of its own.
		var around := holes.slice(1)
		around.append([INSIDE, RailCut.HALF, 0.0, -1.0, 0.0])
		_pierced_end(skin, foot, left, top, hint, around, look["front" if end > 0.0 else "ends"])
		if look.has("nord"):
			p.sign_at(things, "nord to " + ("Montparnasse" if end * p.way > 0.0 else "Montmartre"), end * (p.line.half - 0.03), (RailTunnel._arch(0.0) + look["crown"].y) * 0.5, 0.0, 2.60, 0.475, Vector2(-end, 0.0), 0.8, RailStation.SIGN)
		for side: float in [-1.0, 1.0]:
			# The ends of the platforms in the opening of the tunnel.
			var a := p.at(end * p.line.half, RailBed.TOP, side * EDGE)
			var b := p.at(end * p.line.half, RailBed.TOP, side * RailCut.HALF)
			var h := Vector3.UP * (LEVEL - RailBed.TOP)
			skin.both(a, b, b + h, a + h, -hint, FRONT, UnderSkin.PLAIN, PackedVector2Array([Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN]))
			p.sign_at(things, "PASSAGE INTERDIT", end * (p.line.half - 0.03), LEVEL + 1.55, side * 4.08, 0.62, 0.15, Vector2(-end, 0.0), 0.8, RailStation.SIGN)
			if holes.size() > 1:
				p.sign_at(things, "SORTIE", p.line.half - 0.03, LEVEL + 2.62, side * STAIRS_AT, 1.10, 0.265, Vector2(-1.0, 0.0), 0.9, RailStation.SIGN)


## UnderSkin.pierced for the end of a station: half of -1 stands for the opening of the tunnel, whose vault counts from the rails.
static func _pierced_end(skin: UnderSkin, foot: Vector3, left: Vector3, top: Callable, hint: Vector3, holes: Array, finish: Array) -> void:
	var doors := []
	var strips: Array[Vector2] = []
	var from := 0.0
	var sorted := holes.duplicate()
	sorted.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for h: Array in sorted:
		if h[3] < 0.0:
			strips.append(Vector2(from, h[0] - h[1]))
			from = h[0] + h[1]
		else:
			doors.append(h)
	strips.append(Vector2(from, 2.0 * INSIDE))
	for s in strips:
		var here := []
		for d: Array in doors:
			if d[0] > s.x and d[0] < s.y:
				here.append([d[0] - s.x, d[1], d[2], d[3], d[4]])
		var bends := PackedFloat32Array()
		for k in VAULT + 1:
			bends.append(INSIDE - INSIDE * cos(PI * k / VAULT) - s.x)
		skin.pierced(foot + left * s.x, left, s.y - s.x, func(t: float) -> float: return top.call(t + s.x), hint, here, finish[0], finish[1], true, bends)
	# Above the tunnel.
	for k in 12:
		var a := -RailCut.HALF * cos(PI * k / 12.0)
		var b := -RailCut.HALF * cos(PI * (k + 1) / 12.0)
		var low := Vector2(RailTunnel._arch(a) - LEVEL, RailTunnel._arch(b) - LEVEL)
		skin._upright(foot + left * INSIDE, left, a, b, low, Vector2(top.call(a + INSIDE), top.call(b + INSIDE)), hint, finish[0], finish[1])


# --- The gate at the foot of the stairs in the sidewalk ------------------------------------------

## Takes the gate of the open stairs out of what a chunk's file holds: what stops people there, and the dark box behind it. Their side walls, which go straight down to the lowest step, end below
## the steps: there can be a room under the upper ones. And what stops a head under the edge of the sidewalk rises by LIFT there: where the street falls away over them, the ceiling hangs lower (1.74 m above
## the steps at Bonne Nouvelle), and whoever went down got stuck. The edge that one sees curves up as well. `shift`: from the city to the chunk.
static func open_gates(d: Dictionary, those: Array, shift: Vector3) -> void:
	var v: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	var out := index.slice(0, int(d["ground"]) * 3)
	for k in range(int(d["ground"]) * 3, index.size(), 3):
		if not _behind(those, shift, v[index[k]], v[index[k + 1]], v[index[k + 2]], 0.01):
			out.append(index[k])
			out.append(index[k + 1])
			out.append(index[k + 2])
	d["i"] = out
	var hits: PackedVector3Array = d["hit"]
	var left := PackedVector3Array()
	for k in range(0, hits.size(), 3):
		if not _behind(those, shift, hits[k], hits[k + 1], hits[k + 2], -0.03):
			for j in 3:
				var q := hits[k + j]
				for door: RailLine.Door in those:
					var o := q - shift - door.top
					var z := o.x * door.down.z - o.z * door.down.x
					if absf(q.y - door.ceiling) < 0.02 and absf(z) < door.half + 0.05:
						var on := o.x * door.down.x + o.z * door.down.z
						var side := hits[k + (j + 1) % 3] + hits[k + (j + 2) % 3] - q * 2.0
						if on > 2.0 and on < door.end - 0.5 and absf(side.x * door.down.z - side.z * door.down.x) > 0.1:
							q.y += LIFT
					if absf(q.y - door.floor) < 0.02 and absf(o.x * door.down.x + o.z * door.down.z) < 0.05 and absf(absf(z) - door.half) < 0.05:
						q.y = door.floor + (door.top.y - door.floor) * FOOT
				left.append(q)
	d["hit"] = left


## The folding gates themselves, out of the list of what stands in a chunk.
static func without_gates(things: PackedFloat32Array, origin: Vector3, those: Array) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var grille := ParisDetail.KINDS.find("metro_grille")
	for i in range(0, things.size(), ParisDetail.THING):
		var free := true
		if int(things[i]) == grille:
			var p := Vector3(things[i + 1], things[i + 2], things[i + 3]) + origin
			for door: RailLine.Door in those:
				free = free and p.distance_to(door.foot()) > door.half + 0.5
		if free:
			out.append_array(things.slice(i, i + ParisDetail.THING))
	return out


## Whether a triangle lies wholly behind the foot of the stairs, `more` metres further on.
static func _behind(those: Array, shift: Vector3, a: Vector3, b: Vector3, c: Vector3, more: float) -> bool:
	for door: RailLine.Door in those:
		var all_ := true
		var flat := true
		for q: Vector3 in [a, b, c]:
			var o := q - shift - door.top
			var u := o.x * door.down.x + o.z * door.down.z
			var z := o.x * door.down.z - o.z * door.down.x
			var y := q.y - door.floor
			all_ = all_ and u > door.end + (more if more < 0.0 else -0.005) and u < door.end + 2.2 and absf(z) < door.half + 0.12 and y > -0.15 and y < door.ceiling - door.floor + 0.1
			flat = flat and u < door.end + more
		if all_ and not (more > 0.0 and flat):
			return true
	return false
