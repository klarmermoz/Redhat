# **\[Red hat\] : spec principale**

**Version 6, 15/12/2026**  
*Remplace chaque \[crochet\] par ta réponse. Si tu ne sais pas répondre à une ligne, ton idée n'est pas encore assez claire : prends le temps d'y réfléchir.*

## **L'idée en une phrase**

Le joueur est un guerrier au chapeau rouge qui combat des araignées tour par tour, à l'épée et à la magie, et doit tuer la reine des araignées pour gagner.

## **Technique**

> * Langage : Python 3.12 avec Pygame (pygame-ce)  
> * Lancement : `python main.py`  
> * Tous les réglages chiffrés sont dans `config.py` (dont les sorts, dans la liste `SORTS`)

## **Le personnage**

> * Il ressemble à : un guerrier d'environ 64x128 pixels à l'écran, avec un chapeau rouge, qui se bat avec une épée (sprite `personnage.jpg`)  
> * Il bouge comment : il ne se déplace pas. Pendant son tour, il donne un coup d'épée (flèche du haut) ou lance un sort (flèche du bas). Il choisit ensuite d'esquiver (flèche du haut) ou de bloquer (flèche du bas) pendant le tour des araignées  
> * Nombre de vies : 10 PV maximum  
> * Mana : 10 maximum, 5 au début de la partie. Le mana sert à lancer les sorts  
> * Expérience : chaque araignée tuée rapporte de l'XP (1 XP en vague 1, +1 par vague), rend 1 PV (sans dépasser 10) et rapporte 1 mana (sans dépasser 10)  
> * Niveau : 13 XP = +1 niveau, chaque niveau donne +1 dégât au coup d'épée (les sorts ne changent pas). Ce chiffre est choisi pour que le joueur soit niveau 9 contre la reine

## **Le combat**

> * Combat au tour par tour  
> * Tour du joueur, au choix :
>   * flèche du haut : coup d'épée sur la cible, 2 dégâts (+1 par niveau)  
>   * flèche du bas : ouvre le menu des sorts (voir « La magie »)  
> * Choix de la défense, juste après l'action du joueur (sans limite de temps) :
>   * flèche du haut : esquiver  
>   * flèche du bas : bloquer  
> * Esquiver : chaque araignée recule pendant un temps aléatoire (0,5 à 1,5 s), puis un « ! » rouge apparaît au-dessus d'elle, avec un petit bip, et elle bondit. Le joueur doit appuyer sur la flèche du haut pendant la fenêtre d'esquive qui suit le « ! »  
>   * Appuyer trop tôt (avant le « ! ») compte comme une esquive ratée  
>   * Esquive ratée : le joueur perd les dégâts de l'araignée (1 PV en vague 1, +1 par vague)  
> * Bloquer : le guerrier se met en garde pour tout le tour des araignées. Il ne peut pas esquiver, mais chaque attaque ne lui fait perdre que 1 PV (2 PV contre la reine). La garde tombe au début du tour suivant du joueur  
> * Avec plusieurs araignées (jusqu'à 4) : flèches gauche et droite pour choisir la cible (flèche jaune au-dessus d'elle), les araignées attaquent l'une après l'autre, de gauche à droite  
> * Si plusieurs araignées meurent en même temps (sort, brûlure), elles disparaissent ensemble et leurs gains (PV, XP, mana) s'additionnent

## **La magie**

> * Menu des sorts : pendant son tour, le joueur appuie sur la flèche du bas. Deux cases s'affichent en bas de l'écran, avec le nom, le coût et l'effet de chaque sort  
>   * flèches gauche et droite : choisir le sort (encadré en jaune)  
>   * flèche du haut : lancer le sort. Lancer un sort remplace le coup d'épée pour ce tour  
>   * flèche du bas : refermer le menu  
>   * Les flèches jaunes montrent les araignées qui seront touchées  
>   * Un sort trop cher est grisé. Si on essaie quand même, « Pas assez de mana ! » s'affiche et rien ne se passe  
> * Boule de feu : coûte 4 mana. Inflige 4 dégâts à la cible et à sa voisine de droite (de gauche si la cible est la dernière à droite). S'il n'y a qu'une araignée, elle seule est touchée  
> * Souffle du dragon : coûte 6 mana. Inflige 2 dégâts à toutes les araignées présentes et leur applique l'effet « brûlée » pendant 3 tours  
> * Brûlée :
>   * l'araignée perd 1 PV par tour pendant 3 tours, juste après l'action du joueur, à partir du tour qui suit le souffle  
>   * un nouveau souffle remet la brûlure à 3 tours (elle ne se cumule pas)  
>   * la reine peut être brûlée aussi

## **L'écran**

> * Taille du jeu : 640x360, 60 ips. L'image est agrandie à la taille de la fenêtre choisie dans les options, sans être déformée (bandes noires si le format de l'écran est différent)  
> * Le décor : la grotte du fichier `fond.jpg` (grotte rocheuse gris foncé, pleine de toiles d'araignées)  
> * Placement : le guerrier et les araignées sont au milieu de l'écran (le guerrier à gauche du centre, les araignées à sa droite). À 4 araignées, elles sont un peu resserrées pour tenir dans l'écran  
> * Ce qui est affiché en permanence :
>   * en haut à gauche : les PV, en dessous le niveau avec une barre d'XP, et en dessous la barre de mana (10 carrés violets et « Mana 5/10 »)  
>   * en haut à droite : la vague et le numéro du combat dans la vague (par exemple « Vague 2 - Combat 7/10 »), et en dessous le nombre d'araignées tuées  
>   * au-dessus de chaque araignée : sa barre de vie et son nombre de PV (par exemple « 15/15 »). Une araignée brûlée a ses PV en orange, suivis des tours de brûlure restants (par exemple « 4/10 (3) »)  
>   * pendant le combat contre la reine : sa barre de vie et ses PV en haut au centre, avec « brûlée (3) » si elle brûle  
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
> * D'où ils arrivent et à quelle vitesse : les nouvelles araignées arrivent de la droite de l'écran en marchant jusqu'au guerrier. Chaque araignée d'un groupe arrive un peu après la précédente  
> * Ce qui se passe si on les touche : on perd des PV (1 PV en vague 1, +1 par vague), ou 1 PV si on bloque  
> * Le boss : la reine des araignées, une araignée géante violette aux yeux rouges et au venin vert, d'environ 256x256 pixels à l'écran, sprite `reine-des-araignées.jpg`. Elle arrive au 30e combat (le 10e combat de la vague 3). 200 PV, 4 dégâts (2 si on bloque), fenêtre d'esquive de 260 ms  
> * Aucune araignée normale n'arrive pendant le combat contre la reine

## **Gagner et perdre**

> * On gagne des points quand : on tue une araignée (1 XP en vague 1, 2 XP en vague 2, 3 XP en vague 3, et toujours 1 mana)  
> * On gagne quand : on tue la reine des araignées  
> * On perd quand : nos points de vie atteignent 0  
> * Le jeu devient plus dur quand : une nouvelle vague commence (tous les 10 combats). Ses araignées ont 5 PV supplémentaires, 1 dégât supplémentaire et une fenêtre d'esquive de 300 ms au lieu de 500 ms (elle reste ensuite à 300 ms). En échange, chaque kill rapporte 1 XP de plus  
> * Déroulement d'une partie : 20 araignées en vague 1, 20 en vague 2 et 16 en vague 3, soit 56 araignées avant la reine. Le joueur arrive devant elle avec 108 XP, au niveau 9, et fait 10 dégâts par coup d'épée : il faut 20 coups pour la tuer (moins avec la magie)

## **La sauvegarde**

> * Quand : juste avant le combat contre la reine (après le 29e combat)  
> * Où : dans le fichier `sauvegarde.json`, à côté du jeu. Elle survit à la fermeture du jeu  
> * Contenu : PV, XP, mana, nombre d'araignées tuées, vague, temps de jeu  
> * Si le joueur meurt contre la reine : il réapparaît juste avant le combat, avec les PV et le mana qu'il avait au moment de la sauvegarde  
> * Le temps de jeu reprend celui de la sauvegarde : les essais ratés contre la reine ne sont pas comptés  
> * La sauvegarde est effacée après la victoire  
> * Une sauvegarde faite avant l'arrivée du mana reste lisible : le joueur repart alors avec 5 mana

## **Le son**

> * Tous les sons et la musique sont fabriqués par le code (aucun fichier audio)  
> * Musique de combat : une boucle rétro en la mineur pendant les combats, et une version plus rapide et plus sombre en ré mineur contre la reine. Pas de musique sur les écrans de titre, de game over et de victoire  
> * Effets sonores : attaque, impact, bip du « ! », esquive réussie, coup bloqué (son métallique), boule de feu (souffle et explosion grave), souffle du dragon (grondement), brûlure (crépitement), guerrier touché, mort d'une araignée, montée de niveau, arrivée de la reine, victoire, game over  
> * Si l'ordinateur n'a pas de son disponible, le jeu tourne sans son

## **Les effets visuels**

> * L'écran tremble quand le guerrier est touché (plus fort quand c'est la reine, plus faiblement quand il bloque), quand il lance un sort et à l'arrivée de la reine. Les infos en haut de l'écran restent fixes  
> * L'araignée touchée fait un flash blanc  
> * Le guerrier avance d'un pas quand il attaque ou lance un sort, saute quand il esquive et clignote quand il est touché  
> * En garde, un bouclier d'énergie bleu apparaît devant le guerrier. Il s'illumine à chaque coup bloqué  
> * Boule de feu : une explosion orange sur chaque araignée touchée  
> * Souffle du dragon : un jet de flammes qui part du guerrier jusqu'au bord droit de l'écran, et une explosion sur chaque araignée  
> * Une araignée brûlée a de petites flammes qui dansent sur le dos (plus grandes sur la reine)  
> * Les dégâts, les PV, l'XP et le mana gagnés s'affichent en petits textes qui montent et disparaissent (« En garde ! », « Bloqué ! -1 PV », « Boule de feu ! », « +1 mana »…)  
> * Une araignée morte disparaît en fondu

## **Les options**

> * Accès : touche O sur l'écran titre  
> * Résolution : fenêtres 640x360, 960x540, 1280x720, 1600x900, 1920x1080 ou 2560x1440 (seulement celles qui tiennent dans l'écran du PC), ou plein écran. Par défaut : 1280x720  
> * Volume de la musique : de 0 à 100 %, par pas de 10 (70 % par défaut). La musique de combat joue dans le menu pour entendre le résultat  
> * Volume des effets : de 0 à 100 %, par pas de 10 (80 % par défaut). Un petit son se joue à chaque changement  
> * Commandes : haut et bas pour choisir une ligne, gauche et droite pour changer la valeur, Échap (ou Entrée sur « Retour ») pour revenir au titre  
> * Les choix sont gardés dans le fichier `options.json` et repris au prochain lancement  
> * Sous Windows, le jeu tient compte de la mise à l'échelle de l'écran (125 %, 150 %...) pour que l'image reste nette

## **Les écrans**

> * Écran de départ : le titre, flèche du haut pour commencer. Si une sauvegarde existe : C pour continuer avant la reine. O pour les options  
> * Écran des options : voir « Les options »  
> * Écran de fin : game over, R pour rejouer. Après une mort contre la reine : R pour réapparaître avant la reine, N pour une nouvelle partie  
> * Écran de victoire : après avoir tué la reine des araignées, affiche le temps de jeu, le nombre d'araignées tuées et le niveau, R pour rejouer  
> * Échap pour quitter (sauf dans les options, où Échap ramène au titre)

## **Priorités**

> * Indispensable : le système de combat, game over (fait)  
> * Important : le nombre d'araignées par combat, chaque araignée tuée rend 1 PV, le blocage, la magie (fait)  
> * Bonus : finitions (sons, musique, effets visuels), menu des options (fait)

## **Questions encore ouvertes**

> * Aucune pour l'instant

## **Historique des versions**

| Version | Date | Ce qui a changé |
| :---- | :---- | :---- |
| V1 |  | Première version |
| V2 | 15/12/2026 | Combat au tour par tour (attaque et esquive à la flèche du haut, 2 dégâts), choix de la cible avec gauche/droite, XP et niveaux, PV max 10, arrivée des araignées en marchant, la reine des araignées remplace le roi des monstres, écran de victoire, nouveau fond de grotte (`fond.jpg`) |
| V3 | 15/12/2026 | Jeu codé en Pygame. Signal d'esquive « ! » après une attente aléatoire, appui trop tôt = esquive ratée. Tailles à l'écran (araignées 64x48, reine 128x128). Araignées violettes puis rouges dès la vague 2. Fenêtre d'esquive fixée à 300 ms après la vague 2. Pas d'araignées pendant la reine. La reine arrive au 26e kill (au lieu du niveau 10) et fait 4 dégâts (au lieu de 5). Sauvegarde dans un fichier avant la reine. Affichage de la vague, des kills et de la barre d'XP |
| V4 | 15/12/2026 | Guerrier et araignées agrandis x2 (guerrier 64x128, araignées 128x96, reine 256x256) et placés au milieu de l'écran. Nombre d'araignées par groupe fixé (1, puis 2, puis 3) au lieu du hasard. Nouveau modèle d'araignée verte en vague 3. Fenêtre d'esquive de la reine à 260 ms (au lieu de 200 ms). PV affichés au-dessus des araignées. Musique de combat et effets sonores. Effets visuels (tremblement, flash). Menu des options (résolution, volume de la musique et des effets) |
| V5 | 15/12/2026 | Blocage : après son attaque, le joueur choisit d'esquiver (haut) ou de bloquer (bas). En garde, pas d'esquive mais 1 PV perdu par attaque (2 contre la reine). Vagues de 10 combats (1, 1, 1, 1, 2, 2, 2, 3, 3, 4 araignées) au lieu de vagues de 10 kills. La reine arrive au 30e combat (au lieu du 26e kill). 13 XP par niveau (au lieu de 5) pour être niveau 9 contre la reine. Jusqu'à 4 araignées à la fois. Affichage du numéro du combat dans la vague |
| V6 | 15/12/2026 | Mana (10 max, 5 au départ, +1 par araignée tuée) et barre de mana sous la barre d'XP. Menu des sorts avec la flèche du bas pendant le tour du joueur. Sort « Boule de feu » (4 mana, 4 dégâts à la cible et sa voisine). Sort « Souffle du dragon » (6 mana, 2 dégâts à toutes les araignées + brûlure de 1 dégât par tour pendant 3 tours). Morts multiples. Mana dans la sauvegarde. Sons et effets visuels des sorts |
