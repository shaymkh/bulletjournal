"""Collection thematique du Bullet Journal."""

from datetime import date

from bujo.exceptions import NomVide
from bujo.journal.log import Log


class Collection(Log):
    """Page thematique libre (liste de lecture, idees, courses...)."""

    def __init__(self, nom: str) -> None:
        """Cree une collection avec un nom non vide."""
        if nom.strip() == "":
            raise NomVide("Le nom de la collection ne peut pas etre vide.")
        super().__init__()
        self.nom = nom

    def contient_date(self, jour: date) -> bool:
        """Une collection accepte toutes les dates."""
        return True

    def titre(self) -> str:
        """Renvoie le titre de la collection."""
        return self.nom
