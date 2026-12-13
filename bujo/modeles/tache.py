"""Classe Tache et ses etats."""

from datetime import date
from enum import Enum

from bujo.exceptions import DateInvalide, EtatInvalide
from bujo.modeles.entree import Entree
from bujo.modeles.signifiant import Signifiant


class EtatTache(Enum):
    """Etats possibles d'une tache."""

    A_FAIRE = "a_faire"
    TERMINEE = "terminee"
    MIGREE = "migree"
    PLANIFIEE = "planifiee"
    ABANDONNEE = "abandonnee"


class Tache(Entree):
    """Une tache a faire."""

    def __init__(self, nom: str, description: str = "",
                 date_log: date | None = None,
                 signifiant: Signifiant | None = None) -> None:
        """Cree une tache a faire."""
        super().__init__(nom, description, date_log, signifiant)
        self._etat: EtatTache = EtatTache.A_FAIRE

    @property
    def etat(self) -> EtatTache:
        """Renvoie l'etat de la tache."""
        return self._etat

    def _verifier_a_faire(self) -> None:
        """Leve une erreur si la tache n'est plus a faire."""
        # Seule une tache a faire peut changer d'etat.
        if self._etat != EtatTache.A_FAIRE:
            raise EtatInvalide("Seule une tache a faire peut changer d'etat.")

    def terminer(self) -> None:
        """Marque la tache comme terminee."""
        self._verifier_a_faire()
        self._etat = EtatTache.TERMINEE

    def abandonner(self) -> None:
        """Marque la tache comme abandonnee."""
        self._verifier_a_faire()
        self._etat = EtatTache.ABANDONNEE

    def migrer(self, nouveau_jour: date) -> "Tache":
        """Migre la tache et renvoie la nouvelle tache."""
        self._verifier_a_faire()
        if not isinstance(nouveau_jour, date) or nouveau_jour <= self.date_log:
            raise DateInvalide("La date doit etre apres la date du log.")
        self._etat = EtatTache.MIGREE
        return Tache(self.nom, self.description, nouveau_jour, self.signifiant)

    def planifier(self, jour_futur: date) -> "Tache":
        """Planifie la tache et renvoie la nouvelle tache."""
        self._verifier_a_faire()
        if not isinstance(jour_futur, date) or jour_futur <= self.date_log:
            raise DateInvalide("La date doit etre apres la date du log.")
        self._etat = EtatTache.PLANIFIEE
        return Tache(self.nom, self.description, jour_futur, self.signifiant)

    def symbole(self) -> str:
        """Renvoie le symbole de la tache selon son etat."""
        if self._etat == EtatTache.TERMINEE:
            return "×"
        if self._etat == EtatTache.MIGREE:
            return ">"
        if self._etat == EtatTache.PLANIFIEE:
            return "<"
        if self._etat == EtatTache.ABANDONNEE:
            return "~"
        return "•"
