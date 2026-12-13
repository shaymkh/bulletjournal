"""Tests du Journal et de la sauvegarde JSON."""

from datetime import date, time

import pytest

from bujo.exceptions import EntreeIntrouvable
from bujo.journal.journal import Journal, charger_journal
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.signifiant import Signifiant
from bujo.modeles.tache import EtatTache, Tache


def test_ajouter_trouver_supprimer():
    """On peut ajouter, retrouver puis supprimer une entree."""
    journal = Journal("Journal perso")
    tache = Tache("Preparer la demo", date_log=date(2026, 11, 26))

    identifiant = journal.ajouter(tache)
    assert len(journal) == 1
    assert journal.trouver(identifiant) is tache

    journal.supprimer(identifiant)
    assert len(journal) == 0
    with pytest.raises(EntreeIntrouvable):
        journal.trouver(identifiant)
    with pytest.raises(EntreeIntrouvable):
        journal.supprimer(identifiant)


def test_entrees_par_jour_mois_et_type():
    """On retrouve les entrees par jour, par mois, par date et par type."""
    journal = Journal()
    journal.ajouter(Tache("Tache 1", date_log=date(2026, 11, 26)))
    journal.ajouter(Note("Note 1", date_log=date(2026, 11, 26)))
    journal.ajouter(Evenement("Evenement futur", date(2026, 12, 10),
                              date_log=date(2026, 12, 10)))

    assert len(journal.entrees_quotidiennes(date(2026, 11, 26))) == 2
    assert len(journal.entrees_mensuelles(2026, 11)) == 2
    assert len(journal.log_futur(date(2026, 11, 26))) == 1
    assert len(journal.lister(Note)) == 1
    assert len(journal.lister()) == 3


def test_taches_en_cours():
    """Seules les taches a faire sont en cours."""
    journal = Journal()
    active = Tache("Active", date_log=date(2026, 12, 3))
    finie = Tache("Finie", date_log=date(2026, 12, 3))
    finie.terminer()
    journal.ajouter(active)
    journal.ajouter(finie)
    journal.ajouter(Note("Note", date_log=date(2026, 12, 3)))
    assert journal.taches_en_cours() == [active]


def test_terminer_tache():
    """terminer_tache termine la tache demandee."""
    journal = Journal()
    tache = Tache("Relire", date_log=date(2026, 12, 3))
    journal.ajouter(tache)
    journal.terminer_tache(tache.identifiant)
    assert tache.etat == EtatTache.TERMINEE


def test_terminer_tache_sur_une_note():
    """Terminer une note leve une erreur."""
    journal = Journal()
    note = Note("Idee")
    journal.ajouter(note)
    with pytest.raises(TypeError):
        journal.terminer_tache(note.identifiant)


def test_terminer_tache_sur_un_evenement():
    """Terminer un evenement leve une erreur."""
    journal = Journal()
    evenement = Evenement("Rendez-vous", date(2026, 12, 10))
    journal.ajouter(evenement)
    with pytest.raises(TypeError):
        journal.terminer_tache(evenement.identifiant)


def test_migrer_jour():
    """Seules les taches a faire sont migrees vers le nouveau jour."""
    journal = Journal()
    t1 = Tache("T1", date_log=date(2026, 12, 2))
    t2 = Tache("T2", date_log=date(2026, 12, 2))
    t2.terminer()
    journal.ajouter(t1)
    journal.ajouter(t2)

    assert journal.migrer_jour(date(2026, 12, 2), date(2026, 12, 4)) == 1
    assert t1.etat == EtatTache.MIGREE
    assert len(journal.entrees_quotidiennes(date(2026, 12, 4))) == 1


def test_migrer_mois_decembre_vers_janvier():
    """Les taches de decembre vont au 1er janvier de l'annee suivante."""
    journal = Journal()
    journal.ajouter(Tache("Reviser", date_log=date(2026, 12, 20)))

    assert journal.migrer_mois(2026, 12) == 1
    assert len(journal.entrees_quotidiennes(date(2027, 1, 1))) == 1


def test_sauvegarde_et_chargement(tmp_path):
    """Un journal sauvegarde se recharge sans perte."""
    journal = Journal("Bujo test")
    tache = Tache("Relire PR", date_log=date(2026, 11, 26),
                  signifiant=Signifiant.PRIORITE)
    tache.terminer()
    evenement = Evenement("Reunion", date(2026, 11, 27),
                          date_log=date(2026, 11, 26), heure=time(15, 30))
    note = Note("Rappel", "Verifier la CI", date(2026, 11, 26))
    journal.ajouter(tache)
    journal.ajouter(evenement)
    journal.ajouter(note)

    fichier = str(tmp_path / "journal.json")
    journal.sauvegarder(fichier)
    recharge = charger_journal(fichier)

    assert recharge.nom == "Bujo test"
    assert len(recharge) == 3
    assert recharge.trouver(tache.identifiant).etat == EtatTache.TERMINEE
    assert recharge.trouver(tache.identifiant).signifiant == (
        Signifiant.PRIORITE)
    assert recharge.trouver(evenement.identifiant).heure == time(15, 30)
    assert recharge.trouver(note.identifiant).signifiant is None
