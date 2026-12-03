"""Definition des signifiants places devant les entrees du journal."""

from enum import Enum


class Signifiant(Enum):
    """Signifiants visuels du rapid logging (priorite ou idee)."""

    PRIORITE = "*"
    IDEE = "!"
