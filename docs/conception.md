# Conception du Bullet Journal

## 1. Glossaire

- **Entree** : une ligne du journal. Elle a un identifiant unique, un nom,
  une description, une date de creation, la date de son log et parfois un
  signifiant. C'est une tache, un evenement ou une note.
- **Tache** : une chose a faire. Elle a un etat : `A_FAIRE`, `TERMINEE`,
  `MIGREE`, `PLANIFIEE` ou `ABANDONNEE`.
- **Evenement** : quelque chose qui a lieu a une date, avec ou sans heure.
- **Note** : une information a retenir. Elle n'a pas d'etat.
- **Signifiant** : une marque devant une entree : `*` pour une priorite,
  `!` pour une idee.
- **Log** : une liste d'entrees. C'est la classe de base du Daily Log, du
  Monthly Log, du Future Log et des collections.
- **Daily Log** (`LogQuotidien`) : les entrees d'un jour.
- **Monthly Log** (`LogMensuel`) : les entrees d'un mois.
- **Future Log** (`LogFutur`) : les entrees planifiees ou situees apres une
  date donnee.
- **Collection** : une page thematique libre (liste de lecture, idees,
  projets...) qui accepte toutes les dates et peut s'exporter en Markdown.
- **Journal** : il range chaque entree dans le log de son jour et dans le log
  de son mois.
- **Migration** : a la fin d'un jour ou d'un mois, on recopie une tache non
  terminee dans un autre log.

## 2. Organisation du code

- `bujo/modeles/` : `Entree`, `Tache`, `Evenement`, `Note`, `Signifiant`.
- `bujo/journal/` : `Log`, `LogQuotidien`, `LogMensuel`, `LogFutur`,
  `Collection`, `Journal`.
- `bujo/affichage.py` : transforme un log en texte avec les symboles.
- `bujo/export.py` : exporte un log ou une collection au format Markdown.
- `bujo/journalisation.py` : ecrit les messages dans `debug.log` et les
  erreurs dans `erreurs.log` (dossier `logs` par defaut).
- `bujo/exceptions.py` : nos exceptions. Elles heritent toutes de
  `ErreurBulletJournal` :
  `NomVide`, `DateInvalide`, `EtatInvalide`, `EntreeIntrouvable`.
- `docs/sphinx/` : configuration et sources de la documentation HTML
  generee avec Sphinx.
- `exemple.py` : script illustrant un scenario complet d'utilisation du
  journal, des collections, de l'export Markdown et de la sauvegarde JSON.

## 3. Le Journal

| Methode | Ce qu'elle fait |
| --- | --- |
| `ajouter(entree)` | Ajoute l'entree dans le log de son jour et de son mois |
| `trouver(identifiant)` | Renvoie l'entree, sinon `EntreeIntrouvable` |
| `supprimer(identifiant)` | Supprime l'entree, sinon `EntreeIntrouvable` |
| `terminer_tache(identifiant)` | Termine la tache, `TypeError` si ce n'est pas une tache |
| `taches_en_cours()` | Les taches encore a faire |
| `lister(type_entree)` | Toutes les entrees, ou seulement celles d'un type |
| `entrees_quotidiennes(jour)` | Les entrees d'un jour |
| `entrees_mensuelles(annee, mois)` | Les entrees d'un mois |
| `log_futur(depuis)` | Les entrees apres une date |
| `migrer_jour(depuis, vers)` | Migre les taches a faire d'un jour vers un autre |
| `migrer_mois(annee, mois)` | Migre les taches a faire au 1er du mois suivant |
| `sauvegarder(chemin)` | Enregistre le journal en JSON |

La fonction `charger_journal(chemin)` relit un fichier JSON et renvoie le
journal.

## 4. Symboles

| Symbole | Signification |
| --- | --- |
| `•` | tache a faire |
| `×` | tache terminee |
| `>` | tache migree |
| `<` | tache planifiee |
| `~` | tache abandonnee |
| `o` | evenement |
| `-` | note |
| `*` / `!` | signifiant : priorite / idee |

Dans un Bullet Journal papier, on barre le nom d'une tache abandonnee. Dans
un terminal, on ne peut pas barrer du texte simplement : on a donc choisi le
symbole `~`.

## 5. Etats d'une tache

Une tache peut changer d'etat **seulement si elle est a faire**. Sinon, on
leve `EtatInvalide`.

| Etat actuel | `terminer()` | `abandonner()` | `migrer()` | `planifier()` |
| --- | --- | --- | --- | --- |
| `A_FAIRE` | `TERMINEE` | `ABANDONNEE` | `MIGREE` | `PLANIFIEE` |
| `TERMINEE` | erreur | erreur | erreur | erreur |
| `ABANDONNEE` | erreur | erreur | erreur | erreur |
| `MIGREE` | erreur | erreur | erreur | erreur |
| `PLANIFIEE` | erreur | erreur | erreur | erreur |

Quand on migre ou planifie une tache, on ne la deplace pas : elle garde
l'etat `MIGREE` ou `PLANIFIEE`, et on cree une **nouvelle tache** a faire a
la nouvelle date, avec un nouvel identifiant. La nouvelle date doit etre
apres la date du log, sinon on leve `DateInvalide`.

## 6. Nos choix

- On identifie une entree par un `uuid`, car deux taches peuvent avoir le
  meme nom.
- Le nom d'une entree ne peut pas etre vide (`NomVide`).
- Les fonctions d'affichage renvoient du texte, elles n'utilisent pas
  `print()`.
- L'export Markdown repose sur des fonctions pures (`exporter_log_markdown` et
  `ecrire_markdown`) afin de separer le formatage de la logique metier.