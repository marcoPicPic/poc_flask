# Démarrage de l’application (ordre chronologique)

Ce guide décrit ce qui se passe quand tu lances `make run` (POC Flask) et dans quel ordre les fichiers/méthodes sont exécutés. L’objectif est d’avoir un équivalent « chemin de démarrage » à la Spring (annotations/config), mais en Python/Flask.

## 1) Commande `make run`
- `make run` (voir `Makefile`) exécute `FLASK_APP=manage.py FLASK_ENV=development flask run --debug`.
- Le binaire `flask` (dans `.venv/bin/flask`) se lance en mode debug (reloader activé : deux processus, un principal + un reloader qui surveille les fichiers).

## 2) Résolution de l’app Flask par le CLI
- `flask run` lit `FLASK_APP=manage.py` → il importe `manage.py`.
- `manage.py` contient :
  - `from app import create_app`
  - `app = create_app()`
  - Le `if __name__ == "__main__": app.run()` n’est pas utilisé par `flask run` (c’est le CLI qui sert le WSGI).

## 3) Import `app/__init__.py` et exécution de `create_app`
Dans `app/__init__.py` :
1. **Chargement .env** : `load_dotenv(...)` charge les variables d’environnement locales.
2. **Sélection de la config** : `config_ref = env_config("FLASK_CONFIG", default="app.config.DevelopmentConfig")`.  
   - Par défaut, charge `DevelopmentConfig` depuis `app/config.py`.
3. **Instanciation Flask** : `Flask(__name__, template_folder="templates", static_folder="static")`.
4. **Application de la config** : `app.config.from_object(config_cls)`.
5. **Initialisation des extensions** :
   - `cache.init_app(app)` depuis `app/extensions.py`.
   - `db.init_app(app)` (SQLAlchemy).
   - `csrf.init_app(app)` (protection des formulaires).
6. **Enregistrement des blueprints** (centralisé dans `app/blueprints.py`) :
   - `home_bp` (route `/`) depuis `app/controllers/home_controller.py`.
   - `user_bp` (routes `/users/*`) depuis `app/controllers/user_controller.py`.
7. **Helpers** :
   - `register_shellcontext(app)` : expose `db` et `User` dans `flask shell`.
   - `register_cli(app)` : ajoute la commande `flask create-admin ...`.
8. **Retourne** l’instance `app` au CLI Flask.

## 4) Serveur de développement
- Flask lance le serveur intégré (Werkzeug) sur `http://127.0.0.1:5000`.
- Mode debug : en cas de modification de fichier, le reloader relance le process app.

## 5) Cycle d’une requête (exemple)
### GET `/users/`
1. Entrée dans le blueprint `user_bp` → `list_users()`.
2. Création du formulaire de filtre `UserFilterForm`.
3. Appel `UserService.list_users(...)` → `UserRepository.list(...)` → requête SQLAlchemy vers Postgres.
4. Retour des entités `User`, calcul éventuel des stats (cache via `Flask-Caching`).
5. Rendu du template `templates/users/list.html` (Bootstrap) avec les données.

### POST `/users/create`
1. `UserForm` lit les champs du formulaire.
2. Si valide, le contrôleur appelle `UserService.create_user(payload)`.
3. Le service fait validations métiers (unicité email, longueur password) puis persiste via `UserRepository.save`.
4. Invalidation du cache stats.
5. Redirection vers la liste.

## 6) Rôles clés des fichiers (raccourci)
- `manage.py` : point d’entrée référencé par `FLASK_APP`.
- `app/__init__.py` : factory Flask, init extensions, enregistre les blueprints.
- `app/config.py` : classes de config (dev/test/prod) et URLs DB.
- `app/extensions.py` : instances d’extensions (cache, db, csrf).
- `app/controllers/*.py` : routes (contrôleurs).
- `app/services/*.py` : logique métier, cache, stats pandas/numpy, exports.
- `app/repositories/*.py` : accès DB via SQLAlchemy.
- `app/models/*.py` : mapping ORM (ex. `User`).
- `app/forms/*.py` : formulaires Flask-WTF (validation côté serveur).
- `app/templates/` : vues Jinja + Bootstrap.
- `infrastructure/postgres/docker-compose.yml` : conteneur Postgres (port 5433).
- `database/changelogs/` : changelog Liquibase (SQL versioning).
- `scripts/liquibase_runner.py` : wrapper Liquibase (CLI ou pyliquibase).
- `tests/` : Pytest (service + routes).
- `app/commands/` : commandes CLI (ex. `create-admin`).
- `app/controllers/__init__.py`, `services/__init__.py`, etc. : exposent l’API publique des packages (imports propres).

## Bonnes pratiques appliquées dans ce squelette
- Factory unique (`create_app`), init des extensions via `init_app`.
- Enregistrement des blueprints centralisé (`app/blueprints.py`).
- Config par classe (dev/test/prod), sélectionnée par `FLASK_CONFIG`.
- Séparation des couches : controllers, services, repositories, models, forms, templates.
- Commandes CLI isolées dans `app/commands/`.
- Migrations versionnées (Liquibase) et conteneur Postgres dédié pour le dev.

## Points à retenir (différences avec Spring)
- Pas d’annotations : l’assemblage se fait manuellement dans `create_app` (init extensions + register blueprints).
- La config est chargée explicitement (`app.config.from_object`), pas d’injection automatique.
- Les blueprints jouent le rôle des « controllers ».
- Les formulaires (Flask-WTF) assurent la validation et la protection CSRF.
- Le reloader debug relance l’app à chaque changement de fichier.
