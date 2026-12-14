"""Tests pour Collection, les methodes de collection et l'index du Journal."""

from datetime import date

import pytest

from bujo.exceptions import (
    CollectionExistante,
    CollectionIntrouvable,
    NomVide,
)
from bujo.journal.collection import Collection
from bujo.journal.journal import Journal
from bujo.modeles.note import Note
from bujo.modeles.tache import Tache


def test_collection_nom_valide_et_proprietes() -> None:
    """Verifie la creation d'une collection, titre() et contient_date()."""
    col = Collection("Lectures")
    assert col.nom == "Lectures"
    assert col.titre() == "Lectures"
    assert col.contient_date(date(2026, 12, 13)) is True
    assert col.entrees == []


@pytest.mark.parametrize("nom_invalide", ["", "   ", "\t\n"])
def test_collection_nom_vide_leve_erreur(nom_invalide: str) -> None:
    """Un nom vide ou compose d'espaces leve NomVide."""
    with pytest.raises(NomVide):
        Collection(nom_invalide)


def test_collection_reutilise_methodes_log() -> None:
    """Verifie ajouter, trouver, supprimer taches_en_cours sur Collection."""
    col = Collection("Courses")
    tache = Tache("Acheter du pain", date_log=date(2026, 12, 13))
    note = Note("Idee cadeau", date_log=date(2026, 12, 13))

    col.ajouter(tache)
    col.ajouter(note)

    assert len(col.entrees) == 2
    assert col.trouver(tache.identifiant) == tache
    assert col.taches_en_cours() == [tache]

    col.supprimer(note.identifiant)
    assert len(col.entrees) == 1


def test_journal_creer_et_recuperer_collection() -> None:
    """Verifie creer_collection et collection sur Journal."""
    journal = Journal("Mon BuJo")
    cree = journal.creer_collection("Idees de projet")
    recuperee = journal.collection("Idees de projet")

    assert cree is recuperee
    assert isinstance(recuperee, Collection)


def test_journal_collection_doublon_et_inexistante() -> None:
    """Verifie CollectionExistante et CollectionIntrouvable."""
    journal = Journal()
    journal.creer_collection("Lectures")

    with pytest.raises(CollectionExistante):
        journal.creer_collection("Lectures")

    with pytest.raises(CollectionIntrouvable):
        journal.collection("Inconnue")


def test_journal_index_ordre_chronologique_et_alphabetique() -> None:
    """Verifie le tri des logs mensuels, quotidiens et des collections."""
    journal = Journal()
    journal.ajouter(Tache("Tache dec", date_log=date(2026, 12, 3)))
    journal.ajouter(Tache("Tache nov", date_log=date(2026, 11, 26)))

    journal.creer_collection("Lectures")
    journal.creer_collection("Idees de projet")

    texte_index = journal.index()
    lignes = texte_index.splitlines()

    assert lignes[0] == "Index"
    assert lignes[1] == "Future Log : 0 entrée(s)"
    assert lignes[2] == "Logs mensuels :"
    assert lignes.index("novembre 2026") < lignes.index("decembre 2026")
    assert lignes.index("jeudi 26 novembre 2026") < lignes.index(
        "jeudi 3 decembre 2026"
    )
    assert lignes.index("Idees de projet") < lignes.index("Lectures")
