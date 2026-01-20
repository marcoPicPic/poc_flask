# Flask MVC POC

POC technique illustrant une application Flask structurée selon une approche MVC, avec persistence PostgreSQL, formulaires Flask-WTF, authentification Flask-User/Flask-Login et intégration Liquibase.

## Stack utilisée

- Python 3.12 (testé)
- Flask 3.1, Flask-WTF, Flask-SQLAlchemy, Flask-User, Flask-Login
- Pandas, NumPy, Flask-Caching, Babel
- PostgreSQL 16 (Docker), Liquibase (via pyliquibase optionnel ou CLI)
- Tests : pytest + pytest-cov

## Structure du projet

```
.
├── app/
│   ├── controllers/       # Blueprints (home, users)
│   ├── forms/             # Formulaires Flask-WTF
│   ├── models/            # Modèles SQLAlchemy
│   ├── repositories/      # Accès aux données
│   ├── services/          # Logique métier (pandas + numpy)
│   ├── templates/         # Layout Bootstrap + vues Jinja
│   ├── static/            # CSS/JS
│   ├── config.py          # Configurations (dev, prod, tests)
│   └── extensions.py      # Instances d’extensions Flask
├── infrastructure/postgres/docker-compose.yml  # Lancement du conteneur PostgreSQL
├── database/changelogs/changelog-master.xml     # Exemple de changelog Liquibase
├── scripts/liquibase_runner.py                  # Wrapper Python pour Liquibase
├── tests/                                       # Tests unitaires/func
├── .env.example                                 # Variables d’environnement à copier
├── requirements.txt
├── Makefile
└── README.md
```

## Démarrage rapide

1. **Cloner les sources** et copier la configuration :

   ```bash
   cp .env.example .env
   ```

2. **Installer les dépendances** dans un virtualenv :

   ```bash
   make install
   ```

3. **Lancer PostgreSQL** via Docker :

   ```bash
   make db-up
   ```

   Le service expose `localhost:5433`. Identifiants par défaut dans `.env`.

4. **Initialiser le schéma** (optionnel mais recommandé) avec Liquibase :

   ```bash
   make liquibase
   ```

5. **Créer un compte administrateur** :

   ```bash
   flask --app manage.py create-admin admin@example.com motdepasse123
   ```

6. **Démarrer l’application** :

   ```bash
   make run
   ```

   Interface disponible sur http://127.0.0.1:5000/. (POC sans authentification : accès direct aux écrans.)

## Tests et qualité

```bash
make test
```

Les tests couvrent le service métier et les routes principales. `pytest-cov` affiche la couverture. Ajoutez vos propres jeux de données dans `tests/`.

## Liquibase & base de données

- Les scripts SQL sont décrits dans `database/changelogs/changelog-master.xml`.
- Le changeSet `002-sales-dashboard` crée les tables `sales_reps` / `customers` / `deals`,
  alimente un jeu de données fictif et expose la vue `v_sales_dashboard` utilisée par le
  dashboard de la page d'accueil.
- `scripts/liquibase_runner.py` utilise `pyliquibase` (optionnel) si disponible et bascule automatiquement sur le CLI officiel sinon.
- Configurez les variables `LIQUIBASE_JDBC_URL`, `LIQUIBASE_USERNAME`, `LIQUIBASE_PASSWORD` (et éventuellement `LIQUIBASE_CLASSPATH`) dans votre `.env`.
- Exemple :

  ```bash
  export LIQUIBASE_CLASSPATH=$HOME/liquibase/lib/postgresql-42.7.4.jar
  # Optionnel : installer pyliquibase si vous ne voulez pas utiliser le binaire
  pip install pyliquibase==2.5.0
  python scripts/liquibase_runner.py --action update
  ```
 - Vérifier les scripts sans appliquer : `make liquibase-validate` (équivalent `liquibase ... status`).

## Notes d’architecture
- **MVC** : Blueprints = contrôleurs, formulaires = vues, services/models = couche métier & domaine.
- **Services** : `UserService` orchestre repository + pandas/numpy pour les statistiques et exports CSV.
- **Caching** : `Flask-Caching` mémorise les statistiques pour 30s pour simuler une couche perf.
- **Internationalisation** : Babel pour le formatage des dates (page d’accueil).
- **Tests** : fixtures Pytest mettent en place une base SQLite in-memory et testent service + routes.

## Aller plus loin

- Ajouter vos migrations Liquibase supplémentaires dans `database/changelogs`.
- Brancher la CI GitLab avec `pytest --cov` et `liquibase validate`.
- Déployer sur OpenShift en packageant la commande `flask run` derrière Apache/WSGI.

## Documentation architecture

Consultez `docs/architecture.md` pour un tour détaillé des répertoires et du flux MVC.
Consultez `docs/startup.md` pour l’ordre chronologique du démarrage (`make run`).
