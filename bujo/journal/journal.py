"""Gestion du journal organise en logs quotidiens et mensuels."""

from __future__ import annotations

import json
import logging
from datetime import date, datetime, time
from pathlib import Path
from uuid import UUID

from bujo.exceptions import EntreeIntrouvable
from bujo.journal.log_mensuel import LogMensuel
from bujo.journal.log_quotidien import LogQuotidien
from bujo.modeles.entree import Entree
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.tache import EtatTache, Tache
from bujo.modeles.signifiant import Signifiant

logger = logging.getLogger(__name__)


class Journal:
    """Rassemble les logs quotidiens et mensuels et gere les entrees."""

    def __init__(self, nom: str = "Mon Bullet Journal") -> None:
        """Initialise un journal vide."""
        self.nom = nom
        self._entrees: dict[UUID, Entree] = {}
        self._logs_quotidiens: dict[date, LogQuotidien] = {}
        self._logs_mensuels: dict[tuple[int, int], LogMensuel] = {}

    def __len__(self) -> int:
        """Retourne le nombre d'entrees enregistrees."""
        return len(self._entrees)

    def log_quotidien(self, jour: date) -> LogQuotidien:
        """Renvoie le log quotidien de ce jour, ou le cree."""
        if jour not in self._logs_quotidiens:
            self._logs_quotidiens[jour] = LogQuotidien(jour)
        return self._logs_quotidiens[jour]

    def log_mensuel(self, annee: int, mois: int) -> LogMensuel:
        """Renvoie le log mensuel du mois, ou le cree."""
        cle = (annee, mois)
        if cle not in self._logs_mensuels:
            self._logs_mensuels[cle] = LogMensuel(annee, mois)
        return self._logs_mensuels[cle]

    def ajouter(self, entree: Entree) -> UUID:
        """Ajoute une entree dans le journal et son log quotidien."""
        if not isinstance(entree, Entree):
            raise TypeError("L'objet ajoute doit etre une Entree.")

        log_jour = self.log_quotidien(entree.date_log)
        log_jour.ajouter(entree)

        log_mois = self.log_mensuel(
            entree.date_log.year, entree.date_log.month
        )
        log_mois.ajouter(entree)

        self._entrees[entree.identifiant] = entree
        logger.info(
            "Ajout de l'entree %s (%s) le %s.",
            entree.identifiant,
            type(entree).__name__,
            entree.date_log,
        )
        return entree.identifiant

    def obtenir(self, identifiant: UUID | str) -> Entree:
        """Recupere une entree par ID ou leve EntreeIntrouvable."""
        uid = UUID(str(identifiant))
        if uid not in self._entrees:
            logger.error("Entree introuvable pour l'id %s.", uid)
            raise EntreeIntrouvable(f"Aucune entree avec l'id {uid}.")
        return self._entrees[uid]

    def trouver(self, identifiant: UUID | str) -> Entree:
        """Cherche une entree par ID ou leve EntreeIntrouvable."""
        return self.obtenir(identifiant)

    def supprimer(self, identifiant: UUID | str) -> None:
        """Supprime une entree par ID ou leve EntreeIntrouvable."""
        uid = UUID(str(identifiant))
        if uid not in self._entrees:
            logger.error("Suppression impossible : id %s introuvable.", uid)
            raise EntreeIntrouvable(f"Aucune entree avec l'id {uid}.")

        entree = self._entrees[uid]
        cle_jour = entree.date_log
        if cle_jour in self._logs_quotidiens:
            try:
                self._logs_quotidiens[cle_jour].supprimer(uid)
            except EntreeIntrouvable:
                pass

        cle_mois = (entree.date_log.year, entree.date_log.month)
        if cle_mois in self._logs_mensuels:
            try:
                self._logs_mensuels[cle_mois].supprimer(uid)
            except EntreeIntrouvable:
                pass

        del self._entrees[uid]
        logger.info("Suppression de l'entree %s.", uid)

    def terminer_tache(self, identifiant: UUID | str) -> None:
        """Trouve la tache par ID et la marque comme terminee."""
        entree = self.trouver(identifiant)
        if not isinstance(entree, Tache):
            raise TypeError(
                f"L'entree {entree.identifiant} n'est pas une tache "
                f"({type(entree).__name__})."
            )
        entree.terminer()
        logger.info("Tache %s marquee comme terminee.", entree.identifiant)

    def taches_en_cours(self) -> list[Tache]:
        """Retourne toutes les taches a faire de tous les logs."""
        resultat: list[Tache] = []
        for log_jour in self._logs_quotidiens.values():
            resultat.extend(log_jour.taches_en_cours())
        return resultat

    def migrer_jour(self, depuis: date, vers: date) -> int:
        """Migre les taches a faire de depuis vers vers."""
        if depuis not in self._logs_quotidiens:
            logger.info("Migration du %s vers le %s : 0 tache.", depuis, vers)
            return 0
        taches_a_migrer = list(self._logs_quotidiens[depuis].taches_en_cours())
        compteur = 0
        for tache in taches_a_migrer:
            nouvelle_tache = tache.migrer(vers)
            self.ajouter(nouvelle_tache)
            compteur += 1
        logger.info(
            "Migration du %s vers le %s : %d tache(s) migree(s).",
            depuis,
            vers,
            compteur,
        )
        return compteur

    def migrer_mois(self, annee: int, mois: int) -> int:
        """Migre les taches a faire du mois vers le 1er du mois suivant."""
        cle = (annee, mois)
        if cle not in self._logs_mensuels:
            logger.info(
                "Migration du mois %04d-%02d : 0 tache.", annee, mois
            )
            return 0
        log_mois = self._logs_mensuels[cle]
        suiv_annee, suiv_mois = log_mois.mois_suivant()
        cible_jour = date(suiv_annee, suiv_mois, 1)
        taches_a_migrer = list(log_mois.taches_en_cours())
        compteur = 0
        for tache in taches_a_migrer:
            nouvelle_tache = tache.migrer(cible_jour)
            self.ajouter(nouvelle_tache)
            compteur += 1
        logger.info(
            "Migration du mois %04d-%02d vers %s : %d tache(s).",
            annee,
            mois,
            cible_jour,
            compteur,
        )
        return compteur

    def lister(self, type_entree=None) -> list[Entree]:
        """Retourne toutes les entrees, ou celles d'un type donne."""
        toutes = list(self._entrees.values())
        if type_entree is None:
            return toutes
        return [
            entree for entree in toutes if isinstance(entree, type_entree)
        ]

    def entrees_quotidiennes(self, jour: date) -> list[Entree]:
        """Retourne les entrees d'un jour precis."""
        if jour not in self._logs_quotidiens:
            return []
        return self._logs_quotidiens[jour].entrees

    def entrees_mensuelles(self, annee: int, mois: int) -> list[Entree]:
        """Retourne les entrees d'un mois et d'une annee donnes."""
        cle = (annee, mois)
        if cle not in self._logs_mensuels:
            return []
        return self._logs_mensuels[cle].entrees

    def log_futur(self, depuis: date | None = None) -> list[Entree]:
        """Retourne les entrees prevues apres une date donnee."""
        date_reference = date.today() if depuis is None else depuis
        return [
            entree
            for entree in self._entrees.values()
            if entree.date_log > date_reference
        ]

    def vers_dictionnaire(self) -> dict:
        """Transforme le journal en dictionnaire simple pour le JSON."""
        entrees_liste = []

        for entree in self._entrees.values():
            item = {
                "type": type(entree).__name__,
                "identifiant": str(entree.identifiant),
                "date_creation": entree.date_creation.isoformat(),
                "nom": entree.nom,
                "description": entree.description,
                "date_log": entree.date_log.isoformat(),
                "signifiant": (
                    entree.signifiant.value if entree.signifiant else None
                ),
            }

            if isinstance(entree, Tache):
                item["etat"] = entree.etat.value
            elif isinstance(entree, Evenement):
                item["date_evenement"] = entree.date_evenement.isoformat()
                item["heure"] = (
                    entree.heure.isoformat() if entree.heure else None
                )

            entrees_liste.append(item)

        return {
            "nom": self.nom,
            "entrees": entrees_liste,
        }

    @classmethod
    def depuis_dictionnaire(cls, donnees: dict) -> Journal:
        """Reconstruit un Journal a partir d'un dictionnaire."""
        journal = cls(nom=donnees.get("nom", "Mon Bullet Journal"))

        for item in donnees.get("entrees", []):
            type_nom = item.get("type")
            nom = item["nom"]
            description = item.get("description", "")
            date_log = date.fromisoformat(item["date_log"])
            valeur_signifiant = item.get("signifiant")
            signifiant = (
                Signifiant(valeur_signifiant) if valeur_signifiant else None
            )

            if type_nom == "Tache":
                entree = Tache(
                    nom=nom,
                    description=description,
                    date_log=date_log,
                    signifiant=signifiant,
                )
                if "etat" in item:
                    entree._etat = EtatTache(item["etat"])
            elif type_nom == "Evenement":
                date_evt = date.fromisoformat(item["date_evenement"])
                heure_texte = item.get("heure")
                heure_evt = (
                    time.fromisoformat(heure_texte) if heure_texte else None
                )
                entree = Evenement(
                    nom=nom,
                    date_evenement=date_evt,
                    description=description,
                    heure=heure_evt,
                    date_log=date_log,
                    signifiant=signifiant,
                )
            elif type_nom == "Note":
                entree = Note(
                    nom=nom,
                    description=description,
                    date_log=date_log,
                    signifiant=signifiant,
                )
            else:
                raise ValueError(f"Type d'entree inconnu : {type_nom}")

            entree._identifiant = UUID(item["identifiant"])
            if "date_creation" in item:
                entree._date_creation = datetime.fromisoformat(
                    item["date_creation"]
                )

            journal.ajouter(entree)

        return journal

    def sauvegarder(self, chemin: str | Path) -> None:
        """Ecrit le journal dans un fichier JSON."""
        fichier = Path(chemin)
        fichier.parent.mkdir(parents=True, exist_ok=True)
        texte_json = json.dumps(
            self.vers_dictionnaire(),
            indent=2,
            ensure_ascii=False
        )
        fichier.write_text(texte_json, encoding="utf-8")

    @classmethod
    def charger(cls, chemin: str | Path) -> Journal:
        """Lit un fichier JSON et renvoie un objet Journal."""
        texte_json = Path(chemin).read_text(encoding="utf-8")
        return cls.depuis_dictionnaire(json.loads(texte_json))
