# Conception du Bullet Journal (Semaine 2)

## 1. Glossaire

* **Entree** : element de base du journal partageant des attributs communs
  (identifiant unique, nom, description, date de creation et date du log) et
  definissant un symbole de *rapid logging*.
* **Tache** : entree representant une action a accomplir qui suit un cycle de
  vie (`A_FAIRE`, `TERMINEE`, `MIGREE`, `PLANIFIEE` ou `ABANDONNEE`).
* **Evenement** : entree liee a une date precise, et eventuellement a une
  heure, correspondant a un rendez-vous ou un fait marquant.
* **Note** : entree descriptive permettant de conserver une information, une
  observation ou un rappel sans cycle de tache.
* **Log** : classe abstraite commune aux vues du journal (`contient_date`,
  `titre`, `ajouter`, `trouver`, `supprimer`, `taches_en_cours`).
* **LogQuotidien (Daily Log)** : log associe a un jour precis, avec un titre
  en francais sans dependance a la locale.
* **LogMensuel (Monthly Log)** : log associe a une annee et un mois (1 a 12),
  avec calcul du mois suivant (`mois_suivant()`).
* **Journal** : classe qui centralise les entrees, les logs quotidiens et les
  logs mensuels, gere la migration (`migrer_jour`, `migrer_mois`) et la
  persistance JSON.
* **Migration et planification** : action de reporter une tache `A_FAIRE` vers
  une date posterieure (`migrer(nouveau_jour)` -> `MIGREE`,
  `planifier(jour_futur)` -> `PLANIFIEE`), en renvoyant une nouvelle tache
  `A_FAIRE` a cette date.
* **Signifiant** : marqueur visuel ajoute devant un symbole pour mettre en
  avant une information (par exemple la priorite ou une idee).

## 2. Architecture des modules

* `bujo/modeles/` : `Entree`, `Tache`, `Evenement`, `Note`, `Signifiant`.
* `bujo/journal/` : `Log`, `LogQuotidien`, `LogMensuel`, `Journal`.
* `bujo/affichage.py` : `formater_log_quotidien` et `formater_log_mensuel`
  (renvoient des chaines formatees sans utiliser `print()`).
* `bujo/journalisation.py` : `configurer_journalisation` configurant
  `logs/debug.log` (`DEBUG`) et `logs/erreurs.log` (`ERROR`).
* `bujo/exceptions.py` : exceptions metier (`DateInvalide`, `EtatInvalide`,
  `EntreeIntrouvable`, `NomVide`, etc.).

## 3. Symboles du rapid logging

| Symbole | Signification | Symbole | Signification |
| --- | --- | --- | --- |
| `•` | Tache a faire | `~` | Tache abandonnee |
| `×` | Tache terminee | `o` | Evenement |
| `>` | Tache migree | `-` | Note |
| `<` | Tache planifiee | `*` / `!` | Signifiants : priorite / idee |

## 4. Transitions et report d'une tache

* `terminer()` : passe `A_FAIRE` vers `TERMINEE` (interdit si `TERMINEE`,
  `ABANDONNEE` ou `MIGREE` selon la regle metier en place).
* `abandonner()` : passe une tache non terminee vers `ABANDONNEE` (interdit
  si deja `TERMINEE` ou `ABANDONNEE`).
* `migrer(nouveau_jour)` : exige l'etat `A_FAIRE` et une date strictement
  posterieure a `date_log` (sinon `EtatInvalide` ou `DateInvalide`), marque
  la tache courante `MIGREE` et renvoie une nouvelle `Tache` `A_FAIRE` sur
  `nouveau_jour`.
* `planifier(jour_futur)` : meme validation et meme creation d'une nouvelle
  `Tache` `A_FAIRE` sur `jour_futur`, en marquant la tache courante
  `PLANIFIEE`.