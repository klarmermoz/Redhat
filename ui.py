"""Interface : PV, niveau, écrans de titre et de game over."""
import pygame

from config import (BLANC, BLEU, GRIS, HAUTEUR, JAUNE, LARGEUR, MANA_MAX, NOIR,
                    PV_MAX, ROUGE, VIOLET)
from entities import dessiner_halo
from waves import COMBATS_PAR_VAGUE, combat_dans_vague


def creer_polices():
    return {
        "mini": pygame.font.Font(None, 18),
        "petite": pygame.font.Font(None, 22),
        "moyenne": pygame.font.Font(None, 30),
        "grande": pygame.font.Font(None, 64),
    }


def texte_ombre(ecran, police, texte, couleur, **position):
    """Écrit un texte avec une ombre noire pour qu'il reste lisible sur la grotte."""
    img = police.render(texte, True, couleur)
    rect = img.get_rect(**position)
    ecran.blit(police.render(texte, True, NOIR), rect.move(2, 2))
    ecran.blit(img, rect)


def assombrir(ecran, opacite=160):
    voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
    voile.fill((0, 0, 0, opacite))
    ecran.blit(voile, (0, 0))


def dessiner_hud(ecran, polices, joueur, vague, combat, kills):
    # Vague et combat en haut à droite
    texte_ombre(ecran, polices["petite"],
                f"Vague {vague}  -  Combat {combat_dans_vague(combat)}/{COMBATS_PAR_VAGUE}",
                BLANC, topright=(LARGEUR - 10, 9))
    texte_ombre(ecran, polices["petite"], f"Araignées tuées : {kills}", GRIS,
                topright=(LARGEUR - 10, 28))
    texte_ombre(ecran, polices["mini"], "[O] Options", GRIS, topright=(LARGEUR - 10, 48))

    # PV : 10 petits carrés + texte
    for i in range(PV_MAX):
        case = pygame.Rect(10 + i * 13, 10, 11, 11)
        pygame.draw.rect(ecran, ROUGE if i < joueur.pv else (60, 20, 20), case)
        pygame.draw.rect(ecran, NOIR, case, 1)
    texte_ombre(ecran, polices["petite"], f"PV {joueur.pv}/{PV_MAX}", BLANC, topleft=(146, 9))
    texte_ombre(ecran, polices["petite"], f"Niveau {joueur.niveau}", BLANC, topleft=(10, 28))

    # Barre d'XP vers le prochain niveau
    barre = pygame.Rect(80, 32, 66, 7)
    pygame.draw.rect(ecran, (30, 40, 70), barre)
    plein = barre.copy()
    plein.w = round(barre.w * joueur.xp_dans_niveau / joueur.xp_niveau_suivant)
    pygame.draw.rect(ecran, BLEU, plein)
    pygame.draw.rect(ecran, NOIR, barre, 1)
    texte_ombre(ecran, polices["petite"], f"XP {joueur.xp_dans_niveau}/{joueur.xp_niveau_suivant}", BLANC,
                topleft=(152, 28))

    # Mana : 10 petits carrés violets sous la barre d'XP
    for i in range(MANA_MAX):
        case = pygame.Rect(10 + i * 13, 48, 11, 11)
        pygame.draw.rect(ecran, VIOLET if i < joueur.mana else (45, 25, 65), case)
        pygame.draw.rect(ecran, NOIR, case, 1)
    texte_ombre(ecran, polices["petite"], f"Mana {joueur.mana}/{MANA_MAX}", BLANC,
                topleft=(146, 47))


def format_temps(ms):
    secondes = ms // 1000
    return f"{secondes // 60}:{secondes % 60:02d}"


def poser_fond(ecran, fond, opacite):
    """Le fond donné, assombri ; ou un fond noir si fond vaut None."""
    if fond is None:
        ecran.fill((0, 0, 0))
    else:
        ecran.blit(fond, (0, 0))
        assombrir(ecran, opacite)


def ecran_titre(ecran, polices, fond, a_sauvegarde, sprite, halo, nom_personnage, temps_ms):
    poser_fond(ecran, fond, 160)
    # Le personnage choisi, à gauche, dans sa lueur, avec son nom et la touche pour en changer
    rect = sprite.get_rect(midbottom=(95, 295))
    dessiner_halo(ecran, halo, rect, temps_ms)
    ecran.blit(sprite, rect)
    texte_ombre(ecran, polices["petite"], nom_personnage, JAUNE, center=(95, 312))
    texte_ombre(ecran, polices["mini"], "[P] changer", GRIS, center=(95, 330))
    texte_ombre(ecran, polices["grande"], "RED HAT", ROUGE, center=(LARGEUR // 2, 130))
    texte_ombre(ecran, polices["petite"], "Tue la reine des araignées", GRIS, center=(LARGEUR // 2, 175))
    texte_ombre(ecran, polices["moyenne"], "[Haut] pour commencer", BLANC, center=(LARGEUR // 2, 240))
    if a_sauvegarde:
        texte_ombre(ecran, polices["moyenne"], "[C] continuer (avant la reine)", BLEU,
                    center=(LARGEUR // 2, 275))
    texte_ombre(ecran, polices["petite"], "[O] Options", GRIS, center=(LARGEUR // 2, 320))


def ecran_options(ecran, polices, fond, lignes, selection):
    poser_fond(ecran, fond, 190)
    texte_ombre(ecran, polices["grande"], "OPTIONS", ROUGE, center=(LARGEUR // 2, 60))
    for i, (nom, valeur) in enumerate(lignes):
        y = 130 + i * 45
        couleur = JAUNE if i == selection else BLANC
        if valeur is None:   # « Retour »
            texte_ombre(ecran, polices["moyenne"], nom, couleur, center=(LARGEUR // 2, y + 10))
            continue
        texte_ombre(ecran, polices["moyenne"], nom, couleur, midleft=(150, y))
        if isinstance(valeur, int):   # un volume : barre + pourcentage
            barre = pygame.Rect(320, y - 6, 140, 12)
            pygame.draw.rect(ecran, (40, 40, 40), barre)
            plein = barre.copy()
            plein.w = round(barre.w * valeur / 100)
            pygame.draw.rect(ecran, couleur, plein)
            pygame.draw.rect(ecran, NOIR, barre, 1)
            texte_ombre(ecran, polices["moyenne"], f"{valeur}%", couleur, midleft=(472, y))
        else:
            texte = f"<  {valeur}  >" if i == selection else valeur
            texte_ombre(ecran, polices["moyenne"], texte, couleur, midleft=(320, y))
    texte_ombre(ecran, polices["petite"],
                "[Haut]/[Bas] choisir    [Gauche]/[Droite] changer    [Échap] retour",
                GRIS, center=(LARGEUR // 2, 335))


def ecran_game_over(ecran, polices, kills, peut_reprendre):
    assombrir(ecran, 190)
    texte_ombre(ecran, polices["grande"], "GAME OVER", ROUGE, center=(LARGEUR // 2, 120))
    texte_ombre(ecran, polices["moyenne"], f"Araignées tuées : {kills}", BLANC, center=(LARGEUR // 2, 180))
    if peut_reprendre:
        texte_ombre(ecran, polices["moyenne"], "[R] réapparaître avant la reine", BLANC,
                    center=(LARGEUR // 2, 230))
        texte_ombre(ecran, polices["petite"], "[N] nouvelle partie", GRIS, center=(LARGEUR // 2, 265))
    else:
        texte_ombre(ecran, polices["moyenne"], "[R] pour rejouer", BLANC, center=(LARGEUR // 2, 230))


def ecran_victoire(ecran, polices, temps_ms, kills, niveau):
    assombrir(ecran, 190)
    texte_ombre(ecran, polices["grande"], "VICTOIRE !", JAUNE, center=(LARGEUR // 2, 100))
    texte_ombre(ecran, polices["petite"], "La reine des araignées est vaincue", BLANC,
                center=(LARGEUR // 2, 145))
    texte_ombre(ecran, polices["moyenne"], f"Temps de jeu : {format_temps(temps_ms)}", BLANC,
                center=(LARGEUR // 2, 190))
    texte_ombre(ecran, polices["petite"], f"Araignées tuées : {kills}    Niveau {niveau}", GRIS,
                center=(LARGEUR // 2, 222))
    texte_ombre(ecran, polices["moyenne"], "[R] pour rejouer", BLANC, center=(LARGEUR // 2, 270))
