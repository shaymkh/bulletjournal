"""Le journal : il rassemble les logs et le Future Log."""

import json
import logging
from datetime import date, datetime, time
from uuid import UUID

from bujo.exceptions import (
    CollectionExistante,
    CollectionIntrouvable,
    EntreeIntrouvable,
    ErreurBulletJournal,
    FichierInvalide,
)
from bujo.journal.collection import Collection
from bujo.journal.log_futur import LogFutur
from bujo.journal.log_mensuel import LogMensuel
from bujo.journal.log_quotidien import LogQuotidien
from bujo.modeles.entree import Entree
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.signifiant import Signifiant
from bujo.modeles.tache import EtatTache, Tache

logger = logging.getLogger(__name__)


class Journal:
    """Le journal complet, avec ses logs."""

    def __init__(self, nom: str = "Mon Bullet Journal") -> None:
        """Cree un journal vide."""
        self.nom = nom
        self._entrees: dict[UUID, Entree] = {}
        self._logs_quotidiens: dict[date, LogQuotidien] = {}
        self._logs_mensuels: dict[tuple[int, int], LogMensuel] = {}
        self._log_futur: LogFutur = LogFutur()
        self._collections: dict[str, Collection] = {}

    def __len__(self) -> int:
        """Renvoie le nombre d'entrees du journal."""
        return len(self._entrees)

    @property
    def log_futur(self) -> LogFutur:
        """Renvoie le Future Log du journal."""
        return self._log_futur

    def creer_collection(self, nom: str) -> Collection:
        """Cree une collection et leve CollectionExistante si le nom existe."""
        if nom in self._collections:
            raise CollectionExistante(
                f"La collection '{nom}' existe deja."
            )
        collection = Collection(nom)
        self._collections[nom] = collection
        return collection

    def collection(self, nom: str) -> Collection:
        """Renvoie la collection demandee ou leve CollectionIntrouvable."""
        if nom not in self._collections:
            raise CollectionIntrouvable(
                f"Aucune collection nommee '{nom}'."
            )
        return self._collections[nom]

    def index(self) -> str:
        """Renvoie la table des matieres du journal."""
        nb_futur = len(self._log_futur.entrees)
        lignes = [
            "Index",
            f"Future Log : {nb_futur} entrée(s)",
            "Logs mensuels :",
        ]
        for cle in sorted(self._logs_mensuels.keys()):
            lignes.append(self._logs_mensuels[cle].titre())

        lignes.append("Logs quotidiens :")
        for jour in sorted(self._logs_quotidiens.keys()):
            lignes.append(self._logs_quotidiens[jour].titre())

        lignes.append("Collections :")
        for nom_col in sorted(
            self._collections.keys(), key=lambda nom: nom.lower()
        ):
            lignes.append(self._collections[nom_col].titre())

        return "\n".join(lignes)

    def log_quotidien(self, jour: date) -> LogQuotidien:
        """Renvoie le log de ce jour (il est cree s'il n'existe pas)."""
        if jour not in self._logs_quotidiens:
            self._logs_quotidiens[jour] = LogQuotidien(jour)
        return self._logs_quotidiens[jour]

    def log_mensuel(self, annee: int, mois: int) -> LogMensuel:
        """Renvoie le log de ce mois (il est cree s'il n'existe pas)."""
        if (annee, mois) not in self._logs_mensuels:
            self._logs_mensuels[(annee, mois)] = LogMensuel(annee, mois)
        return self._logs_mensuels[(annee, mois)]

    def ajouter(self, entree: Entree) -> UUID:
        """Ajoute une entree dans son log du jour et son log du mois."""
        jour = entree.date_log
        self.log_quotidien(jour).ajouter(entree)
        self.log_mensuel(jour.year, jour.month).ajouter(entree)
        self._entrees[entree.identifiant] = entree
        logger.info("Ajout de l'entree %s le %s.", entree.nom, jour)
        return entree.identifiant

    def trouver(self, identifiant: UUID) -> Entree:
        """Renvoie l'entree qui a cet identifiant."""
        if identifiant not in self._entrees:
            logger.error("Entree introuvable : %s.", identifiant)
            raise EntreeIntrouvable("Aucune entree avec cet identifiant.")
        return self._entrees[identifiant]

    def supprimer(self, identifiant: UUID) -> None:
        """Supprime une entree du journal et de ses logs."""
        entree = self.trouver(identifiant)
        jour = entree.date_log
        self.log_quotidien(jour).supprimer(identifiant)
        self.log_mensuel(jour.year, jour.month).supprimer(identifiant)
        del self._entrees[identifiant]
        logger.info("Suppression de l'entree %s.", entree.nom)

    def terminer_tache(self, identifiant: UUID) -> None:
        """Termine la tache qui a cet identifiant."""
        entree = self.trouver(identifiant)
        if not isinstance(entree, Tache):
            raise TypeError("Cette entree n'est pas une tache.")
        entree.terminer()
        logger.info("Tache terminee : %s.", entree.nom)

    def taches_en_cours(self) -> list[Tache]:
        """Renvoie toutes les taches a faire."""
        resultat = []
        for log in self._logs_quotidiens.values():
            resultat.extend(log.taches_en_cours())
        return resultat

    def migrer_jour(self, depuis: date, vers: date) -> int:
        """Migre les taches a faire d'un jour vers un autre jour."""
        compteur = 0
        for tache in self.log_quotidien(depuis).taches_en_cours():
            self.ajouter(tache.migrer(vers))
            compteur += 1
        logger.info("Migration du %s vers le %s : %d tache(s).",
                    depuis, vers, compteur)
        return compteur

    def migrer_mois(self, annee: int, mois: int) -> int:
        """Migre les taches a faire du mois vers le 1er du mois suivant."""
        log = self.log_mensuel(annee, mois)
        annee_suivante, mois_suivant = log.mois_suivant()
        premier_jour = date(annee_suivante, mois_suivant, 1)
        compteur = 0
        for tache in log.taches_en_cours():
            self.ajouter(tache.migrer(premier_jour))
            compteur += 1
        logger.info("Migration du mois %d/%d : %d tache(s).",
                    mois, annee, compteur)
        return compteur

    def rechercher(self, type_entree: type | None = None,
                   signifiant: Signifiant | None = None,
                   debut: date | None = None, fin: date | None = None,
                   mot_cle: str | None = None) -> list[Entree]:
        """Renvoie les entrees qui respectent tous les criteres."""
        # Les entrees du journal, puis celles des collections.
        toutes = list(self._entrees.values())
        for collection in self._collections.values():
            for entree in collection.entrees:
                if entree not in toutes:
                    toutes.append(entree)

        resultat = []
        for entree in toutes:
            if type_entree is not None:
                if not isinstance(entree, type_entree):
                    continue
            if signifiant is not None and entree.signifiant != signifiant:
                continue
            if debut is not None and entree.date_log < debut:
                continue
            if fin is not None and entree.date_log > fin:
                continue
            if mot_cle is not None:
                texte = (entree.nom + " " + entree.description).lower()
                if mot_cle.lower() not in texte:
                    continue
            resultat.append(entree)
        return resultat

    def entrees_quotidiennes(self, jour: date) -> list[Entree]:
        """Renvoie les entrees d'un jour."""
        return self.log_quotidien(jour).entrees

    def entrees_mensuelles(self, annee: int, mois: int) -> list[Entree]:
        """Renvoie les entrees d'un mois."""
        return self.log_mensuel(annee, mois).entrees

    def planifier_tache(self, identifiant: UUID, jour_futur: date) -> Tache:
        """Planifie une tache : la nouvelle tache va dans le Future Log."""
        entree = self.trouver(identifiant)
        if not isinstance(entree, Tache):
            raise TypeError("Cette entree n'est pas une tache.")
        nouvelle = entree.planifier(jour_futur)
        self._log_futur.ajouter(nouvelle)
        self._entrees[nouvelle.identifiant] = nouvelle
        logger.info("Tache planifiee : %s le %s.", nouvelle.nom, jour_futur)
        return nouvelle

    def migrer_futur(self, annee: int, mois: int) -> int:
        """Fait passer les entrees du Future Log de ce mois dans le journal."""
        compteur = 0
        for entree in self._log_futur.entrees_du_mois(annee, mois):
            self._log_futur.supprimer(entree.identifiant)
            self.ajouter(entree)
            compteur += 1
        logger.info("Migration du Future Log %d/%d : %d tache(s).",
                    mois, annee, compteur)
        return compteur

    def sauvegarder(self, chemin: str) -> None:
        """Enregistre le journal dans un fichier JSON."""
        toutes = dict(self._entrees)
        for collection in self._collections.values():
            for entree in collection.entrees:
                toutes[entree.identifiant] = entree

        entrees = []
        for entree in toutes.values():
            donnees = {
                "type": type(entree).__name__,
                "identifiant": str(entree.identifiant),
                "date_creation": entree.date_creation.isoformat(),
                "nom": entree.nom,
                "description": entree.description,
                "date_log": entree.date_log.isoformat(),
                "signifiant": None,
            }
            if entree.signifiant is not None:
                donnees["signifiant"] = entree.signifiant.value
            if isinstance(entree, Tache):
                donnees["etat"] = entree.etat.value
            if isinstance(entree, Evenement):
                donnees["date_evenement"] = entree.date_evenement.isoformat()
                donnees["heure"] = None
                if entree.heure is not None:
                    donnees["heure"] = entree.heure.isoformat()
            entrees.append(donnees)

        log_futur = [
            str(entree.identifiant) for entree in self._log_futur.entrees
        ]
        collections = {
            nom: [str(entree.identifiant) for entree in collection.entrees]
            for nom, collection in self._collections.items()
        }
        contenu = {
            "nom": self.nom,
            "entrees": entrees,
            "log_futur": log_futur,
            "collections": collections,
            "entrees_journal": [str(ident) for ident in self._entrees],
        }
        with open(chemin, "w", encoding="utf-8") as fichier:
            json.dump(contenu, fichier, indent=2, ensure_ascii=False)


def _charger_journal(chemin: str) -> Journal:
    """Lit un fichier JSON et renvoie le journal."""
    with open(chemin, encoding="utf-8") as fichier:
        contenu = json.load(fichier)

    journal = Journal(contenu["nom"])
    log_futur = set(contenu.get("log_futur", []))
    entrees_journal = set(contenu.get(
        "entrees_journal",
        [donnees["identifiant"] for donnees in contenu["entrees"]],
    ))
    entrees_rechargees = {}

    for donnees in contenu["entrees"]:
        nom = donnees["nom"]
        description = donnees["description"]
        date_log = date.fromisoformat(donnees["date_log"])
        signifiant = None
        if donnees["signifiant"] is not None:
            signifiant = Signifiant(donnees["signifiant"])

        if donnees["type"] == "Tache":
            entree = Tache(nom, description, date_log, signifiant)
            entree._etat = EtatTache(donnees["etat"])
        elif donnees["type"] == "Evenement":
            date_evenement = date.fromisoformat(donnees["date_evenement"])
            heure = None
            if donnees["heure"] is not None:
                heure = time.fromisoformat(donnees["heure"])
            entree = Evenement(nom, date_evenement, description, date_log,
                               signifiant, heure)
        elif donnees["type"] == "Note":
            entree = Note(nom, description, date_log, signifiant)
        else:
            raise ValueError("Type d'entree inconnu.")

        # On remet l'identifiant et la date de creation d'origine.
        entree._identifiant = UUID(donnees["identifiant"])
        entree._date_creation = datetime.fromisoformat(
            donnees["date_creation"])
        identifiant = str(entree.identifiant)
        entrees_rechargees[identifiant] = entree
        if identifiant in log_futur:
            journal.log_futur.ajouter(entree)
            journal._entrees[entree.identifiant] = entree
            log_futur.remove(identifiant)
        elif identifiant in entrees_journal:
            journal.ajouter(entree)
    if log_futur:
        raise ValueError("Entree du Future Log introuvable.")
    if entrees_journal - entrees_rechargees.keys():
        raise ValueError("Entree du journal introuvable.")
    for nom, identifiants in contenu.get("collections", {}).items():
        collection = journal.creer_collection(nom)
        for identifiant in identifiants:
            collection.ajouter(entrees_rechargees[identifiant])
    return journal


def charger_journal(chemin: str) -> Journal:
    """Charge un journal et controle la validite du fichier."""
    try:
        return _charger_journal(chemin)
    except (OSError, ValueError, KeyError, TypeError,
            AttributeError, ErreurBulletJournal) as erreur:
        raise FichierInvalide(
            f"Fichier illisible : {erreur}"
        ) from erreur
