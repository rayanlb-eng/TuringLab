# TuringLab

TuringLab est un simulateur pédagogique d'une machine de Turing déterministe à une bande. Il a été conçu pour une démonstration universitaire autour des fondements du calcul associés à Alan Turing et Ada Lovelace.

## Objectif pédagogique

L'étudiant peut observer comment une machine lit une cellule, consulte une règle, écrit un symbole, déplace sa tête et change d'état. Le mode **Étape** rend chaque transition explicite; **Lancer** automatise les mêmes transitions et **Pause** permet de reprendre l'observation.

Une machine de Turing possède un ensemble d'états, un état initial, des états finaux, un alphabet et une table de transitions. Une règle a la forme : **état actuel + symbole lu → symbole écrit + déplacement gauche/droite + nouvel état**. Le ruban est considéré infini dans les deux directions; une cellule non écrite contient le symbole blanc `_` (représenté par un point dans l'interface). La machine s'arrête lorsqu'elle atteint un état final/de rejet, qu'aucune règle ne s'applique ou que la limite d'étapes est atteinte.

## Exemples inclus

- **Binary Incrementer** : ajoute un au nombre binaire. `0 → 1`, `1 → 10`, `101 → 110`, `111 → 1000`.
- **Binary Pattern Checker** : accepte exactement les palindromes binaires, c'est-à-dire les chaînes identiques lorsqu'on les lit de gauche à droite et de droite à gauche. Par exemple, `1001` est accepté et `1010` est rejeté. L'entrée vide est considérée comme un palindrome.

Les entrées vont jusqu'à 512 symboles `0` et `1`. La limite d'exécution est réglable de 1 à 100 000 transitions.

## Technologies

- Python 3.10 ou plus récent
- Flask 3.x
- HTML5, CSS3 et JavaScript vanilla
- `unittest` (bibliothèque standard Python)

## Architecture

```text
turinglab/engine.py     Définitions immuables et moteur de transition
turinglab/app.py        Fabrique Flask, page et API JSON
run.py                  Point d'entrée local
templates/index.html    Interface accessible et structure de la page
static/css/style.css    Présentation responsive
static/js/app.js        Contrôles et animation dans le navigateur
tests/                  Tests du moteur et des routes
```

Le moteur Python est l'implémentation de référence pour le calcul complet via l'API. L'interface charge les définitions de machines depuis Flask et applique les mêmes règles une par une pour animer la bande.

## Installation sous Windows PowerShell

Depuis le dossier du projet, créez l'environnement virtuel et installez les dépendances :

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

L'activation n'est pas nécessaire. Si vous préférez activer l'environnement, PowerShell peut bloquer les scripts selon sa stratégie d'exécution. Dans ce cas, utilisez les commandes ci-dessous directement. Évitez de modifier la stratégie système juste pour ce projet.

## Lancer l'application

```powershell
.\.venv\Scripts\python.exe run.py
```

Ouvrez <http://127.0.0.1:5000>. Arrêtez le serveur avec `Ctrl+C`.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Les tests couvrent les quatre incréments demandés, les mouvements, les transitions, l'acceptation et le rejet. Le vérificateur de palindrome est également comparé à la propriété mathématique « égal à son inverse » pour toutes les chaînes binaires jusqu'à six symboles.

## API JSON

- `GET /api/machines` renvoie les états, l'alphabet et les transitions des exemples.
- `POST /api/simulate` exécute une machine complètement.

Exemple PowerShell (serveur démarré) :

```powershell
$payload = @{ machine = 'incrementer'; input = '101'; max_steps = 500 } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/simulate `
  -ContentType 'application/json' -Body $payload
```

## Scénario de démonstration (2 à 3 minutes)

1. **Présenter (20 s)** — « TuringLab illustre une machine abstraite capable de calculer en appliquant des règles simples. »
2. **Expliquer (25 s)** — Montrer les cellules du ruban, le point qui représente une case blanche et la cellule surlignée sous la tête. Lire la légende des états.
3. **Choisir l'incrémenteur (10 s)** — Sélectionner *Binary Incrementer* et charger `101`, qui représente cinq en binaire.
4. **Avancer pas à pas (45 s)** — Cliquer plusieurs fois sur **Étape**. À chaque clic, lire la règle affichée : état, symbole lu, symbole écrit, sens du déplacement et nouvel état. Le balayage va jusqu'au blanc, puis la retenue transforme le dernier `1` en `0` et le `0` précédent en `1`.
5. **Montrer l'automatisation (20 s)** — Réinitialiser, cliquer sur **Lancer**, puis **Pause** et **Lancer** pour montrer la pause et la reprise.
6. **Conclure (15 s)** — Vérifier le résultat `110`, l'état final et le nombre de transitions. Mentionner que l'autre exemple teste les palindromes binaires.
