# Comparaison MongoDb Postgres

Objectif du TP : Récupérer des données via API, les intégrer dans MongoDB et PostgreSQL, puis comparer leurs performances. L'étude analyse l'impact des optimisations (indexation) sur les temps d'exécution de chaque moteur.

## Ingestion des données

Collecte des données : L'exécution de python `ingestion.py` récupère les données (joueurs et matchs) par ligue.

Note : Le temps d'exécution est important en raison des quotas de l'API.

Vérification : Le script `python main.py` permet de valider la volumétrie des données importées dans les bases.

## Migration

Migration : Le script `python migrate.py` assure le transfert et la structuration des données de MongoDB vers PostgreSQL.

## Benchmark avant optimisation

Après avoir lancé `python benchmark.py`

| Requête                 | MongoDB (ms) | Postgres (ms) | Écart / Vainqueur |
| :---------------------- | :----------: | :-----------: | :---------------- |
| **Compter Joueurs**     |    18.99     |     20.10     | Égalité           |
| **Filtrer Nationalité** |    12.79     |     5.74      | Postgres (x2)     |
| **Calcul Score > 3**    |    12.76     |     2.49      | Postgres (x5)     |
| **Jointure Match/Team** |    178.37    |     6.55      | Postgres (x27)    |
| **Recherche Texte**     |     2.06     |     11.06     | MongoDB (x5)      |

L'analyse des résultats en local montre une spécialisation marquée de chaque moteur :

Vitesse Brute (MongoDB) : MongoDB domine sur la recherche textuelle (5x plus rapide) et les accès simples. Son architecture "document" est idéale pour la lecture rapide de profils isolés.

Puissance Relationnelle (PostgreSQL) : PostgreSQL écrase MongoDB sur les jointures (27x plus rapide) et les calculs mathématiques. Le moteur SQL est conçu pour croiser les données (Matchs/Équipes/Joueurs) avec une efficacité que le NoSQL ne peut égaler.

Verdict : MongoDB est excellent pour la souplesse et la recherche rapide, mais PostgreSQL est le choix logique pour la performance globale d'une application de statistiques sportives où tout est interconnecté.

## Benchmark après optimisation

On lance `python optimize.py` afin de faire toute nos optimisations sur les 2 bases:

Ensuite on relance `python benchmark.py` afin de voir la différence.

| Requête                 | MongoDB (ms) | Postgres (ms) | Écart / Vainqueur   |
| :---------------------- | :----------: | :-----------: | :------------------ |
| **Compter Joueurs**     |    10.59     |     1.83      | **Postgres (x6)**   |
| **Filtrer Nationalité** |     8.00     |     1.71      | **Postgres (x4)**   |
| **Calcul Score > 3**    |    22.30     |     1.93      | **Postgres (x11)**  |
| **Jointure Match/Team** |    152.17    |     1.57      | **Postgres (x97)**  |
| **Recherche Texte**     |     0.92     |     0.82      | **Égalité (< 1ms)** |

L'impact des index est flagrant :

- L'excellence du SQL : Grâce aux index B-Tree et aux index calculés, PostgreSQL est devenu quasi instantané sur toutes les tâches. Il traite désormais les jointures et les calculs complexes en moins de 2 ms, ce qui est exceptionnel pour une base relationnelle.
- Le boost de MongoDB : MongoDB a divisé ses temps par deux sur le filtrage et la recherche. Il reste le roi de la recherche textuelle, descendant sous la milliseconde ($0.92$ ms), prouvant son efficacité sur les données non structurées.
- La limite structurelle : Malgré l'optimisation, la jointure reste le point faible de MongoDB ($152$ ms). Cela confirme que même indexé, le NoSQL n'est pas nativement conçu pour croiser des tables aussi efficacement qu'un moteur SQL.

## Conclusion

Ce benchmark démontre que le choix d'une base de données dépend de la nature des requêtes :

PostgreSQL (Vainqueur technique) : C'est le moteur le plus équilibré. Grâce à son optimisation relationnelle, il traite les jointures et calculs complexes 100 fois plus vite que MongoDB. Après indexation, il devient quasi instantané sur toutes les tâches.

MongoDB (Vainqueur flexibilité) : Il excelle dans la recherche textuelle et la lecture de documents simples. C'est l'outil idéal pour stocker des données JSON variées et effectuer des recherches par mots-clés rapides.

Leçon apprise : L'indexation est le facteur de performance n°1 après le shéma de la base et l'optimisation des requêtes . Elle permet de passer de résultats en centaines de millisecondes à des résultats quasi immédiats (moins de 2ms), transformant radicalement l'expérience utilisateur.

Piste de recherche : Il serait pertinent d'évaluer la vitesse d'insertion brute des deux bases. En raison de la pipeline ETL obligatoire pour PostgreSQL (structuration et validation des données), MongoDB serait probablement bien plus performant, car il permet l'ingestion directe du JSON brut sans transformation préalable.
