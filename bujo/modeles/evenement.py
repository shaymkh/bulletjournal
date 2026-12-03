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
        heure_evenement: time | None = None,
        description: str = "",
        date_log: date | None = None,
        signifiant: Signifiant | None = None,
        heure: time | None = None,
    ) -> None:
        """Initialise un evenement avec date, heure et signifiant."""
        super().__init__(nom, description, date_log, signifiant)
        heure_choisie = heure if heure is not None else heure_evenement

        # Verifie le type de la date et de l'heure optionnelle.
        if not isinstance(date_evenement, date) or isinstance(
            date_evenement, bool
        ):
            raise DateInvalide("La date de l'evenement est invalide.")
        if heure_choisie is not None and not isinstance(heure_choisie, time):
            raise DateInvalide("L'heure de l'evenement est invalide.")

        self._date_evenement: date = date_evenement
        self._heure_evenement: time | None = heure_choisie

    @property
    def date_evenement(self) -> date:
        """Retourne la date de l'evenement."""
        return self._date_evenement

    @property
    def heure_evenement(self) -> time | None:
        """Retourne l'heure de l'evenement ou None."""
        return self._heure_evenement

    @property
    def heure(self) -> time | None:
        """Alias de lecture vers l'heure de l'evenement."""
        return self._heure_evenement

    def symbole(self) -> str:
        """Retourne le symbole visuel d'un evenement."""
        return "o"

    def to_dict(self) -> dict[str, object]:
        """Convertit l'evenement en dictionnaire."""
        resultat: dict[str, object] = {
            "type": "Evenement",
            "nom": self.nom,
            "date_evenement": self._date_evenement.isoformat(),
        }
        if self._heure_evenement is not None:
            resultat["heure"] = self._heure_evenement.isoformat()
        return resultat
