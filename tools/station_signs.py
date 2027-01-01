"""Draws what one reads in the stations and the trains of the métro, in a few seconds:

    tools/paris/.venv/Scripts/python tools/station_signs.py

- assets/trains/station_signs.png: one picture with the enamel plates of all stations of the lines that run, their directions, SORTIE and the like, the plan of each line above the
  doors of a train, and the posters on the platforms. The next line is an entry in LINES.
- scripts/rail/station_signs.gd: where each of them lies in it, and how wide it is for its height. Never edit that file.

The plates follow photos (research folder, Metro/Stations of line 6): white capitals on dark blue enamel with a white line around, a second name in smaller letters below. The posters
are drawn here, in the manner of the time, for things that one saw in the métro in 1984: the campaign for the ticket (1981), Dubonnet, Perrier ("c'est fou"), the TGV ("gagnez du temps
sur le temps"), Loto, the electronic directory of the PTT, the motor show of October 1984, and Kandinsky at the Centre Pompidou (from 1 November 1984). Nothing is cut from a picture.
After a change, import the picture.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets" / "fonts"
WIDE = 4096                   # room for the plates of all 300 stations
SHARP = 2                     # drawn so many times larger
GAP = 6                       # between two of them, or the smaller copies of the picture run into each other

BLUE = (17, 36, 98)
WHITE = (236, 236, 228)
RED = (196, 28, 34)
YELLOW = (247, 214, 74)

BOLD = "BarlowSemiCondensed-SemiBold.ttf"
MEDIUM = "BarlowSemiCondensed-Medium.ttf"
FJALLA = "FjallaOne-Regular.ttf"

# As the plates of 1984 have them: the name, and a second one below, if it isn't the name in capitals.
PLATES = {
    "Charles de Gaulle-Étoile": ("CHARLES DE GAULLE", "ÉTOILE"), "Bir-Hakeim": ("BIR-HAKEIM", "GRENELLE"), "La Motte-Picquet-Grenelle": ("LA MOTTE-PICQUET", "GRENELLE"),
    "Montparnasse-Bienvenüe": ("MONTPARNASSE", "BIENVENÜE"), "Daumesnil": ("DAUMESNIL", "FÉLIX ÉBOUÉ"), "Picpus": ("PICPUS", "COURTELINE"),
    "Porte Dauphine": ("PORTE DAUPHINE", "MARÉCHAL DE LATTRE DE TASSIGNY"), "Barbès-Rochechouart": ("BARBÈS", "ROCHECHOUART"),
    "Gare de l'Est": ("GARE DE L'EST", "VERDUN"), "Pont de Levallois": ("PONT DE LEVALLOIS", "BÉCON"), "Pereire": ("PEREIRE", "MARÉCHAL JUIN"), "Gallieni": ("GALLIENI", "PARC DE BAGNOLET"),
    "Voltaire": ("VOLTAIRE", "LÉON BLUM"), "Rue de la Pompe": ("RUE DE LA POMPE", "AVENUE GEORGES MANDEL"), "Porte de Saint-Cloud": ("PORTE DE SAINT-CLOUD", "PARC DES PRINCES"),
    "Trinité": ("TRINITÉ", "D’ESTIENNE D’ORVES"), "Vaugirard": ("VAUGIRARD", "ADOLPHE CHÉRIOUX"), "Porte de la Chapelle": ("PORTE DE LA CHAPELLE", "SAINT-DENIS"), "Porte de Versailles": ("PORTE DE VERSAILLES", "PARC DES EXPOSITIONS"),
    "Maisons-Alfort-École vétérinaire": ("MAISONS-ALFORT", "ÉCOLE VÉTÉRINAIRE"), "Aubervilliers-Pantin-Quatre Chemins": ("AUBERVILLIERS-PANTIN", "QUATRE CHEMINS"),
    "Malakoff-Rue Étienne Dolet": ("MALAKOFF", "RUE ÉTIENNE DOLET"), "Malakoff-Plateau de Vanves": ("MALAKOFF", "PLATEAU DE VANVES"), "Champs-Élysées-Clemenceau": ("CHAMPS-ÉLYSÉES", "CLEMENCEAU"),
    "Porte d'Orléans": ("PORTE D’ORLÉANS", "GÉNÉRAL LECLERC"), "Gare d'Orléans-Austerlitz": ("GARE D’ORLÉANS", "AUSTERLITZ"), "Javel-André Citroën": ("JAVEL", "ANDRÉ CITROËN"),
    "Boulogne-Pont de Saint-Cloud": ("BOULOGNE-PONT DE SAINT-CLOUD", "RHIN ET DANUBE"),
}
# Each line: its colour on the maps, that of its number, its stations in the order of rails.py, and what one changes to there on the plan above the doors.
LINES = {
    "6": ((110, 186, 130), (20, 24, 28), """Charles de Gaulle-Étoile: 1 2 RER, Kléber, Boissière, Trocadéro: 9, Passy, Bir-Hakeim, Dupleix, La Motte-Picquet-Grenelle: 8 10, Cambronne, Sèvres-Lecourbe, Pasteur: 12,
          Montparnasse-Bienvenüe: 4 12 13, Edgar Quinet, Raspail: 4, Denfert-Rochereau: 4 RER, Saint-Jacques, Glacière, Corvisart, Place d'Italie: 5 7, Nationale, Chevaleret, Quai de la Gare, Bercy,
          Dugommier, Daumesnil: 8, Bel-Air, Picpus, Nation: 1 2 9 RER"""),
    "2": ((30, 88, 170), (240, 240, 236), """Porte Dauphine, Victor Hugo, Charles de Gaulle-Étoile: 1 6 RER, Ternes, Courcelles, Monceau, Villiers: 3, Rome, Place de Clichy: 13, Blanche, Pigalle: 12, Anvers,
          Barbès-Rochechouart: 4, La Chapelle, Stalingrad: 5 7, Jaurès: 5 7bis, Colonel Fabien, Belleville: 11, Couronnes, Ménilmontant, Père Lachaise: 3, Philippe Auguste, Alexandre Dumas, Avron,
          Nation: 1 6 9 RER"""),
    "5": ((238, 126, 44), (20, 24, 28), """Place d'Italie: 6 7, Campo-Formio, Saint-Marcel, Gare d'Orléans-Austerlitz: 10 RER, Quai de la Rapée, Bastille: 1 8, Bréguet-Sabin, Richard-Lenoir, Oberkampf: 9, République: 3 8 9 11,
          Jacques Bonsergent, Gare de l'Est: 4 7, Gare du Nord: 4 RER, Stalingrad: 2 7, Jaurès: 2 7bis, Laumière, Ourcq, Porte de Pantin, Hoche, Église de Pantin"""),
    "3": ((146, 134, 44), (240, 240, 236), """Pont de Levallois, Anatole France, Louise Michel, Porte de Champerret, Pereire, Wagram, Malesherbes, Villiers: 2, Europe, Saint-Lazare: 12 13, Havre-Caumartin: 9, Opéra: 7 8,
          Quatre-Septembre, Bourse, Sentier, Réaumur-Sébastopol: 4, Arts et Métiers: 11, Temple, République: 5 8 9 11, Parmentier, Saint-Maur, Père Lachaise: 2, Gambetta: 3bis, Porte de Bagnolet, Gallieni"""),
    "3bis": ((122, 188, 208), (20, 24, 28), """Porte des Lilas: 11, Saint-Fargeau, Pelleport, Gambetta: 3"""),
    "9": ((206, 200, 46), (20, 24, 28), """Mairie de Montreuil, Croix de Chavaux, Robespierre, Porte de Montreuil, Maraîchers, Buzenval, Nation: 1 2 6 RER, Boulets-Montreuil, Charonne, Voltaire, Saint-Ambroise, Oberkampf: 5, République: 3 5 8 11, Strasbourg-Saint-Denis: 4 8,
          Bonne Nouvelle: 8, Rue Montmartre: 8, Richelieu-Drouot: 8, Chaussée d'Antin: 7, Havre-Caumartin: 3, Saint-Augustin, Miromesnil: 13, Saint-Philippe du Roule, Franklin D. Roosevelt: 1, Alma-Marceau, Iéna,
          Trocadéro: 6, Rue de la Pompe, La Muette, Ranelagh, Jasmin, Michel-Ange-Auteuil: 10, Michel-Ange-Molitor: 10, Exelmans, Porte de Saint-Cloud, Marcel Sembat, Billancourt, Pont de Sèvres"""),
    "12": ((0, 118, 76), (240, 240, 236), """Porte de la Chapelle, Marx Dormoy, Marcadet-Poissonniers: 4, Jules Joffrin, Lamarck-Caulaincourt, Abbesses, Pigalle: 2, Saint-Georges, Notre-Dame-de-Lorette, Trinité, Saint-Lazare: 3 13, Madeleine: 8,
          Concorde: 1 8, Chambre des Députés, Solférino, Rue du Bac, Sèvres-Babylone: 10, Rennes, Notre-Dame-des-Champs, Montparnasse-Bienvenüe: 4 6 13, Falguière, Pasteur: 6, Volontaires, Vaugirard, Convention,
          Porte de Versailles, Corentin Celton, Mairie d'Issy"""),
    "8": ((206, 173, 210), (20, 24, 28), """Balard, Lourmel, Boucicaut, Félix Faure, Commerce, La Motte-Picquet-Grenelle: 6 10, École Militaire, La Tour-Maubourg, Invalides: 13 RER, Concorde: 1 12, Madeleine: 12, Opéra: 3 7,
          Richelieu-Drouot: 9, Rue Montmartre: 9, Bonne Nouvelle: 9, Strasbourg-Saint-Denis: 4 9, République: 3 5 9 11, Filles du Calvaire, Saint-Sébastien-Froissart, Chemin Vert, Bastille: 1 5, Ledru-Rollin,
          Faidherbe-Chaligny, Reuilly-Diderot: 1, Montgallet, Daumesnil: 6, Michel Bizot, Porte Dorée, Porte de Charenton, Liberté, Charenton-Écoles, Maisons-Alfort-École vétérinaire"""),
    "7": ((238, 158, 184), (20, 24, 28), """Aubervilliers-Pantin-Quatre Chemins, Porte de la Villette, Corentin Cariou, Crimée, Riquet, Stalingrad: 2 5, Louis Blanc: 7bis, Château-Landon, Gare de l'Est: 4 5, Poissonnière, Cadet, Le Peletier,
          Chaussée d'Antin: 9, Opéra: 3 8, Pyramides, Palais-Royal: 1, Pont Neuf, Châtelet: 1 4 11 RER, Pont Marie, Sully-Morland, Jussieu: 10, Place Monge, Censier-Daubenton, Les Gobelins, Place d'Italie: 5 6, Tolbiac,
          Maison Blanche, Porte d'Italie, Porte de Choisy, Porte d'Ivry, Pierre Curie"""),
    "13": ((150, 200, 196), (20, 24, 28), """Malakoff-Rue Étienne Dolet, Malakoff-Plateau de Vanves, Porte de Vanves, Plaisance, Pernety, Gaîté, Montparnasse-Bienvenüe: 4 6 12, Duroc: 10, Saint-François-Xavier, Varenne, Invalides: 8 RER,
          Champs-Élysées-Clemenceau: 1, Miromesnil: 9, Saint-Lazare: 3 12, Liège, Place de Clichy: 2, La Fourche, Guy Môquet, Porte de Saint-Ouen, Brochant, Porte de Clichy, Mairie de Clichy"""),
    "11": ((108, 70, 38), (240, 240, 236), """Mairie des Lilas, Porte des Lilas: 3bis, Télégraphe, Place des Fêtes: 7bis, Jourdain, Pyrénées, Belleville: 2, Goncourt, République: 3 5 8 9, Arts et Métiers: 3, Rambuteau,
          Hôtel de Ville: 1, Châtelet: 1 4 7 RER"""),
    "4": ((176, 62, 140), (240, 240, 236), """Porte de Clignancourt, Simplon, Marcadet-Poissonniers: 12, Château Rouge, Barbès-Rochechouart: 2, Gare du Nord: 5 RER, Gare de l'Est: 5 7, Château d'Eau, Strasbourg-Saint-Denis: 8 9,
          Réaumur-Sébastopol: 3, Étienne Marcel, Les Halles: RER, Châtelet: 1 7 11 RER, Cité, Saint-Michel, Odéon: 10, Saint-Germain-des-Prés, Saint-Sulpice, Saint-Placide, Montparnasse-Bienvenüe: 6 12 13, Vavin, Raspail: 6,
          Denfert-Rochereau: 6 RER, Mouton-Duvernet, Alésia, Porte d'Orléans"""),
    "1": ((250, 200, 32), (20, 24, 28), """Pont de Neuilly, Les Sablons, Porte Maillot, Argentine, Charles de Gaulle-Étoile: 2 6 RER, George V, Franklin D. Roosevelt: 9, Champs-Élysées-Clemenceau: 13, Concorde: 8 12, Tuileries,
          Palais-Royal: 7, Louvre, Châtelet: 4 7 11 RER, Hôtel de Ville: 11, Saint-Paul, Bastille: 5 8, Gare de Lyon: RER, Reuilly-Diderot: 8, Nation: 2 6 9 RER, Porte de Vincennes, Saint-Mandé-Tourelle, Bérault, Château de Vincennes"""),
    "10": ((206, 158, 48), (20, 24, 28), """Gare d'Orléans-Austerlitz: 5 RER, Jussieu: 7, Cardinal Lemoine, Maubert-Mutualité, Odéon: 4, Mabillon, Sèvres-Babylone: 12, Vaneau, Duroc: 13, Ségur, La Motte-Picquet-Grenelle: 6 8, Avenue Émile Zola,
          Charles Michels, Javel-André Citroën: RER, Mirabeau, Chardon-Lagache, Michel-Ange-Molitor: 9, Église d'Auteuil, Michel-Ange-Auteuil: 9, Porte d'Auteuil, Boulogne-Jean Jaurès, Boulogne-Pont de Saint-Cloud"""),
    "7bis": ((110, 186, 130), (20, 24, 28), """Louis Blanc: 7, Jaurès: 2 5, Bolivar, Buttes-Chaumont, Botzaris, Place des Fêtes: 11, Pré-Saint-Gervais, Danube"""),
}
# Lines that end in a ring: the station before it, and what the signs name as their end.
RINGS = {"7bis": ("Botzaris", "Pré-Saint-Gervais")}
# Lines that go on beyond the map: the stations there, behind their last one and before their first. The plans show them, and the signs name the outermost one.
BEYOND = {"8": ("Maisons-Alfort-Les Juilliottes", "Créteil-L'Échat", "Créteil-Université", "Créteil-Préfecture"), "7": ("Mairie d'Ivry",), "13": ("Gabriel Péri",)}
BEFORE = {"7": ("Fort d'Aubervilliers",), "13": ("Châtillon-Montrouge",)}
# Lines that part: the last station before the fork, and those on the way to the other end.
FORKS = {"7": ("Maison Blanche", ("Le Kremlin-Bicêtre",)),
         "13": ("La Fourche", ("Guy Môquet", "Porte de Saint-Ouen", "Garibaldi", "Mairie de Saint-Ouen", "Carrefour Pleyel", "Saint-Denis-Porte de Paris", "Saint-Denis-Basilique"))}
# Lines whose two directions part and meet again: the stations where only the trains back to the first station stop, in the order of the line.
EYES = {"10": ("Mirabeau", "Chardon-Lagache", "Michel-Ange-Molitor")}
# Stations that have their name in the tiles of the Nord-Sud company, with a frame in brown or, where one changes and at the ends, in green ("nord" in LOOKS of scripts/rail/under_station.gd). All others of the company had sheets of metal before their walls in 1984.
NORD = {"Porte de la Chapelle": 1, "Solférino": 0, "Pasteur": 1, "Porte de Versailles": 1, "Liège": 0, "Place de Clichy": 1, "Porte de Clichy": 1}
AS_TILES = {"Porte de la Chapelle": "PTE DE LA CHAPELLE", "Porte de Versailles": "PTE DE VERSAILLES"}
SHORT = {"Charles de Gaulle-Étoile": "Ch. de Gaulle-Étoile", "Montparnasse-Bienvenüe": "Montparn.-Bienvenüe", "La Motte-Picquet-Grenelle": "La Motte-P.-Grenelle", "Barbès-Rochechouart": "Barbès-Rochech.",
         "Maisons-Alfort-École vétérinaire": "Maisons-Alf.-Éc. vétér.", "Maisons-Alfort-Les Juilliottes": "Les Juilliottes", "Saint-Sébastien-Froissart": "St-Sébastien-Froiss.",
         "Aubervilliers-Pantin-Quatre Chemins": "Aub.-Pantin-Quatre Ch.",
         "Malakoff-Rue Étienne Dolet": "Malakoff-Ét. Dolet", "Malakoff-Plateau de Vanves": "Plateau de Vanves", "Champs-Élysées-Clemenceau": "Ch.-Élysées-Clem.", "Saint-Denis-Porte de Paris": "St-Denis-Pte de Paris",
         "Boulogne-Pont de Saint-Cloud": "Boulogne-Pont de St-Cloud", "Javel-André Citroën": "Javel-A. Citroën"}


def stations(line):
    """[(name, what one changes to)]"""
    return [(n.strip(), c.strip()) for n, _, c in (s.partition(":") for s in LINES[line][2].split(","))]


def ends_of(line):
    """What the signs name as the ends of a line: the first one, the last one, and the other last one of a line that parts."""
    names = [n for n, _ in stations(line)]
    last = [n for n in names if n not in FORKS[line][1]] if line in FORKS else names
    return [BEFORE.get(line, names)[0], RINGS[line][1] if line in RINGS else BEYOND.get(line, last)[-1]] + ([FORKS[line][1][-1]] if line in FORKS else [])


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), int(round(size * SHARP)))


class Cell:
    """A piece of the picture, drawn in its own pixels (from its upper left corner)."""

    def __init__(self, w, h, ground):
        self.w, self.h = w, h
        self.image = Image.new("RGB", (w * SHARP, h * SHARP), ground)
        self.pen = ImageDraw.Draw(self.image)

    def box(self, x0, y0, x1, y1, fill):
        self.pen.rectangle([x0 * SHARP, y0 * SHARP, x1 * SHARP - 1, y1 * SHARP - 1], fill=fill)

    def disc(self, x, y, r, fill, line=None, width=1):
        self.pen.ellipse([(x - r) * SHARP, (y - r) * SHARP, (x + r) * SHARP, (y + r) * SHARP], fill=fill, outline=line, width=int(width * SHARP))

    def shape(self, points, fill):
        self.pen.polygon([(x * SHARP, y * SHARP) for x, y in points], fill=fill)

    def line(self, points, fill, width):
        self.pen.line([(x * SHARP, y * SHARP) for x, y in points], fill=fill, width=int(round(width * SHARP)), joint="curve")

    def rim(self, inset, width, fill):
        k = SHARP
        self.pen.rectangle([inset * k, inset * k, (self.w - inset) * k - 1, (self.h - inset) * k - 1], outline=fill, width=int(width * k))

    def text(self, x, y, words, size, fill, name=BOLD, room=None, anchor="mm", spread=0.0):
        """Shrinks until it fits into `room`. spread: more space between the letters, in parts of the size."""
        while True:
            f = font(name, size)
            wide = sum(f.getlength(c) for c in words) / SHARP + spread * size * (len(words) - 1) if spread else f.getlength(words) / SHARP
            if room is None or wide <= room:
                break
            size *= .97
        if not spread:
            self.pen.text((x * SHARP, y * SHARP), words, font=f, fill=fill, anchor=anchor)
            return wide
        at = x - (wide / 2 if anchor[0] == "m" else 0)
        for c in words:
            self.pen.text((at * SHARP, y * SHARP), c, font=f, fill=fill, anchor="l" + anchor[1])
            at += f.getlength(c) / SHARP + spread * size
        return wide

    def turned(self, x, y, words, size, fill, angle, name=BOLD):
        f = font(name, size)
        l, t, r, b = f.getbbox(words)
        mask = Image.new("L", (r - l + 8, b - t + 8), 0)
        ImageDraw.Draw(mask).text((4 - l, 4 - t), words, font=f, fill=255)
        mask = mask.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.image.paste(Image.new("RGB", mask.size, fill), (int(x * SHARP - mask.width / 2), int(y * SHARP - mask.height / 2)), mask)


def plate(title, w=504, h=92):
    name, second = PLATES.get(title, (title.upper().replace("'", "’"), ""))
    c = Cell(w, h, BLUE)
    c.rim(5, 3, WHITE)
    if second:
        c.text(w / 2, h * .37, name, 50, WHITE, BOLD, w - 40, spread=.03)
        c.text(w / 2, h * .76, second, 25, WHITE, BOLD, w - 60, spread=.05)
    else:
        c.text(w / 2, h * .5, name, 64, WHITE, BOLD, w - 40, spread=.03)
    return c


def tiled(name, green, w=504, h=128):
    """A name in the tiles of the Nord-Sud company: white on blue, with white tiles at both ends."""
    c = Cell(w, h, (82, 98, 52) if green else (133, 73, 34))
    x0, y0, x1, y1 = 12, 12, w - 12, h - 12
    one, high = (x1 - x0) / 20, (y1 - y0) / 8
    c.box(x0, y0, x1, y1, (24, 40, 104))
    for i in range(20):
        for j in range(8):
            if min(i, 19 - i) < (2 if (j // 2) % 2 else 1):
                c.box(x0 + i * one, y0 + j * high, x0 + (i + 1) * one, y0 + (j + 1) * high, (222, 220, 208))
    c.text(w / 2, h * .5, AS_TILES.get(name, name.upper()), 88, (228, 226, 214), FJALLA, w - 130, spread=.02)
    for i in range(1, 20):
        c.line([(x0 + i * one, y0), (x0 + i * one, y1)], (14, 22, 62), .8)
    for j in range(1, 8):
        c.line([(x0, y0 + j * high), (x1, y0 + j * high)], (14, 22, 62), .8)
    return c


def leads_to(words, w=504, h=92):
    """Above the mouth of a tunnel of theirs."""
    c = Cell(w, h, (133, 73, 34))
    c.box(8, 8, w - 8, h - 8, (222, 220, 208))
    c.text(26, h * .5, "DIR", 40, (24, 40, 104), FJALLA, anchor="lm")
    c.text(78, h * .34, "ON", 22, (24, 40, 104), FJALLA, anchor="lm")
    c.text(w / 2 + 44, h * .5, words, 60, (24, 40, 104), FJALLA, w - 150, spread=.03)
    return c


def small(words, ground=BLUE, ink=WHITE, w=248, h=60, size=40):
    c = Cell(w, h, ground)
    c.rim(4, 2, ink)
    c.text(w / 2, h * .5, words, size, ink, BOLD, w - 26, spread=.04)
    return c


def direction(line, words, w=504, h=92, small="DIRECTION"):
    c = Cell(w, h, WHITE)
    tint, ink, _ = LINES[line]
    c.box(0, h - 12, w, h, tuple(int(v * .76) for v in tint) if ink[0] < 128 else tint)
    c.disc(40, 40, 27, WHITE, (40, 42, 48), 3)
    c.text(40, 40, "M", 34, (40, 42, 48))
    c.disc(102, 40, 27, tint)
    c.text(102, 40, line, 40, ink, room=44)
    c.text(146, 24, small, 17, (40, 42, 48), MEDIUM, anchor="lm")
    rows = words.split(" / ")
    for i, row in enumerate(rows):
        c.text(146, 53 if len(rows) == 1 else 44 + 24 * i, row, 42 if len(rows) == 1 else 26, (22, 36, 92), BOLD, w - 160, anchor="lm")
    return c


def front(words, w=1016, h=92):
    """The long enamel above the entrance."""
    c = Cell(w, h, (226, 216, 160))
    c.rim(5, 4, (28, 84, 58))
    c.text(w / 2, h * .5, words, 62, (28, 84, 58), FJALLA, w - 60, spread=.14)
    return c


def plan(line, w=2036, h=128):
    """The line as one reads it above the doors."""
    c = Cell(w, h, (238, 238, 230))
    names = stations(line)
    limb, aside = [], []
    back = [q for q in names if q[0] in EYES.get(line, ())]
    if back:
        before = [n for n, _ in names].index(back[0][0]) - 1          # the last station before both ways part. They meet again at the last but one.
        names = [q for q in names if q not in back]
    if line in FORKS:
        # The way with more stations goes straight on, and the other one leaves it below, with its names beside it.
        fork, other = FORKS[line]
        changes = dict(names)
        at = [n for n, _ in names].index(fork) + 1
        main = [q for q in names[at:] if q[0] not in other] + [(n, "") for n in BEYOND.get(line, ())]
        limb = [(n, changes.get(n, "")) for n in other]
        aside, far = sorted((main, limb), key=len)
        names = names[:at] + far
    else:
        names = names + [(n, "") for n in BEYOND.get(line, ())]
    names = [(n, "") for n in BEFORE.get(line, ())] + names
    last = font(BOLD, 14.5).getlength(SHORT.get(names[-1][0], names[-1][0])) / SHARP
    x = [40 + (w - 54 - max(56, last * .86)) * i / (len(names) - 1) for i in range(len(names))]      # the last name leans out to the right
    c.line([(x[0], 100), (x[-1], 100)], LINES[line][0], 9)
    ring = [n for n, _ in names].index(RINGS[line][0]) if line in RINGS else len(names)
    if line in RINGS:
        # Around it one way only, and back to the station before it.
        way = [(x[-1] + 16 * math.sin(a), 109 - 9 * math.cos(a)) for a in [math.pi * k / 12 for k in range(13)]] + [(x[ring] - 1, 118)]
        c.line(way + [(x[ring] - 14, 109), (x[ring] - 18, 100)], LINES[line][0], 6)
        for a, b, y in [((x[k] + x[k + 1]) / 2, 1, 100) for k in range(ring, len(names) - 1)] + [((x[-1] + x[ring]) / 2, -1, 118)]:
            c.shape([(a + b * 9, y), (a - b * 6, y - 8), (a - b * 6, y + 8)], (30, 34, 40))
    if aside:
        k = [n for n, _ in names].index(FORKS[line][0])
        one = (x[-1] - x[k] - 30) / len(aside)
        c.line([(x[k] + 4, 101), (x[k] + 22, 118), (x[k] + 30 + one * (len(aside) - 1), 118)], LINES[line][0], 7)
        for i, (name, change) in enumerate(aside):
            at = x[k] + 30 + one * i
            c.disc(at, 118, 7 if change else 5, (238, 238, 230) if change else (30, 34, 40), (30, 34, 40), 2.5)
            words = SHORT.get(name, name).replace("'", "’")
            wide = font(BOLD if i == len(aside) - 1 else MEDIUM, 14).getlength(words) / SHARP
            c.box(at + 9, 111, at + 13 + wide, 126, (238, 238, 230))
            c.text(at + 11, 118, words, 14, (24, 28, 36), BOLD if i == len(aside) - 1 else MEDIUM, anchor="lm")
    eye = range(0)
    if back:
        # The way back lies below, with the names beside its stations.
        eye = range(before + 1, len(names) - 2)
        a, b = x[before], x[len(names) - 2]
        c.line([(a + 4, 101), (a + 18, 117), (b - 18, 117), (b - 4, 101)], LINES[line][0], 7)
        wide = [font(MEDIUM, 12.5).getlength(SHORT.get(n, n)) / SHARP + (22 if change else 17) for n, change in back]
        gap = (b - a - 50 - sum(wide)) / len(back)
        at = a + 30
        for (name, change), one in zip(back, wide):
            c.disc(at, 117, 8.5 if change else 5, (238, 238, 230) if change else (30, 34, 40), (30, 34, 40), 2)
            if change:
                c.text(at, 117, change, 11.5, (24, 28, 36), BOLD)
            c.box(at + (11 if change else 8), 110, at + one - 3, 125, (238, 238, 230))
            c.text(at + (13 if change else 9), 117, SHORT.get(name, name), 12.5, (24, 28, 36), MEDIUM, anchor="lm")
            at += one
            c.shape([(at + gap * .5 - 10, 117), (at + gap * .5, 111), (at + gap * .5, 123)], (30, 34, 40))
            at += gap
        for k in range(before, len(names) - 2):
            m = (x[k] + x[k + 1]) / 2
            c.shape([(m + 8, 100), (m - 5, 93), (m - 5, 107)], (30, 34, 40))
    for i, (name, change) in enumerate(names):
        c.disc(x[i], 100, (11 if i > ring or i in eye else 8) if change else 5.5, (238, 238, 230) if change else (30, 34, 40), (30, 34, 40), 2.5)
        f = font(BOLD if i in (0, len(names) - 1) else MEDIUM, 14.5)
        words = SHORT.get(name, name).replace("'", "’")
        l, t, r, b = f.getbbox(words)
        mask = Image.new("L", (r - l + 6, b - t + 6), 0)
        ImageDraw.Draw(mask).text((3 - l, 3 - t), words, font=f, fill=255)
        mask = mask.rotate(31, expand=True, resample=Image.BICUBIC)
        c.image.paste(Image.new("RGB", mask.size, (24, 28, 36)), (int((x[i] + 1) * SHARP), int(90 * SHARP - mask.height)), mask)
        if change:
            c.text(x[i], 100 if i > ring or i in eye else 118, change, 12.5, (24, 28, 36), BOLD)
    return c


# --- Posters: 504 x 370, on the wall 3.0 x 2.2 m ---

def ticket_chic(w=504, h=370):
    c = Cell(w, h, (30, 30, 34))
    c.shape([(70, 150), (400, 92), (432, 262), (102, 320)], YELLOW)
    c.shape([(74, 196), (404, 138), (411, 172), (81, 230)], (92, 48, 32))
    c.turned(330, 226, "2", 78, (92, 50, 78), 10, FJALLA)
    c.turned(196, 252, "RATP", 40, (92, 50, 78), 10)
    c.text(w / 2, 44, "TICKET CHIC", 62, (240, 90, 140), FJALLA, 460, spread=.05)
    c.text(w / 2, 342, "TICKET CHOC", 50, (90, 200, 220), FJALLA, 460, spread=.05)
    return c


def dubonnet(w=504, h=370):
    c = Cell(w, h, (196, 34, 30))
    for i, (word, ground) in enumerate((("DUBO", (26, 52, 118)), ("DUBON", (22, 90, 84)), ("DUBONNET", (24, 26, 34)))):
        y = 26 + i * 108
        c.box(26, y, 478, y + 96, ground)
        c.text(252, y + 48, word, 82, (248, 232, 190), FJALLA, 420, spread=.06)
    return c


def kandinsky(w=504, h=370):
    c = Cell(w, h, (236, 230, 214))
    c.disc(150, 150, 92, (24, 30, 70))
    c.disc(150, 150, 66, (206, 52, 40))
    c.disc(140, 142, 34, (240, 190, 60))
    c.shape([(230, 40), (318, 252), (196, 236)], (70, 132, 170))
    c.shape([(282, 96), (318, 90), (272, 262), (232, 262)], (238, 150, 60))
    c.line([(30, 262), (330, 26)], (20, 20, 24), 6)
    c.line([(62, 40), (336, 214)], (20, 20, 24), 3)
    c.line([(210, 270), (350, 150), (330, 276)], (20, 20, 24), 3)
    for x, y, r, tint in ((60, 60, 14, (70, 132, 170)), (300, 40, 20, (206, 52, 40)), (330, 250, 12, (24, 30, 70)), (60, 250, 18, (86, 140, 80))):
        c.disc(x, y, r, tint)
    c.text(28, 322, "KANDINSKY", 62, (20, 20, 24), FJALLA, 300, "lm")
    c.text(478, 60, "Centre", 26, (20, 20, 24), BOLD, anchor="rm")
    c.text(478, 88, "Georges Pompidou", 24, (20, 20, 24), BOLD, 142, anchor="rm")
    c.text(478, 310, "1er novembre 1984", 21, (20, 20, 24), BOLD, anchor="rm")
    c.text(478, 336, "28 janvier 1985", 21, (20, 20, 24), BOLD, anchor="rm")
    return c


def perrier(w=504, h=370):
    c = Cell(w, h, (20, 108, 62))
    for i in range(60):
        a = i * 2.399
        r = 14 * math.sqrt(i + 1)
        c.disc(140 + r * math.cos(a) * .8, 200 - r * math.sin(a), 3 + (i * 7) % 9, (66, 160, 104))
    c.shape([(120, 60), (160, 60), (164, 130), (196, 200), (200, 340), (80, 340), (84, 200), (116, 130)], (12, 72, 40))
    c.box(114, 44, 166, 66, (232, 226, 190))
    c.box(82, 214, 198, 288, (240, 232, 170))
    c.text(140, 251, "Perrier", 32, (20, 90, 50), FJALLA, 104)
    c.text(350, 130, "PERRIER", 66, (246, 240, 200), FJALLA, 250, spread=.02)
    c.text(350, 212, "c’est fou !", 58, YELLOW, BOLD, 250)
    return c


def tgv(w=504, h=370):
    c = Cell(w, h, (240, 122, 40))
    for i in range(9):
        c.box(0, 96 + i * 15, w, 96 + i * 15 + 1 + i, (250, 176, 96))
    c.shape([(20, 236), (120, 176), (190, 150), (504, 144), (504, 262), (40, 262)], (222, 74, 26))
    c.shape([(150, 172), (196, 158), (232, 158), (222, 190), (132, 192)], (26, 28, 34))
    c.shape([(20, 236), (504, 214), (504, 232), (28, 248)], (236, 236, 230))
    for x in range(262, 500, 50):
        c.box(x, 166, x + 34, 188, (26, 28, 34))
    c.box(0, 262, w, 272, (60, 54, 50))
    c.text(28, 50, "Gagnez du temps sur le temps.", 37, WHITE, BOLD, 450, "lm")
    c.text(28, 318, "TGV", 74, WHITE, FJALLA, anchor="lm", spread=.04)
    c.text(478, 320, "SNCF", 50, WHITE, FJALLA, anchor="rm")
    return c


def loto(w=504, h=370):
    c = Cell(w, h, (236, 236, 228))
    for i, n in enumerate((7, 13, 22, 31, 38, 45)):
        x, y = 66 + (i % 6) * 75, 92 + 34 * math.sin(i * 1.3)
        c.disc(x, y, 36, (RED, (30, 80, 160), YELLOW, (40, 140, 80), (230, 120, 40), (130, 50, 130))[i])
        c.disc(x - 3, y - 3, 23, WHITE)
        c.text(x - 3, y - 3, str(n), 30, (24, 24, 30))
    c.text(w / 2, 212, "LOTO", 104, RED, FJALLA, spread=.06)
    c.text(w / 2, 296, "C’est facile, c’est pas cher,", 34, (24, 24, 30), BOLD, 450)
    c.text(w / 2, 334, "et ça peut rapporter gros !", 34, (24, 24, 30), BOLD, 450)
    return c


def minitel(w=504, h=370):
    c = Cell(w, h, (24, 46, 92))
    c.shape([(60, 80), (270, 80), (286, 268), (44, 268)], (166, 140, 112))
    c.box(80, 98, 250, 226, (18, 20, 20))
    for i, words in enumerate(("ANNUAIRE", "ÉLECTRONIQUE", "", "nom: DUPONT", "ville: PARIS")):
        c.text(92, 116 + i * 22, words, 19, (210, 216, 210), MEDIUM, anchor="lm")
    c.shape([(44, 268), (286, 268), (304, 306), (26, 306)], (140, 116, 92))
    c.text(396, 104, "Minitel", 54, WHITE, BOLD, 180)
    c.text(396, 164, "Composez", 27, WHITE, MEDIUM)
    c.text(396, 206, "le 11", 62, YELLOW, FJALLA)
    c.text(396, 262, "L’annuaire chez vous.", 23, WHITE, MEDIUM, 190)
    c.box(0, 326, w, 370, YELLOW)
    c.text(w / 2, 348, "PTT TÉLÉCOMMUNICATIONS", 30, (24, 46, 92), BOLD, 460, spread=.04)
    return c


def mondial(w=504, h=370):
    c = Cell(w, h, (214, 214, 208))
    c.box(0, 0, w, 176, (28, 60, 130))
    c.shape([(40, 196), (74, 150), (150, 136), (206, 96), (330, 96), (392, 142), (460, 156), (470, 206), (40, 212)], (206, 40, 36))
    c.shape([(166, 138), (212, 106), (258, 106), (258, 140)], (36, 40, 48))
    c.shape([(270, 106), (326, 106), (374, 142), (270, 140)], (36, 40, 48))
    for x in (132, 382):
        c.disc(x, 206, 35, (26, 26, 30))
        c.disc(x, 206, 19, (186, 188, 190))
    c.text(w / 2, 40, "MONDIAL DE L’AUTOMOBILE", 45, WHITE, FJALLA, 460, spread=.02)
    c.text(w / 2, 280, "PARIS  4-14 OCTOBRE 1984", 40, (24, 24, 30), FJALLA, 450, spread=.03)
    c.text(w / 2, 332, "PORTE DE VERSAILLES", 30, (24, 24, 30), BOLD, 430, spread=.06)
    return c


POSTERS = [ticket_chic, dubonnet, kandinsky, perrier, tgv, loto, minitel, mondial]


def main():
    cells = {"poster_%d" % i: draw() for i, draw in enumerate(POSTERS)}
    for line in LINES:
        names = [n for n, _ in stations(line)]
        cells |= {n: plate(n) for n in names if n not in cells}
        ends = ends_of(line)
        cells |= {"%s to %s" % (line, n): direction(line, SHORT.get(n, n)) for n in reversed(ends)}
        cells |= {line + " terminus": direction(line, "Terminus", small="ARRIVÉE"), "plan " + line: plan(line)}
        if line in FORKS:
            # Before the fork the trains go to both ends.
            cells |= {"%s to %s / %s" % (line, *ends[1:]): direction(line, " / ".join(SHORT.get(n, n) for n in ends[1:]))}
        cells |= {line + " change": direction(line, " / ".join([SHORT.get(ends[0], ends[0]), " – ".join(SHORT.get(n, n) for n in ends[1:])]) if line in FORKS else (" / " if sum(len(SHORT.get(n, n)) for n in ends) > 40 else " – ").join(SHORT.get(n, n) for n in ends),
                                              small="CORRESPONDANCE")}
    cells |= {"nord " + n: tiled(n, green) for n, green in NORD.items()}
    cells |= {"nord to " + n: leads_to(n.upper()) for n in ("Montmartre", "Montparnasse")}
    cells |= {"METROPOLITAIN": front("METROPOLITAIN")}
    cells |= {"SORTIE": small("SORTIE"), "ENTRÉE": small("ENTRÉE"), "GUICHET": small("GUICHET", (226, 216, 160), (28, 84, 58)),
              "PASSAGE INTERDIT": small("PASSAGE INTERDIT", RED, WHITE), "ACCÈS AUX QUAIS": small("ACCÈS AUX QUAIS"),
              "LIMITE": small("LIMITE DE VALIDITÉ DES BILLETS", (226, 226, 218), (30, 34, 60), 504, 60, 34)}
    x = y = tall = 0
    places = {}
    order = sorted(cells.items(), key=lambda q: (-q[1].h, -q[1].w))
    for name, c in order:
        if x + c.w + GAP > WIDE:
            x, y, tall = 0, y + tall, 0
        places[name] = (x + GAP // 2, y + GAP // 2, c.w, c.h)
        x += c.w + GAP
        tall = max(tall, c.h + GAP)
    high = math.ceil((y + tall) / 256) * 256
    sheet = Image.new("RGB", (WIDE, high), (90, 90, 90))
    for name, c in order:
        # Its edge goes on into the gap.
        px, py, _, _ = places[name]
        picture = c.image.resize((c.w, c.h), Image.LANCZOS)
        sheet.paste(picture.resize((c.w + GAP, c.h + GAP)), (px - GAP // 2, py - GAP // 2))
        sheet.paste(picture, (px, py))
    out = ROOT / "assets" / "trains" / "station_signs.png"
    sheet.save(out, optimize=True)
    lines = ["class_name StationSigns", "## Where each sign lies in assets/trains/station_signs.png (0 to 1). Made by tools/station_signs.py: never edit it.", "",
             "const POSTERS := %d" % len(POSTERS), "const AT := {"]
    for name in cells:
        px, py, w, h = places[name]
        lines.append('\t"%s": Rect2(%.6f, %.6f, %.6f, %.6f),' % (name, px / WIDE, py / high, w / WIDE, h / high))
    lines += ["}", ""]
    (ROOT / "scripts" / "rail" / "station_signs.gd").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("%d signs, %d of %d rows used, %.0f KB" % (len(cells), y + tall, high, out.stat().st_size / 1e3))


if __name__ == "__main__":
    main()
