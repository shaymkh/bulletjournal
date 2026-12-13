"""Classe Note."""

from bujo.modeles.entree import Entree


class Note(Entree):
    """Une note : une information a retenir."""

    def symbole(self) -> str:
        """Renvoie le symbole d'une note."""
        return "-"
