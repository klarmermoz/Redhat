"""Chargement des images.
Les images sont des JPG avec un fond clair : on retire ce fond automatiquement
pour obtenir des sprites transparents."""
import os

import pygame

from config import (DECOR_REINE, DECORS_VAGUES, HAUTEUR, IMAGE_ARAIGNEES,
                    IMAGE_REINE, LARGEUR, PERSONNAGES, TAILLE_ARAIGNEE,
                    TAILLE_REINE)

DOSSIER = os.path.dirname(os.path.abspath(__file__))


def charger_image(nom):
    return pygame.image.load(os.path.join(DOSSIER, nom)).convert_alpha()


def detourer(image, tolerance=35):
    """Rend transparent le fond (couleur du coin haut-gauche) et recadre l'image."""
    fond = image.get_at((0, 0))
    masque = pygame.mask.from_threshold(image, fond, (tolerance, tolerance, tolerance, 255))
    masque.invert()  # le masque contient maintenant le sujet, pas le fond

    # Recadrage autour du sujet (on ignore les petits points de bruit JPEG)
    rects = [r for r in masque.get_bounding_rects() if r.w * r.h > 30]
    zone = rects[0].unionall(rects[1:]) if rects else image.get_rect()

    sprite = masque.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    sprite.blit(image, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return sprite.subsurface(zone).copy()


def ajuster(image, taille_max):
    """Redimensionne pour tenir dans taille_max en gardant les proportions."""
    w, h = image.get_size()
    ratio = min(taille_max[0] / w, taille_max[1] / h)
    return pygame.transform.smoothscale(image, (max(1, round(w * ratio)), max(1, round(h * ratio))))


def retirer_bandes_blanches(image, seuil=225):
    """Coupe les bandes presque blanches en haut et en bas d'une image
    (certaines images de décor sont posées au milieu d'un fond blanc)."""
    w, h = image.get_size()

    def ligne_claire(y):
        for x in range(0, w, 8):
            r, g, b, _ = image.get_at((x, y))
            if min(r, g, b) < seuil:
                return False
        return True

    haut = 0
    while haut < h - 1 and ligne_claire(haut):
        haut += 1
    bas = h
    while bas > haut + 1 and ligne_claire(bas - 1):
        bas -= 1
    return image.subsurface((0, haut, w, bas - haut))


def charger_decor(nom):
    """Charge un décor et le fait remplir tout l'écran 640x360 sans le déformer :
    on l'agrandit juste assez, puis on coupe ce qui dépasse sur les côtés."""
    image = retirer_bandes_blanches(charger_image(nom))
    w, h = image.get_size()
    echelle = max(LARGEUR / w, HAUTEUR / h)
    taille = (max(LARGEUR, round(w * echelle)), max(HAUTEUR, round(h * echelle)))
    grand = pygame.transform.smoothscale(image, taille)
    zone = pygame.Rect(0, 0, LARGEUR, HAUTEUR)
    zone.center = (taille[0] // 2, taille[1] // 2)
    return grand.subsurface(zone).copy()


def recolorer_en_vert(image):
    """Crée l'araignée verte venimeuse de la vague 3 à partir de la violette.
    Le corps devient vert, les yeux rouges deviennent jaunes."""
    verte = image.copy()
    for x in range(verte.get_width()):
        for y in range(verte.get_height()):
            r, g, b, a = verte.get_at((x, y))
            if a == 0:
                continue
            if r > 120 and r > g + 60:          # les yeux rouges
                verte.set_at((x, y), (255, 230, 60, a))
            else:
                lum = (r + g + b) / 3
                verte.set_at((x, y), (int(lum * 0.45), min(255, int(lum * 1.9 + 25)),
                                      int(lum * 0.35), a))
    return verte


def charger_tout():
    # Un décor par vague, plus celui de la reine (clé "reine")
    decors = {vague: charger_decor(nom) for vague, nom in DECORS_VAGUES.items()}
    decors["reine"] = charger_decor(DECOR_REINE)

    # Un sprite par personnage jouable, dans l'ordre de config.PERSONNAGES
    personnages = [ajuster(detourer(charger_image(p["image"])), p["taille"]) for p in PERSONNAGES]

    # La feuille contient 2 araignées : violette en haut, rouge en bas
    feuille = charger_image(IMAGE_ARAIGNEES)
    w, h = feuille.get_size()
    coupe = int(h * 0.59)
    violette = feuille.subsurface((0, 0, w, coupe))
    rouge = feuille.subsurface((0, coupe, w, h - coupe))
    araignees = {
        "violette": ajuster(detourer(violette), TAILLE_ARAIGNEE),
        "rouge": ajuster(detourer(rouge), TAILLE_ARAIGNEE),
    }
    araignees["verte"] = recolorer_en_vert(araignees["violette"])

    reine = ajuster(detourer(charger_image(IMAGE_REINE)), TAILLE_REINE)

    return {"decors": decors, "personnages": personnages, "araignees": araignees, "reine": reine}
