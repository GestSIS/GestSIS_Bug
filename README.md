# GestSIS_Bug

Configuration et déploiement de l'instance [Bugsink](https://www.bugsink.com/) de GestSIS : [bugsink.gestsis.ch](https://bugsink.gestsis.ch).

Bugsink collecte les erreurs des applications GestSIS. Il est compatible avec les SDK Sentry. Ce dépôt ne contient pas le code de Bugsink, seulement sa version, sa configuration et son déploiement.

> **Il n'y a pas d'environnement de test : tout ce qui arrive sur `main` est déployé en production.**

## Fonctionnement

- Bugsink est une application Django, lancée par Passenger sur l'hébergement web.
- Les données sont dans MySQL. La base SQLite `snappea` ne sert qu'à la file de tâches de Bugsink.
- Aucun processus ne tourne en arrière-plan : les événements sont traités dès leur réception (`TASK_ALWAYS_EAGER` et `DIGEST_IMMEDIATELY`).
- Les événements sont supprimés après 180 jours (`MAX_EVENT_AGE_DAYS`), car ils peuvent contenir des données personnelles. Les issues sont conservées.

## Fichiers

| Fichier                      | Rôle                                            |
| ---------------------------- | ----------------------------------------------- |
| `bugsink_conf.py`            | Configuration de Bugsink                        |
| `pyproject.toml`, `uv.lock`  | Dépendances, verrouillées avec leurs empreintes |
| `passenger_wsgi.py`          | Point d'entrée de Passenger                     |
| `cron.sh`                    | Nettoyage quotidien                             |
| `.github/workflows/main.yml` | Déploiement                                     |

## Configuration

Les valeurs propres au serveur sont dans un fichier `.env`, à la racine du projet. Il n'est jamais commité.

| Variable                                                                                | Contenu                                                                                     |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `SECRET_KEY`                                                                            | Clé secrète de Django                                                                       |
| `BASE_URL`                                                                              | URL publique, sans `/` final                                                                |
| `ALLOWED_HOSTS`                                                                         | Facultatif, noms d'hôte acceptés, séparés par des virgules. Déduit de `BASE_URL` par défaut |
| `DATABASE_NAME`, `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_PORT` | Connexion MySQL                                                                             |
| `EMAIL_BACKEND`                                                                         | `django.core.mail.backends.smtp.EmailBackend` pour un envoi SMTP                            |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`                    | Serveur SMTP                                                                                |
| `EMAIL_USE_SSL`, `EMAIL_USE_TLS`                                                        | `true` ou `false`, une seule des deux à `true` : SSL pour le port 465, TLS pour le port 587 |
| `SENTRY_DSN`                                                                            | Projet qui reçoit les erreurs de Bugsink lui-même                                           |

Sauf `ALLOWED_HOSTS`, toutes ces variables doivent être présentes : sinon, Bugsink ne démarre pas.

## Déploiement

Chaque push sur `main` lance le workflow, qui se connecte au serveur en SSH puis :

1. récupère le code (`git pull`) ;
2. installe exactement les versions de `uv.lock` (`uv sync --locked`) ;
3. applique les migrations des deux bases ;
4. redémarre l'application (`tmp/restart.txt`).

Si une étape échoue, les suivantes ne sont pas lancées. Le code est alors déjà à jour sur le serveur, mais l'application n'est pas redémarrée.

Après un déploiement, vérifier que [bugsink.gestsis.ch](https://bugsink.gestsis.ch) répond.

## Mettre à jour les dépendances

Dependabot ouvre une PR par semaine. Pour le faire à la main, modifier la version dans `pyproject.toml`, puis :

```bash
uv lock
```

Commiter `pyproject.toml` et `uv.lock` ensemble : le déploiement échoue s'ils ne correspondent pas.


## Maintenance

`cron.sh` est lancé chaque jour par le cron de l'hébergeur. Il exécute `bugsink-manage vacuum`, qui supprime les anciens événements et les fichiers devenus inutiles.

Pour lancer une commande Bugsink à la main, sur le serveur :

```bash
cd ~/apps/bugsink.gestsis.ch
source ~/virtualenv/apps/bugsink.gestsis.ch/3.13/bin/activate
bugsink-manage help
```

## Sécurité

Pour signaler une faille, suivre la [politique de sécurité de GestSIS](https://github.com/GestSIS/.github/blob/main/SECURITY.md).
