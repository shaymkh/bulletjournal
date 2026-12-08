"""Tests pour le Journal et la sauvegarde en JSON."""

from datetime import date, time, timedelta
from pathlib import Path
import pytest

from bujo.exceptions import EntreeIntrouvable, EtatInvalide
from bujo.journal import Journal
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.tache import EtatTache, Tache
from bujo.modeles.signifiant import Signifiant


def test_ajout_lecture_suppression():
    """Vérifie qu'on peut ajouter, récupérer puis supprimer une entrée."""
    journal = Journal(nom="Journal Perso")
    tache = Tache(nom="Préparer la démo", date_log=date(2026, 11, 26))

    uid = journal.ajouter(tache)
    assert len(journal) == 1
    assert journal.obtenir(uid) is tache

    # Une fois supprimée, l'entrée ne doit plus être trouvée
    journal.supprimer(uid)
    assert len(journal) == 0

    with pytest.raises(EntreeIntrouvable):
        journal.obtenir(uid)

    with pytest.raises(EntreeIntrouvable):
        journal.supprimer(uid)


def test_vues_et_filtres():
    """Vérifie les vues par jour, mois, futur et le filtre par type."""
    journal = Journal()
    t1 = Tache(nom="Tâche 1", date_log=date(2026, 11, 26))
    n1 = Note(nom="Note 1", date_log=date(2026, 11, 26))
    e1 = Evenement(
        nom="Événement futur",
        date_evenement=date(2026, 12, 10),
        heure=time(10, 0),
        date_log=date(2026, 12, 10),
    )

    journal.ajouter(t1)
    journal.ajouter(n1)
    journal.ajouter(e1)

    # Deux entrées le 26 novembre 2026, et une seule note au total
    assert len(journal.entrees_quotidiennes(date(2026, 11, 26))) == 2
    assert len(journal.entrees_mensuelles(2026, 11)) == 2
    assert len(journal.log_futur(depuis=date(2026, 11, 26))) == 1
    assert len(journal.lister(type_entree=Note)) == 1


def test_sauvegarde_et_chargement_json(tmp_path: Path):
    """Vérifie qu'un journal enregistré en JSON se recharge sans perte."""
    journal = Journal(nom="Bujo Test")

    tache = Tache(nom="Relire PR", date_log=date(2026, 11, 26))
    tache.terminer()

    evt = Evenement(
        nom="Réunion",
        date_evenement=date(2026, 11, 27),
        heure=time(15, 30),
        date_log=date(2026, 11, 26),
    )
    note = Note(
        nom="Rappel",
        description="Vérifier CI",
        date_log=date(2026, 11, 26),
    )

    for entree in [tache, evt, note]:
        journal.ajouter(entree)

    # tmp_path crée un dossier temporaire nettoyé automatiquement par pytest
    fichier = tmp_path / "journal.json"
    journal.sauvegarder(fichier)
    recharge = Journal.charger(fichier)

    assert recharge.nom == "Bujo Test"
    assert len(recharge) == 3
    assert recharge.obtenir(tache.identifiant).etat == EtatTache.TERMINEE
    assert recharge.obtenir(evt.identifiant).heure == time(15, 30)


def test_transitions_tache():
    """Vérifie un parcours d'états autorisé puis une transition interdite."""
    tache = Tache(nom="Planifier sprint", date_log=date(2026, 12, 1))
    prochain_jour = tache.date_log + timedelta(days=1)
    jour_futur = tache.date_log + timedelta(days=5)

    tache.planifier(jour_futur)
    assert tache.etat == EtatTache.PLANIFIEE

    autre_tache = Tache(nom="Relire spec", date_log=date(2026, 12, 1))
    autre_tache.migrer(prochain_jour)
    assert autre_tache.etat == EtatTache.MIGREE

    # On ne peut pas terminer directement après avoir migré selon cette règle
    with pytest.raises(EtatInvalide):
        autre_tache.terminer()


def test_signifiant_conserve_apres_sauvegarde(tmp_path):
    """Le signifiant doit survivre a une sauvegarde et un rechargement."""
    journal = Journal()
    tache = Tache(
        "Rendre le projet",
        date_log=date(2026, 12, 10),
        signifiant=Signifiant.PRIORITE,
    )
    simple = Tache("Sans signifiant", date_log=date(2026, 12, 10))
    journal.ajouter(tache)
    journal.ajouter(simple)

    fichier = tmp_path / "journal.json"
    journal.sauvegarder(fichier)
    recharge = Journal.charger(fichier)

    assert recharge.obtenir(tache.identifiant).signifiant == (
        Signifiant.PRIORITE
    )
    assert recharge.obtenir(simple.identifiant).signifiant is None


def test_terminer_tache_sur_une_note_leve_erreur():
    """Terminer une note doit lever une erreur."""
    journal = Journal()
    note = Note(nom="Idee")
    journal.ajouter(note)
    with pytest.raises(TypeError):
        journal.terminer_tache(note.identifiant)


def test_terminer_tache_sur_un_evenement_leve_erreur():
    """Terminer un evenement doit lever une erreur."""
    journal = Journal()
    evenement = Evenement(
        nom="Rendez-vous", date_evenement=date(2026, 12, 10)
    )
    journal.ajouter(evenement)
    with pytest.raises(TypeError):
        journal.terminer_tache(evenement.identifiant)
