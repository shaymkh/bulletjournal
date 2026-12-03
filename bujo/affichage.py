"""Formatage textuel des logs du Bullet Journal avec les symboles."""

from __future__ import annotations

from bujo.journal.log_mensuel import LogMensuel
from bujo.journal.log_quotidien import LogQuotidien
from bujo.modeles.evenement import Evenement
from bujo.modeles.tache import Tache


def formater_log_quotidien(log: LogQuotidien) -> str:
    """Formate un log quotidien : son titre suivi d'une entree par ligne."""
    lignes = [log.titre()]
    for entree in log.entrees:
        lignes.append(str(entree))
    return "\n".join(lignes)


def formater_log_mensuel(log: LogMensuel) -> str:
    """Formate un log mensuel avec Calendrier (evenements) et Taches."""
    evenements = [
        entree for entree in log.entrees if isinstance(entree, Evenement)
    ]
    evenements_tries = sorted(
        evenements,
        key=lambda evt: (
            evt.date_evenement,
            evt.heure_evenement is None,
            evt.heure_evenement,
        ),
    )

    taches = [
        entree for entree in log.entrees if isinstance(entree, Tache)
    ]

    lignes = [log.titre(), "", "Calendrier"]
    for evt in evenements_tries:
        lignes.append(str(evt))

    lignes.extend(["", "Taches"])
    for tache in taches:
        lignes.append(str(tache))

    return "\n".join(lignes)
