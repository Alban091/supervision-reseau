# supervision-reseau
![Tests](https://github.com/Alban091/supervision-reseau/actions/workflows/tests.yml/badge.svg)

Application web de supervision réseau : elle vérifie en continu des serveurs, postes et imprimantes, et affiche leur état en temps réel sur un tableau de bord.

Projet Python réalisé à Télécom SudParis par Alban ROBERT et Zakari HADJERES.

## Lancer le projet

Prérequis : Docker (Linux, macOS ou Windows avec Docker Desktop).

```bash
git clone https://github.com/Alban091/supervision-reseau.git
cd supervision-reseau
docker compose up -d
```

L'application est ensuite disponible sur http://localhost:8080.

Pour tout arrêter : `docker compose down`.

## Compte par défaut

`admin` / `projetinfo1A`, créé automatiquement au premier lancement.

## Architecture

- `db` : base PostgreSQL 16
- `web` : application Django servie par Gunicorn
- `supervisor` : boucle de supervision, qui teste tous les équipements toutes les 3 s (ping et ports TCP) et enregistre leur état
- `nginx` : reverse proxy sur le port 8080, qui sert aussi les fichiers statiques et les médias

Au démarrage, le conteneur `web` applique les migrations, copie les fichiers statiques et crée le compte admin s'il n'existe pas, puis remplit l'inventaire avec le parc de test s'il est vide.

Le parc de test, défini dans `parcTest/docker-compose.yml`, démarre avec le reste sur le réseau `10.10.0.0/24` :

| Équipement | Adresse IP | Service |
|---|---|---|
| srv-web | 10.10.0.10 | HTTP (80) |
| srv-ssh | 10.10.0.11 | SSH (22) |
| pc-01 | 10.10.0.12 | aucun |
| printer-01 | 10.10.0.13 | impression (9100) |

Un équipement passe hors ligne après 2 pings ratés de suite. Pour simuler une panne :

```bash
docker stop pc-01
docker start pc-01
```

## Tests

```bash
docker compose exec web python manage.py test
```

## Roadmap

- [x] Projet Django et Docker (PostgreSQL, Gunicorn, Nginx)
- [x] Parc de test Docker
- [x] Modèles et administration
- [x] Supervision ping et TCP
- [x] Tableau de bord en temps réel
- [x] Équipements qui parlent (lot 1)

## Modèle de données

Quatre modèles, dans `monitoring/models.py` :

- **Device** : un équipement du parc (serveur, PC ou imprimante), avec son nom, son adresse IP, un avatar et une personnalité. Son état, ses dates de contrôle et sa dernière latence sont mis à jour par la boucle de supervision.
- **Port** : un port TCP à tester sur un équipement, par exemple 80 pour un serveur web, 22 pour SSH ou 9100 pour une imprimante.
- **StatusChange** : l'historique, avec une ligne à chaque changement d'état d'un équipement.
- **DeviceMessage** : les messages écrits par un équipement quand il tombe ou revient, dans le ton de sa personnalité.

![Graphe des modèles](docs/models.png)

```mermaid
erDiagram
    Device ||--o{ Port : "a des ports"
    Device ||--o{ StatusChange : "a un historique"
    Device ||--o{ DeviceMessage : "écrit des messages"
    Device {
        string name "unique"
        string kind "serveur, PC, imprimante"
        string ip_address "unique"
        string avatar "image, facultative"
        string personality "sérieux, décontracté, râleur, dramatique"
        string status "inconnu, en ligne, hors ligne"
        int consecutive_failures
        datetime last_checked_at
        datetime last_seen_at
        float last_latency_ms "vide = pas de réponse au ping"
    }
    Port {
        int device_id FK
        int number "1 à 65535, unique par équipement"
        string label "HTTP, SSH..."
        bool is_open "vide = pas encore testé"
        datetime last_checked_at
    }
    StatusChange {
        int device_id FK
        string old_status
        string new_status
        datetime changed_at
    }
    DeviceMessage {
        int device_id FK
        string text
        datetime created_at
    }
```
Les avatars par défaut viennent de [Bootstrap Icons](https://icons.getbootstrap.com) (licence MIT).