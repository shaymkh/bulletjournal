"""Exceptions personnalisees du Bullet Journal."""


class ErreurBulletJournal(Exception):
    """Classe de base pour les erreurs du journal."""


class NomVide(ErreurBulletJournal):
    """Le nom est vide ou ne contient que des espaces."""


class EntreeIntrouvable(ErreurBulletJournal):
    """Aucune entree ne correspond a l'identifiant."""


class DateInvalide(ErreurBulletJournal):
    """La date ou l'heure n'est pas valide."""


class EtatInvalide(ErreurBulletJournal):
    """Le changement d'etat n'est pas autorise."""


class CollectionExistante(ErreurBulletJournal):
    """Une collection porte deja ce nom."""


class CollectionIntrouvable(ErreurBulletJournal):
    """Aucune collection ne correspond a ce nom."""


class FichierInvalide(ErreurBulletJournal):
    """Le fichier de sauvegarde est invalide ou illisible."""
