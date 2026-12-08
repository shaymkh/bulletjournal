"""Tests pour Entree et Tache."""

from datetime import date, datetime
from uuid import UUID
import pytest

from bujo.modeles.entree import Entree
from bujo.exceptions import EtatInvalide
from bujo.modeles.tache import EtatTache, Tache


def test_entree_non_instanciable():
    """Vérifie qu'on ne peut pas créer une Entree directement."""
    with pytest.raises(TypeError):
        Entree("Entrée abstraite")  # type: ignore[abstract]


def test_creation_tache():
    """Vérifie les valeurs par défaut d'une nouvelle tâche."""
    tache = Tache("Acheter du pain", description="Boulangerie du coin")

    assert isinstance(tache.identifiant, UUID)
    assert tache.nom == "Acheter du pain"
    assert tache.description == "Boulangerie du coin"
    assert isinstance(tache.date_creation, datetime)
    assert tache.date_log == date.today()
    assert tache.etat == EtatTache.A_FAIRE


def test_identifiants_uniques():
    """Vérifie que deux tâches avec le même nom ont deux ID différents."""
    tache_1 = Tache("Faire les courses")
    tache_2 = Tache("Faire les courses")
    assert tache_1.identifiant != tache_2.identifiant


def test_tache_nom_vide():
    """Vérifie qu'un nom vide ou d'espaces lève ValueError."""
    for mauvais_nom in ["", "   ", "\t\n"]:
        with pytest.raises(ValueError):
            Tache(mauvais_nom)


def test_terminer_et_abandonner_tache():
    """Vérifie qu'une tâche à faire peut passer à terminée ou abandonnée."""
    tache_a_terminer = Tache("Lire le chapitre 1")
    tache_a_terminer.terminer()
    assert tache_a_terminer.etat == EtatTache.TERMINEE

    tache_a_abandonner = Tache("Ancienne tâche")
    tache_a_abandonner.abandonner()
    assert tache_a_abandonner.etat == EtatTache.ABANDONNEE


def test_transitions_interdites_apres_fin():
    """Vérifie qu'on ne peut plus changer d'état qd terminée ou abandonnée."""
    tache_abandonnee = Tache("Courses")
    tache_abandonnee.abandonner()
    with pytest.raises(ValueError):
        tache_abandonnee.terminer()

    tache_terminee = Tache("Rapport")
    tache_terminee.terminer()
    with pytest.raises(ValueError):
        tache_terminee.abandonner()


def test_symboles_tache():
    """Vérifie le symbole affiché selon l'état de la tâche."""
    tache = Tache("Vérifier les mails")
    assert tache.symbole() == "•"

    tache.terminer()
    assert tache.symbole() == "×"

    autre = Tache("Tâche abandonnée")
    autre.abandonner()
    assert autre.symbole() == "~"


JOUR = date(2026, 12, 1)
LENDEMAIN = date(2026, 12, 2)


def _tache_a_l_etat(etat):
    """Cree une tache amenee dans l'etat demande."""
    tache = Tache("Faire les courses", date_log=JOUR)
    if etat == EtatTache.TERMINEE:
        tache.terminer()
    elif etat == EtatTache.ABANDONNEE:
        tache.abandonner()
    elif etat == EtatTache.MIGREE:
        tache.migrer(LENDEMAIN)
    elif etat == EtatTache.PLANIFIEE:
        tache.planifier(LENDEMAIN)
    return tache


ETATS_FINAUX = [
    EtatTache.TERMINEE,
    EtatTache.ABANDONNEE,
    EtatTache.MIGREE,
    EtatTache.PLANIFIEE,
]


@pytest.mark.parametrize("etat", ETATS_FINAUX)
@pytest.mark.parametrize(
    "action",
    [
        lambda t: t.terminer(),
        lambda t: t.abandonner(),
        lambda t: t.migrer(date(2026, 12, 5)),
        lambda t: t.planifier(date(2026, 12, 5)),
    ],
    ids=["terminer", "abandonner", "migrer", "planifier"],
)
def test_aucune_transition_depuis_un_etat_final(etat, action):
    """Aucune action n'est possible depuis un etat final."""
    tache = _tache_a_l_etat(etat)
    with pytest.raises(EtatInvalide):
        action(tache)
    assert tache.etat == etat


def test_terminer_tache_a_faire():
    """Une tache a faire peut etre terminee."""
    tache = _tache_a_l_etat(EtatTache.A_FAIRE)
    tache.terminer()
    assert tache.etat == EtatTache.TERMINEE
