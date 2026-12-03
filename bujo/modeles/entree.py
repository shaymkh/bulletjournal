"""Classe abstraite commune a toutes les entrees du journal."""

from abc import ABC, abstractmethod
from datetime import date, datetime
from uuid import UUID, uuid4

from bujo.exceptions import NomVide
from bujo.modeles.signifiant import Signifiant


class Entree(ABC):
    """Base commune a une tache, un evenement ou une note."""

    def __init__(
        self,
        nom: str,
        description: str = "",
        date_log: date | None = None,
        signifiant: Signifiant | None = None,
    ) -> None:
        """Initialise une entree avec ID unique et signifiant."""
        self._identifiant: UUID = uuid4()
        self.nom = nom
        self.description: str = description
        self._date_creation: datetime = datetime.now()
        # Par defaut, une entree est rattachee a la date du jour.
        self.date_log: date = (
            date_log if date_log is not None else date.today()
        )
        self._signifiant: Signifiant | None = signifiant

    @property
    def identifiant(self) -> UUID:
        """Renvoie l'identifiant unique en lecture seule."""
        return self._identifiant

    @property
    def date_creation(self) -> datetime:
        """Renvoie la date et l'heure de creation de l'entree."""
        return self._date_creation

    @property
    def nom(self) -> str:
        """Renvoie le nom de l'entree."""
        return self._nom

    @nom.setter
    def nom(self, valeur: str) -> None:
        """Valide et enregistre un nom non vide."""
        # On retire les espaces autour pour rejeter les chaines vides.
        if not valeur or not valeur.strip():
            # Evite les noms vides ou composes uniquement d'espaces.
            raise NomVide("Le nom d'une entree ne peut pas etre vide.")
        self._nom = valeur

    @property
    def signifiant(self) -> Signifiant | None:
        """Renvoie le signifiant associe a l'entree, ou None."""
        return self._signifiant

    @signifiant.setter
    def signifiant(self, valeur: Signifiant | None) -> None:
        """Ajoute, modifie ou retire le signifiant de l'entree."""
        # Permet de passer a None pour retirer un signifiant existant.
        self._signifiant = valeur

    @abstractmethod
    def symbole(self) -> str:
        """Renvoie le symbole du rapid logging propre a l'entree."""

    def __str__(self) -> str:
        """Formate l'entree avec son signifiant eventuel en debut de chaine."""
        texte = f"{self.symbole()} {self.nom}"
        if self._signifiant is not None:
            return f"{self._signifiant.value} {texte}"
        return texte
