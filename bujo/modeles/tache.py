"""Modele representant une tache dans le journal."""

from __future__ import annotations

from datetime import date
from enum import Enum

from bujo.exceptions import DateInvalide, EtatInvalide
from bujo.modeles.entree import Entree
from bujo.modeles.signifiant import Signifiant


class EtatTache(Enum):
    """Etats possibles du cycle de vie d'une tache."""

    A_FAIRE = "a_faire"
    TERMINEE = "terminee"
    MIGREE = "migree"
    PLANIFIEE = "planifiee"
    ABANDONNEE = "abandonnee"


class Tache(Entree):
    """Entree representant une action a accomplir."""

    def __init__(
        self,
        nom: str,
        description: str = "",
        date_log: date | None = None,
        signifiant: Signifiant | None = None,
    ) -> None:
        """Initialise une tache A_FAIRE avec un signifiant optionnel."""
        super().__init__(nom, description, date_log, signifiant)
        self._etat: EtatTache = EtatTache.A_FAIRE

    @property
    def etat(self) -> EtatTache:
        """Retourne l'etat actuel de la tache."""
        return self._etat

    def _verifier_transition_autorisee(
        self, cible: EtatTache | None = None
    ) -> None:
        """Verifie que le changement d'etat est autorise."""
        if self._etat in (EtatTache.TERMINEE, EtatTache.ABANDONNEE):
            raise EtatInvalide(
                f"Impossible de modifier une tache {self._etat.value}."
            )
        if self._etat == EtatTache.MIGREE and cible == EtatTache.TERMINEE:
            raise EtatInvalide(
                "Impossible de terminer une tache directement apres migration."
            )

    def _preparer_report(
        self, nouvelle_date: date, etat_cible: EtatTache
    ) -> Tache:
        """Valide l'etat et la date puis cree la nouvelle tache reportee."""
        if self._etat != EtatTache.A_FAIRE:
            raise EtatInvalide(
                "Seule une tache a faire peut etre migree ou planifiee."
            )
        if (
            not isinstance(nouvelle_date, date)
            or isinstance(nouvelle_date, bool)
            or nouvelle_date <= self.date_log
        ):
            raise DateInvalide(
                "La nouvelle date doit etre posterieure a la date du log."
            )

        self._etat = etat_cible
        return Tache(
            nom=self.nom,
            description=self.description,
            date_log=nouvelle_date,
            signifiant=self.signifiant,
        )

    def terminer(self) -> None:
        """Marque la tache comme terminee."""
        self._verifier_transition_autorisee(EtatTache.TERMINEE)
        self._etat = EtatTache.TERMINEE

    def abandonner(self) -> None:
        """Marque la tache comme abandonnee."""
        self._verifier_transition_autorisee(EtatTache.ABANDONNEE)
        self._etat = EtatTache.ABANDONNEE

    def migrer(self, nouveau_jour: date) -> Tache:
        """Migre la tache vers nouveau_jour et renvoie la nouvelle tache."""
        return self._preparer_report(nouveau_jour, EtatTache.MIGREE)

    def planifier(self, jour_futur: date) -> Tache:
        """Planifie la tache vers jour_futur et renvoie la nouvelle tache."""
        return self._preparer_report(jour_futur, EtatTache.PLANIFIEE)

    def symbole(self) -> str:
        """Retourne le symbole visuel associe a l'etat de la tache."""
        symboles = {
            EtatTache.A_FAIRE: "•",
            EtatTache.TERMINEE: "×",
            EtatTache.MIGREE: ">",
            EtatTache.PLANIFIEE: "<",
            EtatTache.ABANDONNEE: "~",
        }
        return symboles[self._etat]
