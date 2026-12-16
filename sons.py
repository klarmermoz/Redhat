"""Effets sonores, fabriqués par le code (pas besoin de fichiers audio).
Si la carte son n'est pas disponible, le jeu tourne simplement sans son.

Utilisation :  sons.initialiser()  une fois, puis  sons.jouer("attaque")
Musique     :  sons.musique("combat"), sons.musique("reine") ou sons.musique(None) pour couper
"""
import array
import math
import random

import pygame

VOLUME = 0.35          # effets sonores
VOLUME_MUSIQUE = 0.22  # musique de fond
_sons = {}
_musiques = {}
_canal_musique = None
_musique_courante = None
_reglage_musique = 1.0   # volume choisi dans les options (0 à 1)
_reglage_effets = 1.0

# --- Partitions (notes MIDI : 69 = La 4 ; None = silence), une note par croche ---
# Combat normal : La mineur, 140 BPM, accords Am - F - G - E
COMBAT = {
    "bpm": 140,
    "basse": [45, 57] * 4 + [41, 53] * 4 + [43, 55] * 4 + [40, 52] * 4,
    "melodie": [69, None, 72, 76, 74, 72, 71, 72,
                69, None, 65, 69, 72, None, 69, 65,
                67, None, 71, 74, 72, 71, 67, 71,
                68, None, 71, 76, 74, 71, 68, 64],
    "grosse_caisse": [0, 4],   # croches de la mesure où tape la grosse caisse
}
# La reine : Ré mineur, plus rapide et plus sombre
REINE = {
    "bpm": 165,
    "basse": [38, 50] * 4 + [34, 46] * 4 + [37, 49] * 4 + [33, 45] * 4,
    "melodie": [74, 77, 74, 73, 74, 81, 77, 74,
                70, 74, 77, 74, 70, 74, 77, 82,
                73, 76, 79, 76, 73, 76, 79, 82,
                81, 79, 77, 76, 73, 76, 69, None],
    "grosse_caisse": [0, 2, 4, 6],
}


def _onde(f, t):
    return math.sin(2 * math.pi * f * t)


def _carre(f, t):
    return 1.0 if _onde(f, t) >= 0 else -1.0


def _creer(duree, fonction, freq, canaux, volume=1.0):
    """fonction(t, p) -> échantillon entre -1 et 1 ; t = temps en s, p = progression 0..1."""
    n = int(freq * duree)
    echantillons = array.array("h")
    for i in range(n):
        v = max(-1.0, min(1.0, fonction(i / freq, i / n)))
        e = int(v * volume * VOLUME * 32767)
        echantillons.extend([e] * canaux)
    return pygame.mixer.Sound(buffer=echantillons)


def _notes(frequences, duree_note):
    """Petite mélodie : une suite de notes de même durée."""
    total = duree_note * len(frequences)

    def f(t, p):
        i = min(len(frequences) - 1, int(t / duree_note))
        q = (t - i * duree_note) / duree_note
        return 0.6 * _onde(frequences[i], t) * (1 - q) ** 1.5
    return total, f


def _midi(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def _creer_musique(partition, freq, canaux):
    """Fabrique une boucle de musique : basse carrée, mélodie triangle, batterie."""
    L = int(60 / partition["bpm"] / 2 * freq)   # échantillons par croche
    nb = len(partition["basse"])
    piste = [0.0] * (L * nb)

    for i in range(nb):
        debut = i * L
        # Basse (onde carrée)
        f = _midi(partition["basse"][i])
        for k in range(L):
            piste[debut + k] += 0.22 * (1 if (k * f / freq) % 1 < 0.5 else -1) * (1 - 0.6 * k / L)
        # Mélodie (onde triangle, plus douce)
        note = partition["melodie"][i]
        if note is not None:
            f = _midi(note)
            for k in range(L):
                phase = (k * f / freq) % 1
                piste[debut + k] += 0.3 * (4 * abs(phase - 0.5) - 1) * (1 - k / L) ** 0.5
        pas = i % 8
        # Grosse caisse (son grave qui descend)
        if pas in partition["grosse_caisse"]:
            for k in range(min(L, int(0.12 * freq))):
                t = k / freq
                piste[debut + k] += 0.5 * math.sin(2 * math.pi * (90 - 300 * t) * t) * (1 - t / 0.12)
        # Caisse claire sur les temps 2 et 4, charleston sur les contretemps
        if pas in (2, 6):
            for k in range(min(L, int(0.09 * freq))):
                piste[debut + k] += 0.22 * random.uniform(-1, 1) * (1 - k / (0.09 * freq))
        elif pas % 2 == 1:
            for k in range(min(L, int(0.025 * freq))):
                piste[debut + k] += 0.07 * random.uniform(-1, 1)

    echantillons = array.array("h")
    for v in piste:
        e = int(max(-1.0, min(1.0, v)) * 32767 * 0.7)
        echantillons.extend([e] * canaux)
    return pygame.mixer.Sound(buffer=echantillons)


def musique(nom):
    """Lance une musique en boucle (\"combat\" ou \"reine\"), ou la coupe avec None."""
    global _musique_courante
    if _canal_musique is None or nom == _musique_courante:
        return
    _musique_courante = nom
    _canal_musique.stop()
    if nom in _musiques:
        _canal_musique.play(_musiques[nom], loops=-1, fade_ms=400)
        _canal_musique.set_volume(VOLUME_MUSIQUE * _reglage_musique)


def regler_volumes(musique_pct, effets_pct):
    """Volumes choisis dans le menu Options, de 0 à 100."""
    global _reglage_musique, _reglage_effets
    _reglage_musique = musique_pct / 100
    _reglage_effets = effets_pct / 100
    if _canal_musique is not None:
        _canal_musique.set_volume(VOLUME_MUSIQUE * _reglage_musique)
    for son in _sons.values():
        son.set_volume(_reglage_effets)


def initialiser():
    global _canal_musique
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(22050, -16, 1, 512)
        freq, _, canaux = pygame.mixer.get_init()
    except pygame.error:
        return  # pas de son disponible

    # Le canal 0 est réservé à la musique, les effets utilisent les autres
    pygame.mixer.set_reserved(1)
    _canal_musique = pygame.mixer.Channel(0)
    _canal_musique.set_volume(VOLUME_MUSIQUE)
    _musiques["combat"] = _creer_musique(COMBAT, freq, canaux)
    _musiques["reine"] = _creer_musique(REINE, freq, canaux)

    def creer(nom, duree, fonction, volume=1.0):
        _sons[nom] = _creer(duree, fonction, freq, canaux, volume)

    bruit = lambda: random.uniform(-1, 1)
    creer("attaque", 0.12, lambda t, p: bruit() * (1 - p) ** 3, 0.5)
    creer("coup", 0.14, lambda t, p: _onde(180 - 120 * p, t) * (1 - p) ** 2)
    creer("esquive", 0.18, lambda t, p: _onde(400 + 900 * p, t) * math.sin(math.pi * p), 0.6)
    creer("blesse", 0.25, lambda t, p: _carre(110 - 50 * p, t) * (1 - p) ** 2, 0.45)
    creer("bloque", 0.25, lambda t, p: (0.5 * _onde(880, t) + 0.35 * _onde(1320, t)
                                        + 0.3 * bruit() * (1 - p) ** 8) * (1 - p) ** 2, 0.6)
    creer("boule_de_feu", 0.45, lambda t, p: (0.6 * bruit() * (1 - p) ** 1.5
                                              + 0.6 * _onde(70 - 40 * p, t) * (1 - p)), 0.7)
    creer("souffle", 0.9, lambda t, p: (0.7 * bruit() + 0.3 * _carre(60 + 30 * p, t))
          * math.sin(math.pi * p), 0.55)
    # Sorts des personnages
    creer("tourbillon", 0.45, lambda t, p: bruit() * math.sin(math.pi * p)
          * (0.6 + 0.4 * math.sin(2 * math.pi * 14 * t)), 0.45)          # souffle qui tourne
    creer("soin", *_notes([392, 523, 659, 784], 0.07))                    # petites notes qui montent
    creer("malediction", 0.6, lambda t, p: (_onde(220 - 90 * p + 15 * math.sin(40 * t), t)
                                            * 0.7 + 0.2 * bruit()) * (1 - p), 0.5)  # grave et tremblant
    creer("spectre", 0.8, lambda t, p: (0.5 * _onde(880 - 500 * p, t) + 0.5 * _onde(887 - 500 * p, t))
          * math.sin(math.pi * p), 0.45)                                   # sifflement fantôme
    creer("alerte", 0.07, lambda t, p: _onde(1250, t) * (1 - p), 0.5)
    creer("mort", 0.35, lambda t, p: _onde(650 - 500 * p, t) * (1 - p), 0.6)
    creer("niveau", *_notes([523, 659, 784, 1047], 0.08))
    creer("reine", 1.3, lambda t, p: (0.6 * _carre(55, t) + 0.4 * bruit()) * math.sin(math.pi * p), 0.6)
    creer("victoire", *_notes([523, 659, 784, 1047, 784, 1047], 0.13))
    creer("game_over", *_notes([392, 330, 262, 196], 0.2))


def jouer(nom):
    son = _sons.get(nom)
    if son:
        son.play()
