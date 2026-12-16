# **\[Red hat\] : spec principale**

**Version 1, \[date\]**  
*Remplace chaque \[crochet\] par ta réponse. Si tu ne sais pas répondre à une ligne, ton idée n'est pas encore assez claire : prends le temps d'y réfléchir.*

## **L'idée en une phrase**

Le joueur est un guerrier et doit tuer le roi des monstres pour gagner.

## **Le personnage**

> * Il ressemble à : un guerrier de 32x64 pixels ayant un chapeau rouge, il se bat avec une épée  
> * Il bouge comment : il ne bouge pas  
> * Nombre de vies : il a 10 vies

## **L'écran**

> * Taille de la fenêtre : 640x360, 60ips   
> * Le décor : fond gris avec des toiles d'araignées  
> * Ce qui est affiché en permanence : vies en haut à gauche et niveau du joueur en dessous

## **Les obstacles ou ennemis**

> * Ce que c'est : des araignées seul ou en groupe, de 32x64 pixels, qui ont 5 pv  
> * D'où ils arrivent et à quelle vitesse : ils arrivent de la droite de l’écran  
> * Ce qui se passe si on les touche : on perd 1 pv

## **Gagner et perdre**

> * On gagne des points quand : on tue un ennemie  
> * On perd quand : nos points de vies atteignent 0  
> * Le jeu devient plus dur quand : chaque fois qu’on tue 10 ennemies, d’autres avec 5 pv supplémentaire, une fenêtre d’esquive plus courte (300ms au lieu de 500ms) et 1 dégât supplémentaire les remplacent

## **Les écrans**

> * Écran de départ : le titre, flèche du haut pour commencer  
> * Écran de fin : game over, R pour rejouer

## **Priorités**

> * Indispensable : le système de combat, game over  
> * Important : le nombre d’ennemies/1-2 aléatoirement, chaque ennemie tué rapporte 1 pv  
> * Bonus : \[...\]

## **Questions encore ouvertes**

> * Il peut esquiver les araignées,

## **Historique des versions**

| Version | Date | Ce qui a changé |
| :---- | :---- | :---- |
| V1 |  | Première version |
| V2 |  |  |

