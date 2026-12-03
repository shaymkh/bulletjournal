"""Log quotidien (Daily Log) d'un Bullet Journal."""

from __future__ import annotations

from datetime import date

from bujo.exceptions import DateInvalide
from bujo.journal.log import Log

JOURS = [
    "lundi",
    "mardi",
    "mercredi",
    "jeudi",
    "vendredi",
    "samedi",
    "dimanche",
]

MOIS = [
    "janvier",
    "fevrier",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "aout",
    "septembre",
    "octobre",
    "novembre",
    "decembre",
]


class LogQuotidien(Log):
    """Contient les entrees associees a un jour precis."""

    def __init__(self, jour: date) -> None:
        """Initialise un log quotidien pour la date donnee."""
        if not isinstance(jour, date) or isinstance(jour, bool):
            raise DateInvalide("La date du log quotidien est invalide.")
        super().__init__()
        self._jour = jour

    @property
    def jour(self) -> date:
        """Renvoie la date du log quotidien."""
        return self._jour

    def contient_date(self, jour: date) -> bool:
        """Retourne vrai uniquement si jour correspond a ce log."""
        return jour == self._jour

    def titre(self) -> str:
        """Renvoie le titre formatee en francais sans accents."""
        nom_jour = JOURS[self._jour.weekday()]
        nom_mois = MOIS[self._jour.month - 1]
        return f"{nom_jour} {self._jour.day} {nom_mois} {self._jour.year}"
