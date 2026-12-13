[![CI](https://github.com/shaymkh/bulletjournal/actions/workflows/ci.yml/badge.svg)](https://github.com/shaymkh/bulletjournal/actions/workflows/ci.yml)

# bujo — Bullet Journal en Python

Bibliotheque Python qui modelise un Bullet Journal : taches, evenements
et notes, organises en logs quotidiens et mensuels avec le systeme de
symboles du *rapid logging*, le formatage texte et la journalisation.

## Installation

    git clone https://github.com/shaymkh/bulletjournal.git
    cd bulletjournal
    conda create -n bujo python=3.12
    conda activate bujo
    pip install -r requirements.txt

## Utilisation

    from datetime import date
    from bujo.affichage import formater_log_quotidien
    from bujo.journal.journal import Journal
    from bujo.journalisation import configurer_journalisation
    from bujo.modeles.tache import Tache

    configurer_journalisation("logs")
    journal = Journal(nom="Mon Bullet Journal")

    tache = Tache("Acheter du pain", date_log=date(2026, 12, 3))
    journal.ajouter(tache)

    log_jour = journal.log_quotidien(date(2026, 12, 3))
    print(formater_log_quotidien(log_jour))

    # Migration des taches vers le lendemain
    journal.migrer_jour(
        date(2026, 12, 3),
        date(2026, 12, 4)
    )

    # Affichage du log apres migration
    log_jour = journal.log_quotidien(date(2026, 12, 4))
    print(formater_log_quotidien(log_jour))

## Tests et qualite du code

    pytest                  # lance les tests
    pytest --cov=bujo       # avec la couverture
    flake8 bujo tests       # style PEP 8 et docstrings

## Documentation

* [Conception du Bullet Journal](docs/conception.md)

## Licence

MIT

## Documentation Sphinx

Pour générer la documentation HTML du projet en local :

```bash
sphinx-build -b html docs/sphinx docs/sphinx/_build
