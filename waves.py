"""Les vagues et la taille des groupes.

Chaque vague = 10 combats :
  combats 1 à 4 : 1 araignée, 5 à 7 : 2, 8 et 9 : 3, 10 : 4.
Le 10e combat de la vague 3 (30e combat) est la reine des araignées.

Stats des araignées selon la vague :
Vague 1 : 5 PV, 1 dégât, esquive 500 ms, 1 XP, violettes
Vague 2 : 10 PV, 2 dégâts, esquive 300 ms, 2 XP, rouges
Vague 3 : 15 PV, 3 dégâts, esquive 300 ms, 3 XP, vertes (nouveau modèle)
"""
from config import (DEGATS_ARAIGNEE, FENETRE_ESQUIVE_DURE_MS,
                    FENETRE_ESQUIVE_MS, NB_VAGUES, PV_ARAIGNEE,
                    PV_EN_PLUS_PAR_VAGUE, TAILLES_GROUPES, XP_PAR_KILL)

COMBATS_PAR_VAGUE = len(TAILLES_GROUPES)
COMBAT_REINE = NB_VAGUES * COMBATS_PAR_VAGUE     # 30
COULEURS = {1: "violette", 2: "rouge"}           # à partir de la vague 3 : "verte"


def numero_vague(combat):
    """combat commence à 1 : combats 1-10 = vague 1, 11-20 = vague 2..."""
    return 1 + (combat - 1) // COMBATS_PAR_VAGUE


def combat_dans_vague(combat):
    """Numéro du combat dans sa vague, de 1 à 10."""
    return 1 + (combat - 1) % COMBATS_PAR_VAGUE


def taille_groupe(combat):
    return TAILLES_GROUPES[combat_dans_vague(combat) - 1]


def stats_vague(vague):
    bonus = vague - 1
    return {
        "pv": PV_ARAIGNEE + PV_EN_PLUS_PAR_VAGUE * bonus,
        "degats": DEGATS_ARAIGNEE + bonus,
        "fenetre_ms": FENETRE_ESQUIVE_MS if vague == 1 else FENETRE_ESQUIVE_DURE_MS,
        "xp": XP_PAR_KILL + bonus,
        "couleur": COULEURS.get(vague, "verte"),
    }
