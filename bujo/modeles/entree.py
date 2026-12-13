"""Classe abstraite commune a toutes les entrees du journal."""

from abc import ABC, abstractmethod
from datetime import date, datetime
from uuid import UUID, uuid4

from bujo.exceptions import NomVide
from bujo.modeles.signifiant import Signifiant


class Entree(ABC):
    """Base commune a une tache, un evenement ou une note."""

    def __init__(self, nom: str, description: str = "",
                 date_log: date | None = None,
                 signifiant: Signifiant | None = None) -> None:
        """Initialise une entree avec un identifiant unique."""
        self._identifiant: UUID = uuid4()
        self.nom = nom
        self.description: str = description
        self._date_creation: datetime = datetime.now()
        # Par defaut, l'entree est dans le log du jour.
        if date_log is None:
            date_log = date.today()
        self.date_log: date = date_log
        self._signifiant: Signifiant | None = signifiant

    @property
    def identifiant(self) -> UUID:
        """Renvoie l'identifiant unique (lecture seule)."""
        return self._identifiant

    @property
    def date_creation(self) -> datetime:
        """Renvoie la date et l'heure de creation."""
        return self._date_creation

    @property
    def nom(self) -> str:
        """Renvoie le nom de l'entree."""
        return self._nom

    @nom.setter
    def nom(self, valeur: str) -> None:
        """Change le nom, qui ne doit pas etre vide."""
        if valeur.strip() == "":
            raise NomVide("Le nom d'une entree ne peut pas etre vide.")
        self._nom = valeur

    @property
    def signifiant(self) -> Signifiant | None:
        """Renvoie le signifiant de l'entree, ou None."""
        return self._signifiant

    @signifiant.setter
    def signifiant(self, valeur: Signifiant | None) -> None:
        """Change le signifiant ; None le retire."""
        self._signifiant = valeur

    @abstractmethod
    def symbole(self) -> str:
        """Renvoie le symbole de l'entree."""

    def __str__(self) -> str:
        """Affiche l'entree avec son signifiant et son symbole."""
        texte = self.symbole() + " " + self.nom
        if self._signifiant is not None:
            texte = self._signifiant.value + " " + texte
        return texte
