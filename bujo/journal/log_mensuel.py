"""Log mensuel (Monthly Log) d'un Bullet Journal."""

from __future__ import annotations

from datetime import date

from bujo.exceptions import DateInvalide
from bujo.journal.log import Log
from bujo.journal.log_quotidien import MOIS


class LogMensuel(Log):
    """Contient les entrees associees a une annee et un mois."""

    def __init__(self, annee: int, mois: int) -> None:
        """Initialise un log mensuel apres validation du mois."""
        if (
            isinstance(annee, bool)
            or isinstance(mois, bool)
            or not isinstance(annee, int)
            or not isinstance(mois, int)
            or mois < 1
            or mois > 12
        ):
            raise DateInvalide("Annee ou le mois du log mensuel est invalide.")
        super().__init__()
        self._annee = annee
        self._mois = mois

    @property
    def annee(self) -> int:
        """Renvoie l'annee du log mensuel."""
        return self._annee

    @property
    def mois(self) -> int:
        """Indique le rang du calendrier (de 1 a 12)."""
        return self._mois

    def contient_date(self, jour: date) -> bool:
        """Retourne vrai pour tous les jours de l'annee et du mois du log."""
        return jour.year == self._annee and jour.month == self._mois

    def titre(self) -> str:
        """Renvoie le titre du mois, par exemple 'decembre 2026'."""
        nom_mois = MOIS[self._mois - 1]
        return f"{nom_mois} {self._annee}"

    def mois_suivant(self) -> tuple[int, int]:
        """Renvoie le couple (annee, mois) du mois suivant."""
        if self._mois == 12:
            return (self._annee + 1, 1)
        return (self._annee, self._mois + 1)
