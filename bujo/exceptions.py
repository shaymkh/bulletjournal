"""Exceptions personnalisees du Bullet Journal."""


class ErreurBulletJournal(Exception):
    """Classe de base pour les erreurs liees au journal."""


class NomVide(ErreurBulletJournal, ValueError):
    """Levee quand le nom est vide ou ne contient que des espaces."""


class EntreeIntrouvable(ErreurBulletJournal, LookupError):
    """Levee quand l'identifiant demande n'existe pas."""


class DateInvalide(ErreurBulletJournal, ValueError):
    """Levee quand une date ou une heure est invalide."""


class EtatInvalide(ErreurBulletJournal, ValueError):
    """Levee quand on tente un changement d'etat non autorise."""
