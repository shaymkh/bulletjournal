"""Affichage des logs avec les symboles du rapid logging."""

from bujo.journal.log_mensuel import LogMensuel
from bujo.journal.log_quotidien import LogQuotidien
from bujo.modeles.evenement import Evenement
from bujo.modeles.tache import Tache


def formater_log_quotidien(log: LogQuotidien) -> str:
    """Renvoie le titre du log puis une entree par ligne."""
    lignes = [log.titre()]
    for entree in log.entrees:
        lignes.append(str(entree))
    return "\n".join(lignes)


def formater_log_mensuel(log: LogMensuel) -> str:
    """Renvoie le titre, le calendrier puis les taches du mois."""
    evenements = []
    taches = []
    for entree in log.entrees:
        if isinstance(entree, Evenement):
            evenements.append(entree)
        elif isinstance(entree, Tache):
            taches.append(entree)

    # Le calendrier est trie par date.
    evenements.sort(key=lambda evenement: evenement.date_evenement)

    lignes = [log.titre(), "", "Calendrier"]
    for evenement in evenements:
        lignes.append(str(evenement))
    lignes.append("")
    lignes.append("Taches")
    for tache in taches:
        lignes.append(str(tache))
    return "\n".join(lignes)
