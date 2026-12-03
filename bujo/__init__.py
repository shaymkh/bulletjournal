"""Point d'entrée du module bujo."""

from bujo.exceptions import (
    DateInvalide,
    EntreeIntrouvable,
    ErreurBulletJournal,
    EtatInvalide,
    NomVide,
)
from bujo.journal import Journal

# Permet de contrôler ce qui est exposé lors d'un `from bujo import *`
__all__ = [
    "DateInvalide",
    "EntreeIntrouvable",
    "ErreurBulletJournal",
    "EtatInvalide",
    "Journal",
    "NomVide",
]
