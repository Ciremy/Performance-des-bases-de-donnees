# Performance-des-bases-de-donnees

## Création de la base de donnée

On crée les tables:

```sql
-- 1. Table des Étudiants
CREATE TABLE etudiants (
    id_etudiant SERIAL PRIMARY KEY,
    nom VARCHAR(50) NOT NULL,
    prenom VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    date_inscription TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 2. Table des Cours
CREATE TABLE cours (
    id_cours SERIAL PRIMARY KEY,
    titre VARCHAR(150) NOT NULL,
    description TEXT,
    formateur VARCHAR(100),
    duree_heures INT CHECK (duree_heures > 0)
);

-- 3. Table des Inscriptions
CREATE TABLE inscriptions (
    id_inscription SERIAL PRIMARY KEY,
    id_etudiant INT REFERENCES etudiants(id_etudiant) ON DELETE CASCADE,
    id_cours INT REFERENCES cours(id_cours) ON DELETE CASCADE,
    date_achat TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    statut_progression INT DEFAULT 0 CHECK (statut_progression BETWEEN 0 AND 100),
    UNIQUE(id_etudiant, id_cours)
);

-- 4. Table des Logs de Connexions
CREATE TABLE logs_connexions (
    id_log SERIAL PRIMARY KEY,
    id_etudiant INT REFERENCES etudiants(id_etudiant) ON DELETE CASCADE,
    date_connexion TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    adresse_ip INET,
    appareil VARCHAR(100)
);
```

## Création des données dans la base

On fait une fonction qui génére aléatoirement des données dans la base:

```sql
CREATE OR REPLACE FUNCTION generate_elearning_data()
RETURNS void AS $$
BEGIN
    -- 1. Étudiants
    INSERT INTO etudiants (nom, prenom, email, date_inscription)
    SELECT 'Nom_' || i, 'Prenom_' || i, 'student' || i || '@example.com',
           NOW() - (random() * interval '365 days')
    FROM generate_series(1, 200000) AS i;

    -- 2. Cours
    INSERT INTO cours (titre, description, formateur, duree_heures)
    SELECT 'Cours de ' || i, 'Description ' || i, 'Formateur ' || (floor(random() * 50) + 1),
           (floor(random() * 40) + 5)
    FROM generate_series(1, 1000) AS i;

    -- 3. Inscriptions
    WITH data_inscriptions AS (
        SELECT DISTINCT
            floor(random() * 200000 + 1)::int as eid,
            floor(random() * 1000 + 1)::int as cid
        FROM generate_series(1, 2500000)
        LIMIT 2000000
    )
    INSERT INTO inscriptions (id_etudiant, id_cours, date_achat, statut_progression)
    SELECT eid, cid, NOW() - (random() * interval '180 days'), floor(random() * 101)
    FROM data_inscriptions
    ON CONFLICT (id_etudiant, id_cours) DO NOTHING;

    -- 4. Logs
    WITH data_logs AS (
        SELECT
            floor(random() * 200000 + 1)::int as eid,
            NOW() - (random() * interval '90 days') as d_conn,
            (floor(random()*255) || '.' || floor(random()*255) || '.' || floor(random()*255) || '.' || floor(random()*255))::inet as ip,
            (ARRAY['Windows', 'MacOS', 'iOS', 'Android'])[floor(random() * 4 + 1)] as dev
        FROM generate_series(1, 5000000)
    )
    INSERT INTO logs_connexions (id_etudiant, date_connexion, adresse_ip, appareil)
    SELECT eid, d_conn, ip, dev FROM data_logs;

END;
$$ LANGUAGE plpgsql;

SELECT generate_elearning_data();
```

on test ensuite si la query a bien fonctionné:

```sql
SELECT
    (SELECT COUNT(*) FROM etudiants) AS total_etudiants,
    (SELECT COUNT(*) FROM cours) AS total_cours,
    (SELECT COUNT(*) FROM inscriptions) AS total_inscriptions,
    (SELECT COUNT(*) FROM logs_connexions) AS total_logs;
```

total_cours total_etudiants total_inscriptions total_logs
1000 200000 2000000 5000000

## Test de query non optimisé:

```sql
SELECT * FROM logs_connexions WHERE adresse_ip = '124.8.84.6';
```

Temps d'execution: 196ms

```sql
SELECT COUNT(*) FROM logs_connexions
WHERE date_connexion BETWEEN '2026-01-01' AND '2026-01-31';
```

Temps d'execution: 147ms

```sql
SELECT * FROM etudiants WHERE nom = 'Nom_150000';
```

Temps d'execution: 110ms

```sql
SELECT * FROM inscriptions ORDER BY statut_progression DESC;
```

Temps d'execution: 6.069s

```sql
SELECT id_etudiant FROM logs_connexions WHERE appareil = 'iOS';
```

Temps d'execution: 1910ms

## Création des indexs

```sql
CREATE INDEX idx_logs_connexions_adresse_ip
ON logs_connexions USING btree (adresse_ip);

CREATE INDEX idx_logs_connexions_date_connexion
ON logs_connexions (date_connexion);

CREATE INDEX idx_etudiants_nom
ON etudiants (nom);

CREATE INDEX idx_inscriptions_statut_progression_desc
ON inscriptions (statut_progression DESC);

CREATE INDEX idx_logs_connexions_appareil
ON logs_connexions (appareil);
```

## Test des query après optimisation

```sql
SELECT * FROM logs_connexions WHERE adresse_ip = '124.8.84.6';
```

Temps d'execution: 7ms

```sql
SELECT COUNT(*) FROM logs_connexions
WHERE date_connexion BETWEEN '2026-01-01' AND '2026-01-31';
```

Temps d'execution: 191ms

```sql
SELECT * FROM etudiants WHERE nom = 'Nom_150000';
```

Temps d'execution: 9ms

```sql
SELECT * FROM inscriptions ORDER BY statut_progression DESC;
```

Temps d'execution: 6.35s

```sql
SELECT id_etudiant FROM logs_connexions WHERE appareil = 'iOS';
```

Temps d'execution: 1834ms

## Conclusion

On voit que certaines requêtes ont une enorme variation de temps d'executions tandis que d'autre non.
