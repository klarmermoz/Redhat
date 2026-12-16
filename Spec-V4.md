# **\[Red hat\] : spec principale**

**Version 4, 15/12/2026**  
*Remplace chaque \[crochet\] par ta réponse. Si tu ne sais pas répondre à une ligne, ton idée n'est pas encore assez claire : prends le temps d'y réfléchir.*

## **L'idée en une phrase**

Le joueur est un guerrier au chapeau rouge qui combat des araignées tour par tour et doit tuer la reine des araignées pour gagner.

## **Technique**

> * Langage : Python 3.12 avec Pygame (pygame-ce)  
> * Lancement : `python main.py`  
> * Tous les réglages chiffrés sont dans `config.py`

## **Le personnage**

> * Il ressemble à : un guerrier d'environ 64x128 pixels à l'écran, avec un chapeau rouge, qui se bat avec une épée (sprite `personnage.jpg`)  
> * Il bouge comment : il ne se déplace pas. Il attaque avec la flèche du haut pendant son tour et esquive avec la flèche du haut pendant le tour de l'araignée  
> * Nombre de vies : 10 PV maximum  
> * Expérience : chaque araignée tuée rapporte de l'XP (1 XP en vague 1, +1 par vague) et rend 1 PV (sans dépasser 10)  
> * Niveau : 5 XP = +1 niveau, chaque niveau donne +1 dégât d'attaque

## **Le combat**

> * Combat au tour par tour  
> * Tour du joueur : flèche du haut pour attaquer, 2 dégâts par coup (+1 par niveau)  
> * Tour de l'araignée : elle recule pendant un temps aléatoire (0,5 à 1,5 s), puis un « ! » rouge apparaît au-dessus d'elle, avec un petit bip, et elle bondit. Le joueur doit appuyer sur la flèche du haut pendant la fenêtre d'esquive qui suit le « ! »  
> * Appuyer trop tôt (avant le « ! ») compte comme une esquive ratée  
> * Esquive ratée : le joueur perd les dégâts de l'araignée (1 PV en vague 1, +1 par vague)  
> * Avec plusieurs araignées (jusqu'à 3) : flèches gauche et droite pour choisir la cible (flèche jaune au-dessus d'elle), les araignées attaquent l'une après l'autre, de gauche à droite

## **L'écran**

> * Taille du jeu : 640x360, 60 ips. L'image est agrandie à la taille de la fenêtre choisie dans les options, sans être déformée (bandes noires si le format de l'écran est différent)  
> * Le décor : la grotte du fichier `fond.jpg` (grotte rocheuse gris foncé, pleine de toiles d'araignées)  
> * Placement : le guerrier et les araignées sont au milieu de l'écran (le guerrier à gauche du centre, les araignées à sa droite)  
> * Ce qui est affiché en permanence :
>   * en haut à gauche : les PV, et en dessous le niveau avec une barre d'XP  
>   * en haut à droite : la vague et le nombre d'araignées tuées  
>   * au-dessus de chaque araignée : sa barre de vie et son nombre de PV (par exemple « 15/15 »)  
>   * pendant le combat contre la reine : sa barre de vie et ses PV en haut au centre  
>   * en bas : la consigne du moment, sur un bandeau sombre

## **Les obstacles ou ennemis**

> * Ce que c'est : des araignées seules ou en groupe, d'environ 128x96 pixels à l'écran (les proportions des images sont gardées), qui ont 5 PV en vague 1  
> * Nombre d'araignées par groupe (sur toute la partie, sans hasard) :
>   * groupes 1 à 4 : 1 araignée  
>   * groupes 5 à 7 : 2 araignées  
>   * à partir du groupe 8 : 3 araignées, jusqu'à la reine (le dernier groupe est réduit pour finir pile au 26e kill)  
> * Apparence :
>   * vague 1 : araignées violettes (`arraignées-1-2.jpg`, en haut)  
>   * vague 2 : araignées rouges (`arraignées-1-2.jpg`, en bas)  
>   * vague 3 : araignées vertes aux yeux jaunes, un nouveau modèle fabriqué par le code en recolorant l'araignée violette  
> * D'où ils arrivent et à quelle vitesse : les nouvelles araignées arrivent de la droite de l'écran en marchant jusqu'au guerrier. Chaque araignée d'un groupe arrive un peu après la précédente  
> * Ce qui se passe si on les touche : on perd des PV (1 PV en vague 1, +1 par vague)  
> * Le boss : la reine des araignées, une araignée géante violette aux yeux rouges et au venin vert, d'environ 256x256 pixels à l'écran, sprite `reine-des-araignées.jpg`. Elle apparaît quand la 26e araignée est tuée. 200 PV, 4 dégâts, fenêtre d'esquive de 260 ms  
> * Aucune araignée normale n'arrive pendant le combat contre la reine

## **Gagner et perdre**

> * On gagne des points quand : on tue une araignée (1 XP, +1 XP par kill à chaque nouvelle vague de 10)  
> * On gagne quand : on tue la reine des araignées  
> * On perd quand : nos points de vie atteignent 0  
> * Le jeu devient plus dur quand : chaque fois qu'on tue 10 araignées, la vague suivante commence avec le groupe suivant. Ses araignées ont 5 PV supplémentaires, 1 dégât supplémentaire et une fenêtre d'esquive de 300 ms au lieu de 500 ms (elle reste ensuite à 300 ms). En échange, chaque kill rapporte 1 XP de plus  
> * Déroulement d'une partie : la vague 2 commence au 10e kill et la vague 3 vers le 22e kill. La vague 3 ne compte donc que 4 araignées avant la reine. Le joueur arrive devant la reine au niveau 10

## **La sauvegarde**

> * Quand : juste avant le combat contre la reine (après le 26e kill)  
> * Où : dans le fichier `sauvegarde.json`, à côté du jeu. Elle survit à la fermeture du jeu  
> * Contenu : PV, XP, nombre d'araignées tuées, vague, temps de jeu  
> * Si le joueur meurt contre la reine : il réapparaît juste avant le combat, avec les PV qu'il avait au moment de la sauvegarde  
> * Le temps de jeu reprend celui de la sauvegarde : les essais ratés contre la reine ne sont pas comptés  
> * La sauvegarde est effacée après la victoire

## **Le son**

> * Tous les sons et la musique sont fabriqués par le code (aucun fichier audio)  
> * Musique de combat : une boucle rétro en la mineur pendant les combats, et une version plus rapide et plus sombre en ré mineur contre la reine. Pas de musique sur les écrans de titre, de game over et de victoire  
> * Effets sonores : attaque, impact, bip du « ! », esquive réussie, guerrier touché, mort d'une araignée, montée de niveau, arrivée de la reine, victoire, game over  
> * Si l'ordinateur n'a pas de son disponible, le jeu tourne sans son

## **Les effets visuels**

> * L'écran tremble quand le guerrier est touché (plus fort quand c'est la reine) et à l'arrivée de la reine. Les infos en haut de l'écran restent fixes  
> * L'araignée touchée fait un flash blanc  
> * Le guerrier avance d'un pas quand il attaque, saute quand il esquive et clignote quand il est touché  
> * Les dégâts, les PV et l'XP gagnés s'affichent en petits textes qui montent et disparaissent  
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
> * Important : le nombre d'araignées par groupe, chaque araignée tuée rend 1 PV (fait)  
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
