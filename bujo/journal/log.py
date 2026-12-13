"""Classe abstraite commune aux logs du journal."""

from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from bujo.exceptions import DateInvalide, EntreeIntrouvable
from bujo.modeles.entree import Entree
from bujo.modeles.tache import EtatTache, Tache


class Log(ABC):
    """Base commune du Daily Log et du Monthly Log."""

    def __init__(self) -> None:
        """Cree un log vide."""
        self._entrees: list[Entree] = []

    @property
    def entrees(self) -> list[Entree]:
        """Renvoie une copie de la liste des entrees."""
        return list(self._entrees)

    @abstractmethod
    def contient_date(self, jour: date) -> bool:
        """Indique si une date appartient a ce log."""

    @abstractmethod
    def titre(self) -> str:
        """Renvoie le titre du log."""

    def ajouter(self, entree: Entree) -> None:
        """Ajoute une entree si sa date est dans ce log."""
        if not self.contient_date(entree.date_log):
            raise DateInvalide("La date de l'entree n'est pas dans ce log.")
        self._entrees.append(entree)

    def trouver(self, identifiant: UUID) -> Entree:
        """Renvoie l'entree qui a cet identifiant."""
        for entree in self._entrees:
            if entree.identifiant == identifiant:
                return entree
        raise EntreeIntrouvable("Aucune entree avec cet identifiant.")

    def supprimer(self, identifiant: UUID) -> None:
        """Supprime l'entree qui a cet identifiant."""
        entree = self.trouver(identifiant)
        self._entrees.remove(entree)

    def taches_en_cours(self) -> list[Tache]:
        """Renvoie les taches qui sont encore a faire."""
        resultat = []
        for entree in self._entrees:
            if isinstance(entree, Tache) and entree.etat == EtatTache.A_FAIRE:
                resultat.append(entree)
        return resultat
