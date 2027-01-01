"""The French names under which the GPS finds the famous buildings: writes scripts/ui/monuments.gd from the table below and the places in docs/LANDMARKS.md. No bake is needed.

    python tools/monument_names.py            writes the file anew (after a new landmark, or a change below)
    python tools/monument_names.py --check    only says whether it is up to date, and whether every landmark of the list has a line here

A line of NAMES:   model: Name | other words that find it
  model   as in docs/LANDMARKS.md, which knows where it stands. Two lines may have the same one (the Conciergerie and the Palais de Justice). "@x,z" instead: a place of its own, in the game's x and z or in Lambert 93.
  Name    as people called it in 1984, in French. "=Name": the map has it already (CityMap.PLACES or LOCAL_PLACES), and "-": nobody looks for it by name (a part of something, a hall that stands where a newer tower is today).
The arrondissement or the town is worked out here. ParisPlaces reads the result."""
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST, OUT = ROOT / "docs" / "LANDMARKS.md", ROOT / "scripts" / "ui" / "monuments.gd"
TOWNS, DISTRICTS, MAP = ROOT / "tools" / "paris" / "towns.json", ROOT / "scripts" / "paris" / "paris_districts.gd", ROOT / "scripts" / "ui" / "city_map.gd"
L93 = (652000, 6861800)

NAMES = """
# Large churches
notre_dame: =Notre-Dame
sainte_chapelle: Sainte-Chapelle
sacre_coeur: =Sacré-Cœur
madeleine: =Madeleine
sulpice: Église Saint-Sulpice
eustache: =Saint-Eustache
germain: =Saint-Germain-des-Prés
auxerrois: Église Saint-Germain-l’Auxerrois
severin: Église Saint-Séverin
etienne: Église Saint-Étienne-du-Mont
val_de_grace: Église du Val-de-Grâce
sorbonne: Chapelle de la Sorbonne | richelieu
salpetriere: Chapelle de la Salpêtrière | saint-louis
jacques: Tour Saint-Jacques
trinite: Église de la Trinité | sainte
augustin: Église Saint-Augustin
vincent_paul: Église Saint-Vincent-de-Paul
philippe: Église Saint-Philippe-du-Roule
pierre_chaillot: Église Saint-Pierre-de-Chaillot
american: Cathédrale américaine | american cathedral sainte-trinite
odile: Église Sainte-Odile
jean_montmartre: Église Saint-Jean de Montmartre | abbesses
christophe_villette: Église Saint-Jacques-Saint-Christophe | villette
ambroise: Église Saint-Ambroise
croix: Église Notre-Dame-de-la-Croix | menilmontant
belleville: Église Saint-Jean-Baptiste de Belleville
joseph: Église Saint-Joseph-des-Nations
montrouge: Église Saint-Pierre de Montrouge | alesia
anne: Église Sainte-Anne de la Butte-aux-Cailles
gare: Église Notre-Dame-de-la-Gare | jeanne-d'arc
lambert: Église Saint-Lambert de Vaugirard
clignancourt: Église Notre-Dame de Clignancourt
charonne: Église Saint-Germain de Charonne
auteuil: Église Notre-Dame d’Auteuil
esprit: =Saint-Esprit
gentilly: Église du Sacré-Cœur
vincennes_chapel: Sainte-Chapelle de Vincennes
mosquee: Grande Mosquée de Paris | mosque
marie_batignolles: Église Sainte-Marie des Batignolles
gros_caillou: Église Saint-Pierre du Gros-Caillou
gervais: Église Saint-Gervais | protais
paul_louis: Église Saint-Paul-Saint-Louis
clotilde: Basilique Sainte-Clotilde | eglise
roch: Église Saint-Roch
nicolas: Église Saint-Nicolas-du-Chardonnet
julien: Église Saint-Julien-le-Pauvre
nicolas_champs: Église Saint-Nicolas-des-Champs
martin_champs: Prieuré Saint-Martin-des-Champs | eglise arts et metiers
merri: Église Saint-Merri
laurent: Église Saint-Laurent
louis_ile: Église Saint-Louis-en-l’Île
leu: Église Saint-Leu-Saint-Gilles
medard: Église Saint-Médard | mouffetard
pierre_montmartre: Église Saint-Pierre de Montmartre
xavier: Église Saint-François-Xavier
jeanne_arc: Basilique Sainte-Jeanne-d’Arc | saint-denys de la chapelle eglise
lorette: Église Notre-Dame-de-Lorette
michel_batignolles: Église Saint-Michel des Batignolles
antoine_padoue: Église Saint-Antoine-de-Padoue
christophe: Église Saint-Christophe de Javel
eugene: Église Saint-Eugène | sainte-cecile
victoires: Basilique Notre-Dame-des-Victoires | eglise
pierre_neuilly: Église Saint-Pierre de Neuilly
perpetuel: Basilique Notre-Dame-du-Perpétuel-Secours | eglise
bernard: Église Saint-Bernard de la Chapelle
nd_champs: Église Notre-Dame-des-Champs
grace_passy: Église Notre-Dame-de-Grâce de Passy
ferdinand: Église Saint-Ferdinand des Ternes
marguerite: Église Sainte-Marguerite
leon: Église Saint-Léon
honore_nouvelle: Nouvelle église Saint-Honoré-d’Eylau
denys_sacrement: Église Saint-Denys-du-Saint-Sacrement
thomas_aquin: Église Saint-Thomas-d’Aquin
travail: Église Notre-Dame-du-Travail
haut_pas: Église Saint-Jacques-du-Haut-Pas
baptiste_grenelle: Église Saint-Jean-Baptiste de Grenelle
blancs_manteaux: Église Notre-Dame-des-Blancs-Manteaux
elisabeth: Église Sainte-Élisabeth | temple hongrie
eloi: Église Saint-Éloi
rosaire: Église Notre-Dame-du-Rosaire
assomption_passy: Église de l’Assomption de Passy | notre-dame
gabriel: Église Saint-Gabriel
ignace: Église Saint-Ignace
hippolyte: Église Saint-Hippolyte
fatima: Église Notre-Dame-de-Fatima | portugaise
salette: Église Notre-Dame de la Salette
quinze_vingts: Église Saint-Antoine des Quinze-Vingts
georges: Église Saint-Georges de la Villette
bonne_nouvelle: Église Notre-Dame-de-Bonne-Nouvelle
clichy: Église Saint-Vincent-de-Paul
justin: Église Saint-Justin
baptiste_neuilly: Église Saint-Jean-Baptiste
jacques_montrouge: Église Saint-Jacques-le-Majeur
saint_mande: Église Notre-Dame
pierre_charenton: Église Saint-Pierre
famille: Église de la Sainte-Famille
pontmain: Église Notre-Dame de Pontmain
pagoda: Pagode de Vincennes | temple bouddhiste lac daumesnil pagoda

# Smaller churches and chapels
assomption: Église de l’Assomption | polonaise notre-dame
condorcet: Église Saint-Louis-d’Antin
condorcet: Lycée Condorcet
carmes: Église Saint-Joseph-des-Carmes | institut catholique
expiatoire: Chapelle expiatoire | louis xvi square
nevsky: Cathédrale Saint-Alexandre-Nevsky | russe orthodoxe eglise russian
grec: Cathédrale grecque Saint-Étienne | orthodoxe
armen: Cathédrale arménienne Saint-Jean-Baptiste
sales_old: Ancienne église Saint-François-de-Sales
sales_new: Nouvelle église Saint-François-de-Sales
monceau: Église Saint-Charles de Monceau
eylau: Ancienne église Saint-Honoré-d’Eylau
marcel_hopital: Église Saint-Marcel
thomas: Église Saint-Martin-des-Champs
artisan: Église Saint-Joseph-Artisan | allemands
dominique: Église Saint-Dominique
genevieve_carrieres: Église Sainte-Geneviève des Grandes-Carrières
helene: Église Sainte-Hélène
epinettes: Église Saint-Joseph des Épinettes
andre: Église Saint-André de l’Europe | antin
bosco: Église Saint-Jean-Bosco
coeur: Église du Cœur-Eucharistique de Jésus
cyrille: Église Saint-Cyrille-et-Saint-Méthode
chantal: Église Sainte-Jeanne-de-Chantal
medaille: Chapelle de la Médaille miraculeuse | rue du bac
missions: Chapelle des Missions étrangères
laennec: Hôpital Laennec | chapelle
compassion: Chapelle Notre-Dame de la Compassion | saint-ferdinand orleans
consolation: Chapelle Notre-Dame de Consolation | bazar de la charite
columbarium: Crématorium du Père-Lachaise | columbarium
chapelle_lachaise: Chapelle du Père-Lachaise
louis_vincennes: Église Saint-Louis
liban: Église Notre-Dame du Liban | maronite
ephrem: Église Saint-Éphrem | syriaque
archanges: Église des Saints-Archanges | roumaine beauvais
francois_assise: Église Saint-François-d’Assise | mouzaia
otages: Église Notre-Dame-des-Otages
immaculee: Église de l’Immaculée-Conception
bon_pasteur: Église du Bon-Pasteur
jb_salle: Église Saint-Jean-Baptiste-de-la-Salle
rosalie: Église Sainte-Rosalie
albert_grand: Église Saint-Albert-le-Grand
claire: Église Sainte-Claire
foyers: Église Notre-Dame des Foyers
bon_conseil: Église Notre-Dame du Bon-Conseil
assomption_buttes: Église Notre-Dame-de-l’Assomption
port_royal: Abbaye de Port-Royal | chapelle maternite baudelocque
tenon: Hôpital Tenon | chapelle
stlouis_chapel: Chapelle de l’hôpital Saint-Louis
auteuil_apprentis: Orphelins-Apprentis d’Auteuil | chapelle sainte-therese
sacrement: Chapelle Notre-Dame du Saint-Sacrement
espagnole: Église espagnole | iglesia
croix_armen: Cathédrale Sainte-Croix-de-Paris | armenienne catholique saint-jean-saint-francois
vladimir: Cathédrale Saint-Vladimir-le-Grand | ukrainienne eglise
serge: Église Saint-Serge | russe orthodoxe
docteurs: Église des Trois-Saints-Docteurs | russe orthodoxe
irenee: Église Saint-Irénée | orthodoxe
source: Abbaye Sainte-Marie | benedictins
issy_chapelle: Chapelle du séminaire Saint-Sulpice
issy_etienne: Église Saint-Étienne
vanves: Église Saint-Rémy
malakoff: Église Notre-Dame
gentilly_saturnin: Église Saint-Saturnin
ivry_esperance: Église Notre-Dame de l’Espérance | saint-pierre-saint-paul
agnes: Église Sainte-Agnès
anges: Église des Saints-Anges-Gardiens
pantin_germain: Église Saint-Germain
bagnolet: Église Saint-Leu-Saint-Gilles
lilas_rosaire: Église Notre-Dame-du-Rosaire
bernadette: Église Sainte-Bernadette
isabelle: Église de la Bienheureuse-Isabelle
jacques_neuilly: Église Saint-Jacques
claude_bernard_chapel: Chapelle Claude-Bernard
bon_secours_armees: Chapelle du Bon-Secours
janson_chapel: Lycée Janson-de-Sailly | chapelle
belleville_low: Chapelle Notre-Dame de Belleville
bon_secours_plantes: Hôpital Notre-Dame de Bon-Secours | chapelle
valmy: Chapelle Notre-Dame de Valmy | conflans
bonne_delivrance: Chapelle Notre-Dame de la Bonne-Délivrance
paix_soult: Chapelle Notre-Dame de la Paix
anges_vaugirard: Chapelle Notre-Dame des Anges
lys_blomet: Chapelle Notre-Dame du Lys
grace_fondary: Chapelle Notre-Dame-de-Grâce
charles_simon: Hôpital de la Croix-Saint-Simon | chapelle saint-charles
joseph_cluny: Chapelle Saint-Joseph de Cluny
louis_alfort: Chapelle Saint-Louis
marc_malakoff: Chapelle Saint-Marc
paul_plaisance: Chapelle Saint-Paul
pierre_paul_tissandier: Chapelle Saint-Pierre-Saint-Paul
pierre_stsulpice: Chapelle du lycée Saint-Sulpice | saint-pierre
remi_vingts: Chapelle Saint-Rémi | quinze-vingts
sauveur_issy: Chapelle Saint-Sauveur | hospice petits menages
yves_foyer: Chapelle Saint-Yves
bernadette_auteuil: Chapelle Sainte-Bernadette
velankany: Chapelle Sainte-Bernadette | velankany
jeanne_reille: Chapelle Sainte-Jeanne-d’Arc | franciscaines
conflans_chapel: Chapelle de Conflans
jesus_enfant: Chapelle de Jésus-Enfant
boucicaut_chapel: Hôpital Boucicaut | chapelle
vincent_hopital: Hôpital Saint-Vincent-de-Paul | chapelle
chardon_lagache: Hôpital Chardon-Lagache | chapelle
joseph_hopital: Hôpital Saint-Joseph | chapelle
france_malakoff: Chapelle de l’école Notre-Dame de France
blomet_chapel: Clinique Blomet | chapelle
dominicaines_charles: Chapelle des Dominicaines | saint-charles
loriettes: Chapelle des Loriettes
auxiliatrices: Chapelle des Sœurs auxiliatrices
jean_dieu: Clinique Saint-Jean-de-Dieu | chapelle
christ_mediateur: Chapelle du Christ-Médiateur
clos_sacre: Chapelle du Clos-Sacré-Cœur
corpus_christi: Chapelle du Corpus-Christi
marie_reparatrice: Couvent de Marie-Réparatrice | chapelle
visitation: Couvent de la Visitation | monastere chapelle
grace_hospital: Chapelle de l’hôpital du Val-de-Grâce
coreenne: Chapelle de la rue Boissonade | coreenne
charite_malar: Chapelle des Filles de la Charité | malar
lalique: Chapelle Notre-Dame de Fidélité | lalique
assomption_violet: Chapelle des Petites Sœurs de l’Assomption
annonciation_honore: Couvent de l’Annonciation | dominicains chapelle
francois_rose: Couvent Saint-François | franciscains chapelle
martyrium: Martyrium de Saint-Denis | crypte chapelle
benoit_priory: Prieuré Saint-Benoît | benedictines montmartre chapelle
adventiste_neuilly: Église adventiste
armenienne_issy: Église arménienne Sainte-Marie
roumaine_ribera: Église roumaine Saint-Georges
auxiliatrice_clichy: Église Notre-Dame-Auxiliatrice
nazareth_lecourbe: Église Notre-Dame de Nazareth
coptes: Église copte | notre-dame coptes
pauvres_issy: Église Notre-Dame-des-Pauvres
benoit_issy: Église Saint-Benoît
bruno_issy: Église Saint-Bruno
francois_vanves: Église Saint-François-d’Assise
deux_moulins: Église Saint-Jean-des-Deux-Moulins
joseph_raymond: Église Saint-Joseph-Saint-Raymond
sava: Église Saint-Sava | serbe orthodoxe
seraphin: Église Saint-Séraphin-de-Sarov | russe orthodoxe
genevieve_auteuil: Église Sainte-Geneviève d’Auteuil
reine_levallois: Église Sainte-Reine
mariavite: Église mariavite Sainte-Marie
presentation: Église de la Présentation | russe orthodoxe olivier de serres
evangelique_issy: Église évangélique arménienne
croix_thouin: Chapelle Sainte-Croix | armeniens thouin

# Protestant churches, synagogues and others
oratoire: Oratoire du Louvre | temple protestant
synagogue: Grande Synagogue | victoire
temple_marais: Temple du Marais | sainte-marie protestant
pentemont: Temple de Pentemont | protestant
billettes: Église des Billettes | cloitre lutherienne
american_quay: Église américaine | american church
redemption: Temple de la Rédemption | protestant
pavee: Synagogue de la rue Pavée | guimard agoudas hakehilos
tournelles: Synagogue des Tournelles
nazareth: Synagogue de Nazareth
buffault: Synagogue de la rue Buffault
roquepine: Temple du Saint-Esprit | protestant roquepine
annonciation: Temple de l’Annonciation | protestant
temple_etoile: Temple de l’Étoile | protestant
temple_batignolles: Temple des Batignolles | protestant
temple_belleville: Temple de Belleville | protestant
swedish: Église suédoise | svenska kyrkan
scientist: Église du Christ scientiste
adventist: Église adventiste
antoinist: Temple antoiniste
copernic: Synagogue Copernic

# Monuments, statues and fountains
arc: =Arc de Triomphe
eiffel: =Tour Eiffel
pantheon: =Panthéon
@-942,-818: Arc du Carrousel | triomphe
denis: Porte Saint-Denis
martin: Porte Saint-Martin
vendome: Colonne Vendôme
july: Colonne de Juillet | bastille
concorde: Obélisque de la Concorde
column_north: Colonnes du Trône | barriere vincennes
denfert: Barrière d’Enfer | catacombes pavillons
villette: Rotonde de la Villette | stalingrad
rotonde: Rotonde du parc Monceau
lutece: Arènes de Lutèce
fountain: Fontaine Saint-Sulpice
lions: Fontaine aux Lions de Nubie | villette
sibylle: Temple de la Sibylle | buttes-chaumont belvedere
republique: Monument à la République | marianne statue
nation: Le Triomphe de la République | dalou statue
lion: Lion de Belfort
liberty: Statue de la Liberté | grenelle cygnes liberty
louis14: Statue de Louis XIV | victoires 14
henri: Statue d’Henri IV | pont neuf 4
place_des_vosges: =Place des Vosges
jeanne: Statue de Jeanne d’Arc, place des Pyramides
moncey: Monument au maréchal Moncey | clichy statue
saint_michel: Fontaine Saint-Michel
palmier: Fontaine du Palmier | chatelet colonne
innocents: Fontaine des Innocents
quatre_parties: Fontaine de l’Observatoire | quatre-parties-du-monde carpeaux
medicis: Fontaine Médicis
stravinsky: Fontaine Stravinsky | tinguely niki
varsovie: Fontaines de Varsovie | trocadero jardins
marly_north: Chevaux de Marly
marly_south: -
charlemagne: Statue de Charlemagne
foch: Statue du maréchal Foch
balzac: Statue de Balzac, par Rodin | vavin
danton: Statue de Danton
metro_abbesses: Métro Abbesses | guimard station
metro_dauphine: Édicule Guimard | metro station
marcel: Statue d’Étienne Marcel
clemenceau: Statue de Clemenceau
joffre: Statue du maréchal Joffre
albert: Statue d’Albert Ier
washington: Statue de George Washington
bolivar: Statue de Simón Bolívar
ney: Statue du maréchal Ney
gallieni: Statue de Gallieni
vauban: Statue de Vauban
grasse: Statue de l’amiral de Grasse | trocadero
fusilles_cascade: Mémorial des fusillés de la Cascade | bois de boulogne resistance
fayolle: Statue du maréchal Fayolle
mangin: Statue du général Mangin
leclerc: Statue du général Leclerc
diderot: Statue de Diderot
montaigne: Statue de Montaigne
comte: Monument à Auguste Comte | statue
beaumarchais: Statue de Beaumarchais
balzac_friedland: Statue de Balzac, par Falguière | friedland
dumas: Monument à Alexandre Dumas | statue
dumas_fils: Monument à Alexandre Dumas fils | statue
sarah: Statue de Sarah Bernhardt
alphand: Monument à Alphand | statue
pasteur: Monument à Pasteur | statue breteuil
jeanne_augustin: Statue de Jeanne d’Arc, place Saint-Augustin
france: La France renaissante | statue bir-hakeim
zouave: Zouave de l’Alma | statue pont
genevieve: Statue de sainte Geneviève | tournelle
athena: Statue d’Athéna | porte doree
vierge: Fontaine de la Vierge | notre-dame
moliere: Fontaine Molière
saisons: Fontaine des Quatre-Saisons
louvois: Fontaine Louvois
rondpoint: Rond-Point des Champs-Élysées | fontaines
malraux: Fontaines de la place André-Malraux | theatre francais
eboue: Fontaine aux Lions de Daumesnil | felix eboue chateau d'eau
hugo: Fontaine Victor-Hugo
gavarni: Monument à Gavarni | saint-georges
aux_morts: Monument aux morts du Père-Lachaise | bartholome
mur_federes: Mur des Fédérés | commune
tomb_thiers: Tombeau de Thiers | tombe
cone_beaujour: Tombeau de Félix de Beaujour | tombe
abelard: Tombeau d’Héloïse et Abélard | tombe
casimir_perier: Tombeau de Casimir Perier | tombe
demidoff: Tombeau de la comtesse Demidoff | tombe
victimes_revolutions: Monument aux victimes des révolutions | travailleurs municipaux
tombs_gate: -
@655345,6862475: Tombe du baron Haussmann | tombeau
@655333,6862473: Tombe d’Alfred de Musset | tombeau
@655293,6862458: Tombe de Colette | tombeau
@655305,6862455: Tombe de Rossini | tombeau
@655380,6862389: Tombe de Sarah Bernhardt | tombeau
tombs_chopin: -
@655449,6862390: Tombe de Chopin | tombeau
@655520,6862309: Tombe de Jim Morrison | tombeau doors
@655457,6862490: Tombe de Géricault | tombeau
tombs_poets: -
@655476,6862699: Tombe de Balzac | tombeau
@655482,6862696: Tombe de Gérard de Nerval | tombeau
@655499,6862690: Tombe de Delacroix | tombeau
@655474,6862670: Tombe de Michelet | tombeau
@655378,6862649: Tombe de Bizet | tombeau
tombs_hill: -
@655600,6862513: Tombes de Molière et de La Fontaine | tombeau
@655731,6862481: Tombe de Victor Noir | tombeau
@655673,6862514: Tombe de Blanqui | tombeau
@655573,6862636: Tombe d’Allan Kardec | tombeau
@655648,6862404: Tombe de Parmentier | tombeau
tombs_marshals: -
@655725,6862277: Tombe du maréchal Masséna | tombeau
@655735,6862283: Tombe du maréchal Murat | tombeau
@655574,6862256: Tombe de Ferdinand de Lesseps | tombeau
tomb_wilde: Tombe d’Oscar Wilde | tombeau
tomb_proust: Tombe de Marcel Proust | tombeau
camps: Monuments aux déportés | camps auschwitz buchenwald ravensbruck mauthausen
@655898,6862351: Tombe d’Édith Piaf | tombeau
tombs_montmartre: Cimetière de Montmartre | tombes
@650981,6865345: Tombe d’Émile Zola | tombeau
@650944,6865529: Tombe d’Alexandre Dumas fils | tombeau
@650866,6865411: Tombe de Stendhal | tombeau beyle
@650766,6865645: Tombe d’Offenbach | tombeau
@650946,6865457: Tombe de Heinrich Heine | tombeau henri
tombs_montparnasse: Cimetière du Montparnasse | tombes
@650716,6859915: Tombe de Baudelaire | tombeau cenotaphe
moulin_charite: Moulin de la Charité | cimetiere montparnasse
deportation: Mémorial de la Déportation
shoah: Mémorial du Martyr juif inconnu | shoah
lux_queens_west: -
lux_queens_east: -
lux_parterre: Jardin du Luxembourg | statues reines bassin
lux_east: -
lux_west: -
lux_south_west: -
tui_gate: -
tui_basin: -
tui_pools: Jardin des Tuileries | statues bassin
tui_round: -
tui_east: -
carrousel_statues: -
jean_sans_peur: Tour Jean-sans-Peur
garibaldi: Statue de Garibaldi
franklin: Statue de Benjamin Franklin
mickiewicz: Monument à Mickiewicz | statue bourdelle
garnier: Monument à Francis Garnier | statue
jeanne_marcel: Statue de Jeanne d’Arc, boulevard Saint-Marcel
pinel: Statue de Philippe Pinel
berlioz: Statue de Berlioz
serpollet: Monument à Léon Serpollet | statue
daubenton: Statue de Daubenton
barye: Monument à Barye | statue
steinlen: Monument à Steinlen | statue
naumachie: Naumachie du parc Monceau | colonnade
cuvier: Fontaine Cuvier
mars: Fontaine de Mars
gaillon: Fontaine Gaillon
fellah: Fontaine du Fellah | egyptienne
mire: Mire de l’Observatoire | montsouris arago
pavillon_indes: Pavillon des Indes
temple_reuilly: Temple de Reuilly | arboretum
wm_montrouge: Monument aux morts
wm_saintmande: Monument aux morts
wm_levallois: Monument aux morts
wm_lilas: Monument aux morts
wm_gentilly: Monument aux morts
wm_kremlin: Monument aux morts
wm_vincennes: Monument aux morts
wm_neuilly: Monument aux morts
wm_clichy: Monument aux morts
wm_pantin: Monument aux morts
wm_pre: Monument aux morts
wm_malakoff: Monument aux morts
wm_vanves: Monument aux morts
wm_issy: Monument aux morts
wm_clichy_wall: -
vosges_fountain_nw: -
vosges_fountain_ne: -
vosges_fountain_sw: -
vosges_fountain_se: -
concorde_fountains: Fontaines de la Concorde
concorde_towns: -
concorde_columns: -
golden_figures: -
fayette_washington: Monument à La Fayette et Washington | statue
fayette_louvre: Statue de La Fayette | cour napoleon louvre
rochambeau: Statue de Rochambeau
writers: -
louis13: Statue de Louis XIII | vosges 13

# Bridges
bridge_concorde: Pont de la Concorde
alexandre: Pont Alexandre-III | 3
bridge_neuf: Pont Neuf
bridge_neuf_2: -
bridge_bir_hakeim: Pont de Bir-Hakeim
bridge_arts: Pont des Arts | passerelle
bridge_iena: Pont d’Iéna
bridge_carrousel: Pont du Carrousel
bridge_royal: Pont Royal
bridge_au_change: Pont au Change
bridge_saint_michel: Pont Saint-Michel
bridge_marie: Pont Marie
bridge_mirabeau: =Pont Mirabeau
bridge_alma: Pont de l’Alma
bridge_alexandre_iii: -
bridge_louis_philippe: Pont Louis-Philippe
bridge_tournelle: Pont de la Tournelle
bridge_austerlitz: Pont d’Austerlitz
bridge_bercy: Pont de Bercy
bridge_tolbiac: =Pont de Tolbiac
bridge_national: =Pont National
bridge_petit_pont_cardinal: Petit-Pont
bridge_invalides: Pont des Invalides
bridge_sully: Pont de Sully
bridge_sully_2: -
bridge_notre_dame: Pont Notre-Dame
bridge_arcole: Pont d’Arcole
bridge_au_double: Pont au Double
bridge_saint_louis: Pont Saint-Louis
bridge_archeveche: Pont de l’Archevêché
bridge_foot_debilly: Passerelle Debilly | pont
bridge_foot_leopold_sedar: Passerelle de Solférino | pont senghor
bridge_grenelle_cadets_de: Pont de Grenelle
bridge_garigliano: Pont du Garigliano
bridge_issy_les_moulineaux: Pont d’Issy
bridge_courbevoie: Pont de Courbevoie
bridge_marechal_juin: -
bridge_levallois: Pont de Levallois
bridge_asnieres: Pont d’Asnières
bridge_conflans_aval: =Pont de Conflans
bridge_conflans_amont: -
bridge_ivry: =Pont d’Ivry
bridge_charenton: =Pont de Charenton
bridge_foot_d_ivry: Passerelle d’Ivry
bridge_foot_de_charenton: Passerelle de Charenton
bridge_foot_d_alfortville: Passerelle d’Alfortville
bridge_morland: Pont Morland | arsenal
bridge_voi_mazas: -
bridge_maria_casares: -
bridge_helene_duc: Pont tournant de la Grange-aux-Belles | canal saint-martin
bridge_bernadette_lafont: Pont tournant de la rue Dieu | canal saint-martin
bridge_foot_arletty: Passerelle de la Grange-aux-Belles | canal saint-martin hotel du nord atmosphere
bridge_foot_michele_morgan: -
bridge_foot_emmanuelle_riva: -
bridge_foot_maria_schneider: -
bridge_foot_jane_birkin: -
bridge_foot_jim_morrison: -
bridge_maria_pacome: -
bridge_r_de_crimee: Pont levant de la rue de Crimée | canal ourcq villette
bridge_r_de_l: -
bridge_foot_de_la: -
bridge_foot_de_crimee: -
bridge_boulevard_macdonald: -
bridge_av_corentin_cariou: -
bridge_boulevard_macdonald_l_ourcq: -
bridge_avenue_du_general: -
bridge_delizy: -

# Palaces, museums, schools, hospitals
louvre: =Louvre
opera: =Opéra Garnier
justice: Palais de Justice | tribunal
@-23,-195: Conciergerie | marie-antoinette tour de l'horloge
institut: Institut de France | academie francaise coupole
luxembourg: Palais du Luxembourg | senat
royal: Palais-Royal | jardin
elysee: Palais de l’Élysée | president
dome: Dôme des Invalides | tombeau napoleon
ecole: =École militaire
observatoire: =Observatoire
bourse: Palais Brongniart | bourse de paris
exchange: Bourse de commerce
town_hall: Mairie du 1er | hotel de ville premier 1
mairie_19: Mairie du 19e | hotel de ville dix-neuvieme 19
grand_palais: =Grand Palais
petit_palais: Petit Palais | musee
orsay: =Orsay
castle: =Château de Vincennes
bagatelle: =Bagatelle
moulin_rouge: Moulin-Rouge | cabaret french cancan
radet: =Le Radet
moulin: =Moulin de Longchamp
city_hall: =Hôtel de Ville
invalides: Hôtel des Invalides | musee de l'armee
sorbonne_halls: Sorbonne | universite
bourbon: Palais Bourbon | assemblee nationale chambre des deputes
marine: Hôtel de la Marine | ministere garde-meuble
crillon: Hôtel de Crillon | palace
place_vendome: =Place Vendôme
rivoli_1: Arcades de la rue de Rivoli
rivoli_2: -
rivoli_3: -
rivoli_4: -
rivoli_5: -
rivoli_6: -
rivoli_7: -
rivoli_8: -
rivoli_9: -
rivoli_10: -
rivoli_11: -
castiglione_west: -
castiglione_east: -
commerce: Tribunal de commerce
blutefin: Moulin de la Galette | blute-fin
dauphine_north: Place Dauphine, les deux pavillons | pont neuf
dauphine_south: -
place_des_victoires: -
comedie: Comédie-Française | theatre francais salle richelieu
abbey: Val-de-Grâce | abbaye hopital
monnaie: Hôtel de la Monnaie | musee
hoteldieu: Hôtel-Dieu | hopital
prefpolice: Préfecture de police | quai des orfevres
matignon: Hôtel Matignon | premier ministre
quaidorsay: Ministère des Affaires étrangères | quai d'orsay
lassay: Hôtel de Lassay | president assemblee
brienne: Hôtel de Brienne | ministere de la defense guerre
defense: Ministère de la Défense | guerre
beauvau: Ministère de l’Intérieur | place beauvau
banque: Banque de France
comptes: Cour des comptes
cdc: Caisse des dépôts
salm: Hôtel de Salm | musee de la legion d'honneur
soubise: Archives nationales | hotel de soubise
rohan: Hôtel de Rohan | archives
carnavalet: Musée Carnavalet | hotel histoire de paris
sale: Hôtel Salé | musee picasso
sens: Hôtel de Sens | bibliotheque forney
sully: Hôtel de Sully
aumont: Hôtel d’Aumont | tribunal administratif
beauvais: Hôtel de Beauvais
aignan: Hôtel de Saint-Aignan
guenegaud: Hôtel de Guénégaud | musee de la chasse
hotel_lambert: Hôtel Lambert
lauzun: Hôtel de Lauzun
cluny: Musée de Cluny | hotel thermes moyen age
biron: Musée Rodin | hotel biron
richelieu: Bibliothèque nationale | richelieu
arsenal: Bibliothèque de l’Arsenal
pavarsenal: Pavillon de l’Arsenal
artsmetiers: Arts et Métiers | conservatoire national musee cnam
college: Collège de France
droit: Faculté de droit | pantheon universite
mairie5: Mairie du 5e | hotel de ville cinquieme 5
bsg: Bibliothèque Sainte-Geneviève
beauxarts: École des Beaux-Arts
malaquais: -
medecine: Faculté de médecine | ecole
cordeliers: Couvent des Cordeliers | refectoire
henri4: Lycée Henri-IV | tour clovis 4
louislegrand: Lycée Louis-le-Grand
mines: École des Mines
art: Institut d’art et d’archéologie | michelet
galliera: Palais Galliera | musee de la mode
orangerie: Musée de l’Orangerie | nympheas monet
jeupaume: Musée du Jeu de paume | impressionnistes
guimet: Musée Guimet | arts asiatiques
jacquemart: Musée Jacquemart-André
camondo: Musée Nissim-de-Camondo
cernuschi: Musée Cernuschi
evolution: Muséum d’histoire naturelle | galerie de zoologie grande galerie evolution
paleonto: Galerie de paléontologie | museum anatomie dinosaures
mineralogie: Galerie de minéralogie | museum
serres_plantes: Serres du Jardin des Plantes | museum
salp_front: Hôpital de la Salpêtrière | pitie
stlouis: Hôpital Saint-Louis
lariboisiere: Hôpital Lariboisière
sante: Prison de la Santé
recollets: Couvent des Récollets | hopital villemin
gobelins: Manufacture des Gobelins | tapisseries
hallepierre: Halle Saint-Pierre
verines: Caserne Vérines | garde republicaine
celestins: Caserne des Célestins | garde republicaine
babylone: Caserne de Babylone
quinzevingts: Hôpital des Quinze-Vingts
muette: Château de la Muette | ocde
imprimerie: Imprimerie nationale
seminaire: Séminaire Saint-Sulpice | centre des impots
chateau_deau: Château d’eau de la rue Lepic | reservoir montmartre
water_tower: Château d’eau de Montmartre | tour
moulin_ivry: Moulin de la Tour
longchamp_chateau: Château de Longchamp
longchamp_tour: Tour de l’abbaye de Longchamp | moulin
conflans_gate: Château de Conflans
issy_seminaire: Séminaire Saint-Sulpice
monge: Caserne Monge | garde republicaine
cite_deutsch: Fondation Deutsch-de-la-Meurthe | cite universitaire
cite_entree: -
cite_lyon: Fondation Victor-Lyon | cite universitaire
cite_college_east: -
cite_college_west: -
cite_canada: Maison des étudiants canadiens | cite universitaire canada
cite_argentine: Fondation argentine | cite universitaire argentine
cite_tunisie: Maison de Tunisie | cite universitaire
cite_paye: Fondation Lucien-Paye | cite universitaire outre-mer
cite_grece: Fondation hellénique | cite universitaire grece
cite_cuba: Maison de Cuba | cite universitaire
cite_asie: Maison des étudiants de l’Asie du Sud-Est | cite universitaire indochine
cite_hollande: Collège néerlandais | cite universitaire hollande dudok
cite_provinces: Maison des Provinces de France | cite universitaire
cite_usa: Fondation des États-Unis | cite universitaire usa
cite_mexique: Maison du Mexique | cite universitaire
cite_franco: Collège franco-britannique | cite universitaire
cite_belgique: Fondation Biermans-Lapôtre | cite universitaire belgique
cite_espagne: Collège d’Espagne | cite universitaire
cite_suede: Maison des étudiants suédois | cite universitaire suede
cite_danemark: Fondation danoise | cite universitaire danemark
cite_norvege: Maison de Norvège | cite universitaire
cite_agro: Maison des élèves de l’Agro | cite universitaire
cite_japon: Maison du Japon | cite universitaire
cite_italie: Maison de l’Italie | cite universitaire
cite_iaa: Maison des Industries agricoles | cite universitaire
cite_inde: Maison de l’Inde | cite universitaire
cite_maroc: Maison du Maroc | cite universitaire
cite_portugal: Maison du Portugal | cite universitaire gulbenkian
cite_allemagne: Maison Heinrich-Heine | cite universitaire allemagne
cite_cambodge: Maison du Cambodge | cite universitaire
cite_metiers: Maison des Arts et Métiers | cite universitaire
cite_liban: Maison du Liban | cite universitaire
suisse: Pavillon suisse | cite universitaire le corbusier
bresil: Maison du Brésil | cite universitaire le corbusier
philippe_auguste: Lycée Charlemagne | enceinte mur philippe auguste
anet: -
bourbon_court: -
bretonvilliers: Hôtel de Bretonvilliers

# Town halls
mairie10: Mairie du 10e | hotel de ville dixieme 10
mairie14: Mairie du 14e | hotel de ville quatorzieme 14
mairie13: Mairie du 13e | hotel de ville treizieme 13
mairie12: Mairie du 12e | hotel de ville douzieme 12
mairie18: =Mairie du 18e
mairie20: Mairie du 20e | hotel de ville vingtieme 20
mairie3: Mairie du 3e | hotel de ville troisieme 3
mairie4: Mairie du 4e | hotel de ville quatrieme 4
mairie6: Mairie du 6e | hotel de ville sixieme 6
mairie11: Mairie du 11e | hotel de ville onzieme 11
mairie15: Mairie du 15e | hotel de ville quinzieme 15
mairie16: Mairie du 16e | hotel de ville seizieme 16
mairie9: Mairie du 9e | hotel de ville neuvieme 9 augny
mairie7: Mairie du 7e | hotel de ville septieme 7
mairie8: Mairie du 8e | hotel de ville huitieme 8
mairie17: Mairie du 17e | hotel de ville dix-septieme 17
@-375,-1412: Mairie du 2e | hotel de ville deuxieme 2
beffroi: Beffroi de Montrouge | tour
mairie_montrouge: Mairie de Montrouge | hotel de ville
mairie_pre: Mairie du Pré-Saint-Gervais | hotel de ville
lilas: Mairie des Lilas | hotel de ville
neuilly: Mairie de Neuilly | hotel de ville
pantin: Mairie de Pantin | hotel de ville
mairie_levallois: Mairie de Levallois-Perret | hotel de ville
ivry: Mairie d’Ivry | hotel de ville
issy: Mairie d’Issy | hotel de ville
mairie_clichy: Mairie de Clichy | hotel de ville
mairie_vanves: Mairie de Vanves | hotel de ville
mairie_malakoff: Mairie de Malakoff | hotel de ville
mairie_gentilly: Mairie de Gentilly | hotel de ville
mairie_kremlin: Mairie du Kremlin-Bicêtre | hotel de ville
mairie_saintmande: Mairie de Saint-Mandé | hotel de ville
mairie_charenton: Mairie de Charenton | hotel de ville pavillon antoine de navarre
mairie_bagnolet: Mairie de Bagnolet | hotel de ville

# Theatres and cinemas
chatelet: Théâtre du Châtelet | musical de paris
theatre_ville: Théâtre de la Ville
odeon: Théâtre de l’Odéon | europe
favart: Opéra-Comique | salle favart
rex: Grand Rex | cinema
olympia: Olympia | music-hall bruno coquatrix
folies: Folies-Bergère | music-hall theatre
cirque: Cirque d’Hiver | bouglione
tce: Théâtre des Champs-Élysées
portemartin: Théâtre de la Porte-Saint-Martin
renaissance: Théâtre de la Renaissance
gymnase: Théâtre du Gymnase
varietes: Théâtre des Variétés
antoine: Théâtre Antoine
marigny: Théâtre Marigny
glace: Théâtre du Rond-Point | palais de glace renaud barrault
cardin: Espace Cardin | theatre des ambassadeurs
gaite: Théâtre de la Gaîté-Lyrique
elysee_montmartre: Élysée-Montmartre | salle de concert
trianon: Le Trianon | theatre cinema
cigale: La Cigale | salle de concert cinema
bataclan: Bataclan | salle de concert
atelier: Théâtre de l’Atelier
bouffes: Bouffes du Nord | theatre peter brook
palroyal: Théâtre du Palais-Royal
mogador: Théâtre Mogador
casino: Casino de Paris | music-hall theatre
athenee: Théâtre de l’Athénée | louis jouvet
pleyel: Salle Pleyel | concert
pagode: La Pagode | cinema
drouot: Hôtel Drouot | encheres ventes

# Department stores, hotels, banks, cafes
lafayette: Galeries Lafayette | grand magasin
printemps_west: Le Printemps | grand magasin
printemps_east: -
samaritaine: La Samaritaine | grand magasin
grand_hotel: Le Grand Hôtel | intercontinental palace
@-1005,-1820: Café de la Paix
opera_north_east: -
opera_east: -
opera_south_east: -
opera_south: -
opera_south_west: -
magots: Les Deux Magots | cafe
flore: Café de Flore
lipp: Brasserie Lipp | restaurant
coupole: La Coupole | brasserie restaurant
closerie: La Closerie des Lilas | cafe restaurant
bonmarche: Au Bon Marché | grand magasin
bhv: BHV | bazar de l'hotel de ville grand magasin
lutetia: Hôtel Lutetia | palace
lyonnais: Crédit lyonnais | banque
escompte: Comptoir d’escompte | banque bnp
generale: Société générale | banque
postes: Hôtel des Postes | grande poste du louvre ptt
potin_rennes: Tati, rue de Rennes | felix potin
potin_sebasto: Félix Potin
ritz: Hôtel Ritz | palace
@-1291,-1206: Hôtel Meurice | palace
george5: Hôtel George-V | palace 5
plaza: Plaza Athénée | hotel palace
vivienne: Galerie Vivienne | passage
colbert: Galerie Colbert | passage
panoramas: Passage des Panoramas
jouffroy: Passage Jouffroy | musee grevin
lyon_railway: Siège de la SNCF
maxims: Maxim’s | restaurant

# Buildings of the 20th century
montparnasse: =Tour Montparnasse
radio: =Maison de la Radio
pompidou: Centre Pompidou | beaubourg musee art moderne
forum: Forum des Halles
seine: =Front de Seine
seine_north: -
seine_south: -
later_cristal: -
tour_totem: Tour Totem | front de seine beaugrenelle
hotel_nikko: Hôtel Nikko | front de seine beaugrenelle
tour_beaugrenelle: Tour Beaugrenelle | front de seine
seine_chimney: Cheminée du Front de Seine | beaugrenelle stahly
congres: Palais des Congrès | hotel concorde la fayette
chaillot: Palais de Chaillot | musee de l'homme marine theatre
tokyo: Palais de Tokyo | musee art moderne
unesco: UNESCO | maison
fabien: Siège du Parti communiste | pcf niemeyer
doree: Musée des Arts africains et océaniens | palais de la porte doree colonies aquarium
barracks: Cité administrative du Quai Branly | ministere commerce exterieur baraquements
internationale: Maison internationale | cite universitaire
avicenne: Fondation Avicenne | iran cite universitaire
telegraphe: Château d’eau du Télégraphe | tour reservoir belleville
omnisports: Palais omnisports de Paris-Bercy | popb
science: Musée des Sciences de la Villette | cite et de l'industrie
smokestack_north: Cheminées d’Ivry | usine d'incineration
edison: Immeuble-pont de l’avenue Edison
lido: Le Lido | cabaret champs-elysees
drugstore: Drugstore Publicis | champs-elysees
citroen: Citroën, Champs-Élysées | garage magasin
claridge: Claridge | hotel galerie champs-elysees
fouquets: Fouquet’s | cafe restaurant champs-elysees
jussieu: Faculté de Jussieu | universite campus pierre et marie curie tour centrale
iena: Palais d’Iéna | conseil economique et social
superitalie: Tour Super-Italie
tour_albert: Tour Albert | croulebarbe
olympiades: =Olympiades
flandre: Orgues de Flandre
mercuriales: Les Mercuriales | tours
galaxie: Centre commercial Galaxie | italie 2 tours
morland: Préfecture de Paris | morland
plm: Hôtel PLM Saint-Jacques
hilton: Hôtel Hilton
sheraton: Montparnasse Park Hotel | sheraton
sofitel: Hôtel Sofitel Paris | porte de sevres
palaissports: Palais des Sports
expo: Parc des Expositions | porte de versailles foire
dauphine: Université Dauphine | faculte
russie: Ambassade d’URSS | union sovietique russie
australie: Ambassade d’Australie
refuge: Cité de Refuge | armee du salut le corbusier
laroche: Villa La Roche | le corbusier fondation
mallet: Rue Mallet-Stevens, les villas
beranger: Castel Béranger | guimard
lavirotte: Immeuble Lavirotte | rapp
ceramic: Ceramic Hotel | lavirotte wagram
guimard: Hôtel Guimard | mozart
mezzara: Hôtel Mezzara | guimard
perret: Immeuble Perret | franklin
verre: Maison de verre | chareau
molitor: Piscine Molitor
cailles: Piscine de la Butte-aux-Cailles
amiraux: Piscine des Amiraux | sauvage
cnit: =CNIT | la defense exposition salon voute
defense_corolles: Place des Corolles | la defense tours
defense_vosges: Tour Septentrion | la defense
defense_reflets: Place des Reflets | la defense tour
defense_manhattan: Tour Manhattan | la defense
defense_gan: Tour GAN | la defense
defense_uap: Tour UAP | la defense assur
defense_nobel: Tour Nobel | la defense
defense_neptune: Tour Neptune | la defense
defense_pyramide: Place de la Pyramide | la defense tours
defense_ariane: Tour Ariane | la defense
defense_franklin: Tour Franklin | la defense
defense_boieldieu: Tour Winterthur | la defense
defense_fiat: Tour Fiat | la defense
defense_villon: -
defense_2000: Résidence Défense 2000 | la defense tour puteaux
defense_eve: Tour Ève | la defense
defense_alsace: -
defense_esso: Immeuble Esso | la defense
towers_charras: Tours Charras | courbevoie
towers_massena: Tours Masséna
towers_ivry: Tours de la porte d’Ivry
towers_cheops: Tours Chéops
towers_dunois: Tours de la rue Dunois
towers_nationale: Tours de la rue Nationale
towers_chateau: Tours de la rue du Château-des-Rentiers
tower_clisson: -
towers_glaciere: Tours de la Glacière
tower_tolbiac: -
tower_choisy: -
tower_italie: -
towers_vitruve: Tours Saint-Blaise | vitruve
tower_vitruve: -
towers_fetes: Tours de la place des Fêtes
towers_compans: -
tower_belleville: -
tower_borrego: -
towers_sabliere: Tours de la porte de la Chapelle
tower_boucry: Tour Boucry
tower_tristan: -
tower_paris_seine: -
tower_riquet: -
tower_jaures: -
towers_michelet_w: Cité Michelet | tours
towers_michelet_e: -
tower_villette: Tour La Villette
towers_quatre_chemins: -
tower_mars: Tour Mars | front de seine beaugrenelle
tower_evasion: Tour Évasion 2000 | front de seine beaugrenelle
tower_panorama: Tour Panorama | front de seine beaugrenelle
blocks_grenelle: -
tower_bagnolet: -
hotel_bagnolet: Hôtel Novotel
towers_procession: Tours de la rue de la Procession
towers_alleray: -
tower_falguiere: -
towers_vaugirard: -
towers_vanves: -
tower_lacretelle: -
tower_mirabeau: Tour Mirabeau
tower_convention: -
tower_maine: Tour Maine-Montparnasse II | cit
tower_levallois: -
towers_levallois: -
towers_boulogne: -
crescent_boulogne: -
tower_charenton: -
towers_rapee: Tours de la Rapée
towers_gamma: Tours Gamma
towers_charolais: -
tower_essor: Tour Essor | pantin
blocks_essor: -
tower_cambronne: -
crescent_malakoff: -
tower_pyrenees: -
hospital_bichat: Hôpital Bichat | claude bernard
later_sequana: -
later_ivry: -
later_duo: -
later_clichy: -
later_orion: -
later_plaza: -
pajol_station: Station Total, place de la Chapelle | tchao pantin pajol essence

# Stations, sport, industry, markets
gare_du_nord: =Gare du Nord
gare_de_l_est: =Gare de l’Est
gare_saint_lazare: =Saint-Lazare
gare_de_lyon: =Gare de Lyon
austerlitz: Gare d’Austerlitz | station
montparnasse_station: Gare Montparnasse | station
vincennes: Gare de la Bastille | station
daumesnil_0: Viaduc Daumesnil | des arts bastille
crimee: -
princes: =Parc des Princes
central: =Roland-Garros
longchamp: Hippodrome de Longchamp | courses
serres: Serres d’Auteuil | jardin botanique fleuriste
dam_south: Barrage de Suresnes | ecluse
petit_bercy: Entrepôts de Bercy | halle aux vins chais
rocher: Grand Rocher du zoo | vincennes
zoo_gate: -
zoo_west: -
zoo_north: -
zoo_horseshoe: -
zoo_lawn: -
zoo_middle: -
zoo_east: -
zoo_south: -
zoo_south_east: =Zoo de Vincennes
temple: Carreau du Temple | marche
saint_quentin: Marché Saint-Quentin
secretan: Marché Secrétan
aligre: Marché Beauvau | aligre
olive: Marché de la Chapelle | olive
moulins: Grands Moulins de Paris
farines: Halle aux farines
sudac: Usine Sudac | air comprime
freyssinet: Halle Freyssinet | sernam
frigos: Les Frigos | entrepots frigorifiques
docks: Magasins généraux | quai d'austerlitz
montsouris: Réservoir de Montsouris
passy_station: Gare de Passy-la-Muette
foch_station: Gare de l’Avenue-Foch
auteuil_works: Usine des eaux d’Auteuil
auteuil_waterworks: -
jean_bouin: Stade Jean-Bouin
auteuil_stands: -
vincennes_stand: -

# The fire stations: in docs/LANDMARKS.md without a place, see scripts/paris/fire_stations.gd
@-1016,-2686: Caserne Blanche | pompiers fire station
@-941,-4117: Caserne de Montmartre | pompiers fire station carpeaux
@2790,797: Caserne de Chaligny | pompiers fire station
@-1047,327: Caserne du Vieux-Colombier | pompiers fire station
@-4482,-1601: Caserne Dauphine | pompiers fire station
@-59,-1051: Caserne Rousseau | pompiers fire station
@2136,3525: Caserne Masséna | pompiers fire station
@1186,-109: Caserne de Sévigné | pompiers fire station
@-172,1840: Caserne de Port-Royal | pompiers fire station
@-4270,-3377: Caserne de Champerret | pompiers fire station
"""


def inside(x, z, ring):
    hit = False
    for i in range(0, len(ring), 2):
        ax, az, bx, bz = ring[i], ring[i + 1], ring[i - 2], ring[i - 1]
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            hit = not hit
    return hit


def districts():
    """{arrondissement: its outline (x, z, x, z, ...)}, from the game's own table."""
    text = DISTRICTS.read_text(encoding="utf-8")
    text = text[text.index("var POLYS"):]
    return {int(n): [float(v) for v in ring.split(",") if v.strip()] for n, ring in re.findall(r"^\t(\d+): PackedFloat32Array\(\[([^\]]+)\]", text, re.M)}


def around(x, z, arr, towns):
    """Where a place lies: "11e", or the name of the town."""
    for n, ring in arr.items():
        if inside(x, z, ring):
            return "1er" if n == 1 else "%de" % n
    return next((t for t, ring in towns.items() if t != "Paris" and inside(x, z, ring)), "Paris")


def read():
    """[(name, x, z, where it is, other words)], sorted by name."""
    text = LIST.read_text(encoding="utf-8")
    text = text[text.index("## Places: "):text.index("## Left out")]
    places, waiting = {}, []
    for model, x, z in re.findall(r"`(\w+)`|\((-?\d+), (-?\d+)\)", text):         # a place holds for all models before it that have none
        if model:
            waiting.append(model)
        else:
            for m in waiting:
                places.setdefault(m, (int(x), int(z)))
            waiting = []
    known = re.findall(r'^\t"([^"]+)": Vector2', MAP.read_text(encoding="utf-8"), re.M)
    arr, towns = districts(), json.loads(TOWNS.read_text(encoding="utf-8"))
    towns = {t: [v for p in ring for v in p] for t, ring in towns.items()}
    out, named, wrong = [], set(), []
    for line in NAMES.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        model, rest = line.split(": ", 1)
        name, _, also = (p.strip() for p in rest.partition("|"))
        if model.startswith("@"):
            x, z = (float(v) for v in model[1:].split(","))
            if x > 1e5:
                x, z = x - L93[0], L93[1] - z
        elif model not in places:
            wrong.append("%s is not in docs/LANDMARKS.md" % model)
            continue
        else:
            named.add(model)
            x, z = places[model]
        if name == "-":
            continue
        if name.startswith("="):
            if name[1:] not in known:
                wrong.append("the map has no %s" % name[1:])
            continue
        if name in known:
            wrong.append("the map has %s already" % name)
        where = {around(x, z, arr, towns)}
        for r in (50, 100, 150) if "bridge_" in model or model == "alexandre" else ():                      # both its banks
            if len(where - {"Paris"}) < 2:
                where |= {around(x + r * a, z + r * b, arr, towns) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))}
        where = sorted(where - {"Paris"} or where, key=lambda w: (not w[0].isdigit(), int(re.sub(r"\D", "", w) or 0), w))
        out.append((name, round(x), round(z), ", ".join(where), also))
    wrong += ["%s has no line in tools/monument_names.py" % m for m in places if m not in named]
    twice = {(n, w) for n, _, _, w, _ in out if sum((n, w) == (q[0], q[3]) for q in out) > 1}
    wrong += ["%s (%s) stands there twice" % t for t in sorted(twice)]
    plain = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.replace("Œ", "Oe").replace("œ", "oe")).lower() if not unicodedata.combining(c))
    number = lambda s: [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", plain(s))]
    return sorted(out, key=lambda q: (number(q[0]), q[3])), wrong


def main():
    places, wrong = read()
    if wrong:
        sys.exit("\n".join(wrong))
    rows = "".join('\t["%s", %d, %d, "%s", "%s"],\n' % p for p in places)
    text = ("class_name Monuments\n## The famous buildings that the GPS finds besides the names on the map (CityMap.PLACES): name, x, z, where it is, other words that find it.\n"
            "## Written by tools/monument_names.py from docs/LANDMARKS.md: change the names there.\n\nconst LIST := [\n" + rows + "]\n")
    if "--check" in sys.argv:
        sys.exit(0 if OUT.exists() and OUT.read_text(encoding="utf-8") == text else "scripts/ui/monuments.gd is out of date: run tools/monument_names.py")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("%d places" % len(places))


if __name__ == "__main__":
    main()
