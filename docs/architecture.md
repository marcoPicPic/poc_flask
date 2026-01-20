# Architecture MVC (POC Flask)

Ce document décrit rapidement l’organisation du code et le rôle de chaque couche.

## Vue d’ensemble

- **Entrée** : `manage.py` appelle `create_app()` et démarre Flask.
- **Configuration** : `app/config.py` définit les profils (dev, test, prod), base de données, cache, i18n.
- **Extensions** : `app/extensions.py` instancie SQLAlchemy et le cache.
- **Modèle** : `app/models/user.py` (entité SQLAlchemy) représente un utilisateur en base.
- **Repository** : `app/repositories/user_repository.py` encapsule les requêtes SQLAlchemy (listage, lecture, sauvegarde, suppression).
- **Service** : `app/services/user_service.py` porte la logique métier (validations, stats pandas/numpy, export CSV) et invalide le cache après mutation.
- **Contrôleurs (controllers)** : `app/controllers/home_controller.py` et `user_controller.py` exposent les routes, orchestrent formulaire → service → templates.
- **Formulaires (forms)** : `app/forms/user.py` regroupe les formulaires Flask-WTF utilisés par les vues.
- **Templates / statiques** : `app/templates/...` (Jinja + Bootstrap) et `app/static/...` pour CSS/JS.
- **Infra** : `infrastructure/postgres/docker-compose.yml` démarre PostgreSQL; `database/changelogs` contient le changelog Liquibase.
- **Scripts** : `scripts/liquibase_runner.py` (wrapper CLI/pyliquibase), `Makefile` (cibles install/run/test/liquibase).
- **Tests** : `tests/` couvre le service et les routes principales.
- **Docs** : `docs/architecture.md` (vue d’ensemble) et `docs/startup.md` (ordre de démarrage).

## Bonnes pratiques Flask appliquées dans le squelette

- **Factory pattern** : `create_app` dans `app/__init__.py` assemble config, extensions, blueprints, CLI/shell.
- **Extensions centralisées** : instances dans `app/extensions.py`, initialisées via `init_app` (pas de logique métier).
- **Enregistrement des routes** : `app/blueprints.py` centralise l’ajout de tous les blueprints pour éviter de gonfler `create_app`.
- **Séparation MVC** :
  - Controllers (blueprints) : orchestrent requête, formulaires, templates.
  - Services : logique métier + validations + stats/cache.
  - Repositories : accès données SQLAlchemy.
  - Models : mapping ORM.
  - Templates : rendu Jinja/Bootstrap.
- **Config par environnement** : classes `DevelopmentConfig`, `TestingConfig`, `ProductionConfig` dans `app/config.py`; `FLASK_CONFIG` pour choisir la classe.
- **Formulaires Flask-WTF** : validations côté serveur, CSRF activé (`csrf` dans `__init__.py`).
- **Tâches annexes isolées** : commandes CLI dans `app/commands/`, blueprints dans `app/blueprints.py`.
- **Migrations DB** : Liquibase (changelog versionné), commandes `make liquibase*`.
- **Tests unitaires** : base SQLite in-memory pour la vitesse, `pytest` + fixtures dans `tests/`.
- **API de package** : les `__init__.py` exposent les objets publics (ex. `from app.services import UserService`) sans y mettre de logique.
- **Sans authentification** : POC accessible directement (CSRF actif), pas de gestion Flask-Login.

## Flux HTTP (exemple)

1. Requête GET `/users/` → `user_controller.list_users` instancie un filtre, appelle `UserService.list_users`.
2. Le service s’appuie sur `UserRepository` pour lire en base, puis renvoie les entités.
3. Le contrôleur rend `templates/users/list.html` avec les données.
4. Sur POST `/users/create`, le contrôleur valide `UserForm`, appelle `UserService.create_user`, puis redirige.

## MV*C* et séparation des rôles

- **Controllers** : orchestrent requête/réponse HTTP, gèrent les formulaires, déclenchent le service, sélectionnent le template.
- **Services** : logique métier, validation métier, calculs (stats, export), invalidation du cache.
- **Repositories** : accès aux données, requêtes SQLAlchemy dédiées.
- **Models** : mapping ORM des tables.
- **Templates** : rendu HTML (Bootstrap).

## Base de données et migrations

- Conteneur Postgres : `make db-up` (port 5433).
- Migrations Liquibase : `make liquibase-validate` (status), `make liquibase` (update). Utilise `database/changelogs/changelog-master.xml`.

## Tests

- `make test` lance pytest (base SQLite in-memory via `TestingConfig`).
- Les tests de routes simulent une session authentifiée minimale si besoin et vérifient les vues principales.
