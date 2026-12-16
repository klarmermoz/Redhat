"""Tous les chiffres du jeu, tirés de Spec-V2.md.
Pour équilibrer le jeu, c'est ici qu'on modifie les valeurs."""

# --- Fenêtre ---
LARGEUR, HAUTEUR = 640, 360
FPS = 60
TITRE = "Red Hat"

# --- Images (noms exacts des fichiers dans le dossier du jeu) ---
IMAGE_FOND = "fond.jpg"
# Décor de chaque vague : on s'enfonce peu à peu dans le repaire de la reine
DECORS_VAGUES = {
    1: "1st-background.jpg",   # la forêt, devant la grotte
    2: "2nd-background.jpg",   # l'entrée de la grotte
    3: IMAGE_FOND,             # la grotte
}
DECOR_REINE = "1st-boss-background.jpg"   # la grotte couverte de toiles
IMAGE_JOUEUR = "personnage.jpg"
IMAGE_ARAIGNEES = "arraignées-1-2.jpg"   # violette en haut, rouge en bas
IMAGE_REINE = "reine-des-araignées.jpg"

# Personnages au choix (touche [P] sur l'écran titre) : nom, image, taille max à l'écran.
# Les personnages armés d'une arme longue ont droit à plus de largeur.
PERSONNAGES = [
    {"nom": "Le Guerrier", "arme": "épée", "image": IMAGE_JOUEUR, "taille": (64, 128)},
    {"nom": "La Bûcheronne", "arme": "hache", "image": "personnage-2.jpg", "taille": (120, 128)},
    {"nom": "Le Fermier", "arme": "fourche", "image": "personnage-3.jpg", "taille": (120, 128)},
    {"nom": "La Faucheuse", "arme": "faux", "image": "personnage-4.jpg", "taille": (120, 128)},
]
# Petite lumière chaude autour du personnage (couleur RGB, intensité au centre 0-255)
HALO_COULEUR = (255, 200, 120)
HALO_OPACITE = 90

# Tailles max à l'écran (les proportions des images sont gardées)
TAILLE_JOUEUR = (64, 128)
TAILLE_ARAIGNEE = (128, 96)
TAILLE_REINE = (256, 256)

# --- Placement (la scène est centrée dans l'écran) ---
SOL_Y = 335           # ligne où posent les pieds
JOUEUR_X = 215        # centre du guerrier
ARAIGNEE_X = 325      # centre de la 1re araignée une fois arrivée
ECART_ARAIGNEES = 115 # distance entre deux araignées voisines (resserrée à 4 araignées)
DERNIERE_ARAIGNEE_X_MAX = 578  # la plus à droite ne doit pas sortir de l'écran
TEXTE_Y = SOL_Y - 150 # hauteur des textes au-dessus du guerrier (+PV, Esquivé...)

# --- Joueur ---
PV_MAX = 10
DEGATS_BASE = 2      # +1 par niveau
# --- Mana et sorts ---
MANA_MAX = 10
MANA_DEPART = 5
MANA_PAR_KILL = 1

# --- Sorts : 2 par personnage (même ordre que PERSONNAGES) ---
# Champs possibles d'un sort :
#   nom, cout (mana)
#   cibles       : "cible" (l'araignée visée), "toutes", "plus_loin" (la plus à droite), "soi"
#   degats       : dégâts fixes          degats_arme : x fois les dégâts de l'arme (qui montent avec le niveau)
#   etourdit     : les araignées touchées n'attaquent pas à ce tour
#   soin         : PV rendus au personnage
#   malediction_tours : la cible perd 1/10 de ses PV restants (au moins 1) par tour, pendant ce nombre de tours
#   mana_par_kill: mana gagné en plus pour chaque araignée tuée par le sort
#   par_vague    : ce qui s'ajoute au sort à chaque nouvelle vague (vague 2 : +1 fois, vague 3 : +2 fois)
#                  pour que le sort reste fort face aux araignées qui ont +5 PV par vague.
#                  Un sort amélioré prend un chiffre romain : « Fendoir sismique II », « III »
#   son, couleur : pour l'effet visuel et sonore
SORTS_PAR_PERSONNAGE = [
    [   # Le Guerrier
        {"nom": "Frappe héroïque", "cout": 4, "cibles": "cible", "degats_arme": 2,
         "par_vague": {"degats": 3}, "son": "coup", "couleur": (255, 220, 90)},
        {"nom": "Lame tourbillon", "cout": 5, "cibles": "toutes", "degats_arme": 1,
         "par_vague": {"degats": 2}, "son": "tourbillon", "couleur": (200, 220, 255)},
    ],
    [   # La Bûcheronne
        {"nom": "Hache lancée", "cout": 3, "cibles": "plus_loin", "degats_arme": 2,
         "par_vague": {"degats": 3}, "son": "tourbillon", "couleur": (220, 220, 230)},
        {"nom": "Fendoir sismique", "cout": 6, "cibles": "toutes", "degats": 3, "etourdit": True,
         "par_vague": {"degats": 3}, "son": "boule_de_feu", "couleur": (190, 140, 80)},
    ],
    [   # Le Fermier
        {"nom": "Coup de fourche", "cout": 3, "cibles": "cible", "degats": 3, "etourdit": True,
         "par_vague": {"degats": 4}, "son": "coup", "couleur": (230, 200, 120)},
        {"nom": "Bonne récolte", "cout": 4, "cibles": "soi", "soin": 4,
         "par_vague": {"soin": 1}, "son": "soin", "couleur": (90, 230, 100)},
    ],
    [   # La Faucheuse
        # La Malédiction n'est pas améliorée : elle suit déjà les PV de la cible (1/10)
        {"nom": "Malédiction", "cout": 6, "cibles": "cible", "malediction_tours": 5,
         "son": "malediction", "couleur": (180, 100, 255)},
        {"nom": "Faux spectrale", "cout": 6, "cibles": "toutes", "degats": 3, "mana_par_kill": 2,
         "par_vague": {"degats": 3}, "son": "spectre", "couleur": (140, 230, 255)},
    ],
]
MALEDICTION_PART = 10   # la malédiction retire 1/10 des PV restants à chaque tour

DEGATS_BLOCAGE = 1        # dégâts reçus par attaque quand on bloque
DEGATS_BLOCAGE_REINE = 2  # la reine perce un peu la garde
# Chaque niveau demande plus d'XP que le précédent :
# niveau 1->2 : 6 XP, 2->3 : 8 XP, 3->4 : 10 XP... (+2 à chaque fois)
# -> niveau 3 fin de vague 1, niveau 6 fin de vague 2, niveau 9 (104 XP sur 108) contre la reine
XP_PREMIER_NIVEAU = 6
XP_EN_PLUS_PAR_NIVEAU = 2
XP_PAR_KILL = 1      # en vague 1, puis +1 par vague
SOIN_PAR_KILL = 1

# --- Araignées (vague 1) ---
PV_ARAIGNEE = 5
DEGATS_ARAIGNEE = 1
FENETRE_ESQUIVE_MS = 500
VITESSE_MARCHE = 140  # pixels par seconde

# --- Vagues ---
# Chaque vague = 10 combats. Nombre d'araignées pour les combats 1 à 10 d'une vague :
TAILLES_GROUPES = [1, 1, 1, 1, 2, 2, 2, 3, 3, 4]
NB_VAGUES = 3     # le 10e combat de la dernière vague est la reine (30e combat)
PV_EN_PLUS_PAR_VAGUE = 5
FENETRE_ESQUIVE_DURE_MS = 300   # à partir de la vague 2 (ne raccourcit plus ensuite)

# --- La reine des araignées ---
REINE_PV = 200
REINE_DEGATS = 4
REINE_FENETRE_MS = 260
REINE_X = 405              # centre de la reine une fois arrivée

# --- Sauvegarde (faite juste avant la reine) ---
FICHIER_SAUVEGARDE = "sauvegarde.json"

# --- Rythme du combat (en millisecondes) ---
ATTENTE_MIN_MS = 500      # délai aléatoire avant le « ! »
ATTENTE_MAX_MS = 1500
PAUSE_APRES_COUP_MS = 500
PAUSE_MORT_MS = 700

# --- Couleurs ---
BLANC = (240, 240, 240)
NOIR = (10, 10, 10)
ROUGE = (220, 40, 40)
VERT = (80, 220, 90)
JAUNE = (250, 220, 70)
GRIS = (150, 150, 150)
BLEU = (110, 170, 255)
VIOLET = (180, 100, 255)   # mana
ORANGE = (255, 140, 40)    # feu
