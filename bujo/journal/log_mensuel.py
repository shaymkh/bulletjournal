"""Log mensuel (Monthly Log)."""

from datetime import date

from bujo.exceptions import DateInvalide
from bujo.journal.log import Log
from bujo.journal.log_quotidien import MOIS


class LogMensuel(Log):
    """Les entrees d'un mois."""

    def __init__(self, annee: int, mois: int) -> None:
        """Cree le log d'un mois (mois entre 1 et 12)."""
        if mois < 1 or mois > 12:
            raise DateInvalide("Le mois doit etre entre 1 et 12.")
        super().__init__()
        self._annee = annee
        self._mois = mois

    @property
    def annee(self) -> int:
        """Renvoie l'annee du log."""
        return self._annee

    @property
    def mois(self) -> int:
        """Renvoie le mois du log (1 a 12)."""
        return self._mois

    def contient_date(self, jour: date) -> bool:
        """Vrai pour tous les jours du mois."""
        return jour.year == self._annee and jour.month == self._mois

    def titre(self) -> str:
        """Renvoie le titre, par exemple 'decembre 2026'."""
        return f"{MOIS[self._mois - 1]} {self._annee}"

    def mois_suivant(self) -> tuple[int, int]:
        """Renvoie (annee, mois) du mois suivant."""
        if self._mois == 12:
            return (self._annee + 1, 1)
        return (self._annee, self._mois + 1)
