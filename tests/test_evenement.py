"""Tests pour la classe Evenement."""

from datetime import date, time
import pytest

from bujo.exceptions import DateInvalide, NomVide
from bujo.modeles.evenement import Evenement


def test_creation_evenement():
    """Vérifie qu'un événement se crée bien avec ou sans heure."""
    # Cas sans heure : l'heure reste à None et le symbole est "o"
    evt = Evenement(
        nom="Réunion équipe",
        date_evenement=date(2026, 12, 1),
        description="Point hebdo",
    )
    assert evt.nom == "Réunion équipe"
    assert evt.heure is None
    assert evt.symbole() == "o"

    # Cas avec heure : on vérifie que l'heure est bien enregistrée
    evt_avec_heure = Evenement(
        nom="Dentiste",
        date_evenement=date(2026, 12, 1),
        heure=time(14, 30),
    )
    assert evt_avec_heure.heure == time(14, 30)


def test_evenement_nom_vide():
    """Vérifie qu'un nom vide ou fait uniquement d'espaces est refusé."""
    for mauvais_nom in ["", "   ", "\t\n"]:
        with pytest.raises(NomVide):
            Evenement(nom=mauvais_nom, date_evenement=date(2026, 12, 1))


def test_evenement_date_ou_heure_invalide():
    """Vérifie qu'une mauvaise date ou une mauvaise heure lève DateInvalide."""
    # On passe du texte au lieu d'un objet date
    with pytest.raises(DateInvalide):
        Evenement(
            nom="Atelier",
            date_evenement="2026-12-01")  # type: ignore[arg-type]

    # On passe du texte au lieu d'un objet time
    with pytest.raises(DateInvalide):
        Evenement(
            nom="Atelier",
            date_evenement=date(2026, 12, 1),
            heure="10:00",  # type: ignore[arg-type]
        )
