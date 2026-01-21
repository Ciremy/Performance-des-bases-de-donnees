# Performance des Bases de Données - Masterclass

Ce dépôt regroupe l'ensemble des travaux pratiques dédiés à l'optimisation, la migration et le monitoring des bases de données SQL et NoSQL.

## Structure du Projet

### 📂 [/J1](./J1) : Optimisation SQL & Indexation

Focus sur la gestion de la volumétrie sous PostgreSQL (E-learning App).

- **Schéma Relationnel** : Création de tables pour étudiants, cours, inscriptions et logs.
- **Génération de Masse** : Utilisation de `generate_series` pour injecter **200k** étudiants, **2M** inscriptions et **5M** logs.
- **Benchmarks** : Comparaison des temps d'exécution (Sequential Scan vs Index Scan).
- **Résultats** : Gains massifs sur les recherches ciblées (ex: passage de 196ms à 7ms sur une recherche IP).

### 📂 [/J2](./J2) : Benchmark Comparatif & Migration

Étude de la performance entre les modèles relationnels et orientés documents.

- **PostgreSQL vs MongoDB** : Script d'ingestion de données de football.
- **Stress-tests** : Mesure du débit (writes/sec) et de la latence de lecture.
- **Migration** : Script Python de transfert de données d'un moteur à l'autre via `.env`.

### 📂 [/J3](./J3) : Observabilité & Monitoring (Stack TIG)

Mise en place d'une infrastructure d'analyse en temps réel.

- **Stack Docker** : Prometheus, Grafana, et Postgres Exporter.
- **Monitoring Météo** : Ingestion de 500k données météo mondiales pour visualiser la charge.
- **Stress-test Violent** : Simulation de charge multithreadée pour observer en direct l'effondrement de la latence suite à une optimisation sur Grafana.

## Conclusion du Cours

La performance n'est pas qu'une question de puissance brute, mais de structure (Indexation), de choix de moteur (SQL vs NoSQL) et surtout de visibilité (Monitoring).
