"""Modele representant un evenement dans le journal."""

from datetime import date, time

from bujo.exceptions import DateInvalide
from bujo.modeles.entree import Entree
from bujo.modeles.signifiant import Signifiant


class Evenement(Entree):
    """Entree liee a une date precise et eventuellement une heure."""

    def __init__(
        self,
        nom: str,
        date_evenement: date,
        description: str = "",
        date_log: date | None = None,
        signifiant: Signifiant | None = None,
        heure: time | None = None,
    ) -> None:
        """Initialise un evenement avec date, heure et signifiant."""
        super().__init__(nom, description, date_log, signifiant)

        # Verifie le type de la date et de l'heure optionnelle.
        if not isinstance(date_evenement, date):
            raise DateInvalide("La date de l'evenement est invalide.")
        if heure is not None and not isinstance(heure, time):
            raise DateInvalide("L'heure de l'evenement est invalide.")

        self._date_evenement: date = date_evenement
        self._heure: time | None = heure

    @property
    def date_evenement(self) -> date:
        """Retourne la date de l'evenement."""
        return self._date_evenement

    @property
    def heure(self) -> time | None:
        """Retourne l'heure de l'evenement ou None."""
        return self._heure

    def symbole(self) -> str:
        """Retourne le symbole visuel d'un evenement."""
        return "o"
