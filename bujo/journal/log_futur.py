
"""Future Log : les taches planifiees pour les mois a venir."""

from datetime import date

from bujo.journal.log import Log
from bujo.modeles.entree import Entree


class LogFutur(Log):
    """Les entrees prevues plus tard."""

    def contient_date(self, jour: date) -> bool:
        """Toujours vrai : n'importe quelle date future peut etre notee."""
        return True

    def titre(self) -> str:
        """Renvoie le titre du log."""
        return "Future Log"

    def entrees_du_mois(self, annee: int, mois: int) -> list[Entree]:
        """Renvoie les entrees dont la date de log tombe dans ce mois."""
        resultat = []
        for entree in self._entrees:
            if entree.date_log.year == annee and entree.date_log.month == mois:
                resultat.append(entree)
        return resultat
