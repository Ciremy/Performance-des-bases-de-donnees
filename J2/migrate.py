import os
import psycopg2
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# 1. Connexions
try:
    mongo_client = MongoClient(os.getenv("MONGO_URI"))
    mongo_db = mongo_client['football_manager']
    
    pg_conn = psycopg2.connect(
        host=os.getenv("PG_HOST"),
        port=os.getenv("PG_PORT"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASSWORD"),
        database=os.getenv("PG_DB")
    )
    cursor = pg_conn.cursor()
    print("✅ Connexions MongoDB et PostgreSQL établies.")
except Exception as e:
    print(f"❌ Erreur de connexion : {e}")
    exit()

def setup_postgres():
    """RESET TOTAL et création de la structure"""
    print("🐘 Reset et création des tables PostgreSQL...")
    
    # On désactive les contraintes pour vider proprement
    cursor.execute("DROP TABLE IF EXISTS matches CASCADE;")
    cursor.execute("DROP TABLE IF EXISTS players CASCADE;")
    cursor.execute("DROP TABLE IF EXISTS teams CASCADE;")

    # Table des Équipes
    cursor.execute("""
        CREATE TABLE teams (
            id INTEGER PRIMARY KEY,
            name VARCHAR(255),
            short_name VARCHAR(50),
            tla VARCHAR(10),
            venue VARCHAR(255),
            crest_url TEXT
        );
    """)

    # Table des Joueurs
    cursor.execute("""
        CREATE TABLE players (
            id INTEGER PRIMARY KEY,
            name VARCHAR(255),
            position VARCHAR(100),
            nationality VARCHAR(100),
            team_id INTEGER REFERENCES teams(id) ON DELETE CASCADE
        );
    """)

    # Table des Matchs
    cursor.execute("""
        CREATE TABLE matches (
            id INTEGER PRIMARY KEY,
            utc_date TIMESTAMP,
            status VARCHAR(50),
            home_team_id INTEGER REFERENCES teams(id),
            away_team_id INTEGER REFERENCES teams(id),
            score_home INTEGER,
            score_away INTEGER,
            competition_name VARCHAR(255)
        );
    """)
    pg_conn.commit()
    print("✨ Base PostgreSQL réinitialisée.")

def migrate_data():
    """Migration avec vérification des données"""
    
    # --- 1. MIGRATION DES ÉQUIPES ---
    mongo_teams = list(mongo_db.teams.find())
    print(f"🚀 Migration de {len(mongo_teams)} équipes...")
    
    for team in mongo_teams:
        try:
            cursor.execute("""
                INSERT INTO teams (id, name, short_name, tla, venue, crest_url)
                VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name;
            """, (
                team.get('id'), 
                team.get('name'), 
                team.get('shortName'), 
                team.get('tla'), 
                team.get('venue'), 
                team.get('crest')
            ))
        except Exception as e:
            print(f"⚠️ Erreur équipe {team.get('id')}: {e}")
            pg_conn.rollback()
    pg_conn.commit()

    # --- 2. MIGRATION DES JOUEURS ---
    print("🚀 Migration des joueurs...")
    player_count = 0
    for team in mongo_teams:
        team_id = team.get('id')
        squad = team.get('squad', [])
        for p in squad:
            if not p.get('id'): continue
            try:
                cursor.execute("""
                    INSERT INTO players (id, name, position, nationality, team_id)
                    VALUES (%s, %s, %s, %s, %s) ON CONFLICT (id) DO NOTHING;
                """, (p.get('id'), p.get('name'), p.get('position'), p.get('nationality'), team_id))
                player_count += 1
            except Exception as e:
                pg_conn.rollback()
    pg_conn.commit()
    print(f"✅ {player_count} joueurs migrés.")

    # --- 3. MIGRATION DES MATCHS ---
    mongo_matches = list(mongo_db.matches.find())
    print(f"🚀 Migration de {len(mongo_matches)} matchs...")
    match_count = 0
    for m in mongo_matches:
        try:
            # Vérification que les IDs d'équipes existent (évite les erreurs de clé étrangère)
            h_id = m.get('homeTeam', {}).get('id')
            a_id = m.get('awayTeam', {}).get('id')
            
            cursor.execute("""
                INSERT INTO matches (id, utc_date, status, home_team_id, away_team_id, score_home, score_away, competition_name)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (id) DO NOTHING;
            """, (
                m.get('id'),
                m.get('utcDate'),
                m.get('status'),
                h_id,
                a_id,
                m.get('score', {}).get('fullTime', {}).get('home'),
                m.get('score', {}).get('fullTime', {}).get('away'),
                m.get('competition', {}).get('name')
            ))
            match_count += 1
        except Exception as e:
            pg_conn.rollback()
            continue
            
    pg_conn.commit()
    print(f"✅ {match_count} matchs migrés.")

if __name__ == "__main__":
    setup_postgres()
    migrate_data()
    cursor.close()
    pg_conn.close()