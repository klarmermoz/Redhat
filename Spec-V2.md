# **\[Red hat\] : spec principale**

**Version 2, 15/12/2026**  
*Remplace chaque \[crochet\] par ta réponse. Si tu ne sais pas répondre à une ligne, ton idée n'est pas encore assez claire : prends le temps d'y réfléchir.*

## **L'idée en une phrase**

Le joueur est un guerrier au chapeau rouge qui combat des araignées tour par tour et doit tuer la reine des araignées pour gagner.

## **Le personnage**

> * Il ressemble à : un guerrier de 32x64 pixels ayant un chapeau rouge, il se bat avec une épée  
> * Il bouge comment : il ne se déplace pas. Il attaque avec la flèche du haut (2 dégâts par coup) et esquive avec la flèche du haut pendant le tour de l'araignée  
> * Nombre de vies : 10 PV maximum  
> * Expérience : chaque araignée tuée rapporte 1 XP et rend 1 PV (sans dépasser 10)  
> * Niveau : 5 XP = +1 niveau, chaque niveau donne +1 dégât d'attaque

## **Le combat**

> * Combat au tour par tour  
> * Tour du joueur : flèche du haut pour attaquer, 2 dégâts par coup (+1 par niveau)  
> * Tour de l'araignée : elle attaque, le joueur esquive en appuyant sur la flèche du haut pendant la fenêtre d'esquive (500 ms, puis 300 ms dans les vagues plus dures)  
> * Esquive ratée : le joueur perd des PV (1 PV, +1 par vague)  
> * Avec 2 araignées : flèches gauche et droite pour choisir la cible, les araignées attaquent l'une après l'autre

## **L'écran**

> * Taille de la fenêtre : 640x360, 60ips   
> * Le décor : la grotte du fichier `fond.jpg` (grotte rocheuse gris foncé, pleine de toiles d'araignées)  
> * Ce qui est affiché en permanence : vies en haut à gauche et niveau du joueur en dessous

## **Les obstacles ou ennemis**

> * Ce que c'est : des araignées seules ou en groupe (1 ou 2, au hasard), de 32x64 pixels, qui ont 5 PV  
> * D'où ils arrivent et à quelle vitesse : les nouvelles araignées arrivent de la droite de l'écran en marchant jusqu'au guerrier  
> * Ce qui se passe si on les touche : on perd 1 PV  
> * Le boss : la reine des araignées (remplace le roi des monstres), une araignée géante violette aux yeux rouges et au venin vert, sprite `reine-des-araignees.jpg`. Elle apparaît quand le joueur atteint le niveau 10. 200 PV, 5 dégâts, fenêtre d'esquive de 200 ms

## **Gagner et perdre**

> * On gagne des points quand : on tue une araignée (1 XP, +1 XP par kill à chaque nouvelle vague de 10)  
> * On gagne quand : on tue la reine des araignées  
> * On perd quand : nos points de vie atteignent 0  
> * Le jeu devient plus dur quand : chaque fois qu'on tue 10 araignées, d'autres les remplacent avec 5 PV supplémentaires, une fenêtre d'esquive plus courte (300 ms au lieu de 500 ms) et 1 dégât supplémentaire. En échange, chaque kill rapporte 1 XP de plus

## **Les écrans**

> * Écran de départ : le titre, flèche du haut pour commencer  
> * Écran de fin : game over, R pour rejouer  
> * Écran de victoire : après avoir tué la reine des araignées, affiche le temps de jeu, R pour rejouer

## **Priorités**

> * Indispensable : le système de combat, game over  
> * Important : le nombre d'araignées (1 ou 2 au hasard), chaque araignée tuée rend 1 PV  
> * Bonus : \[...\]

## **Questions encore ouvertes**

> * Après la deuxième vague, la fenêtre d'esquive reste-t-elle à 300 ms ou continue-t-elle de raccourcir ?  
> * Les araignées normales continuent-elles d'arriver pendant le combat contre la reine ?  
> * Bonus : rien n'est encore décidé

## **Historique des versions**

| Version | Date | Ce qui a changé |
| :---- | :---- | :---- |
| V1 |  | Première version |
| V2 | 15/12/2026 | Combat au tour par tour (attaque et esquive à la flèche du haut, 2 dégâts), choix de la cible avec gauche/droite, XP et niveaux, PV max 10, arrivée des araignées en marchant, la reine des araignées remplace le roi des monstres, écran de victoire, nouveau fond de grotte (`fond.jpg`) |
