"""Tests de la classe Note."""

from datetime import date

import pytest

from bujo.exceptions import NomVide
from bujo.modeles.note import Note
from bujo.modeles.signifiant import Signifiant


def test_creation_note():
    """Une note garde son nom, sa description et sa date."""
    note = Note("Idee projet", "Ajouter l'export JSON", date(2026, 11, 26))
    assert note.nom == "Idee projet"
    assert note.description == "Ajouter l'export JSON"
    assert note.date_log == date(2026, 11, 26)
    assert note.symbole() == "-"


def test_note_nom_vide():
    """Une note sans nom leve NomVide."""
    with pytest.raises(NomVide):
        Note("")
    with pytest.raises(NomVide):
        Note("   ")


def test_affichage_note_avec_signifiant():
    """Le signifiant s'affiche avant le symbole."""
    note = Note("Faire un site web", signifiant=Signifiant.IDEE)
    assert str(note) == "! - Faire un site web"
