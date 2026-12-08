"""Tests unitaires pour les ajouts de la Semaine 2."""

from datetime import date, time
import logging
from pathlib import Path
from uuid import UUID

import pytest

from bujo.affichage import formater_log_mensuel, formater_log_quotidien
from bujo.exceptions import DateInvalide, EntreeIntrouvable, EtatInvalide
from bujo.journal import Journal, Log, LogMensuel, LogQuotidien
from bujo.journalisation import configurer_journalisation
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.signifiant import Signifiant
from bujo.modeles.tache import EtatTache, Tache


def test_log_est_abstrait():
    """Verifie qu'on ne peut pas instancier Log directement."""
    with pytest.raises(TypeError):
        Log()  # type: ignore[abstract]


def test_migrer_tache_nominale():
    """Verifie la migration d'une tache vers un jour posterieur."""
    origine = Tache(
        nom="Rediger le rapport",
        description="Partie methodologie",
        date_log=date(2026, 12, 1),
        signifiant=Signifiant.PRIORITE,
    )
    cible = date(2026, 12, 3)

    nouvelle = origine.migrer(cible)

    assert origine.etat == EtatTache.MIGREE
    assert origine.symbole() == ">"
    assert isinstance(nouvelle, Tache)
    assert nouvelle is not origine
    assert nouvelle.identifiant != origine.identifiant
    assert isinstance(nouvelle.identifiant, UUID)
    assert nouvelle.etat == EtatTache.A_FAIRE
    assert nouvelle.date_log == cible
    assert nouvelle.nom == origine.nom
    assert nouvelle.description == origine.description
    assert nouvelle.signifiant == Signifiant.PRIORITE


def test_migrer_date_invalide():
    """Verifie que migrer vers la meme date / date passee leve une erreur."""
    tache = Tache(nom="Tache test", date_log=date(2026, 12, 5))

    for mauvaise_date in [date(2026, 12, 5), date(2026, 12, 1)]:
        with pytest.raises(DateInvalide):
            tache.migrer(mauvaise_date)
    assert tache.etat == EtatTache.A_FAIRE


def test_migrer_etat_invalide():
    """Verifie qu'on ne peut migrer qu'une tache a faire."""
    tache_finie = Tache(nom="Tache finie", date_log=date(2026, 12, 1))
    tache_finie.terminer()
    with pytest.raises(EtatInvalide):
        tache_finie.migrer(date(2026, 12, 4))

    tache_abandonnee = Tache(nom="Tache abandonnee",
                             date_log=date(2026, 12, 1))
    tache_abandonnee.abandonner()
    with pytest.raises(EtatInvalide):
        tache_abandonnee.migrer(date(2026, 12, 4))


def test_planifier_tache_nominale():
    """Verifie la planification d'une tache vers une date future."""
    origine = Tache(
        nom="Preparer soutenance",
        date_log=date(2026, 12, 1),
        signifiant=Signifiant.IDEE,
    )
    futur = date(2026, 12, 15)

    nouvelle = origine.planifier(futur)

    assert origine.etat == EtatTache.PLANIFIEE
    assert origine.symbole() == "<"
    assert nouvelle.identifiant != origine.identifiant
    assert nouvelle.etat == EtatTache.A_FAIRE
    assert nouvelle.date_log == futur
    assert nouvelle.signifiant == Signifiant.IDEE


def test_planifier_date_ou_etat_invalide():
    """Verifie les refus de planification sur date invalide ou mauvais etat."""
    tache = Tache(nom="Reviser", date_log=date(2026, 12, 5))
    with pytest.raises(DateInvalide):
        tache.planifier(date(2026, 12, 5))
    with pytest.raises(DateInvalide):
        tache.planifier(date(2026, 12, 2))

    tache.terminer()
    with pytest.raises(EtatInvalide):
        tache.planifier(date(2026, 12, 10))


def test_log_quotidien_titre_et_date():
    """Verifie le titre et contient_date d'un LogQuotidien."""
    log_jour = LogQuotidien(date(2026, 12, 3))

    assert log_jour.jour == date(2026, 12, 3)
    assert log_jour.titre() == "jeudi 3 decembre 2026"
    assert log_jour.contient_date(date(2026, 12, 3)) is True
    assert log_jour.contient_date(date(2026, 12, 4)) is False


def test_log_quotidien_date_invalide():
    """Verifie qu'une date invalide a la creation leve DateInvalide."""
    with pytest.raises(DateInvalide):
        LogQuotidien("2026-12-03")  # type: ignore[arg-type]


def test_log_ajouter_refuse_mauvaise_date():
    """Verifie qu'ajouter une entree d'un autre jour leve DateInvalide."""
    log_jour = LogQuotidien(date(2026, 12, 3))
    note = Note(nom="Note decalee", date_log=date(2026, 12, 4))

    with pytest.raises(DateInvalide):
        log_jour.ajouter(note)


def test_log_trouver_supprimer_et_copie():
    """Verifie trouver(), supprimer(), entree absente et copie de la liste."""
    log_jour = LogQuotidien(date(2026, 12, 3))
    tache = Tache(nom="Verifier notes", date_log=date(2026, 12, 3))
    log_jour.ajouter(tache)

    assert log_jour.trouver(tache.identifiant) is tache
    copie = log_jour.entrees
    copie.clear()
    assert len(log_jour.entrees) == 1

    log_jour.supprimer(tache.identifiant)
    assert log_jour.entrees == []

    with pytest.raises(EntreeIntrouvable):
        log_jour.trouver(tache.identifiant)
    with pytest.raises(EntreeIntrouvable):
        log_jour.supprimer(tache.identifiant)


def test_log_taches_en_cours():
    """Verifie que taches_en_cours ne renvoie que les taches A_FAIRE."""
    log_jour = LogQuotidien(date(2026, 12, 3))
    t_active = Tache(nom="Active", date_log=date(2026, 12, 3))
    t_finie = Tache(nom="Finie", date_log=date(2026, 12, 3))
    t_finie.terminer()
    note = Note(nom="Simple note", date_log=date(2026, 12, 3))

    log_jour.ajouter(t_active)
    log_jour.ajouter(t_finie)
    log_jour.ajouter(note)

    en_cours = log_jour.taches_en_cours()
    assert en_cours == [t_active]


def test_log_mensuel_titre_contient_date_et_mois_suivant():
    """Verifie LogMensuel dont le passage de decembre a janvier."""
    log_dec = LogMensuel(2026, 12)
    assert log_dec.annee == 2026
    assert log_dec.mois == 12
    assert log_dec.titre() == "decembre 2026"
    assert log_dec.contient_date(date(2026, 12, 31)) is True
    assert log_dec.contient_date(date(2027, 1, 1)) is False
    assert log_dec.mois_suivant() == (2027, 1)

    log_mars = LogMensuel(2026, 3)
    assert log_mars.mois_suivant() == (2026, 4)


def test_log_mensuel_mois_invalide():
    """Verifie qu'un mois hors 1..12 leve DateInvalide."""
    for mauvais_mois in [0, 13, -1]:
        with pytest.raises(DateInvalide):
            LogMensuel(2026, mauvais_mois)


def test_formater_log_quotidien():
    """Verifie le rendu texte d'un LogQuotidien avec signifiant."""
    log_jour = LogQuotidien(date(2026, 12, 3))
    tache = Tache(
        nom="Envoyer TP",
        date_log=date(2026, 12, 3),
        signifiant=Signifiant.PRIORITE,
    )
    note = Note(nom="Resume cours", date_log=date(2026, 12, 3))

    log_jour.ajouter(tache)
    log_jour.ajouter(note)

    texte = formater_log_quotidien(log_jour)
    lignes = texte.splitlines()
    assert lignes[0] == "jeudi 3 decembre 2026"
    assert "* • Envoyer TP" in lignes
    assert "- Resume cours" in lignes


def test_formater_log_mensuel_tri_evenements():
    """Verifie que formater_log_mensuel trie les evenements par date."""
    log_mois = LogMensuel(2026, 12)
    evt_tard = Evenement(
        nom="Examen",
        date_evenement=date(2026, 12, 18),
        heure=time(14, 0),
        date_log=date(2026, 12, 18),
    )
    evt_tot = Evenement(
        nom="Atelier",
        date_evenement=date(2026, 12, 5),
        heure=time(9, 30),
        date_log=date(2026, 12, 5),
    )
    tache = Tache(nom="Reviser", date_log=date(2026, 12, 10))

    log_mois.ajouter(evt_tard)
    log_mois.ajouter(evt_tot)
    log_mois.ajouter(tache)

    texte = formater_log_mensuel(log_mois)
    lignes = texte.splitlines()
    idx_atelier = lignes.index("o Atelier")
    idx_examen = lignes.index("o Examen")
    idx_tache = lignes.index("• Reviser")

    assert "decembre 2026" in lignes
    assert "Calendrier" in lignes
    assert "Taches" in lignes
    assert idx_atelier < idx_examen
    assert idx_tache > lignes.index("Taches")


def test_configurer_journalisation_et_sans_doublons(tmp_path: Path):
    """Verifie la creation des fichiers de log et l'absence de doublon."""
    logger = logging.getLogger("bujo")
    anciens_handlers = list(logger.handlers)
    ancien_niveau = logger.level
    logger.handlers.clear()

    try:
        dossier_logs = tmp_path / "logs"
        configurer_journalisation(str(dossier_logs))
        nb_handlers = len(logger.handlers)
        assert nb_handlers == 2
        assert (dossier_logs / "debug.log").exists()
        assert (dossier_logs / "erreurs.log").exists()

        # Un second appel ne doit pas ajouter de nouveaux handlers.
        configurer_journalisation(str(dossier_logs))
        assert len(logger.handlers) == nb_handlers
    finally:
        for h in list(logger.handlers):
            h.close()
            logger.removeHandler(h)
        for h in anciens_handlers:
            logger.addHandler(h)
        logger.setLevel(ancien_niveau)


def test_journal_logs_info_et_erreur(caplog: pytest.LogCaptureFixture):
    """Verifie que Journal emet des logs INFO et ERROR aux bons moments."""
    journal = Journal(nom="Logs Test")
    tache = Tache(nom="Tache log", date_log=date(2026, 12, 3))

    with caplog.at_level(logging.INFO, logger="bujo"):
        uid = journal.ajouter(tache)
        journal.terminer_tache(uid)
        journal.supprimer(uid)

    assert any(rec.levelno == logging.INFO for rec in caplog.records)

    caplog.clear()
    with caplog.at_level(logging.ERROR, logger="bujo"):
        with pytest.raises(EntreeIntrouvable):
            journal.obtenir(uid)

    assert any(rec.levelno == logging.ERROR for rec in caplog.records)


def test_journal_migrer_jour_et_mois():
    """Verifie migrer_jour et migrer_mois dans Journal."""
    journal = Journal()
    t1 = Tache(nom="T1", date_log=date(2026, 12, 2))
    t2 = Tache(nom="T2", date_log=date(2026, 12, 2))
    t2.terminer()
    journal.ajouter(t1)
    journal.ajouter(t2)

    nb_jour = journal.migrer_jour(date(2026, 12, 2), date(2026, 12, 4))
    assert nb_jour == 1
    assert t1.etat == EtatTache.MIGREE
    assert len(journal.entrees_quotidiennes(date(2026, 12, 4))) == 1

    nb_mois = journal.migrer_mois(2026, 12)
    assert nb_mois == 1
    assert len(journal.entrees_quotidiennes(date(2027, 1, 1))) == 1
