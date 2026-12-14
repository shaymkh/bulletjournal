[![CI](https://github.com/shaymkh/bulletjournal/actions/workflows/ci.yml/badge.svg)](https://github.com/shaymkh/bulletjournal/actions/workflows/ci.yml)

# bujo — Bullet Journal en Python

Bibliotheque Python qui modelise un Bullet Journal : taches, evenements
et notes, organises en logs quotidiens, mensuels et futurs avec le systeme
de symboles du *rapid logging*.

Le journal permet de gerer les signifiants, les migrations de taches,
les collections, l'index, la recherche d'entrees, la sauvegarde JSON,
l'export Markdown et la journalisation.

## Installation

```bash
git clone https://github.com/shaymkh/bulletjournal.git
cd bulletjournal
conda create -n bujo python=3.12
conda activate bujo
pip install -r requirements.txt
```

## Utilisation

### Creation du journal et des entrees

```python
from datetime import date
from bujo.affichage import formater_log_quotidien, formater_log_mensuel
from bujo.journal.journal import Journal
from bujo.journalisation import configurer_journalisation
from bujo.modeles.tache import Tache
from bujo.modeles.evenement import Evenement
from bujo.modeles.note import Note
from bujo.modeles.signifiant import Signifiant

configurer_journalisation("logs")
journal = Journal(nom="Mon Bullet Journal")
jour = date(2026, 12, 3)

tache = Tache("Acheter du pain", date_log=jour)
tache.signifiant = Signifiant.PRIORITE
journal.ajouter(tache)
journal.ajouter(Evenement("Reunion", jour, date_log=jour))
journal.ajouter(Note("Penser au projet", date_log=jour))
```

### Logs quotidiens et mensuels

```python
log_jour = journal.log_quotidien(jour)
print(formater_log_quotidien(log_jour))

log_mois = journal.log_mensuel(2026, 12)
print(formater_log_mensuel(log_mois))
```

### Gestion des taches

```python
a_faire = Tache("Envoyer le TP", date_log=jour)
journal.ajouter(a_faire)
journal.terminer_tache(a_faire.identifiant)

annulee = Tache("Reserver le train", date_log=jour)
journal.ajouter(annulee)
annulee.abandonner()
```

### Migration des taches

Les taches a faire peuvent etre reportees vers un autre jour ou vers
le mois suivant.

```python
journal.migrer_jour(date(2026, 12, 3), date(2026, 12, 4))
print(formater_log_quotidien(journal.log_quotidien(date(2026, 12, 4))))

journal.migrer_mois(2026, 12)
```

### Future Log

Le Future Log permet de planifier des taches pour les mois suivants.
Les taches planifiees sont ensuite transferees dans les logs du mois choisi.

```python
tache = Tache("Preparer un examen", date_log=date(2026, 12, 15))
journal.ajouter(tache)
journal.planifier_tache(tache.identifiant, date(2027, 1, 10))

print(journal.log_futur.entrees_du_mois(2027, 1))
journal.migrer_futur(2027, 1)
```

### Collections et index

Une collection permet de regrouper des entrees autour d'un theme.
L'index liste les logs et les collections du journal.

```python
collection = journal.creer_collection("Lectures")
collection.ajouter(Note("Lire un livre"))

print(journal.collection("Lectures").entrees)
print(journal.index())
```

### Recherche des entrees

La recherche permet de filtrer les entrees par type, signifiant,
periode ou mot-cle. Les criteres peuvent etre combines.
Elle prend aussi en compte le Future Log et les collections.

```python
journal.rechercher(type_entree=Tache)
journal.rechercher(signifiant=Signifiant.PRIORITE)
journal.rechercher(debut=date(2026, 12, 1), fin=date(2026, 12, 31))
journal.rechercher(mot_cle="examen")
journal.rechercher(type_entree=Tache, signifiant=Signifiant.PRIORITE)
```

### Sauvegarde et chargement JSON

Le journal peut etre sauvegarde dans un fichier JSON.
Les entrees, les signifiants, le Future Log et les collections sont conserves.

```python
from bujo.journal.journal import charger_journal

journal.sauvegarder("journal.json")
journal = charger_journal("journal.json")
```

Si le fichier est invalide ou inexistant, une exception `FichierInvalide`
est levee.

```python
from bujo.exceptions import FichierInvalide

try:
    journal = charger_journal("journal.json")
except FichierInvalide as erreur:
    print(erreur)
```

### Export Markdown

Un log peut etre exporte sous forme de texte Markdown ou dans un fichier.

```python
from bujo.export import exporter_log_markdown, ecrire_markdown

log = journal.log_mensuel(2026, 12)
print(exporter_log_markdown(log))
ecrire_markdown(log, "decembre_2026.md")
```

## Programme de demonstration

```bash
python exemple.py
```

Le programme d'exemple utilise les fonctionnalites du journal et genere :

- `exemples/journal.json` : la sauvegarde du journal.
- `exemples/decembre_2026.md` : l'export Markdown.
- `exemples/logs/debug.log` : les messages de journalisation.
- `exemples/logs/erreurs.log` : les messages d'erreur.

## Tests et qualite du code

```bash
pytest
flake8 bujo tests
pytest --cov=bujo --cov-report=term-missing --cov-fail-under=90
```

La CI GitHub Actions verifie automatiquement les tests, le respect de
la norme PEP 8, les docstrings et la couverture du code.
Le seuil de couverture configure dans la CI est de 90 %.

## Documentation

- [Conception du Bullet Journal](docs/conception.md)

La documentation HTML est generee avec Sphinx a partir des docstrings.

```bash
sphinx-build -b html docs/sphinx docs/sphinx/_build
```

La documentation generee est disponible dans `docs/sphinx/_build/index.html`.

## Organisation du depot

```text
bulletjournal/
├── bujo/
│   ├── modeles/
│   ├── journal/
│   ├── affichage.py
│   ├── exceptions.py
│   ├── export.py
│   └── journalisation.py
├── tests/
├── docs/
│   ├── conception.md
│   └── sphinx/
├── exemples/
│   ├── logs/
│   ├── journal.json
│   └── decembre_2026.md
├── .github/workflows/ci.yml
├── exemple.py
├── requirements.txt
├── pytest.ini
├── .flake8
├── README.md
└── LICENSE
```

## Auteurs

- Shayma Mokhtari
- Renoua Fassi Fehri

## Licence

MIT

## Documentation Sphinx

Pour générer la documentation HTML du projet en local :

```bash
sphinx-build -b html docs/sphinx docs/sphinx/_build

## Exemples et fichiers de logs

L'exécution de `python exemple.py` génère les fichiers suivants dans le dossier `exemples/` :

- `exemples/journal.json` : sauvegarde JSON du journal généré par le scénario d'exemple.
- `exemples/collection_lectures.md` : export Markdown de la collection d'exemple.
- `exemples/logs/debug.log` : traces détaillées de journalisation.
- `exemples/logs/erreurs.log` : erreurs interceptées lors de l'exécution (notamment une recherche d'identifiant inexistant).

Contrairement au dossier `logs/` à la racine (ignoré par `.gitignore`), le dossier `exemples/` et son sous-dossier `exemples/logs/` sont versionnés dans le dépôt.
