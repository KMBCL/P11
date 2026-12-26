# gudlift-registration

## 1. Pourquoi

Ce projet est une preuve de concept (POC) d'une version légère de notre plateforme de réservation de compétitions.
L'objectif est de rester le plus simple possible et d'itérer à partir des retours des utilisateurs.

## 2. Technologies

* **Python 3.14** (testé avec 3.14.7). Les autres versions ne sont pas validées pour ce projet.
* **[Flask](https://flask.palletsprojects.com/)** 3.1.x : micro-framework web. Contrairement à Django, on n'ajoute que ce dont on a besoin.
* **[Pipenv](https://pipenv.pypa.io/)** : gestion de l'environnement virtuel et des dépendances.
  `Pipfile` liste les dépendances directes, `Pipfile.lock` fige toutes les versions (dépendances transitives incluses)
  pour une installation reproductible.

Dépendances installées (voir `Pipfile.lock` pour la référence exacte) :
Flask 3.1.3, Werkzeug 3.1.9, Jinja2 3.1.6, MarkupSafe 3.0.4, itsdangerous 2.2.0, click 8.5.1, blinker 1.9.0.

## 3. Installation et lancement

Les commandes sont données pour **PowerShell (Windows)**, avec l'équivalent Linux/macOS quand il diffère.
Toutes se lancent depuis le dossier du projet (celui qui contient `server.py`).

### Méthode recommandée : Pipenv

1. Installer pipenv (une seule fois, hors environnement virtuel) :

   ```
   python -m pip install --user pipenv
   ```

2. Créer l'environnement et installer exactement les versions du `Pipfile.lock` :

   ```
   python -m pipenv sync --dev
   ```

   (`--dev` installe aussi les outils de test, dont pytest. Sans `--dev`, seules les dépendances de l'application sont installées.)

   Si Python 3.14 n'est pas le Python par défaut : `python -m pipenv --python 3.14 sync --dev`
   (sous Windows, `py -3.14 -m pipenv sync --dev`).

3. Indiquer à Flask le fichier de l'application, puis lancer le serveur :

   PowerShell :
   ```
   $env:FLASK_APP = "server.py"
   python -m pipenv run flask run
   ```

   Linux / macOS :
   ```
   export FLASK_APP=server.py
   python -m pipenv run flask run
   ```

   (`pipenv shell` ouvre un shell dans l'environnement ; `flask run` s'y lance alors directement.)

4. Ouvrir l'adresse affichée dans le terminal, par défaut <http://127.0.0.1:5000>.
   Pour se connecter, utiliser un email de `data/clubs.json` (par exemple `john@simplylift.co`).
   Arrêt du serveur : `Ctrl+C`.

### Alternative sans pipenv : venv + pip

```
py -3.14 -m venv .venv          # Linux/macOS : python3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1    # Linux/macOS : source .venv/bin/activate
python -m pip install -r requirements-dev.txt   # ou requirements.txt seul, sans les outils de test
$env:FLASK_APP = "server.py"    # Linux/macOS : export FLASK_APP=server.py
python -m flask run
```

`requirements.txt` (application) et `requirements-dev.txt` (application + tests) sont générés depuis `Pipfile.lock` ;
ils contiennent les mêmes versions.
`deactivate` quitte l'environnement virtuel.

### Gérer les dépendances

* Ajouter une dépendance : `python -m pipenv install <paquet>` (met à jour `Pipfile` et `Pipfile.lock`).
* Mettre à jour les versions : `python -m pipenv update`.
* Ajouter une dépendance de test : `python -m pipenv install --dev <paquet>`.
* Régénérer les fichiers pip après tout changement du lock :
  `python -m pipenv requirements > requirements.txt`, puis `python -m pipenv requirements --dev-only`
  pour obtenir les lignes à reporter dans `requirements-dev.txt` (qui garde sa première ligne `-r requirements.txt`).

### Si une commande ne fonctionne plus (dérive des outils)

Les commandes de ce README ont été validées en décembre 2026. Si un outil a changé :

* Consulter la documentation : [Flask](https://flask.palletsprojects.com/), [Pipenv](https://pipenv.pypa.io/),
  [venv](https://docs.python.org/3/library/venv.html).
* Principe à retenir, indépendant des outils : (1) créer un environnement virtuel Python 3.14,
  (2) y installer les versions de `Pipfile.lock` / `requirements.txt`,
  (3) définir `FLASK_APP=server.py`, (4) lancer `flask run` depuis ce dossier.
* Le point d'entrée est l'objet `app` de `server.py` ; l'application n'a pas d'autre configuration.

## 4. Fonctionnement actuel

L'application s'appuie sur des [fichiers JSON](https://www.tutorialspoint.com/json/json_quick_guide.htm) pour éviter
d'avoir une base de données tant qu'elle n'est pas nécessaire. Ils sont regroupés dans le dossier `data/`, lu
relativement au dossier de lancement (lancer le serveur depuis la racine du projet) :

* `data/competitions.json` : liste des compétitions.
* `data/clubs.json` : liste des clubs et leurs informations. On y trouve les emails acceptés pour la connexion.
* `data/bookings.json` : réservations enregistrées (club, compétition, places commandées, date).

## 5. Tests

### Tests de performance : Locust

Le test de charge de `tests/performance/` se lance à part (pytest ne l'exécute pas), depuis le dossier du projet :

* avec pipenv : `python -m pipenv run python tests/performance/run_load_test.py`
* dans un venv activé : `python tests/performance/run_load_test.py`

Le script démarre lui-même le serveur Flask sur des données de test : les fichiers de `data/` ne sont pas modifiés.
6 utilisateurs connectés en même temps réservent l'un après l'autre, avec 20, 60 puis 180 compétitions à venir.
Les seuils vérifiés sont ceux des spécifications : chargement d'une page en moins de 5 s, mise à jour des points
en moins de 2 s. Les résultats sont écrits dans un dossier `load_test_<date>`, créé à côté du dossier du projet :
un rapport Locust par palier (`locust_report.html`) et la courbe de montée en charge (`scaling_report.html`).

Le framework de tests est [pytest](https://docs.pytest.org/) (installé avec `--dev` / `requirements-dev.txt`).
Lancer la suite depuis le dossier du projet : `python -m pipenv run pytest` (ou `python -m pytest` dans un venv activé).

* `tests/unit/` : une fonction isolée, sans `server.py`.
* `tests/integration/` : la vraie application, via le client de test Flask.
* `tests/functional/` : parcours utilisateur de bout en bout, dans un vrai navigateur piloté par
  [Playwright](https://playwright.dev/python/) (`pytest-playwright`), sur un vrai serveur lancé par la fixture
  `live_server`. Après l'installation des dépendances de dev, installer le navigateur une fois :
  `python -m playwright install chromium`. Voir le navigateur pendant les tests : `pytest tests/functional --headed`.

### Couverture de tests : pytest-cov

La couverture (instructions et branches) du serveur et des services se mesure avec
[pytest-cov](https://pytest-cov.readthedocs.io/) :

* Rapport dans le terminal : `python -m pipenv run pytest --cov=server --cov=services --cov-branch --cov-report=term-missing`
* Rapport HTML : ajouter `--cov-report=html`, puis ouvrir `htmlcov/index.html` (dossier ignoré par git).

### Qualité du code : flake8

[flake8](https://flake8.pycqa.org/) est configuré dans `.flake8`, avec le plugin `flake8-docstrings` :
docstring obligatoire pour les modules, les packages (`__init__.py` compris), les classes (une phrase courte),
les méthodes et les fonctions. Les arguments ne sont pas documentés : les annotations de type suffisent.
Les fichiers qui ne sont pas les nôtres (venvs, migrations, sorties d'outils) sont exclus.

* Rapport dans le terminal : `python -m pipenv run flake8`
* Rapport HTML (plugin `flake8-html`) : `python -m pipenv run flake8 --format=html`,
  puis ouvrir `flake8_report/index.html` (dossier ignoré par git).

Il faut aussi mesurer la couverture avec le module [coverage](https://coverage.readthedocs.io/) (pas encore installé).
