"""Options du joueur (résolution, volumes), gardées dans options.json entre deux parties."""
import json
import os

import pygame

from assets import DOSSIER
from config import HAUTEUR, LARGEUR, PERSONNAGES

CHEMIN = os.path.join(DOSSIER, "options.json")
PLEIN_ECRAN = "Plein écran"
DEFAUT = {"resolution": "1280x720", "musique": 70, "effets": 80, "personnage": 0}


ZOOMS = (1, 1.5, 2, 2.5, 3, 4)   # 640x360, 960x540, 1280x720, 1600x900, 1920x1080, 2560x1440


def activer_dpi_windows():
    """Sous Windows avec une mise à l'échelle (125 %, 150 %...), demande la vraie taille
    de l'écran : sinon Windows agrandit lui-même la fenêtre et l'image devient floue.
    À appeler avant pygame.init()."""
    try:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    except (ImportError, AttributeError, OSError):
        pass  # pas sous Windows


def resolutions_disponibles():
    """Les tailles de fenêtre qui tiennent dans l'écran du PC, puis le plein écran."""
    try:
        bureau_l, bureau_h = pygame.display.get_desktop_sizes()[0]
    except (pygame.error, IndexError):
        bureau_l, bureau_h = 1920, 1080
    liste = []
    for zoom in ZOOMS:
        l, h = round(LARGEUR * zoom), round(HAUTEUR * zoom)
        # On garde un peu de marge pour la barre des tâches et le titre de la fenêtre
        if zoom == 1 or (l < bureau_l and h < bureau_h - 60):
            liste.append(f"{l}x{h}")
    liste.append(PLEIN_ECRAN)
    return liste


def charger(resolutions):
    options = dict(DEFAUT)
    try:
        with open(CHEMIN, encoding="utf-8") as f:
            lu = json.load(f)
        if lu.get("resolution") in resolutions:
            options["resolution"] = lu["resolution"]
        for cle in ("musique", "effets"):
            options[cle] = max(0, min(100, int(lu[cle])))
        options["personnage"] = int(lu.get("personnage", 0)) % len(PERSONNAGES)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    if options["resolution"] not in resolutions:
        # La plus grande fenêtre disponible (l'avant-dernier choix, le dernier étant le plein écran)
        options["resolution"] = resolutions[-2]
    return options


def sauvegarder(options):
    try:
        with open(CHEMIN, "w", encoding="utf-8") as f:
            json.dump(options, f, indent=2, ensure_ascii=False)
    except OSError:
        pass  # pas grave : les options seront simplement perdues à la fermeture


class MenuOptions:
    """Navigation : [Haut]/[Bas] choisir une ligne, [Gauche]/[Droite] changer la valeur,
    [Échap] ou [Entrée] sur « Retour » pour revenir au titre."""
    NB_LIGNES = 4

    def __init__(self, options, resolutions):
        self.options = options
        self.resolutions = resolutions
        self.selection = 0

    def lignes(self):
        o = self.options
        return [("Résolution", o["resolution"]), ("Musique", o["musique"]),
                ("Effets", o["effets"]), ("Retour", None)]

    def touche(self, t):
        """Renvoie ce qui a changé : "resolution", "musique", "effets", "retour" ou None."""
        if t == pygame.K_ESCAPE:
            return "retour"
        if t == pygame.K_UP:
            self.selection = (self.selection - 1) % self.NB_LIGNES
        elif t == pygame.K_DOWN:
            self.selection = (self.selection + 1) % self.NB_LIGNES
        elif t in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) and self.selection == 3:
            return "retour"
        elif t in (pygame.K_LEFT, pygame.K_RIGHT):
            sens = -1 if t == pygame.K_LEFT else 1
            if self.selection == 0:
                i = self.resolutions.index(self.options["resolution"])
                self.options["resolution"] = self.resolutions[(i + sens) % len(self.resolutions)]
                return "resolution"
            if self.selection in (1, 2):
                cle = "musique" if self.selection == 1 else "effets"
                self.options[cle] = max(0, min(100, self.options[cle] + 10 * sens))
                return cle
        return None
