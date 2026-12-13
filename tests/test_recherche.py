
"""Tests de la recherche d'entrees."""

from datetime import date

from bujo.journal.journal import Journal
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.signifiant import Signifiant
from bujo.modeles.tache import Tache


def creer_journal():
    """Cree un petit journal pour les tests."""
    journal = Journal()
    journal.tache = Tache("Envoyer TP", "Rendu Python",
                          date(2026, 12, 3), Signifiant.PRIORITE)
    journal.note = Note("Idee site", "Faire un SITE web",
                        date(2026, 12, 5), Signifiant.IDEE)
    journal.evenement = Evenement("Examen", date(2026, 12, 18),
                                  date_log=date(2026, 12, 18))
    journal.ajouter(journal.tache)
    journal.ajouter(journal.note)
    journal.ajouter(journal.evenement)
    return journal


def test_rechercher_sans_critere():
    """Sans argument, on obtient toutes les entrees."""
    assert len(creer_journal().rechercher()) == 3


def test_rechercher_par_type():
    """Le critere type_entree garde un seul type."""
    journal = creer_journal()
    assert journal.rechercher(type_entree=Tache) == [journal.tache]


def test_rechercher_par_signifiant():
    """Le critere signifiant garde les entrees marquees."""
    journal = creer_journal()
    assert journal.rechercher(signifiant=Signifiant.IDEE) == [journal.note]


def test_rechercher_par_periode():
    """Les bornes de la periode sont incluses."""
    journal = creer_journal()
    resultat = journal.rechercher(debut=date(2026, 12, 3),
                                  fin=date(2026, 12, 5))
    assert resultat == [journal.tache, journal.note]


def test_rechercher_debut_seul():
    """On peut donner seulement debut."""
    journal = creer_journal()
    resultat = journal.rechercher(debut=date(2026, 12, 6))
    assert resultat == [journal.evenement]


def test_rechercher_mot_cle():
    """Le mot-cle est cherche dans le nom et la description."""
    journal = creer_journal()
    assert journal.rechercher(mot_cle="python") == [journal.tache]
    assert journal.rechercher(mot_cle="site") == [journal.note]
    assert journal.rechercher(mot_cle="examen") == [journal.evenement]


def test_rechercher_criteres_cumules():
    """Les criteres se cumulent."""
    journal = creer_journal()
    resultat = journal.rechercher(type_entree=Tache,
                                  signifiant=Signifiant.PRIORITE)
    assert resultat == [journal.tache]
    assert journal.rechercher(type_entree=Note,
                              signifiant=Signifiant.PRIORITE) == []


def test_rechercher_rien_trouve():
    """Un mot-cle absent donne une liste vide."""
    assert creer_journal().rechercher(mot_cle="zzz") == []


def test_rechercher_dans_le_future_log():
    """La recherche porte aussi sur le Future Log."""
    journal = creer_journal()
    nouvelle = journal.planifier_tache(journal.tache.identifiant,
                                       date(2027, 2, 5))
    assert nouvelle in journal.rechercher(debut=date(2027, 1, 1))


def test_rechercher_dans_collection():
    """La recherche porte aussi sur les collections."""
    journal = Journal()
    collection = journal.creer_collection("Lectures")
    note = Note("Lire un livre")
    collection.ajouter(note)

    assert journal.rechercher(mot_cle="livre") == [note]
