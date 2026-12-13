"""Classe Evenement."""

from datetime import date, time

from bujo.exceptions import DateInvalide
from bujo.modeles.entree import Entree
from bujo.modeles.signifiant import Signifiant


class Evenement(Entree):
    """Un evenement a une date et parfois une heure."""

    def __init__(self, nom: str, date_evenement: date,
                 description: str = "",
                 date_log: date | None = None,
                 signifiant: Signifiant | None = None,
                 heure: time | None = None) -> None:
        """Cree un evenement."""
        super().__init__(nom, description, date_log, signifiant)
        if not isinstance(date_evenement, date):
            raise DateInvalide("La date de l'evenement est invalide.")
        if heure is not None and not isinstance(heure, time):
            raise DateInvalide("L'heure de l'evenement est invalide.")
        self._date_evenement: date = date_evenement
        self._heure: time | None = heure

    @property
    def date_evenement(self) -> date:
        """Renvoie la date de l'evenement."""
        return self._date_evenement

    @property
    def heure(self) -> time | None:
        """Renvoie l'heure de l'evenement, ou None."""
        return self._heure

    def symbole(self) -> str:
        """Renvoie le symbole d'un evenement."""
        return "o"
