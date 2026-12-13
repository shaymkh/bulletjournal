"""Tests de la sauvegarde JSON."""

import json
from datetime import date

import pytest

from bujo.exceptions import FichierInvalide
from bujo.journal.journal import Journal, charger_journal
from bujo.modeles.note import Note
from bujo.modeles.tache import Tache


def test_fichier_inexistant(tmp_path):
    """Verifie le chargement d'un fichier inexistant."""
    fichier = tmp_path / "inexistant.json"

    with pytest.raises(FichierInvalide):
        charger_journal(fichier)


def test_json_invalide(tmp_path):
    """Verifie le chargement d'un JSON invalide."""
    fichier = tmp_path / "journal.json"
    fichier.write_text("JSON invalide", encoding="utf-8")

    with pytest.raises(FichierInvalide):
        charger_journal(fichier)


def test_cle_manquante(tmp_path):
    """Verifie la detection d'une cle manquante."""
    fichier = tmp_path / "journal.json"
    fichier.write_text("{}", encoding="utf-8")

    with pytest.raises(FichierInvalide):
        charger_journal(fichier)


def test_type_inconnu(tmp_path):
    """Verifie la detection d'un type inconnu."""
    journal = Journal()
    journal.ajouter(Note("Rappel"))
    fichier = tmp_path / "journal.json"
    journal.sauvegarder(fichier)

    contenu = json.loads(fichier.read_text(encoding="utf-8"))
    contenu["entrees"][0]["type"] = "Inconnu"
    fichier.write_text(json.dumps(contenu), encoding="utf-8")

    with pytest.raises(FichierInvalide):
        charger_journal(fichier)


def test_date_invalide(tmp_path):
    """Verifie la detection d'une date invalide."""
    journal = Journal()
    journal.ajouter(Note("Rappel"))
    fichier = tmp_path / "journal.json"
    journal.sauvegarder(fichier)

    contenu = json.loads(fichier.read_text(encoding="utf-8"))
    contenu["entrees"][0]["date_log"] = "date invalide"
    fichier.write_text(json.dumps(contenu), encoding="utf-8")

    with pytest.raises(FichierInvalide):
        charger_journal(fichier)


def test_sauvegarde_complete(tmp_path):
    """Verifie la sauvegarde et le rechargement du journal."""
    journal = Journal()
    tache = Tache("Reviser", date_log=date(2026, 12, 13))
    journal.ajouter(tache)

    future = journal.planifier_tache(
        tache.identifiant, date(2027, 1, 15)
    )

    collection = journal.creer_collection("Lectures")
    note = Note("Lire un livre")
    collection.ajouter(note)

    fichier = tmp_path / "journal.json"
    journal.sauvegarder(fichier)
    recharge = charger_journal(fichier)

    assert len(recharge.log_futur.entrees) == 1
    assert recharge.log_futur.entrees[0].identifiant == future.identifiant
    assert recharge.entrees_quotidiennes(date(2027, 1, 15)) == []
    assert len(recharge.collection("Lectures").entrees) == 1
    assert recharge.collection("Lectures").entrees[0].nom == note.nom
    assert recharge.trouver(tache.identifiant).nom == "Reviser"
