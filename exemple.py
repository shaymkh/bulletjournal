"""Script d'exemple illustrant les fonctionnalites du Bullet Journal."""

from datetime import date, time
from pathlib import Path
from uuid import uuid4

from bujo.affichage import formater_log_mensuel, formater_log_quotidien
from bujo.export import ecrire_markdown, exporter_log_markdown
from bujo.journal.collection import Collection
from bujo.journal.journal import Journal, charger_journal
from bujo.journal.log_mensuel import LogMensuel
from bujo.journal.log_quotidien import LogQuotidien
from bujo.journalisation import configurer_journalisation
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.signifiant import Signifiant
from bujo.modeles.tache import Tache


def main() -> None:
    """Execute un scenario complet d'utilisation du journal."""
    dossier_exemples = Path("exemples")
    dossier_exemples.mkdir(parents=True, exist_ok=True)
    configurer_journalisation(str(dossier_exemples / "logs"))

    journal = Journal()
    jour = date(2026, 12, 13)

    # 1. Creation d'entrees (tache, evenement, note) avec signifiants
    tache_prioritaire = Tache(
        nom="Finaliser la documentation du projet",
        date_log=jour,
        description="Verifier Sphinx, l'exemple et la conception.",
        signifiant=Signifiant.PRIORITE,
    )
    tache_secondaire = Tache(
        nom="Relire les notes de cours",
        date_log=jour,
        signifiant=Signifiant.IDEE,
    )
    reunion = Evenement(
        nom="Revue d'equipe Bullet Journal",
        date_log=jour,
        date_evenement=jour,
        heure=time(14, 0),
        description="Point sur les livrables de la semaine 3.",
    )
    note_astuce = Note(
        nom="Garder des commits courts et clairs",
        date_log=jour,
    )

    journal.ajouter(tache_prioritaire)
    journal.ajouter(tache_secondaire)
    journal.ajouter(reunion)
    journal.ajouter(note_astuce)

    # 2. Changement d'etat d'une tache et migration vers un autre jour
    journal.terminer_tache(tache_prioritaire.identifiant)
    journal.migrer_jour(jour, date(2026, 12, 14))

    # 3. Affichage des logs quotidien et mensuel
    log_jour = LogQuotidien(jour)
    for entree in journal.entrees_quotidiennes(jour):
        log_jour.ajouter(entree)
    print("=== Log quotidien ===")
    print(formater_log_quotidien(log_jour))

    log_mois = LogMensuel(jour.year, jour.month)
    for entree in journal.entrees_mensuelles(jour.year, jour.month):
        log_mois.ajouter(entree)
    print("=== Log mensuel ===")
    print(formater_log_mensuel(log_mois))

    print("=== Taches en cours ===")
    for tache in journal.taches_en_cours():
        print(f"- {tache.nom} ({tache.date_log})")

    # 4. Collection thematique et export Markdown
    collection_lectures = Collection("Lectures Python")
    collection_lectures.ajouter(
        Note(nom="Documentation officielle Sphinx", date_log=jour)
    )
    collection_lectures.ajouter(
        Tache(nom="Lire le guide pytest-cov", date_log=jour)
    )

    print("=== Export Markdown (collection) ===")
    print(exporter_log_markdown(collection_lectures))

    # 5. Sauvegarde JSON, rechargement et ecriture Markdown dans exemples/
    chemin_json = dossier_exemples / "journal.json"
    chemin_md = dossier_exemples / "collection_lectures.md"

    journal.sauvegarder(chemin_json)
    journal_recharge = charger_journal(chemin_json)
    ecrire_markdown(collection_lectures, chemin_md)

    # 6. Erreur rattrapee pour alimenter exemples/logs/erreurs.log
    try:
        journal.trouver(uuid4())
    except Exception:
        pass

    nb_mensuelles = len(
        journal_recharge.entrees_mensuelles(jour.year, jour.month)
    )
    nb_en_cours = len(journal_recharge.taches_en_cours())
    print(
        f"Journal recharge : {nb_mensuelles} entree(s) ce mois, "
        f"{nb_en_cours} tache(s) en cours, "
        f"export ecrit dans {chemin_md.name}."
    )


if __name__ == "__main__":
    main()
