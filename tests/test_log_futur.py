
"""Tests du Future Log."""

from datetime import date

import pytest

from bujo.exceptions import DateInvalide, EntreeIntrouvable, EtatInvalide
from bujo.journal.journal import Journal
from bujo.journal.log_futur import LogFutur
from bujo.modeles.note import Note
from bujo.modeles.tache import EtatTache, Tache


def test_log_futur_accepte_toute_date():
    """Le Future Log contient n'importe quelle date et a son titre."""
    log = LogFutur()
    assert log.titre() == "Future Log"
    assert log.contient_date(date(2030, 5, 1))
    assert log.contient_date(date(2020, 1, 1))


def test_entrees_du_mois():
    """entrees_du_mois ne renvoie que les entrees du mois demande."""
    log = LogFutur()
    janvier = Tache("Janvier", date_log=date(2027, 1, 10))
    fevrier = Tache("Fevrier", date_log=date(2027, 2, 3))
    autre_annee = Tache("2028", date_log=date(2028, 1, 10))
    for tache in (janvier, fevrier, autre_annee):
        log.ajouter(tache)
    assert log.entrees_du_mois(2027, 1) == [janvier]
    assert log.entrees_du_mois(2027, 3) == []


def test_journal_a_un_log_futur():
    """Le journal cree son Future Log, vide au depart."""
    journal = Journal()
    assert isinstance(journal.log_futur, LogFutur)
    assert journal.log_futur.entrees == []


def test_planifier_tache():
    """La nouvelle tache va dans le Future Log, pas dans un log quotidien."""
    journal = Journal()
    tache = Tache("Passeport", date_log=date(2026, 12, 3))
    journal.ajouter(tache)

    nouvelle = journal.planifier_tache(tache.identifiant, date(2027, 2, 5))

    assert tache.etat == EtatTache.PLANIFIEE
    assert nouvelle.etat == EtatTache.A_FAIRE
    assert journal.log_futur.entrees == [nouvelle]
    assert journal.trouver(nouvelle.identifiant) is nouvelle
    assert journal.entrees_quotidiennes(date(2027, 2, 5)) == []
    assert journal.entrees_mensuelles(2027, 2) == []


def test_planifier_tache_date_invalide():
    """On ne peut pas planifier vers une date passee."""
    journal = Journal()
    tache = Tache("Passeport", date_log=date(2026, 12, 3))
    journal.ajouter(tache)
    with pytest.raises(DateInvalide):
        journal.planifier_tache(tache.identifiant, date(2026, 12, 1))
    assert tache.etat == EtatTache.A_FAIRE


def test_planifier_tache_deja_terminee():
    """Une tache terminee ne peut pas etre planifiee."""
    journal = Journal()
    tache = Tache("Fini", date_log=date(2026, 12, 3))
    tache.terminer()
    journal.ajouter(tache)
    with pytest.raises(EtatInvalide):
        journal.planifier_tache(tache.identifiant, date(2027, 1, 5))


def test_planifier_une_note():
    """Planifier une note leve TypeError."""
    journal = Journal()
    note = Note("Idee", date_log=date(2026, 12, 3))
    journal.ajouter(note)
    with pytest.raises(TypeError):
        journal.planifier_tache(note.identifiant, date(2027, 1, 5))


def test_planifier_identifiant_inconnu():
    """Un identifiant inconnu leve EntreeIntrouvable."""
    journal = Journal()
    tache = Tache("Hors journal", date_log=date(2026, 12, 3))
    with pytest.raises(EntreeIntrouvable):
        journal.planifier_tache(tache.identifiant, date(2027, 1, 5))


def test_migrer_futur():
    """Les taches du mois quittent le Future Log et entrent dans les logs."""
    journal = Journal()
    t1 = Tache("Passeport", date_log=date(2026, 12, 3))
    t2 = Tache("Impots", date_log=date(2026, 12, 3))
    journal.ajouter(t1)
    journal.ajouter(t2)
    janvier = journal.planifier_tache(t1.identifiant, date(2027, 1, 12))
    fevrier = journal.planifier_tache(t2.identifiant, date(2027, 2, 5))

    assert journal.migrer_futur(2027, 1) == 1

    assert journal.log_futur.entrees == [fevrier]
    assert journal.entrees_quotidiennes(date(2027, 1, 12)) == [janvier]
    assert journal.entrees_mensuelles(2027, 1) == [janvier]
    assert len(journal) == 4


def test_migrer_futur_mois_vide():
    """Un mois sans tache planifiee renvoie 0."""
    assert Journal().migrer_futur(2027, 5) == 0
