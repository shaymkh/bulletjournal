"""Configuration de la journalisation du Bullet Journal."""

from __future__ import annotations

import logging
from pathlib import Path

FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"


def configurer_journalisation(dossier: str = "logs") -> None:
    """Envoie les messages de bujo dans debug.log et erreurs.log."""
    chemin_dossier = Path(dossier)
    chemin_dossier.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("bujo")
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return

    formateur = logging.Formatter(FORMAT)

    handler_debug = logging.FileHandler(
        chemin_dossier / "debug.log", encoding="utf-8"
    )
    handler_debug.setLevel(logging.DEBUG)
    handler_debug.setFormatter(formateur)

    handler_erreurs = logging.FileHandler(
        chemin_dossier / "erreurs.log", encoding="utf-8"
    )
    handler_erreurs.setLevel(logging.ERROR)
    handler_erreurs.setFormatter(formateur)

    logger.addHandler(handler_debug)
    logger.addHandler(handler_erreurs)
