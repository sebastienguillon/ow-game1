class_name ParisNames
extends RefCounted
## What the shops of Paris sell. tools/blender/signs.py draws the list into assets/surfaces/signs_paris.png,
## one name per cell, in this order. The names are trades, never real businesses.

const SHOPS := [
	"BOULANGERIE", "TABAC", "LIBRAIRIE", "PHARMACIE", "CAFÉ", "BOUCHERIE", "FLEURS", "PÂTISSERIE",
	"LAVERIE", "BRASSERIE", "DISQUES", "OPTICIEN", "CORDONNERIE", "ÉPICERIE", "TAILLEUR", "CRÊPERIE",
	"BROCANTE", "CYCLES", "SALON DE THÉ", "PHOTO", "CHARCUTERIE", "POISSONNERIE", "BISTROT", "JOUETS",
	"BIJOUTERIE", "MERCERIE", "PRESSING", "VINS FINS", "BEAUX-ARTS", "COIFFEUR", "ESTAMPES", "LUTHIER",
	"ANTIQUITÉS", "GLACIER", "HORLOGER", "NUMISMATE", "SERRURIER", "COUSCOUS", "PAPETERIE", "QUINCAILLERIE",
	"TISSUS", "RELIURE", "RESTAURANT", "FROMAGERIE", "LUMINAIRES", "CHAUSSURES", "PRIMEURS", "DROGUERIE",
	"HÔTEL", "TIMBRES", "MUSIQUE", "CHAPELLERIE", "GALERIE", "ENCADREMENT", "HI-FI", "PRESSE",
	"AUTO-ÉCOLE", "CHOCOLATIER", "MAROQUINERIE", "PARFUMERIE", "LIVRES ANCIENS", "BAR À VIN", "CARTES POSTALES", "VOYAGES",
]
const WITH_BAR := [1, 4, 9, 15, 18, 22, 37, 42, 61]      ## Those you see a bar and benches in.
