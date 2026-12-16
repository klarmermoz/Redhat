"""Sauvegarde dans un fichier JSON, faite juste avant le combat contre la reine.
Contenu : PV, XP, mana, nombre de kills, vague et temps de jeu au moment de la sauvegarde."""
import json
import os

from assets import DOSSIER
from config import FICHIER_SAUVEGARDE

CHEMIN = os.path.join(DOSSIER, FICHIER_SAUVEGARDE)
CLES = ("pv", "xp", "kills", "vague", "temps_ms")


def sauvegarder(donnees):
    with open(CHEMIN, "w", encoding="utf-8") as f:
        json.dump(donnees, f, indent=2)


def charger():
    """Renvoie la sauvegarde, ou None s'il n'y en a pas (ou si le fichier est abîmé)."""
    try:
        with open(CHEMIN, encoding="utf-8") as f:
            donnees = json.load(f)
        resultat = {cle: int(donnees[cle]) for cle in CLES}
        if "mana" in donnees:   # absent des sauvegardes plus anciennes
            resultat["mana"] = int(donnees["mana"])
        return resultat
    except (OSError, ValueError, KeyError, TypeError):
        return None


def effacer():
    if os.path.exists(CHEMIN):
        os.remove(CHEMIN)
