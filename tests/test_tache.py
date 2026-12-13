"""Tests de Entree et de Tache."""

from datetime import date

import pytest

from bujo.exceptions import DateInvalide, EtatInvalide, NomVide
from bujo.modeles.entree import Entree
from bujo.modeles.signifiant import Signifiant
from bujo.modeles.tache import EtatTache, Tache


def test_entree_est_abstraite():
    """On ne peut pas creer une Entree directement."""
    with pytest.raises(TypeError):
        Entree("Entree abstraite")


def test_creation_tache():
    """Une nouvelle tache est a faire, dans le log du jour."""
    tache = Tache("Acheter du pain", "Boulangerie du coin")
    assert tache.nom == "Acheter du pain"
    assert tache.description == "Boulangerie du coin"
    assert tache.date_log == date.today()
    assert tache.etat == EtatTache.A_FAIRE


def test_identifiants_differents():
    """Deux taches avec le meme nom ont des identifiants differents."""
    tache1 = Tache("Faire les courses")
    tache2 = Tache("Faire les courses")
    assert tache1.identifiant != tache2.identifiant


def test_nom_vide():
    """Un nom vide ou avec seulement des espaces leve NomVide."""
    with pytest.raises(NomVide):
        Tache("")
    with pytest.raises(NomVide):
        Tache("   ")


def test_terminer():
    """Une tache a faire peut etre terminee."""
    tache = Tache("Lire le chapitre 1")
    tache.terminer()
    assert tache.etat == EtatTache.TERMINEE
    assert tache.symbole() == "×"


def test_abandonner():
    """Une tache a faire peut etre abandonnee."""
    tache = Tache("Ancienne tache")
    tache.abandonner()
    assert tache.etat == EtatTache.ABANDONNEE
    assert tache.symbole() == "~"


def test_terminer_tache_abandonnee():
    """On ne peut pas terminer une tache abandonnee."""
    tache = Tache("Courses")
    tache.abandonner()
    with pytest.raises(EtatInvalide):
        tache.terminer()


def test_abandonner_tache_terminee():
    """On ne peut pas abandonner une tache terminee."""
    tache = Tache("Rapport")
    tache.terminer()
    with pytest.raises(EtatInvalide):
        tache.abandonner()


def test_rien_possible_apres_migration():
    """Une tache migree ne peut plus changer d'etat."""
    tache = Tache("Courses", date_log=date(2026, 12, 1))
    tache.migrer(date(2026, 12, 2))
    with pytest.raises(EtatInvalide):
        tache.terminer()
    with pytest.raises(EtatInvalide):
        tache.abandonner()
    with pytest.raises(EtatInvalide):
        tache.migrer(date(2026, 12, 5))
    with pytest.raises(EtatInvalide):
        tache.planifier(date(2026, 12, 5))


def test_rien_possible_apres_planification():
    """Une tache planifiee ne peut plus changer d'etat."""
    tache = Tache("Courses", date_log=date(2026, 12, 1))
    tache.planifier(date(2026, 12, 20))
    with pytest.raises(EtatInvalide):
        tache.terminer()
    with pytest.raises(EtatInvalide):
        tache.abandonner()


def test_migrer():
    """La migration renvoie une nouvelle tache a faire a la nouvelle date."""
    tache = Tache("Rediger le rapport", "Partie methode",
                  date(2026, 12, 1), Signifiant.PRIORITE)
    nouvelle = tache.migrer(date(2026, 12, 3))

    assert tache.etat == EtatTache.MIGREE
    assert tache.symbole() == ">"
    assert nouvelle.etat == EtatTache.A_FAIRE
    assert nouvelle.date_log == date(2026, 12, 3)
    assert nouvelle.nom == tache.nom
    assert nouvelle.signifiant == Signifiant.PRIORITE
    assert nouvelle.identifiant != tache.identifiant


def test_migrer_date_passee():
    """Migrer vers le meme jour ou un jour passe leve DateInvalide."""
    tache = Tache("Tache", date_log=date(2026, 12, 5))
    with pytest.raises(DateInvalide):
        tache.migrer(date(2026, 12, 5))
    with pytest.raises(DateInvalide):
        tache.migrer(date(2026, 12, 1))
    assert tache.etat == EtatTache.A_FAIRE


def test_migrer_tache_terminee():
    """On ne peut pas migrer une tache terminee."""
    tache = Tache("Tache finie", date_log=date(2026, 12, 1))
    tache.terminer()
    with pytest.raises(EtatInvalide):
        tache.migrer(date(2026, 12, 4))


def test_planifier():
    """La planification renvoie une nouvelle tache a la date future."""
    tache = Tache("Preparer soutenance", date_log=date(2026, 12, 1))
    nouvelle = tache.planifier(date(2026, 12, 15))

    assert tache.etat == EtatTache.PLANIFIEE
    assert tache.symbole() == "<"
    assert nouvelle.etat == EtatTache.A_FAIRE
    assert nouvelle.date_log == date(2026, 12, 15)


def test_affichage_avec_signifiant():
    """Le signifiant s'affiche avant le symbole."""
    tache = Tache("Envoyer TP", signifiant=Signifiant.PRIORITE)
    assert str(tache) == "* • Envoyer TP"


def test_migrer_avec_une_date_en_texte():
    """Une date en texte leve DateInvalide."""
    tache = Tache("Tache", date_log=date(2026, 12, 1))
    with pytest.raises(DateInvalide):
        tache.migrer("2026-12-05")
    with pytest.raises(DateInvalide):
        tache.planifier("2026-12-20")
