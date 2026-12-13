"""Tests pour l'export Markdown dans bujo/export.py."""

from datetime import date
from pathlib import Path

from bujo.export import ecrire_markdown, exporter_log_markdown
from bujo.journal.collection import Collection
from bujo.journal.log_quotidien import LogQuotidien
from bujo.modeles.signifiant import Signifiant
from bujo.modeles.tache import Tache


def test_exporter_log_markdown_taches_et_signifiants() -> None:
    """Verifie le titre, les accents graves sur symboles et le barre."""
    jour = date(2026, 12, 3)
    log = LogQuotidien(jour)

    tache_prio = Tache(
        "Envoyer le TP",
        date_log=jour,
        signifiant=Signifiant.PRIORITE,
    )
    tache_abandonnee = Tache("Reserver le train", date_log=jour)
    tache_abandonnee.abandonner()

    log.ajouter(tache_prio)
    log.ajouter(tache_abandonnee)

    md = exporter_log_markdown(log)
    assert md.startswith("# jeudi 3 decembre 2026\n")
    assert "`*`" in md
    assert "Envoyer le TP" in md
    assert "~~Reserver le train~~" in md


def test_ecrire_markdown_fichier_utf8(tmp_path: Path) -> None:
    """Verifie l'ecriture d'un fichier .md en UTF-8."""
    col = Collection("Idées")
    col.ajouter(Tache("Lire un livre café", date_log=date(2026, 12, 13)))

    fichier_md = tmp_path / "idees.md"
    ecrire_markdown(col, fichier_md)

    assert fichier_md.exists()
    contenu = fichier_md.read_text(encoding="utf-8")
    assert contenu.startswith("# Idées\n")
    assert "Lire un livre café" in contenu
