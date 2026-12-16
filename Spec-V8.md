# **\[Red hat\] : spec principale**

**Version 8, 16/12/2026**  
*Remplace chaque \[crochet\] par ta réponse. Si tu ne sais pas répondre à une ligne, ton idée n'est pas encore assez claire : prends le temps d'y réfléchir.*

## **L'idée en une phrase**

Le joueur choisit un héros au chapeau rouge, avec son arme et ses deux sorts à lui, qui combat des araignées tour par tour, de la forêt jusqu'au fond de leur grotte, et doit tuer la reine des araignées pour gagner.

## **Technique**

> * Langage : Python 3.12 avec Pygame (pygame-ce)  
> * Lancement : `python main.py`  
> * Tous les réglages chiffrés sont dans `config.py` (dont les personnages, dans la liste `PERSONNAGES`, leurs sorts, dans `SORTS_PAR_PERSONNAGE`, et les décors, dans `DECORS_VAGUES` et `DECOR_REINE`)

## **Les personnages**

> * Choix : sur l'écran titre, la touche P passe au personnage suivant. Le personnage choisi s'affiche à gauche du titre, avec son nom. Le choix est gardé dans `options.json` et repris au prochain lancement  
> * Les 4 personnages, tous avec un chapeau rouge :

| Personnage | Arme | Ses 2 sorts | Sprite | Taille max à l'écran |
| :---- | :---- | :---- | :---- | :---- |
| Le Guerrier | épée (et bouclier) | Frappe héroïque, Lame tourbillon | `personnage.jpg` | 64x128 |
| La Bûcheronne | hache | Hache lancée, Fendoir sismique | `personnage-2.jpg` | 120x128 |
| Le Fermier | fourche | Coup de fourche, Bonne récolte | `personnage-3.jpg` | 120x128 |
| La Faucheuse | faux | Malédiction, Faux spectrale | `personnage-4.jpg` | 120x128 |

> * Les personnages à arme longue ont droit à plus de largeur pour ne pas être rapetissés. Les proportions des images sont gardées  
> * Ce qui change d'un personnage à l'autre : l'apparence, le nom de l'arme et les 2 sorts (voir « La magie »). PV, mana et dégâts de l'arme sont les mêmes pour tous  
> * Il bouge comment : il ne se déplace pas. Pendant son tour, il attaque avec son arme (flèche du haut) ou lance un sort (flèche du bas). Il choisit ensuite d'esquiver (flèche du haut) ou de bloquer (flèche du bas) pendant le tour des araignées  
> * Nombre de vies : 10 PV maximum  
> * Mana : 10 maximum, 5 au début de la partie. Le mana sert à lancer les sorts  
> * Expérience : chaque araignée tuée rapporte de l'XP (1 XP en vague 1, +1 par vague), rend 1 PV (sans dépasser 10) et rapporte 1 mana (sans dépasser 10)  
> * Niveau : chaque niveau demande plus d'XP que le précédent. Il faut 6 XP pour passer du niveau 1 au niveau 2, puis 2 XP de plus à chaque niveau. Chaque niveau donne +1 dégât à l'arme (et donc aux sorts qui utilisent les dégâts de l'arme)

| Passage de niveau | 1→2 | 2→3 | 3→4 | 4→5 | 5→6 | 6→7 | 7→8 | 8→9 | 9→10 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| XP demandée | 6 | 8 | 10 | 12 | 14 | 16 | 18 | 20 | 22 |
| XP totale | 6 | 14 | 24 | 36 | 50 | 66 | 84 | 104 | 126 |

> * Ces chiffres sont choisis pour que le joueur soit niveau 3 à la fin de la vague 1, niveau 6 à la fin de la vague 2 et niveau 9 contre la reine  
> * Réglages : `XP_PREMIER_NIVEAU = 6` et `XP_EN_PLUS_PAR_NIVEAU = 2` dans `config.py`

## **Le combat**

> * Combat au tour par tour  
> * Tour du joueur, au choix :
>   * flèche du haut : coup d'arme sur la cible, 2 dégâts (+1 par niveau). La consigne affiche le nom de l'arme du personnage (« [Haut] épée », « [Haut] hache », « [Haut] fourche » ou « [Haut] faux »)  
>   * flèche du bas : ouvre le menu des sorts (voir « La magie »)  
> * Choix de la défense, juste après l'action du joueur (sans limite de temps) :
>   * flèche du haut : esquiver  
>   * flèche du bas : bloquer  
>   * si toutes les araignées sont étourdies, ce choix est sauté : aucune n'attaque, « Elle est étourdie ! » (ou « Elles sont étourdies ! ») s'affiche et le joueur rejoue  
> * Esquiver : chaque araignée recule pendant un temps aléatoire (0,5 à 1,5 s), puis un « ! » rouge apparaît au-dessus d'elle, avec un petit bip, et elle bondit. Le joueur doit appuyer sur la flèche du haut pendant la fenêtre d'esquive qui suit le « ! »  
>   * Appuyer trop tôt (avant le « ! ») compte comme une esquive ratée  
>   * Esquive ratée : le joueur perd les dégâts de l'araignée (1 PV en vague 1, +1 par vague)  
> * Bloquer : le personnage se met en garde pour tout le tour des araignées. Il ne peut pas esquiver, mais chaque attaque ne lui fait perdre que 1 PV (2 PV contre la reine). La garde tombe au début du tour suivant du joueur  
> * Avec plusieurs araignées (jusqu'à 4) : flèches gauche et droite pour choisir la cible (flèche jaune au-dessus d'elle), les araignées attaquent l'une après l'autre, de gauche à droite. Une araignée étourdie passe son tour  
> * Si plusieurs araignées meurent en même temps (sort, malédiction), elles disparaissent ensemble et leurs gains (PV, XP, mana) s'additionnent  
> * Pause : la touche O ouvre les options à tout moment. Le combat est figé (araignées, temps de jeu, fenêtre d'esquive) et reprend exactement au même point quand on revient

## **La magie**

> * Chaque personnage a 2 sorts à lui. Les anciens sorts communs (Boule de feu, Souffle du dragon) n'existent plus  
> * Menu des sorts : pendant son tour, le joueur appuie sur la flèche du bas. Deux cases s'affichent en bas de l'écran, avec le nom, le coût et l'effet de chaque sort. Les dégâts affichés sont ceux du moment (ils tiennent compte du niveau et de la vague)  
>   * flèches gauche et droite : choisir le sort (encadré en jaune)  
>   * flèche du haut : lancer le sort. Lancer un sort remplace le coup d'arme pour ce tour  
>   * flèche du bas : refermer le menu  
>   * Les flèches jaunes montrent les araignées qui seront touchées  
>   * Un sort trop cher est grisé. Si on essaie quand même, « Pas assez de mana ! » s'affiche et rien ne se passe  
> * Les 8 sorts (valeurs en vague 1) :

| Personnage | Sort | Mana | Effet | Amélioration par vague |
| :---- | :---- | :---- | :---- | :---- |
| Guerrier | Frappe héroïque | 4 | Le double des dégâts de l'épée sur la cible | +3 dégâts |
| Guerrier | Lame tourbillon | 5 | Les dégâts de l'épée sur toutes les araignées | +2 dégâts |
| Bûcheronne | Hache lancée | 3 | Le double des dégâts de la hache sur l'araignée la plus lointaine (la plus à droite) | +3 dégâts |
| Bûcheronne | Fendoir sismique | 6 | 3 dégâts à toutes les araignées, qui sont étourdies | +3 dégâts |
| Fermier | Coup de fourche | 3 | 3 dégâts à la cible, qui est étourdie | +4 dégâts |
| Fermier | Bonne récolte | 4 | +4 PV (sans dépasser 10) | +1 PV |
| Faucheuse | Malédiction | 6 | La cible est maudite pendant 5 tours | aucune |
| Faucheuse | Faux spectrale | 6 | 3 dégâts à toutes les araignées, +2 mana pour chaque araignée tuée par le sort (en plus du +1 mana normal) | +3 dégâts |

> * Étourdie : l'araignée n'attaque pas au prochain tour des araignées. L'effet ne dure qu'un tour. La reine peut être étourdie aussi  
> * Maudite :
>   * l'araignée perd 1/10 de ses PV restants (arrondi en dessous, au moins 1) à chaque tour, juste après l'action du joueur, pendant 5 tours, à partir du tour qui suit le sort  
>   * un nouveau sort remet la malédiction à 5 tours (elle ne se cumule pas)  
>   * la reine peut être maudite aussi : sur ses 200 PV, la malédiction lui retire environ 20, puis 18, 16, 14 et 13 PV  
> * Amélioration à chaque vague : pour que les sorts restent forts face aux araignées (qui gagnent 5 PV par vague), chaque sort gagne son amélioration au début de la vague 2, puis encore au début de la vague 3. Le sort prend alors un chiffre romain (« Hache lancée II », puis « Hache lancée III »), et « Tes sorts sont plus puissants ! » s'affiche sous « VAGUE 2 ! ». La Malédiction n'est pas améliorée : elle suit déjà les PV de sa cible. Le coût en mana ne change pas  
> * Valeur des sorts au début de chaque vague, au niveau habituel du joueur à ce moment-là :

| Sort | Vague 1 (niv. 1) | Vague 2 (niv. 3) | Vague 3 (niv. 6) | Reine (niv. 9) |
| :---- | :---- | :---- | :---- | :---- |
| Frappe héroïque | 4 | 11 | 20 | 26 |
| Lame tourbillon | 2 | 6 | 11 | 14 |
| Hache lancée | 4 | 11 | 20 | 26 |
| Fendoir sismique | 3 | 6 | 9 | 9 |
| Coup de fourche | 3 | 7 | 11 | 11 |
| Bonne récolte | +4 PV | +5 PV | +6 PV | +6 PV |
| Faux spectrale | 3 | 6 | 9 | 9 |

> * Réglages : chaque sort est décrit dans `SORTS_PAR_PERSONNAGE` (`config.py`). Son amélioration par vague est dans son champ `par_vague`, la part de PV retirée par la malédiction dans `MALEDICTION_PART`

## **L'écran**

> * Taille du jeu : 640x360, 60 ips. L'image est agrandie à la taille de la fenêtre choisie dans les options, sans être déformée (bandes noires si le format de l'écran est différent)  
> * Les décors : un par vague. On part de la forêt et on s'enfonce peu à peu jusqu'au repaire de la reine :

| Moment | Décor | Fichier |
| :---- | :---- | :---- |
| Vague 1 | La forêt, devant l'entrée de la grotte | `1st-background.jpg` |
| Vague 2 | L'entrée de la grotte, la forêt encore visible derrière | `2nd-background.jpg` |
| Vague 3 | La grotte rocheuse gris foncé, pleine de toiles | `fond.jpg` |
| La reine | Le repaire de la reine, couvert de toiles et de cocons | `1st-boss-background.jpg` |

> * Chaque décor remplit tout l'écran sans être déformé (il est un peu rogné sur les bords si son format est différent). Les bandes blanches autour d'une image (comme celles de `1st-background.jpg`) sont coupées automatiquement  
> * Le décor change d'un coup au début d'une nouvelle vague et à l'arrivée de la reine  
> * Placement : le personnage et les araignées sont au milieu de l'écran (le personnage à gauche du centre, les araignées à sa droite). À 4 araignées, elles sont un peu resserrées pour tenir dans l'écran  
> * Ce qui est affiché en permanence :
>   * en haut à gauche : les PV, en dessous le niveau avec une barre d'XP (XP gagnée dans le niveau / XP demandée pour le suivant, par exemple « XP 4/22 »), et en dessous la barre de mana (10 carrés violets et « Mana 5/10 »)  
>   * en haut à droite : la vague et le numéro du combat dans la vague (par exemple « Vague 2 - Combat 7/10 »), en dessous le nombre d'araignées tuées, et en dessous un rappel « [O] Options »  
>   * au-dessus de chaque araignée : sa barre de vie et son nombre de PV (par exemple « 15/15 »). Une araignée maudite a ses PV en violet, suivis des tours de malédiction restants (par exemple « 12/15 (3) »)  
>   * pendant le combat contre la reine : sa barre de vie et ses PV en haut au centre, avec « maudite (3) » et/ou « étourdie » si c'est le cas  
>   * en bas : la consigne du moment, sur un bandeau sombre

## **Les obstacles ou ennemis**

> * Ce que c'est : des araignées seules ou en groupe, d'environ 128x96 pixels à l'écran (les proportions des images sont gardées), qui ont 5 PV en vague 1  
> * Les vagues : la partie compte 3 vagues de 10 combats chacune. Nombre d'araignées par combat, le même dans chaque vague (sans hasard) :
>   * combats 1 à 4 : 1 araignée  
>   * combats 5 à 7 : 2 araignées  
>   * combats 8 et 9 : 3 araignées  
>   * combat 10 : 4 araignées dans les vagues 1 et 2, la reine dans la vague 3  
> * Apparence :
>   * vague 1 : araignées violettes (`arraignées-1-2.jpg`, en haut)  
>   * vague 2 : araignées rouges (`arraignées-1-2.jpg`, en bas)  
>   * vague 3 : araignées vertes aux yeux jaunes, un nouveau modèle fabriqué par le code en recolorant l'araignée violette  
> * D'où ils arrivent et à quelle vitesse : les nouvelles araignées arrivent de la droite de l'écran en marchant jusqu'au personnage. Chaque araignée d'un groupe arrive un peu après la précédente  
> * Ce qui se passe si on les touche : on perd des PV (1 PV en vague 1, +1 par vague), ou 1 PV si on bloque  
> * Le boss : la reine des araignées, une araignée géante violette aux yeux rouges et au venin vert, d'environ 256x256 pixels à l'écran, sprite `reine-des-araignées.jpg`. Elle arrive au 30e combat (le 10e combat de la vague 3). 200 PV, 4 dégâts (2 si on bloque), fenêtre d'esquive de 260 ms  
> * Aucune araignée normale n'arrive pendant le combat contre la reine

## **Gagner et perdre**

> * On gagne des points quand : on tue une araignée (1 XP en vague 1, 2 XP en vague 2, 3 XP en vague 3, et toujours 1 mana)  
> * On gagne quand : on tue la reine des araignées  
> * On perd quand : nos points de vie atteignent 0  
> * Le jeu devient plus dur quand : une nouvelle vague commence (tous les 10 combats). Ses araignées ont 5 PV supplémentaires, 1 dégât supplémentaire et une fenêtre d'esquive de 300 ms au lieu de 500 ms (elle reste ensuite à 300 ms). En échange, chaque kill rapporte 1 XP de plus et les sorts sont améliorés. Les niveaux, eux, demandent de plus en plus d'XP  
> * Déroulement d'une partie : 20 araignées en vague 1 (20 XP, niveau 3), 20 en vague 2 (60 XP au total, niveau 6) et 16 en vague 3, soit 56 araignées avant la reine. Le joueur arrive devant elle avec 108 XP, au niveau 9 (4/22 XP vers le niveau 10), et fait 10 dégâts par coup d'arme : il faut 20 coups pour la tuer (moins avec la magie). Pendant le combat contre la reine, on ne regagne pas de mana (aucune araignée à tuer) : on n'a que le mana avec lequel on arrive

## **La sauvegarde**

> * Quand : juste avant le combat contre la reine (après le 29e combat)  
> * Où : dans le fichier `sauvegarde.json`, à côté du jeu. Elle survit à la fermeture du jeu  
> * Contenu : PV, XP totale, mana, nombre d'araignées tuées, vague, temps de jeu. Le niveau est recalculé à partir de l'XP totale (une sauvegarde faite avec l'ancien système d'XP reste donc valable)  
> * Le personnage n'est pas sauvegardé : on reprend avec celui choisi sur l'écran titre (et donc avec ses sorts)  
> * Si le joueur meurt contre la reine : il réapparaît juste avant le combat, avec les PV et le mana qu'il avait au moment de la sauvegarde  
> * Le temps de jeu reprend celui de la sauvegarde : les essais ratés contre la reine ne sont pas comptés  
> * La sauvegarde est effacée après la victoire  
> * Une sauvegarde faite avant l'arrivée du mana reste lisible : le joueur repart alors avec 5 mana

## **Le son**

> * Tous les sons et la musique sont fabriqués par le code (aucun fichier audio)  
> * Musique de combat : une boucle rétro en la mineur pendant les combats, et une version plus rapide et plus sombre en ré mineur contre la reine. Pas de musique sur les écrans de titre, de game over et de victoire  
> * Dans les options, la musique du combat en cours continue (celle de la reine si on est contre elle, sinon la musique de combat), pour régler le volume en l'entendant  
> * Effets sonores : attaque, impact, bip du « ! », esquive réussie, coup bloqué (son métallique), personnage touché, mort d'une araignée, montée de niveau, arrivée de la reine, victoire, game over  
> * Sons des sorts :
>   * Frappe héroïque, Coup de fourche : un impact  
>   * Lame tourbillon, Hache lancée : un souffle qui tourne  
>   * Fendoir sismique : une explosion grave  
>   * Bonne récolte : petites notes qui montent  
>   * Malédiction (et chaque tour de malédiction) : un son grave et tremblant  
>   * Faux spectrale : un sifflement fantôme  
> * Si l'ordinateur n'a pas de son disponible, le jeu tourne sans son

## **Les effets visuels**

> * Une petite lumière chaude (orangée, comme une lanterne) entoure le personnage, sur l'écran titre et en combat. Elle respire doucement (son intensité varie lentement). Elle éclaircit ce qui est derrière le personnage. Réglages : `HALO_COULEUR` et `HALO_OPACITE` dans `config.py`  
> * L'écran tremble quand le personnage est touché (plus fort quand c'est la reine, plus faiblement quand il bloque), quand il lance un sort sur les araignées et à l'arrivée de la reine. Les infos en haut de l'écran restent fixes  
> * L'araignée touchée fait un flash blanc  
> * Le personnage avance d'un pas quand il attaque ou lance un sort, saute quand il esquive et clignote quand il est touché  
> * En garde, un bouclier d'énergie bleu apparaît devant le personnage. Il s'illumine à chaque coup bloqué  
> * Chaque sort a sa couleur (doré, bleu acier, gris, brun, paille, vert, violet, bleu spectral) :
>   * sort sur une cible : un éclat rond de la couleur du sort sur l'araignée touchée  
>   * sort sur toutes les araignées : une vague de la couleur du sort qui part du personnage jusqu'au bord droit de l'écran, et un éclat sur chaque araignée  
>   * Hache lancée : une hache qui vole en tournoyant jusqu'à l'araignée la plus lointaine  
>   * Bonne récolte : un éclat vert sur le personnage  
> * Une araignée étourdie a trois petites étoiles jaunes qui tournent au-dessus de sa tête  
> * Une araignée maudite a des volutes violettes qui montent autour d'elle (plus grandes sur la reine)  
> * Les dégâts, les PV, l'XP et le mana gagnés s'affichent en petits textes qui montent et disparaissent (« En garde ! », « Bloqué ! -1 PV », « Frappe héroïque ! », « Étourdie ! », « Maudite ! », « +1 mana »…)  
> * Une araignée morte disparaît en fondu

## **Les options**

> * Accès : touche O, à tout moment (écran titre, combat, game over, victoire). En partie, le combat est en pause et les options s'affichent par-dessus la scène assombrie. Depuis le titre, elles s'affichent sur un fond noir  
> * Résolution : fenêtres 640x360, 960x540, 1280x720, 1600x900, 1920x1080 ou 2560x1440 (seulement celles qui tiennent dans l'écran du PC), ou plein écran. Par défaut : 1280x720  
> * Volume de la musique : de 0 à 100 %, par pas de 10 (70 % par défaut)  
> * Volume des effets : de 0 à 100 %, par pas de 10 (80 % par défaut). Un petit son se joue à chaque changement  
> * Commandes : haut et bas pour choisir une ligne, gauche et droite pour changer la valeur, Échap (ou Entrée sur « Retour ») pour revenir là où on était (titre, combat, game over ou victoire)  
> * Les choix (et le personnage choisi) sont gardés dans le fichier `options.json` et repris au prochain lancement  
> * Sous Windows, le jeu tient compte de la mise à l'échelle de l'écran (125 %, 150 %...) pour que l'image reste nette

## **Les écrans**

> * Écran de départ : sur un fond noir, le titre et le personnage choisi (dans sa lumière, avec son nom). Flèche du haut pour commencer, P pour changer de personnage. Si une sauvegarde existe : C pour continuer avant la reine. O pour les options  
> * Écran des options : voir « Les options »  
> * Écran de fin : game over, R pour rejouer. Après une mort contre la reine : R pour réapparaître avant la reine, N pour une nouvelle partie  
> * Écran de victoire : après avoir tué la reine des araignées, affiche le temps de jeu, le nombre d'araignées tuées et le niveau. R ramène à l'écran titre (on peut y changer de personnage avant de rejouer)  
> * Échap pour quitter (sauf dans les options, où Échap ramène à l'écran précédent)

## **Priorités**

> * Indispensable : le système de combat, game over (fait)  
> * Important : le nombre d'araignées par combat, chaque araignée tuée rend 1 PV, le blocage, la magie (fait)  
> * Bonus : finitions (sons, musique, effets visuels), menu des options (fait), choix du personnage, décors par vague, sorts propres à chaque personnage et améliorés à chaque vague (fait)

## **Questions encore ouvertes**

> * Échap ferme le jeu même en plein combat : on peut quitter par erreur. Faut-il qu'Échap ouvre plutôt les options en partie, avec une ligne « Quitter » dans les options ?  
> * Faut-il un fondu au noir quand le décor change (nouvelle vague, arrivée de la reine) ?  
> * Équilibre des sorts à vérifier en jouant :
>   * la Malédiction retire environ 80 PV à la reine pour 6 mana : faut-il plafonner ses dégâts par tour ?  
>   * le Coup de fourche (3 mana) et le Fendoir sismique étourdissent aussi la reine : faut-il qu'elle y résiste ?  
>   * les sorts qui utilisent les dégâts de l'arme (Frappe héroïque, Lame tourbillon, Hache lancée) montent avec le niveau ET avec la vague : 26 dégâts contre la reine, est-ce trop ?  
> * Le texte de l'écran de victoire dit encore « [R] pour rejouer » : faut-il écrire « [R] retour au titre » ?

## **Historique des versions**

| Version | Date | Ce qui a changé |
| :---- | :---- | :---- |
| V1 |  | Première version |
| V2 | 15/12/2026 | Combat au tour par tour (attaque et esquive à la flèche du haut, 2 dégâts), choix de la cible avec gauche/droite, XP et niveaux, PV max 10, arrivée des araignées en marchant, la reine des araignées remplace le roi des monstres, écran de victoire, nouveau fond de grotte (`fond.jpg`) |
| V3 | 15/12/2026 | Jeu codé en Pygame. Signal d'esquive « ! » après une attente aléatoire, appui trop tôt = esquive ratée. Tailles à l'écran (araignées 64x48, reine 128x128). Araignées violettes puis rouges dès la vague 2. Fenêtre d'esquive fixée à 300 ms après la vague 2. Pas d'araignées pendant la reine. La reine arrive au 26e kill (au lieu du niveau 10) et fait 4 dégâts (au lieu de 5). Sauvegarde dans un fichier avant la reine. Affichage de la vague, des kills et de la barre d'XP |
| V4 | 15/12/2026 | Guerrier et araignées agrandis x2 (guerrier 64x128, araignées 128x96, reine 256x256) et placés au milieu de l'écran. Nombre d'araignées par groupe fixé (1, puis 2, puis 3) au lieu du hasard. Nouveau modèle d'araignée verte en vague 3. Fenêtre d'esquive de la reine à 260 ms (au lieu de 200 ms). PV affichés au-dessus des araignées. Musique de combat et effets sonores. Effets visuels (tremblement, flash). Menu des options (résolution, volume de la musique et des effets) |
| V5 | 15/12/2026 | Blocage : après son attaque, le joueur choisit d'esquiver (haut) ou de bloquer (bas). En garde, pas d'esquive mais 1 PV perdu par attaque (2 contre la reine). Vagues de 10 combats (1, 1, 1, 1, 2, 2, 2, 3, 3, 4 araignées) au lieu de vagues de 10 kills. La reine arrive au 30e combat (au lieu du 26e kill). 13 XP par niveau (au lieu de 5) pour être niveau 9 contre la reine. Jusqu'à 4 araignées à la fois. Affichage du numéro du combat dans la vague |
| V6 | 15/12/2026 | Mana (10 max, 5 au départ, +1 par araignée tuée) et barre de mana sous la barre d'XP. Menu des sorts avec la flèche du bas pendant le tour du joueur. Sort « Boule de feu » (4 mana, 4 dégâts à la cible et sa voisine). Sort « Souffle du dragon » (6 mana, 2 dégâts à toutes les araignées + brûlure de 1 dégât par tour pendant 3 tours). Morts multiples. Mana dans la sauvegarde. Sons et effets visuels des sorts |
| V7 | 16/12/2026 | Choix du personnage avec P sur l'écran titre, parmi 4 (Guerrier à l'épée, Bûcheronne à la hache, Fermier à la fourche, Faucheuse à la faux), gardé entre deux lancements. La consigne affiche le nom de l'arme. Petite lumière chaude autour du personnage. Chaque niveau demande plus d'XP (6, puis +2 par niveau, au lieu de 13 fixes), toujours niveau 9 contre la reine. Options accessibles à tout moment avec O (le combat est en pause). Un décor par vague (forêt, entrée de la grotte, grotte) et un décor pour la reine (repaire couvert de toiles). Écran titre sur fond noir |
| V8 | 16/12/2026 | 2 sorts propres à chaque personnage, qui remplacent Boule de feu et Souffle du dragon : Frappe héroïque et Lame tourbillon (Guerrier), Hache lancée et Fendoir sismique (Bûcheronne), Coup de fourche et Bonne récolte (Fermier), Malédiction et Faux spectrale (Faucheuse). Nouveaux effets : étourdie (l'araignée passe son tour) et maudite (1/10 des PV restants par tour pendant 5 tours, remplace la brûlure). Les sorts sont améliorés à chaque vague (chiffre romain II, III), sauf la Malédiction. Nouveaux sons et effets visuels des sorts. Après une victoire, R ramène à l'écran titre |
