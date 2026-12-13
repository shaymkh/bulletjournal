"""Tests des logs, de l'affichage et de la journalisation."""

import logging
from datetime import date, time

import pytest

from bujo.affichage import formater_log_mensuel, formater_log_quotidien
from bujo.exceptions import DateInvalide, EntreeIntrouvable
from bujo.journal.log import Log
from bujo.journal.log_mensuel import LogMensuel
from bujo.journal.log_quotidien import LogQuotidien
from bujo.journalisation import configurer_journalisation
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.signifiant import Signifiant
from bujo.modeles.tache import Tache


def test_log_est_abstrait():
    """On ne peut pas creer un Log directement."""
    with pytest.raises(TypeError):
        Log()


def test_log_quotidien_titre():
    """Le titre du log quotidien est en francais."""
    log = LogQuotidien(date(2026, 12, 3))
    assert log.jour == date(2026, 12, 3)
    assert log.titre() == "jeudi 3 decembre 2026"
    assert log.contient_date(date(2026, 12, 3))
    assert not log.contient_date(date(2026, 12, 4))


def test_log_quotidien_date_invalide():
    """Une date en texte leve DateInvalide."""
    with pytest.raises(DateInvalide):
        LogQuotidien("2026-12-03")


def test_ajouter_entree_d_un_autre_jour():
    """On ne peut pas ajouter une entree d'un autre jour."""
    log = LogQuotidien(date(2026, 12, 3))
    with pytest.raises(DateInvalide):
        log.ajouter(Note("Note decalee", date_log=date(2026, 12, 4)))


def test_trouver_et_supprimer():
    """On retrouve puis on supprime une entree du log."""
    log = LogQuotidien(date(2026, 12, 3))
    tache = Tache("Verifier notes", date_log=date(2026, 12, 3))
    log.ajouter(tache)
    assert log.trouver(tache.identifiant) is tache

    log.supprimer(tache.identifiant)
    assert log.entrees == []
    with pytest.raises(EntreeIntrouvable):
        log.supprimer(tache.identifiant)


def test_entrees_renvoie_une_copie():
    """Modifier la liste renvoyee ne change pas le log."""
    log = LogQuotidien(date(2026, 12, 3))
    log.ajouter(Note("Note", date_log=date(2026, 12, 3)))
    copie = log.entrees
    copie.clear()
    assert len(log.entrees) == 1


def test_log_taches_en_cours():
    """taches_en_cours ne renvoie que les taches a faire."""
    log = LogQuotidien(date(2026, 12, 3))
    active = Tache("Active", date_log=date(2026, 12, 3))
    finie = Tache("Finie", date_log=date(2026, 12, 3))
    finie.terminer()
    log.ajouter(active)
    log.ajouter(finie)
    log.ajouter(Note("Note", date_log=date(2026, 12, 3)))
    assert log.taches_en_cours() == [active]


def test_log_mensuel():
    """Titre, dates du mois et mois suivant."""
    log = LogMensuel(2026, 12)
    assert log.titre() == "decembre 2026"
    assert log.contient_date(date(2026, 12, 31))
    assert not log.contient_date(date(2027, 1, 1))
    assert log.mois_suivant() == (2027, 1)
    assert LogMensuel(2026, 3).mois_suivant() == (2026, 4)


def test_log_mensuel_mois_invalide():
    """Un mois hors de 1..12 leve DateInvalide."""
    with pytest.raises(DateInvalide):
        LogMensuel(2026, 0)
    with pytest.raises(DateInvalide):
        LogMensuel(2026, 13)


def test_formater_log_quotidien():
    """Le texte du log contient le titre puis les entrees."""
    log = LogQuotidien(date(2026, 12, 3))
    log.ajouter(Tache("Envoyer TP", date_log=date(2026, 12, 3),
                      signifiant=Signifiant.PRIORITE))
    log.ajouter(Note("Resume cours", date_log=date(2026, 12, 3)))

    texte = formater_log_quotidien(log)
    assert texte == "jeudi 3 decembre 2026\n* • Envoyer TP\n- Resume cours"


def test_formater_log_mensuel():
    """Les evenements sont tries par date, puis viennent les taches."""
    log = LogMensuel(2026, 12)
    log.ajouter(Evenement("Examen", date(2026, 12, 18),
                          date_log=date(2026, 12, 18), heure=time(14, 0)))
    log.ajouter(Evenement("Atelier", date(2026, 12, 5),
                          date_log=date(2026, 12, 5)))
    log.ajouter(Tache("Reviser", date_log=date(2026, 12, 10)))

    lignes = formater_log_mensuel(log).split("\n")
    assert lignes == ["decembre 2026", "", "Calendrier", "o Atelier",
                      "o Examen", "", "Taches", "• Reviser"]


def test_fichiers_de_logs(tmp_path):
    """Les messages vont dans debug.log et les erreurs dans erreurs.log."""
    configurer_journalisation(str(tmp_path))
    logging.getLogger("bujo.test").info("message info")
    logging.getLogger("bujo.test").error("probleme")

    debug = (tmp_path / "debug.log").read_text(encoding="utf-8")
    erreurs = (tmp_path / "erreurs.log").read_text(encoding="utf-8")
    assert "message info" in debug
    assert "probleme" in debug
    assert "probleme" in erreurs
    assert "message info" not in erreurs

    # Un deuxieme appel n'ajoute pas de handlers en double.
    configurer_journalisation(str(tmp_path))
    assert len(logging.getLogger("bujo").handlers) == 2
