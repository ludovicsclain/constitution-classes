from __future__ import annotations

import re
from typing import Iterable

from unidecode import unidecode


_SPACES_RE = re.compile(r"\s+")
_NON_KEY_RE = re.compile(r"[^A-Z0-9]+")


def texte(valeur: object) -> str:
    """Convertit une valeur en texte propre."""
    if valeur is None:
        return ""
    s = str(valeur)
    if s.lower() in {"nan", "none", "<na>"}:
        return ""
    s = s.replace("\ufeff", "")
    s = s.replace("\u00a0", " ")
    s = _SPACES_RE.sub(" ", s)
    return s.strip()


def texte_majuscule(valeur: object) -> str:
    """Texte nettoyé en majuscules."""
    return texte(valeur).upper()


def cle_simple(valeur: object) -> str:
    """
    Produit une clé de rapprochement robuste :
    - majuscules
    - sans accents
    - apostrophes / tirets / espaces neutralisés
    """
    s = texte_majuscule(valeur)
    s = unidecode(s)
    s = _NON_KEY_RE.sub("", s)
    return s.strip()


def cle_eleve(nom: object, prenom: object = "") -> str:
    """Clé stable NOM + PRENOM pour rapprochements."""
    return cle_simple(f"{nom} {prenom}")


def normaliser_nom_complet(nom_complet: object) -> str:
    """Normalise un nom complet sans supprimer toute lisibilité."""
    s = texte(nom_complet)
    s = _SPACES_RE.sub(" ", s)
    return s.strip()


def est_oui(valeur: object) -> bool:
    """Interprète les valeurs oui/non fréquentes."""
    s = cle_simple(valeur)
    return s in {"O", "OUI", "Y", "YES", "TRUE", "VRAI", "1", "X"}


def est_non_vide(valeur: object) -> bool:
    """Vrai si la cellule contient une information exploitable."""
    return texte(valeur) != ""


def split_liste(valeur: object, separateurs: str = r"[|,;/]") -> list[str]:
    """
    Découpe une liste saisie sous forme texte.
    Exemples :
    - 5 CASSIOPEE|5 MARS
    - PAP, PAI
    """
    s = texte(valeur)
    if not s:
        return []
    items = re.split(separateurs, s)
    return [texte(item) for item in items if texte(item)]


def joindre_liste(valeurs: Iterable[object], sep: str = "|") -> str:
    """Joint une liste en texte, en supprimant les vides et doublons."""
    result: list[str] = []
    seen: set[str] = set()

    for valeur in valeurs:
        s = texte(valeur)
        if not s:
            continue
        k = cle_simple(s)
        if k in seen:
            continue
        seen.add(k)
        result.append(s)

    return sep.join(result)


def extraire_nom_prenom_depuis_nom_complet(nom_complet: object) -> tuple[str, str]:
    """
    Découpe approximativement une cellule ProNote de type 'NOM Prénom'.

    Convention :
    - les tokens initiaux intégralement en majuscules sont considérés comme le nom ;
    - le reste est considéré comme le prénom.

    Ce n'est pas parfait, mais suffisant pour amorcer les contrôles.
    Le nom complet reste la référence principale.
    """
    s = normaliser_nom_complet(nom_complet)
    if not s:
        return "", ""

    morceaux = s.split(" ")
    nom_parts: list[str] = []
    prenom_parts: list[str] = []

    bascule_prenom = False
    for morceau in morceaux:
        morceau_clean = morceau.strip()
        if not morceau_clean:
            continue

        lettres = re.sub(r"[^A-Za-zÀ-ÖØ-öø-ÿ'-]", "", morceau_clean)
        est_nom = lettres != "" and lettres.upper() == lettres

        if est_nom and not bascule_prenom:
            nom_parts.append(morceau_clean)
        else:
            bascule_prenom = True
            prenom_parts.append(morceau_clean)

    if not nom_parts:
        return s, ""

    return " ".join(nom_parts), " ".join(prenom_parts)
