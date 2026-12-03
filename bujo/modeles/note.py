"""Modele representant une note dans le journal."""

from datetime import date

from bujo.modeles.entree import Entree
from bujo.modeles.signifiant import Signifiant


class Note(Entree):
    """Entree libre pour conserver une information ou une idee."""

    def __init__(
        self,
        nom: str,
        description: str = "",
        date_log: date | None = None,
        signifiant: Signifiant | None = None,
    ) -> None:
        """Initialise une note avec un signifiant optionnel."""
        super().__init__(nom, description, date_log, signifiant)

    def symbole(self) -> str:
        """Renvoie le symbole d'une note."""
        return "-"
