# **\[Red hat\] : spec principale**

**Version 3, 15/12/2026**  
*Remplace chaque \[crochet\] par ta réponse. Si tu ne sais pas répondre à une ligne, ton idée n'est pas encore assez claire : prends le temps d'y réfléchir.*

## **L'idée en une phrase**

Le joueur est un guerrier au chapeau rouge qui combat des araignées tour par tour et doit tuer la reine des araignées pour gagner.

## **Technique**

> * Langage : Python 3.12 avec Pygame (pygame-ce)  
> * Lancement : `python main.py`  
> * Tous les réglages chiffrés sont dans `config.py`

## **Le personnage**

> * Il ressemble à : un guerrier de 32x64 pixels ayant un chapeau rouge, il se bat avec une épée (sprite `personnage.jpg`)  
> * Il bouge comment : il ne se déplace pas. Il attaque avec la flèche du haut pendant son tour et esquive avec la flèche du haut pendant le tour de l'araignée  
> * Nombre de vies : 10 PV maximum  
> * Expérience : chaque araignée tuée rapporte de l'XP (1 XP en vague 1, +1 par vague) et rend 1 PV (sans dépasser 10)  
> * Niveau : 5 XP = +1 niveau, chaque niveau donne +1 dégât d'attaque

## **Le combat**

> * Combat au tour par tour  
> * Tour du joueur : flèche du haut pour attaquer, 2 dégâts par coup (+1 par niveau)  
> * Tour de l'araignée : elle recule pendant un temps aléatoire (0,5 à 1,5 s), puis un « ! » rouge apparaît au-dessus d'elle et elle bondit. Le joueur doit appuyer sur la flèche du haut pendant la fenêtre d'esquive qui suit le « ! »  
> * Appuyer trop tôt (avant le « ! ») compte comme une esquive ratée  
> * Esquive ratée : le joueur perd les dégâts de l'araignée (1 PV en vague 1, +1 par vague)  
> * Avec 2 araignées : flèches gauche et droite pour choisir la cible (flèche jaune au-dessus d'elle), les araignées attaquent l'une après l'autre, de gauche à droite

## **L'écran**

> * Taille de la fenêtre : 640x360, 60ips  
> * Le décor : la grotte du fichier `fond.jpg` (grotte rocheuse gris foncé, pleine de toiles d'araignées)  
> * Ce qui est affiché en permanence :
>   * en haut à gauche : les PV, et en dessous le niveau avec une barre d'XP  
>   * en haut à droite : la vague et le nombre d'araignées tuées  
>   * pendant le combat contre la reine : sa barre de vie en haut au centre

## **Les obstacles ou ennemis**

> * Ce que c'est : des araignées seules ou en groupe (1 ou 2, au hasard), d'environ 64x48 pixels à l'écran (les proportions des images sont gardées), qui ont 5 PV en vague 1  
> * Apparence : sprites de `arraignées-1-2.jpg`. Araignées violettes en vague 1, rouges à partir de la vague 2  
> * D'où ils arrivent et à quelle vitesse : les nouvelles araignées arrivent de la droite de l'écran en marchant jusqu'au guerrier. La 2e araignée d'un groupe arrive un peu après la 1re  
> * Ce qui se passe si on les touche : on perd des PV (1 PV en vague 1, +1 par vague)  
> * Le boss : la reine des araignées, une araignée géante violette aux yeux rouges et au venin vert, d'environ 128x128 pixels à l'écran, sprite `reine-des-araignées.jpg`. Elle apparaît quand la 26e araignée est tuée. 200 PV, 4 dégâts, fenêtre d'esquive de 200 ms  
> * Aucune araignée normale n'arrive pendant le combat contre la reine

## **Gagner et perdre**

> * On gagne des points quand : on tue une araignée (1 XP, +1 XP par kill à chaque nouvelle vague de 10)  
> * On gagne quand : on tue la reine des araignées  
> * On perd quand : nos points de vie atteignent 0  
> * Le jeu devient plus dur quand : chaque fois qu'on tue 10 araignées, la vague suivante commence avec le groupe suivant. Ses araignées ont 5 PV supplémentaires, 1 dégât supplémentaire et une fenêtre d'esquive de 300 ms au lieu de 500 ms (elle reste ensuite à 300 ms). En échange, chaque kill rapporte 1 XP de plus

## **La sauvegarde**

> * Quand : juste avant le combat contre la reine (après le 26e kill)  
> * Où : dans le fichier `sauvegarde.json`, à côté du jeu. Elle survit à la fermeture du jeu  
> * Contenu : PV, XP, nombre d'araignées tuées, vague, temps de jeu  
> * Si le joueur meurt contre la reine : il réapparaît juste avant le combat, avec les PV qu'il avait au moment de la sauvegarde  
> * Le temps de jeu reprend celui de la sauvegarde : les essais ratés contre la reine ne sont pas comptés  
> * La sauvegarde est effacée après la victoire

## **Les écrans**

> * Écran de départ : le titre, flèche du haut pour commencer. Si une sauvegarde existe : C pour continuer avant la reine  
> * Écran de fin : game over, R pour rejouer. Après une mort contre la reine : R pour réapparaître avant la reine, N pour une nouvelle partie  
> * Écran de victoire : après avoir tué la reine des araignées, affiche le temps de jeu, le nombre d'araignées tuées et le niveau, R pour rejouer  
> * Échap pour quitter

## **Priorités**

> * Indispensable : le système de combat, game over (fait)  
> * Important : le nombre d'araignées (1 ou 2 au hasard), chaque araignée tuée rend 1 PV (fait)  
> * Bonus : finitions (animations, sons)

## **Questions encore ouvertes**

> * Aucune pour l'instant

## **Historique des versions**

| Version | Date | Ce qui a changé |
| :---- | :---- | :---- |
| V1 |  | Première version |
| V2 | 15/12/2026 | Combat au tour par tour (attaque et esquive à la flèche du haut, 2 dégâts), choix de la cible avec gauche/droite, XP et niveaux, PV max 10, arrivée des araignées en marchant, la reine des araignées remplace le roi des monstres, écran de victoire, nouveau fond de grotte (`fond.jpg`) |
| V3 | 15/12/2026 | Jeu codé en Pygame. Signal d'esquive « ! » après une attente aléatoire, appui trop tôt = esquive ratée. Tailles à l'écran (araignées 64x48, reine 128x128). Araignées violettes puis rouges dès la vague 2. Fenêtre d'esquive fixée à 300 ms après la vague 2. Pas d'araignées pendant la reine. La reine arrive au 26e kill (au lieu du niveau 10) et fait 4 dégâts (au lieu de 5). Sauvegarde dans un fichier avant la reine. Affichage de la vague, des kills et de la barre d'XP |
