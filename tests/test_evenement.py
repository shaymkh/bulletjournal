"""Tests de la classe Evenement."""

from datetime import date, time

import pytest

from bujo.exceptions import DateInvalide, NomVide
from bujo.modeles.evenement import Evenement


def test_evenement_sans_heure():
    """Un evenement peut ne pas avoir d'heure."""
    evenement = Evenement("Reunion equipe", date(2026, 12, 1))
    assert evenement.nom == "Reunion equipe"
    assert evenement.heure is None
    assert evenement.symbole() == "o"


def test_evenement_avec_heure():
    """L'heure de l'evenement est bien enregistree."""
    evenement = Evenement("Dentiste", date(2026, 12, 1), heure=time(14, 30))
    assert evenement.heure == time(14, 30)
    assert evenement.date_evenement == date(2026, 12, 1)


def test_evenement_nom_vide():
    """Un evenement sans nom leve NomVide."""
    with pytest.raises(NomVide):
        Evenement("", date(2026, 12, 1))


def test_evenement_date_invalide():
    """Une date en texte leve DateInvalide."""
    with pytest.raises(DateInvalide):
        Evenement("Atelier", "2026-12-01")


def test_evenement_heure_invalide():
    """Une heure en texte leve DateInvalide."""
    with pytest.raises(DateInvalide):
        Evenement("Atelier", date(2026, 12, 1), heure="10:00")
