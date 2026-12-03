"""Tests pour la classe Note."""

from datetime import date
import pytest

from bujo.exceptions import NomVide
from bujo.modeles.note import Note


def test_creation_note():
    """Vérifie qu'une note garde ses infos et affiche le symbole '-'."""
    date_log = date(2026, 11, 26)
    note = Note(
        nom="Idée projet",
        description="Ajouter l'export JSON",
        date_log=date_log,
    )

    assert note.nom == "Idée projet"
    assert note.description == "Ajouter l'export JSON"
    assert note.date_log == date_log
    assert note.symbole() == "-"


def test_note_nom_vide():
    """Vérifie qu'une note sans nom ou avec juste des espaces lève NomVide."""
    for mauvais_nom in ["", "   ", "\t\n"]:
        with pytest.raises(NomVide):
            Note(nom=mauvais_nom)
