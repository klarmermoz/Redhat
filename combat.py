"""Le combat au tour par tour (machine à états).

    arrivee -> tour_joueur -> apres_attaque -> [mort] -> choix_defense -> attente -> fenetre -> resultat
                 |    ^                                                     ^                     |
          [Bas]  v    |                                                     +-- araignée suivante-+
              menu_sorts                                                                          |
                   +--------------------- toutes les araignées ont attaqué ----------------------+

- arrivee       : le groupe (1 à 4 araignées, voir waves.py) arrive de la droite.
- tour_joueur   : [Gauche]/[Droite] = choisir la cible, [Haut] = coup d'arme,
                  [Bas] = ouvrir le menu des sorts (2 sorts propres à chaque personnage).
- menu_sorts    : [Gauche]/[Droite] = choisir le sort, [Haut] = lancer, [Bas] = refermer.
- apres_attaque : la malédiction fait ses dégâts, puis on regarde qui est mort.
                  Si toutes les araignées sont étourdies, on saute choix_defense.
- mort          : les araignées mortes disparaissent (+PV, +XP, +mana). S'il n'en reste plus ->
                  combat suivant, ou la reine si c'est le 30e combat (sauvegarde juste avant).
- choix_defense : [Haut] = esquiver, [Bas] = bloquer pendant tout le tour des araignées
                  (pas d'esquive possible, mais seulement 1 dégât par attaque, 2 pour la reine).
- attente       : l'araignée qui attaque recule pendant un temps aléatoire.
                  [Haut] ici = esquive ratée (trop tôt).
- fenetre       : un « ! » apparaît et l'araignée bondit. [Haut] = esquive réussie.
                  Si la fenêtre se termine sans appui = touché.
- resultat      : courte pause, puis l'araignée suivante attaque (ou retour au joueur).
- defaite       : le joueur n'a plus de PV.
- victoire      : la reine est morte.
"""
import math
import random

import pygame

import sauvegarde
import sons
from config import (ARAIGNEE_X, ATTENTE_MAX_MS, ATTENTE_MIN_MS, BLANC, BLEU,
                    DEGATS_BLOCAGE, DEGATS_BLOCAGE_REINE,
                    DERNIERE_ARAIGNEE_X_MAX, ECART_ARAIGNEES, GRIS, JAUNE,
                    JOUEUR_X, LARGEUR, MALEDICTION_PART, MANA_DEPART,
                    MANA_PAR_KILL, NB_VAGUES, NOIR, ORANGE, PAUSE_APRES_COUP_MS,
                    PAUSE_MORT_MS, REINE_DEGATS, REINE_FENETRE_MS, REINE_PV,
                    REINE_X, ROUGE, SOIN_PAR_KILL, SOL_Y, TEXTE_Y, VERT, VIOLET)
from entities import Araignee
from waves import COMBAT_REINE, numero_vague, stats_vague, taille_groupe

RECUL = 20   # recul avant l'attaque
CHIFFRES_ROMAINS = {2: "II", 3: "III", 4: "IV", 5: "V"}


def sort_ameliore(sort, vague):
    """Le sort tel qu'il est à cette vague : chaque valeur de "par_vague" est ajoutée
    une fois par vague après la première, et le nom prend un chiffre romain."""
    bonus = sort.get("par_vague")
    if not bonus or vague <= 1:
        return sort
    s = dict(sort)
    for cle, valeur in bonus.items():
        s[cle] = s.get(cle, 0) + valeur * (vague - 1)
    s["nom"] = f"{sort['nom']} {CHIFFRES_ROMAINS.get(vague, vague)}"
    return s


class TexteFlottant:
    def __init__(self, texte, x, y, couleur, duree=800):
        self.texte, self.x, self.y, self.couleur = texte, x, y, couleur
        self.reste = duree

    def update(self, dt):
        self.reste -= dt
        self.y -= 0.04 * dt


class Effet:
    """Effet visuel d'un sort, de la couleur du sort :
    - "explosion"  : un éclat rond sur une araignée (ou sur le personnage pour un soin)
    - "balayage"   : une vague qui part du personnage jusqu'au bord droit (sorts sur toutes)
    - "projectile" : un objet qui vole du personnage jusqu'à x_fin (hache lancée)"""
    def __init__(self, sorte, x, y, duree, couleur=ORANGE, x_fin=None):
        self.sorte, self.x, self.y, self.couleur, self.x_fin = sorte, x, y, couleur, x_fin
        self.duree = self.reste = duree

    def update(self, dt):
        self.reste -= dt

    def dessiner(self, ecran):
        p = 1 - self.reste / self.duree          # 0 au début, 1 à la fin
        alpha = int(255 * (1 - p))
        clair = tuple(min(255, c + 90) for c in self.couleur)
        if self.sorte == "explosion":
            rayon = int(12 + 34 * p)
            calque = pygame.Surface((rayon * 2 + 4, rayon * 2 + 4), pygame.SRCALPHA)
            c = (rayon + 2, rayon + 2)
            pygame.draw.circle(calque, (*self.couleur, alpha), c, rayon)
            pygame.draw.circle(calque, (*clair, alpha), c, int(rayon * 0.55))
            ecran.blit(calque, calque.get_rect(center=(self.x, self.y)))
        elif self.sorte == "balayage":
            calque = pygame.Surface(ecran.get_size(), pygame.SRCALPHA)
            front = self.x + (LARGEUR - self.x) * min(1, p * 1.6)   # la vague avance
            for i in range(14):
                x = self.x + (LARGEUR - self.x) * i / 13
                if x > front:
                    break
                y = self.y + 10 * math.sin(i * 1.7 + p * 12)
                rayon = 10 + i * 2.5
                couleur = self.couleur if i % 2 else clair
                pygame.draw.circle(calque, (*couleur, int(alpha * 0.6)), (x, y), rayon)
            ecran.blit(calque, (0, 0))
        else:   # projectile : il tourne sur lui-même en volant
            x = self.x + (self.x_fin - self.x) * min(1, p * 1.5)
            angle = p * 4 * math.pi
            bout = (x + 12 * math.cos(angle), self.y + 12 * math.sin(angle))
            autre = (x - 12 * math.cos(angle), self.y - 12 * math.sin(angle))
            pygame.draw.line(ecran, (120, 80, 40), autre, bout, 3)
            pygame.draw.circle(ecran, self.couleur, bout, 6)


class Combat:
    def __init__(self, joueur, images, depuis_sauvegarde=None):
        """images : le dictionnaire de assets.charger_tout().
        depuis_sauvegarde : si donné, on reprend juste avant la reine."""
        self.joueur = joueur
        self.images = images
        self.textes = []
        self.effets = []
        self.kills = 0
        self.vague = 1
        self.temps_ms = 0         # temps de jeu (pour l'écran de victoire)
        self.araignees = []       # de gauche à droite
        self.cible = 0            # index de la cible du joueur
        self.mourantes = []       # araignées en train de disparaître
        self.file_attaque = []    # araignées qui doivent encore attaquer ce tour-ci
        self.attaquante = None    # araignée qui attaque en ce moment
        self.contre_reine = False
        self.groupes = 0          # numéro du combat en cours (1 à 30, sur toute la partie)
        self.bloque = False       # le guerrier bloque pendant ce tour des araignées
        self.sort_choisi = 0      # sort sélectionné dans le menu des sorts
        self.secousse = 0         # ms restantes de tremblement d'écran

        if depuis_sauvegarde:
            s = depuis_sauvegarde
            self.joueur.pv = s["pv"]
            self.joueur.gagner_xp(s["xp"])
            self.joueur.mana = s.get("mana", MANA_DEPART)
            self.kills, self.vague, self.temps_ms = s["kills"], s["vague"], s["temps_ms"]
            self.arrivee_reine()
        else:
            self.nouveau_groupe()

    # --- Outils ---------------------------------------------------------
    def changer(self, etat):
        self.etat = etat
        self.chrono = 0

    def texte(self, texte, x, y, couleur, duree=800):
        self.textes.append(TexteFlottant(texte, x, y, couleur, duree))

    def texte_sur(self, araignee, texte, couleur, decalage=0):
        """Petit texte au-dessus d'une araignée, plus haut que ses PV
        (sous la barre de vie pour la reine)."""
        r = araignee.rect()
        y = r.top + (40 if araignee.boss else -45) + decalage
        self.texte(texte, r.centerx, y, couleur)

    def nouveau_groupe(self):
        """Le combat suivant : le nombre d'araignées dépend du numéro du combat dans
        la vague (voir waves.py), leurs stats de la vague. Chaque araignée arrive
        un peu après la précédente."""
        self.groupes += 1
        vague = numero_vague(self.groupes)
        if vague > self.vague:
            self.vague = vague
            self.texte(f"VAGUE {vague} !", LARGEUR // 2, 120, ROUGE, duree=1800)
            if any("par_vague" in s for s in self.joueur.sorts):
                self.texte("Tes sorts sont plus puissants !", LARGEUR // 2, 145, VIOLET, duree=2200)
        s = stats_vague(self.vague)
        nombre = taille_groupe(self.groupes)
        # On resserre les araignées si elles ne tiennent pas dans l'écran (à 4)
        ecart = ECART_ARAIGNEES
        if nombre > 1:
            ecart = min(ECART_ARAIGNEES, (DERNIERE_ARAIGNEE_X_MAX - ARAIGNEE_X) / (nombre - 1))
        self.araignees = []
        for i in range(nombre):
            a = Araignee(self.images["araignees"][s["couleur"]], s["pv"], s["degats"],
                         s["fenetre_ms"], s["xp"], round(ARAIGNEE_X + i * ecart))
            a.x += i * ECART_ARAIGNEES
            self.araignees.append(a)
        self.cible = 0
        self.changer("arrivee")

    def donnees_sauvegarde(self):
        return {"pv": self.joueur.pv, "xp": self.joueur.xp, "mana": self.joueur.mana,
                "kills": self.kills, "vague": self.vague, "temps_ms": self.temps_ms}

    def arrivee_reine(self):
        self.contre_reine = True
        self.groupes = COMBAT_REINE
        self.vague = NB_VAGUES
        reine = Araignee(self.images["reine"], REINE_PV, REINE_DEGATS, REINE_FENETRE_MS,
                         0, REINE_X, boss=True)
        self.araignees = [reine]
        self.cible = 0
        self.texte("LA REINE DES ARAIGNÉES ARRIVE !", LARGEUR // 2, 120, ROUGE, duree=2200)
        sons.jouer("reine")
        self.secousse = 700
        self.changer("arrivee")

    def decalage_ecran(self):
        """Petit décalage aléatoire de l'image quand l'écran tremble."""
        if not self.secousse:
            return (0, 0)
        force = 2 + self.secousse // 80
        return (random.randint(-force, force), random.randint(-force, force))

    @property
    def defaite(self):
        return self.etat == "defaite"

    @property
    def victoire(self):
        return self.etat == "victoire"

    # --- Sorts ----------------------------------------------------------
    @property
    def sorts(self):
        """Les sorts du personnage, améliorés selon la vague en cours."""
        return [sort_ameliore(s, self.vague) for s in self.joueur.sorts]

    def cibles_du_sort(self, sort):
        """Les araignées touchées : la cible, toutes, la plus lointaine, ou aucune (sort sur soi)."""
        if sort["cibles"] == "toutes":
            return list(self.araignees)
        if sort["cibles"] == "plus_loin":
            return [self.araignees[-1]]
        if sort["cibles"] == "cible":
            return [self.araignees[self.cible]]
        return []   # "soi"

    def degats_du_sort(self, sort):
        return sort.get("degats", 0) + sort.get("degats_arme", 0) * self.joueur.degats

    def decrire_sort(self, sort):
        """La petite ligne d'explication sous le nom du sort, dans le menu."""
        morceaux = []
        degats = self.degats_du_sort(sort)
        qui = {"cible": "à la cible", "toutes": "à toutes", "plus_loin": "à la plus lointaine"}
        if degats:
            morceaux.append(f"{degats} dégâts {qui[sort['cibles']]}")
        if sort.get("etourdit"):
            morceaux.append("étourdies" if sort["cibles"] == "toutes" else "étourdie")
        if "soin" in sort:
            morceaux.append(f"+{sort['soin']} PV")
        if "malediction_tours" in sort:
            morceaux.append(f"-1/{MALEDICTION_PART} des PV par tour, {sort['malediction_tours']} tours")
        if "mana_par_kill" in sort:
            morceaux.append(f"+{sort['mana_par_kill']} mana par kill")
        return ", ".join(morceaux)

    def lancer_sort(self):
        sort = self.sorts[self.sort_choisi]
        if self.joueur.mana < sort["cout"]:
            self.texte("Pas assez de mana !", JOUEUR_X, TEXTE_Y - 30, VIOLET)
            return
        couleur = sort["couleur"]
        self.joueur.mana -= sort["cout"]
        self.joueur.attaquer()
        sons.jouer(sort["son"])
        self.texte(f"{sort['nom']} !", JOUEUR_X + 40, TEXTE_Y - 55, couleur)
        cibles = self.cibles_du_sort(sort)
        y_milieu = self.araignees[0].rect().centery

        # L'effet visuel qui part du personnage
        if sort["cibles"] == "toutes":
            self.effets.append(Effet("balayage", JOUEUR_X + 30, y_milieu, 700, couleur))
        elif sort["cibles"] == "plus_loin":
            self.effets.append(Effet("projectile", JOUEUR_X + 30, cibles[0].rect().centery,
                                     500, couleur, x_fin=cibles[0].rect().centerx))

        # Sort sur soi : le soin
        if "soin" in sort:
            avant = self.joueur.pv
            self.joueur.soigner(sort["soin"])
            self.texte(f"+{self.joueur.pv - avant} PV", JOUEUR_X, TEXTE_Y, VERT)
            self.effets.append(Effet("explosion", JOUEUR_X, SOL_Y - 60, 600, couleur))

        # Les araignées touchées
        degats = self.degats_du_sort(sort)
        tuees = 0
        for a in cibles:
            vivante = not a.morte
            r = a.rect()
            if degats:
                a.subir(degats)
                self.texte_sur(a, f"-{degats}", couleur)
                self.effets.append(Effet("explosion", r.centerx, r.centery, 450, couleur))
            if sort.get("etourdit") and not a.morte:
                a.etourdie = True
                self.texte_sur(a, "Étourdie !", JAUNE, decalage=-18)
            if "malediction_tours" in sort:
                a.maudire(sort["malediction_tours"])
                self.texte_sur(a, "Maudite !", VIOLET)
                self.effets.append(Effet("explosion", r.centerx, r.centery, 600, couleur))
            if vivante and a.morte:
                tuees += 1

        # Faux spectrale : du mana en plus pour chaque araignée tuée par le sort
        if tuees and "mana_par_kill" in sort:
            bonus = sort["mana_par_kill"] * tuees
            self.joueur.gagner_mana(bonus)
            self.texte(f"+{bonus} mana", JOUEUR_X + 40, TEXTE_Y - 30, VIOLET)

        self.secousse = 200 if cibles else 0
        self.fin_action()

    # --- Entrées --------------------------------------------------------
    def changer_cible(self, sens):
        """sens = -1 (gauche) ou +1 (droite) : la cible, ou le sort dans le menu."""
        if self.etat == "tour_joueur":
            self.cible = max(0, min(len(self.araignees) - 1, self.cible + sens))
        elif self.etat == "menu_sorts":
            self.sort_choisi = max(0, min(len(self.sorts) - 1, self.sort_choisi + sens))

    def touche_haut(self):
        if self.etat == "tour_joueur":
            a = self.araignees[self.cible]
            a.subir(self.joueur.degats)
            self.joueur.attaquer()
            sons.jouer("attaque")
            sons.jouer("coup")
            self.texte_sur(a, f"-{self.joueur.degats}", JAUNE)
            self.fin_action()
        elif self.etat == "menu_sorts":
            self.lancer_sort()
        elif self.etat == "choix_defense":
            self.bloque = False          # il choisit d'esquiver
            self.debut_attaques()
        elif self.bloque:
            return                       # en garde : il ne peut pas esquiver
        elif self.etat == "attente":
            self.texte("Trop tôt !", JOUEUR_X, TEXTE_Y - 30, ROUGE)
            self.esquive_ratee()
        elif self.etat == "fenetre":
            self.joueur.esquiver()
            sons.jouer("esquive")
            self.texte("Esquivé !", JOUEUR_X, TEXTE_Y - 30, VERT)
            self.changer("resultat")

    def touche_bas(self):
        if self.etat == "tour_joueur":
            self.changer("menu_sorts")
        elif self.etat == "menu_sorts":
            self.changer("tour_joueur")
        elif self.etat == "choix_defense":
            self.bloque = True
            self.joueur.en_garde = True
            self.texte("En garde !", JOUEUR_X, TEXTE_Y - 30, BLEU)
            self.debut_attaques()

    # --- Actions --------------------------------------------------------
    def fin_action(self):
        """Après le coup d'arme ou le sort : la malédiction fait ses dégâts
        (1/10 des PV restants, au moins 1)."""
        maudite = False
        for a in self.araignees:
            if a.malediction and not a.malediction_nouvelle and not a.morte:
                degats = a.degats_malediction()
                a.subir(degats)
                a.malediction -= 1
                self.texte_sur(a, f"-{degats}", VIOLET, decalage=-18)
                maudite = True
            a.malediction_nouvelle = False
        if maudite:
            sons.jouer("malediction")
        self.changer("apres_attaque")

    def tour_des_araignees(self):
        """Avant le tour des araignées : le joueur choisit sa défense,
        sauf si elles sont toutes étourdies (aucune n'attaquera)."""
        if all(a.etourdie for a in self.araignees):
            texte = "Elles sont étourdies !" if len(self.araignees) > 1 else "Elle est étourdie !"
            self.texte(texte, LARGEUR // 2, 140, JAUNE, duree=1200)
            self.bloque = False
            self.debut_attaques()
        else:
            self.changer("choix_defense")

    def degats_bloques(self, araignee):
        limite = DEGATS_BLOCAGE_REINE if araignee.boss else DEGATS_BLOCAGE
        return min(araignee.degats, limite)

    def coup_bloque(self):
        """L'attaque arrive sur le bouclier : dégâts réduits."""
        degats = self.degats_bloques(self.attaquante)
        self.joueur.subir(degats, bloque=True)
        sons.jouer("bloque")
        self.secousse = 150
        self.texte(f"Bloqué ! -{degats} PV", JOUEUR_X, TEXTE_Y, BLEU)
        self.changer("resultat")

    def esquive_ratee(self):
        degats = self.attaquante.degats
        self.joueur.subir(degats)
        sons.jouer("blesse")
        self.secousse = 450 if self.attaquante.boss else 250
        self.texte(f"-{degats} PV", JOUEUR_X, TEXTE_Y, ROUGE)
        self.changer("resultat")

    def recompenser(self, mortes):
        """Araignées tuées : +PV, +XP, +mana (un seul texte pour chaque gain)."""
        n = len(mortes)
        xp = sum(a.xp for a in mortes)
        self.kills += n
        self.joueur.soigner(SOIN_PAR_KILL * n)
        self.joueur.gagner_mana(MANA_PAR_KILL * n)
        self.texte(f"+{SOIN_PAR_KILL * n} PV", JOUEUR_X, TEXTE_Y, VERT)
        self.texte(f"+{xp} XP", JOUEUR_X, TEXTE_Y + 20, BLEU)
        self.texte(f"+{MANA_PAR_KILL * n} mana", JOUEUR_X, TEXTE_Y + 40, VIOLET)
        if self.joueur.gagner_xp(xp):
            sons.jouer("niveau")
            self.texte(f"NIVEAU {self.joueur.niveau} !  Dégâts {self.joueur.degats}",
                       JOUEUR_X + 60, TEXTE_Y - 55, JAUNE)

    def debut_attaques(self):
        """Les araignées encore en vie attaquent l'une après l'autre
        (sauf les étourdies, qui passent leur tour)."""
        self.file_attaque = [a for a in self.araignees if not a.etourdie]
        self.attaque_suivante()

    def attaque_suivante(self):
        if self.file_attaque:
            self.attaquante = self.file_attaque.pop(0)
            self.attente_ms = random.randint(ATTENTE_MIN_MS, ATTENTE_MAX_MS)
            self.changer("attente")
        else:
            self.attaquante = None
            self.bloque = False
            self.joueur.en_garde = False
            for a in self.araignees:
                a.etourdie = False   # l'étourdissement ne dure qu'un tour
            self.changer("tour_joueur")

    def fin_de_mort(self):
        """Appelé quand l'animation de mort est terminée."""
        mortes = self.mourantes
        self.mourantes = []
        ancienne_cible = self.araignees[self.cible]
        for a in mortes:
            self.araignees.remove(a)
        if any(a.boss for a in mortes):
            self.changer("victoire")
            return
        self.recompenser(mortes)
        if self.araignees:
            # On garde la même cible si elle est encore en vie
            if ancienne_cible in self.araignees:
                self.cible = self.araignees.index(ancienne_cible)
            else:
                self.cible = min(self.cible, len(self.araignees) - 1)
            self.tour_des_araignees()
        elif self.groupes + 1 >= COMBAT_REINE:   # le prochain combat est celui de la reine
            sauvegarde.sauvegarder(self.donnees_sauvegarde())
            self.texte("Partie sauvegardée", LARGEUR // 2, 150, BLANC, duree=2200)
            self.arrivee_reine()
        else:
            self.nouveau_groupe()

    # --- Mise à jour ----------------------------------------------------
    def update(self, dt):
        if self.etat not in ("defaite", "victoire"):
            self.temps_ms += dt
        self.chrono += dt
        self.secousse = max(0, self.secousse - dt)
        self.joueur.update(dt)
        for a in self.araignees:
            a.update(dt)
        for t in self.textes:
            t.update(dt)
        self.textes = [t for t in self.textes if t.reste > 0]
        for e in self.effets:
            e.update(dt)
        self.effets = [e for e in self.effets if e.reste > 0]

        if self.etat == "arrivee":
            for a in self.araignees:
                a.marcher(dt)
            if all(a.arrivee for a in self.araignees):
                self.changer("tour_joueur")

        elif self.etat == "apres_attaque":
            if self.chrono >= PAUSE_APRES_COUP_MS:
                mortes = [a for a in self.araignees if a.morte]
                if mortes:
                    self.mourantes = mortes
                    sons.jouer("mort")
                    self.changer("mort")
                else:
                    self.tour_des_araignees()

        elif self.etat == "mort":
            duree = PAUSE_MORT_MS * (3 if any(a.boss for a in self.mourantes) else 1)
            for a in self.mourantes:
                a.opacite = max(0, 255 - 255 * self.chrono // duree)
            if self.chrono >= duree:
                self.fin_de_mort()

        elif self.etat == "attente":
            a = self.attaquante
            a.decalage = min(RECUL, a.decalage + 0.05 * dt)   # recule doucement
            if self.chrono >= self.attente_ms:
                sons.jouer("alerte")
                self.changer("fenetre")

        elif self.etat == "fenetre":
            a = self.attaquante
            # Bondit jusqu'à toucher le guerrier
            bond = (a.x_cible - a.image.get_width() / 2) - (JOUEUR_X + 10)
            t = min(1, self.chrono / a.fenetre_ms)
            a.decalage = RECUL - (RECUL + bond) * t
            if self.chrono >= a.fenetre_ms:
                if self.bloque:
                    self.coup_bloque()
                else:
                    self.esquive_ratee()

        elif self.etat == "resultat":
            self.attaquante.decalage *= 0.85   # revient à sa place
            if self.chrono >= PAUSE_APRES_COUP_MS:
                self.attaquante.decalage = 0
                if self.joueur.mort:
                    self.changer("defaite")
                else:
                    self.attaque_suivante()

    # --- Dessin ---------------------------------------------------------
    def dessiner(self, ecran, polices):
        # La plus lointaine d'abord, l'attaquante par-dessus les autres
        ordre = sorted(self.araignees, key=lambda a: (a is self.attaquante, -a.x))
        for a in ordre:
            a.dessiner(ecran, polices["mini"])
        self.joueur.dessiner(ecran)
        for e in self.effets:
            e.dessiner(ecran)

        # Flèches jaunes au-dessus des cibles : la cible de l'épée (s'il y a un choix),
        # ou toutes les araignées touchées par le sort sélectionné
        cibles = []
        if self.etat == "tour_joueur" and len(self.araignees) > 1:
            cibles = [self.araignees[self.cible]]
        elif self.etat == "menu_sorts":
            cibles = self.cibles_du_sort(self.sorts[self.sort_choisi])
        for a in cibles:
            r = a.rect()
            x, y = r.centerx, r.top - (4 if a.boss else 28)
            pygame.draw.polygon(ecran, JAUNE, [(x - 6, y - 8), (x + 6, y - 8), (x, y)])

        # « ! » au-dessus de l'araignée qui attaque
        if self.etat == "fenetre":
            r = self.attaquante.rect()
            a_boss = self.attaquante.boss
            img = polices["grande"].render("!", True, ROUGE)
            ecran.blit(img, img.get_rect(midbottom=(r.centerx, r.top - (4 if a_boss else 26))))

        # Barre de vie de la reine, en haut au centre
        if self.contre_reine and self.araignees and self.araignees[0].boss:
            self.dessiner_barre_reine(ecran, polices, self.araignees[0])

        for t in self.textes:
            img = polices["petite"].render(t.texte, True, t.couleur)
            img.set_alpha(max(0, min(255, 255 * t.reste // 400)))
            ecran.blit(img, img.get_rect(center=(t.x, t.y)))

        if self.etat == "menu_sorts":
            self.dessiner_menu_sorts(ecran, polices)

        if self.etat == "tour_joueur":
            consigne = f"[Haut] {self.joueur.arme}    [Bas] magie"
            if len(self.araignees) > 1:
                consigne += "    [Gauche]/[Droite] cible"
        elif self.etat == "menu_sorts":
            consigne = "[Gauche]/[Droite] choisir    [Haut] lancer    [Bas] retour"
        elif self.etat == "choix_defense":
            reine = self.araignees[0].boss
            consigne = (f"[Haut] esquiver    [Bas] bloquer "
                        f"(-{DEGATS_BLOCAGE_REINE if reine else DEGATS_BLOCAGE} PV par attaque)")
        elif self.etat in ("attente", "fenetre") and self.bloque:
            consigne = "En garde : tu ne peux pas esquiver"
        elif self.etat in ("attente", "fenetre"):
            consigne = "Attends le  !  puis [Haut] pour esquiver"
        else:
            consigne = None
        if consigne:
            # Bandeau sombre en bas pour que la consigne reste lisible devant les pieds
            bandeau = pygame.Surface((ecran.get_width(), 22), pygame.SRCALPHA)
            bandeau.fill((0, 0, 0, 150))
            ecran.blit(bandeau, (0, ecran.get_height() - 22))
            img = polices["petite"].render(consigne, True, BLANC)
            ecran.blit(img, img.get_rect(midbottom=(ecran.get_width() // 2, ecran.get_height() - 3)))

    def dessiner_menu_sorts(self, ecran, polices):
        """Deux cases au-dessus du bandeau : le sort choisi est encadré en jaune,
        les sorts trop chers sont en gris."""
        sorts = self.sorts
        largeur, hauteur, espace = 290, 40, 10
        x0 = LARGEUR // 2 - (len(sorts) * largeur + (len(sorts) - 1) * espace) // 2
        y = ecran.get_height() - 22 - hauteur - 6
        for i, sort in enumerate(sorts):
            case = pygame.Rect(x0 + i * (largeur + espace), y, largeur, hauteur)
            fond = pygame.Surface(case.size, pygame.SRCALPHA)
            fond.fill((15, 10, 30, 210))
            ecran.blit(fond, case)
            assez = self.joueur.mana >= sort["cout"]
            choisi = i == self.sort_choisi
            pygame.draw.rect(ecran, JAUNE if choisi else (90, 80, 120), case, 2)
            couleur = (JAUNE if choisi else BLANC) if assez else GRIS
            nom = polices["petite"].render(f"{sort['nom']}  ({sort['cout']} mana)", True, couleur)
            ecran.blit(nom, nom.get_rect(midtop=(case.centerx, case.top + 4)))
            info = polices["mini"].render(self.decrire_sort(sort), True, VIOLET if assez else GRIS)
            ecran.blit(info, info.get_rect(midbottom=(case.centerx, case.bottom - 4)))

    def dessiner_barre_reine(self, ecran, polices, reine):
        barre = pygame.Rect(0, 0, 240, 10)
        barre.midtop = (LARGEUR // 2, 62)
        nom = polices["petite"].render("Reine des araignées", True, BLANC)
        ecran.blit(nom, nom.get_rect(midbottom=(barre.centerx, barre.top - 3)))
        pygame.draw.rect(ecran, (40, 10, 40), barre)
        plein = barre.copy()
        plein.w = round(barre.w * reine.pv / reine.pv_max)
        pygame.draw.rect(ecran, (170, 60, 200), plein)
        pygame.draw.rect(ecran, NOIR, barre, 1)
        texte = f"{reine.pv}/{reine.pv_max}"
        if reine.malediction:
            texte += f"   maudite ({reine.malediction})"
        if reine.etourdie:
            texte += "   étourdie"
        pv = polices["petite"].render(texte, True, VIOLET if reine.malediction else BLANC)
        ecran.blit(pv, pv.get_rect(midtop=(barre.centerx, barre.bottom + 2)))
