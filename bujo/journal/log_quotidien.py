"""Log quotidien (Daily Log)."""

from datetime import date

from bujo.exceptions import DateInvalide
from bujo.journal.log import Log

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi",
         "dimanche"]

MOIS = ["janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet",
        "aout", "septembre", "octobre", "novembre", "decembre"]


class LogQuotidien(Log):
    """Les entrees d'un jour."""

    def __init__(self, jour: date) -> None:
        """Cree le log d'un jour."""
        if not isinstance(jour, date):
            raise DateInvalide("La date du log quotidien est invalide.")
        super().__init__()
        self._jour = jour

    @property
    def jour(self) -> date:
        """Renvoie le jour du log."""
        return self._jour

    def contient_date(self, jour: date) -> bool:
        """Vrai seulement pour le jour de ce log."""
        return jour == self._jour

    def titre(self) -> str:
        """Renvoie le titre, par exemple 'jeudi 3 decembre 2026'."""
        nom_jour = JOURS[self._jour.weekday()]
        nom_mois = MOIS[self._jour.month - 1]
        return f"{nom_jour} {self._jour.day} {nom_mois} {self._jour.year}"
