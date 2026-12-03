"""Classe abstraite commune aux logs du Bullet Journal."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from bujo.exceptions import DateInvalide, EntreeIntrouvable
from bujo.modeles.entree import Entree
from bujo.modeles.tache import EtatTache, Tache


class Log(ABC):
    """Base commune du Daily Log et du Monthly Log."""

    def __init__(self) -> None:
        """Initialise un log vide."""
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
        """Titre lisible du log."""

    def ajouter(self, entree: Entree) -> None:
        """Ajoute une entree si sa date appartient au log."""
        if not self.contient_date(entree.date_log):
            raise DateInvalide(
                "La date de l'entree ne correspond pas a ce log."
            )
        self._entrees.append(entree)

    def trouver(self, identifiant: UUID | str) -> Entree:
        """Renvoie entree correspondant a l'identifiant ou leve une erreur."""
        uid = UUID(str(identifiant))
        for entree in self._entrees:
            if entree.identifiant == uid:
                return entree
        raise EntreeIntrouvable(f"Aucune entree avec l'id {uid}.")

    def supprimer(self, identifiant: UUID | str) -> None:
        """Supprime entree correspondant a l'identifiant ou leve une erreur."""
        uid = UUID(str(identifiant))
        for index, entree in enumerate(self._entrees):
            if entree.identifiant == uid:
                del self._entrees[index]
                return
        raise EntreeIntrouvable(f"Aucune entree avec l'id {uid}.")

    def taches_en_cours(self) -> list[Tache]:
        """Renvoie les taches dont l'etat est A_FAIRE."""
        return [
            entree
            for entree in self._entrees
            if isinstance(entree, Tache) and entree.etat == EtatTache.A_FAIRE
        ]
