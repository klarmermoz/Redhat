"""Le guerrier et les araignées."""
import math

import pygame

from config import (DEGATS_BASE, HALO_COULEUR, HALO_OPACITE, JOUEUR_X, LARGEUR,
                    MALEDICTION_PART, MANA_DEPART, MANA_MAX, PV_MAX, ROUGE, SOL_Y,
                    VERT, VIOLET, VITESSE_MARCHE, XP_EN_PLUS_PAR_NIVEAU,
                    XP_PREMIER_NIVEAU)


def xp_pour_passer(niveau):
    """XP à gagner pour passer du niveau donné au suivant (6, 8, 10, 12...)."""
    return XP_PREMIER_NIVEAU + XP_EN_PLUS_PAR_NIVEAU * (niveau - 1)


def xp_total_pour(niveau):
    """XP totale qu'il faut avoir accumulée pour atteindre ce niveau (niveau 1 = 0 XP)."""
    return sum(xp_pour_passer(n) for n in range(1, niveau))


def creer_halo(sprite):
    """Une lueur ovale et douce, un peu plus grande que le sprite, à poser derrière lui."""
    # Lumière « additive » : noir = aucun effet, couleur = on éclaircit ce qui est derrière
    w, h = sprite.get_width() + 60, sprite.get_height() + 40
    halo = pygame.Surface((w, h))
    etapes = 24
    for i in range(etapes):   # des ellipses de plus en plus petites et lumineuses vers le centre
        t = i / etapes
        rect = pygame.Rect(0, 0, w * (1 - t), h * (1 - t))
        rect.center = (w / 2, h / 2)
        force = HALO_OPACITE / 255 * t ** 1.3
        pygame.draw.ellipse(halo, [round(c * force) for c in HALO_COULEUR], rect)
    return halo


def dessiner_halo(ecran, halo, rect_sprite, temps_ms=0):
    """Pose la lueur centrée sur le sprite, avec une légère respiration."""
    k = round(215 + 40 * math.sin(temps_ms / 600))
    lueur = halo.copy()
    lueur.fill((k, k, k), special_flags=pygame.BLEND_RGB_MULT)
    ecran.blit(lueur, lueur.get_rect(center=rect_sprite.center), special_flags=pygame.BLEND_RGB_ADD)


class Joueur:
    def __init__(self, image, arme="épée", sorts=()):
        self.image = image
        self.arme = arme          # nom affiché dans la consigne : « [Haut] hache »...
        self.sorts = list(sorts)  # ses 2 sorts à lui (config.SORTS_PAR_PERSONNAGE)
        self.halo = creer_halo(image)
        self.temps = 0
        self.pv = PV_MAX
        self.niveau = 1
        self.xp = 0
        self.mana = MANA_DEPART
        self.x = JOUEUR_X
        # Petites animations (en ms restantes)
        self.anim_attaque = 0
        self.anim_esquive = 0
        self.anim_touche = 0
        self.en_garde = False   # bloque pendant le tour des araignées
        self.anim_bloque = 0

    @property
    def degats(self):
        return DEGATS_BASE + (self.niveau - 1)

    @property
    def mort(self):
        return self.pv <= 0

    def subir(self, degats, bloque=False):
        self.pv = max(0, self.pv - degats)
        if bloque:
            self.anim_bloque = 250   # le bouclier s'illumine au lieu de clignoter
        else:
            self.anim_touche = 400

    def soigner(self, pv):
        self.pv = min(PV_MAX, self.pv + pv)

    def gagner_mana(self, mana):
        self.mana = min(MANA_MAX, self.mana + mana)

    def gagner_xp(self, xp):
        """Ajoute de l'XP et renvoie le nombre de niveaux gagnés."""
        ancien = self.niveau
        self.xp += xp
        while self.xp >= xp_total_pour(self.niveau + 1):
            self.niveau += 1
        return self.niveau - ancien

    @property
    def xp_dans_niveau(self):
        """XP gagnée depuis le début du niveau actuel."""
        return self.xp - xp_total_pour(self.niveau)

    @property
    def xp_niveau_suivant(self):
        """XP à gagner dans ce niveau pour passer au suivant."""
        return xp_pour_passer(self.niveau)

    def attaquer(self):
        self.anim_attaque = 200

    def esquiver(self):
        self.anim_esquive = 400

    def update(self, dt):
        self.anim_attaque = max(0, self.anim_attaque - dt)
        self.anim_esquive = max(0, self.anim_esquive - dt)
        self.anim_touche = max(0, self.anim_touche - dt)
        self.anim_bloque = max(0, self.anim_bloque - dt)
        self.temps += dt

    def dessiner(self, ecran):
        # Clignote quand il est touché
        if self.anim_touche and (self.anim_touche // 80) % 2 == 0:
            return
        dx = 22 * math.sin(math.pi * self.anim_attaque / 200) if self.anim_attaque else 0
        dy = -50 * math.sin(math.pi * self.anim_esquive / 400) if self.anim_esquive else 0
        rect = self.image.get_rect(midbottom=(self.x + dx, SOL_Y + dy))
        dessiner_halo(ecran, self.halo, rect, self.temps)
        ecran.blit(self.image, rect)

        # En garde : un bouclier d'énergie bleu devant le guerrier
        if self.en_garde:
            eclat = self.anim_bloque / 250   # 1 juste après un coup bloqué, puis 0
            garde = pygame.Surface((70, rect.h + 20), pygame.SRCALPHA)
            couleur = (120 + int(135 * eclat), 190 + int(65 * eclat), 255)
            pygame.draw.arc(garde, (*couleur, 110 + int(145 * eclat)), garde.get_rect(),
                            -math.pi / 2.6, math.pi / 2.6, 5 + int(4 * eclat))
            ecran.blit(garde, garde.get_rect(midleft=(rect.centerx - 10, rect.centery)))


class Araignee:
    def __init__(self, image, pv, degats, fenetre_ms, xp, x_cible, boss=False):
        self.image = image
        self.boss = boss        # la reine : sa barre de vie est en haut de l'écran
        self.pv_max = pv
        self.pv = pv
        self.degats = degats
        self.fenetre_ms = fenetre_ms
        self.xp = xp            # XP gagnée en la tuant
        self.x = LARGEUR + image.get_width()  # arrive de la droite, hors écran
        self.x_cible = x_cible
        self.decalage = 0      # recul (+) ou bond vers le joueur (-)
        self.opacite = 255
        self.temps_marche = 0
        self.flash = 0          # ms restantes du flash blanc quand elle est touchée
        self.malediction = 0    # tours de malédiction restants
        self.malediction_nouvelle = False  # maudite ce tour-ci : l'effet commence au tour suivant
        self.etourdie = False   # n'attaque pas au prochain tour des araignées
        self.temps = 0          # pour l'animation des ombres et des étoiles
        # Silhouette blanche pour le flash
        self.image_blanche = pygame.mask.from_surface(image).to_surface(
            setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))

    @property
    def arrivee(self):
        return self.x <= self.x_cible

    @property
    def morte(self):
        return self.pv <= 0

    def marcher(self, dt):
        self.temps_marche += dt
        self.x = max(self.x_cible, self.x - VITESSE_MARCHE * dt / 1000)

    def subir(self, degats):
        self.pv = max(0, self.pv - degats)
        self.flash = 120

    def maudire(self, tours):
        """Applique (ou relance) la malédiction. Elle ne se cumule pas."""
        self.malediction = tours
        self.malediction_nouvelle = True

    def degats_malediction(self):
        """1/10 des PV restants, au moins 1."""
        return max(1, self.pv // MALEDICTION_PART)

    def update(self, dt):
        self.flash = max(0, self.flash - dt)
        self.temps += dt

    def rect(self):
        rebond = 0 if self.arrivee else -abs(math.sin(self.temps_marche / 70)) * 5
        return self.image.get_rect(midbottom=(self.x + self.decalage, SOL_Y + rebond))

    def dessiner(self, ecran, police):
        rect = self.rect()
        if self.opacite < 255:
            img = self.image.copy()
            img.set_alpha(self.opacite)
            ecran.blit(img, rect)
        else:
            ecran.blit(self.image, rect)
        if self.flash:
            ecran.blit(self.image_blanche, rect)

        echelle = rect.h / 96   # effets plus gros sur la reine
        # Maudite : des volutes violettes qui montent autour d'elle
        if self.malediction and self.pv > 0:
            calque = pygame.Surface(rect.size, pygame.SRCALPHA)
            for i in range(4):
                p = (self.temps / 1400 + i / 4) % 1          # 0 en bas, 1 en haut
                x = rect.w * (0.2 + 0.2 * i) + 6 * echelle * math.sin(self.temps / 200 + i)
                y = rect.h * (0.9 - 0.8 * p)
                taille = (4 + 3 * p) * echelle
                pygame.draw.circle(calque, (*VIOLET, int(170 * (1 - p))), (x, y), taille)
            ecran.blit(calque, rect)
        # Étourdie : des petites étoiles jaunes qui tournent au-dessus de la tête
        if self.etourdie and self.pv > 0:
            for i in range(3):
                angle = self.temps / 250 + i * 2 * math.pi / 3
                x = rect.centerx + 18 * echelle * math.cos(angle)
                y = rect.top + rect.h * 0.15 + 5 * echelle * math.sin(angle)
                pygame.draw.circle(ecran, (255, 235, 90), (x, y), 3 * echelle)

        # Barre de vie et nombre de PV au-dessus de la tête
        if self.pv > 0 and not self.boss:
            barre = pygame.Rect(0, 0, 60, 6)
            barre.midbottom = (rect.centerx, rect.top - 4)
            pygame.draw.rect(ecran, (40, 40, 40), barre)
            plein = barre.copy()
            plein.w = round(barre.w * self.pv / self.pv_max)
            pygame.draw.rect(ecran, VERT if self.pv > self.pv_max / 3 else ROUGE, plein)
            # Maudite : PV en violet, avec le nombre de tours de malédiction restants entre ()
            texte = f"{self.pv}/{self.pv_max}"
            couleur = (240, 240, 240)
            if self.malediction:
                texte += f" ({self.malediction})"
                couleur = VIOLET
            ombre = police.render(texte, True, (0, 0, 0))
            img = police.render(texte, True, couleur)
            pos = img.get_rect(midbottom=(barre.centerx, barre.top - 1))
            ecran.blit(ombre, pos.move(1, 1))
            ecran.blit(img, pos)
