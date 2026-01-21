# Observabilité et Optimisation PostgreSQL

## Objectifs du TP

L'objectif est de mettre en place une infrastructure d'observabilité complète pour surveiller les performances d'une base de données PostgreSQL en temps réel, mesurer l'impact des optimisations (indexation) et simuler des conditions de production via des tests de charge.

Initialement, les données ont été injectées via `python weather_ingest.py`. Pour pallier la lenteur des quotas API et atteindre une volumétrie critique (500 000 entrées) nécessaire au benchmark, nous avons généré des données synthétiques par injection SQL directe :

```sql
INSERT INTO weather_data (city, temp, humidity, pressure, description, timestamp)
SELECT
    (ARRAY[
        'Paris', 'London', 'New York', 'Tokyo', 'Sydney', 'Dakar', 'Mumbai', 'Rio de Janeiro', 'Madrid', 'Jakarta',
        'Bayonne', 'Rabat', 'Berlin', 'Rome', 'Amsterdam', 'Brussels', 'Lisbon', 'Vienna', 'Prague', 'Budapest',
        'Warsaw', 'Dublin', 'Copenhagen', 'Stockholm', 'Oslo', 'Helsinki', 'Athens', 'Istanbul', 'Moscow', 'Zurich',
        'Geneva', 'Barcelona', 'Milan', 'Munich', 'Lyon', 'Marseille', 'Los Angeles', 'Chicago', 'Houston', 'Toronto',
        'Montreal', 'Vancouver', 'Mexico City', 'Miami', 'San Francisco', 'Boston', 'Washington', 'Las Vegas', 'Seattle', 'Atlanta',
        'Buenos Aires', 'Santiago', 'Lima', 'Bogota', 'Sao Paulo', 'Caracas', 'Quito', 'Montevideo', 'Beijing', 'Shanghai',
        'Hong Kong', 'Seoul', 'Bangkok', 'Singapore', 'Kuala Lumpur', 'Hanoi', 'Manila', 'Delhi', 'Bangalore', 'Dubai',
        'Abu Dhabi', 'Tehran', 'Riyadh', 'Cairo', 'Lagos', 'Nairobi', 'Cape Town', 'Johannesburg',
        'Casablanca', 'Tunis', 'Algiers', 'Addis Ababa', 'Accra', 'Melbourne', 'Auckland', 'Brisbane', 'Perth', 'Adelaide',
        'Kyoto', 'Osaka', 'Taipei', 'Ho Chi Minh City', 'Phnom Penh', 'Yangon', 'Kathmandu', 'Colombo', 'Dhaka'
        ])[floor(random() * 99 + 1)] as city,
    (random() * 35)::decimal as temp,
    (floor(random() * 100))::int as humidity,
    (floor(random() * (1050 - 950 + 1) + 950))::int as pressure,
    (ARRAY['clear sky', 'few clouds', 'scattered clouds', 'rain', 'thunderstorm'])[floor(random() * 5 + 1)] as description,
    now() - (random() * interval '30 days') as timestamp
FROM generate_series(1, 500000);
```

## Infrastructure de Monitoring

L'infrastructure a été déployée via Docker Compose, incluant quatre services interconnectés :

PostgreSQL : Stockage des données (500 000 entrées météo générées).

Postgres Exporter : Collecte les métriques internes de la base (Shared Buffers, Transactions, Latence).

Prometheus : Base de données temporelle pour stocker les métriques scrapées toutes les 5 secondes.

Grafana : Interface de visualisation (Dashboard ID: 9628) pour l'analyse des courbes de performance.

## Phase d'Observation : Impact de l'Indexation

Scénario de Test:
Un script de stress-test multithreadé (15 threads simultanés) (lancé avec `python stress-test.py`) a été exécuté pour réaliser des agrégations complexes (AVG, MAX, COUNT) sur une table de 500 000 lignes le tout sans indexation. Ensuite on vient rajouter l'indexation pour voir la différence d'impact sur la base.

![Graph transactions](transactions.png "Graph transactions")

On voit clairement sur le graph le moment ou les indexes on été ajouté.

## Ajout d'alerte

Nous avons configuré une règle d'alerte sur Grafana surveillant le taux de transactions. En définissant un seuil critique et une période d'évaluation de 30 secondes, le système détecte automatiquement les surcharges.

![Alerte](alerte.png "Alerte")

## Conclusion

Pour des flux de données massifs (type IoT météo), une base NoSQL comme MongoDB serait plus performante à l'écriture, tandis que PostgreSQL reste supérieur pour l'analyse complexe grâce à son moteur d'agrégation et ses vues matérialisées.
