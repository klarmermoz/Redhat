"""Red Hat : lance le jeu avec  python main.py
Version navigateur : avec pygbag (pip install pygbag), lancer  pygbag .  dans ce dossier."""
import asyncio
import sys

import pygame

import options
import sauvegarde
import sons
import ui
from assets import charger_tout
from combat import Combat
from config import (FPS, HAUTEUR, LARGEUR, PERSONNAGES, SORTS_PAR_PERSONNAGE,
                    TITRE)
from entities import Joueur, creer_halo

DANS_NAVIGATEUR = sys.platform == "emscripten"   # vrai quand le jeu tourne avec pygbag


class Jeu:
    def __init__(self):
        options.activer_dpi_windows()
        pygame.mixer.pre_init(22050, -16, 1, 512)   # petit tampon = sons sans retard
        pygame.init()
        sons.initialiser()
        pygame.display.set_caption(TITRE)

        # Options (résolution, volumes) gardées entre deux lancements
        self.resolutions = options.resolutions_disponibles()
        self.options = options.charger(self.resolutions)
        self.menu_options = options.MenuOptions(self.options, self.resolutions)
        sons.regler_volumes(self.options["musique"], self.options["effets"])
        self.appliquer_resolution()

        # Le jeu est toujours dessiné en 640x360 sur self.ecran,
        # puis agrandi à la taille de la fenêtre (voir presenter)
        self.ecran = pygame.Surface((LARGEUR, HAUTEUR))
        self.monde = pygame.Surface((LARGEUR, HAUTEUR))   # la scène, qu'on peut faire trembler
        self.horloge = pygame.time.Clock()
        self.images = charger_tout()
        self.halos = [creer_halo(s) for s in self.images["personnages"]]   # pour l'écran titre
        self.polices = ui.creer_polices()
        self.etat = "titre"   # titre, options, jeu, game_over, victoire
        self.combat = None
        self.sauvegarde_titre = sauvegarde.charger()   # lue une fois au lancement
        self.reprise_possible = False
        self.etat_avant_options = "titre"   # où revenir en quittant les options

    # --- Affichage ------------------------------------------------------
    def appliquer_resolution(self):
        choix = self.options["resolution"]
        if choix == options.PLEIN_ECRAN:
            self.fenetre = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            largeur, hauteur = (int(v) for v in choix.split("x"))
            self.fenetre = pygame.display.set_mode((largeur, hauteur))

    def presenter(self):
        """Agrandit l'image 640x360 à la taille de la fenêtre, sans la déformer
        (bandes noires si le format de l'écran est différent)."""
        fl, fh = self.fenetre.get_size()
        echelle = min(fl / LARGEUR, fh / HAUTEUR)
        taille = (round(LARGEUR * echelle), round(HAUTEUR * echelle))
        if taille == (LARGEUR, HAUTEUR):
            image = self.ecran
        elif echelle == int(echelle):
            image = pygame.transform.scale(self.ecran, taille)        # pixels nets
        else:
            image = pygame.transform.smoothscale(self.ecran, taille)  # zoom non entier : lissé
        self.fenetre.fill((0, 0, 0))
        self.fenetre.blit(image, image.get_rect(center=(fl // 2, fh // 2)))
        pygame.display.flip()

    # --- Parties --------------------------------------------------------
    def nouvelle_partie(self, depuis_sauvegarde=None):
        choix = self.options["personnage"]
        joueur = Joueur(self.images["personnages"][choix], PERSONNAGES[choix]["arme"],
                        SORTS_PAR_PERSONNAGE[choix])
        self.combat = Combat(joueur, self.images, depuis_sauvegarde)
        self.etat = "jeu"

    def peut_reprendre(self):
        """Après une mort contre la reine, on peut réapparaître juste avant elle."""
        return self.combat.contre_reine and sauvegarde.charger() is not None

    # --- Entrées --------------------------------------------------------
    def ouvrir_options(self):
        """[O] ouvre les options depuis n'importe quel écran. Le combat est en pause
        (il n'est plus mis à jour) et reprend tel quel au retour."""
        self.etat_avant_options = self.etat
        self.menu_options.selection = 0
        self.etat = "options"

    def gerer_touche(self, touche):
        if touche == pygame.K_o and self.etat != "options":
            self.ouvrir_options()
            return

        if self.etat == "titre":
            if touche == pygame.K_UP:
                self.nouvelle_partie()
            elif touche == pygame.K_c and self.sauvegarde_titre:
                self.nouvelle_partie(self.sauvegarde_titre)
            elif touche == pygame.K_p:   # personnage suivant (gardé pour les prochains lancements)
                self.options["personnage"] = (self.options["personnage"] + 1) % len(PERSONNAGES)
                options.sauvegarder(self.options)

        elif self.etat == "options":
            self.gerer_options(self.menu_options.touche(touche))

        elif self.etat == "jeu":
            if touche == pygame.K_UP:
                self.combat.touche_haut()
            elif touche == pygame.K_DOWN:
                self.combat.touche_bas()
            elif touche == pygame.K_LEFT:
                self.combat.changer_cible(-1)
            elif touche == pygame.K_RIGHT:
                self.combat.changer_cible(+1)

        elif self.etat == "game_over":
            if self.reprise_possible:
                if touche == pygame.K_r:
                    self.nouvelle_partie(sauvegarde.charger())
                elif touche == pygame.K_n:
                    self.nouvelle_partie()
            elif touche == pygame.K_r:
                self.nouvelle_partie()

        elif self.etat == "victoire" and touche == pygame.K_r:
            # Retour à l'écran titre (pour pouvoir changer de personnage avant de rejouer)
            self.sauvegarde_titre = None   # la sauvegarde a été effacée à la victoire
            self.etat = "titre"

    def gerer_options(self, changement):
        if changement is None:
            return
        if changement == "retour":
            self.etat = self.etat_avant_options   # retour là où on était (titre ou combat)
            return
        if changement == "resolution":
            self.appliquer_resolution()
        else:
            sons.regler_volumes(self.options["musique"], self.options["effets"])
            if changement == "effets":
                sons.jouer("coup")   # pour entendre le nouveau volume
        options.sauvegarder(self.options)

    # --- Boucle ---------------------------------------------------------
    def update(self, dt):
        # Musique : pendant les combats (et dans les options, pour régler le volume)
        if self.etat == "jeu":
            sons.musique("reine" if self.combat.contre_reine else "combat")
        elif self.etat == "options":
            en_combat = self.etat_avant_options == "jeu" and self.combat.contre_reine
            sons.musique("reine" if en_combat else "combat")
        else:
            sons.musique(None)

        if self.etat == "jeu":
            self.combat.update(dt)
            if self.combat.defaite:
                self.etat = "game_over"
                self.reprise_possible = self.peut_reprendre()
                sons.jouer("game_over")
            elif self.combat.victoire:
                self.etat = "victoire"
                sauvegarde.effacer()   # partie terminée : plus besoin de la sauvegarde
                sons.jouer("victoire")

    def dessiner(self):
        if self.etat == "titre":
            choix = self.options["personnage"]
            ui.ecran_titre(self.ecran, self.polices, None,   # None = fond noir
                           self.sauvegarde_titre is not None,
                           self.images["personnages"][choix], self.halos[choix],
                           PERSONNAGES[choix]["nom"], pygame.time.get_ticks())
        elif self.etat == "options":
            fond = None   # depuis le titre : fond noir
            if self.etat_avant_options != "titre":
                # Depuis une partie : les options s'affichent sur le combat figé
                self.dessiner_partie(self.etat_avant_options)
                fond = self.ecran.copy()
            ui.ecran_options(self.ecran, self.polices, fond,
                             self.menu_options.lignes(), self.menu_options.selection)
        else:
            self.dessiner_partie(self.etat)
        self.presenter()

    def dessiner_partie(self, etat):
        c = self.combat
        # La scène est dessinée à part, puis posée avec un décalage si l'écran tremble.
        # L'interface (PV, niveau...) reste fixe par-dessus.
        decors = self.images["decors"]
        decor = decors["reine"] if c.contre_reine else decors[c.vague]
        self.monde.blit(decor, (0, 0))
        c.dessiner(self.monde, self.polices)
        self.ecran.fill((0, 0, 0))
        self.ecran.blit(self.monde, c.decalage_ecran())
        ui.dessiner_hud(self.ecran, self.polices, c.joueur, c.vague, c.groupes, c.kills)
        if etat == "game_over":
            ui.ecran_game_over(self.ecran, self.polices, c.kills, self.reprise_possible)
        elif etat == "victoire":
            ui.ecran_victoire(self.ecran, self.polices, c.temps_ms, c.kills, c.joueur.niveau)

    async def lancer(self):
        """Boucle principale, asynchrone pour pygbag (le jeu dans un navigateur) :
        à chaque image, « await asyncio.sleep(0) » rend la main au navigateur pour
        qu'il affiche l'image et lise le clavier. Sur PC, ça ne change rien."""
        en_cours = True
        while en_cours:
            dt = min(self.horloge.tick(FPS), 50)   # ms, plafonné pour éviter les sauts
            for event in pygame.event.get():
                # Échap quitte le jeu (sauf dans les options, où Échap = retour).
                # Dans le navigateur, on ne quitte pas : la page resterait figée.
                echap = (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                         and self.etat != "options" and not DANS_NAVIGATEUR)
                if event.type == pygame.QUIT or echap:
                    en_cours = False   # la boucle s'arrête, le programme se termine
                elif event.type == pygame.KEYDOWN:
                    self.gerer_touche(event.key)
            self.update(dt)
            self.dessiner()
            await asyncio.sleep(0)


async def main():
    await Jeu().lancer()


if __name__ == "__main__":
    asyncio.run(main())
