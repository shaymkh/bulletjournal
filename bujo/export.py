"""Export d'un log au format Markdown."""

from pathlib import Path

from bujo.journal.log import Log
from bujo.modeles.entree import Entree
from bujo.modeles.tache import EtatTache, Tache


def _formater_entree(entree: Entree) -> str:
    """Formate une entree en ligne de liste Markdown."""
    nom = entree.nom
    if isinstance(entree, Tache) and entree.etat == EtatTache.ABANDONNEE:
        nom = f"~~{nom}~~"

    ligne = f"- `{entree.symbole()}` {nom}"
    if entree.signifiant is not None:
        ligne = f"- `{entree.signifiant.value}` `{entree.symbole()}` {nom}"
    if entree.description:
        ligne = f"{ligne}\n  {entree.description}"
    return ligne


def exporter_log_markdown(log: Log) -> str:
    """Convertit un log en texte Markdown."""
    lignes = [f"# {log.titre()}"]
    for entree in log.entrees:
        lignes.append(_formater_entree(entree))
    return "\n".join(lignes) + "\n"


def ecrire_markdown(log: Log, chemin: str | Path) -> None:
    """Ecrit l'export Markdown d'un log dans un fichier (UTF-8)."""
    contenu = exporter_log_markdown(log)
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write(contenu)
