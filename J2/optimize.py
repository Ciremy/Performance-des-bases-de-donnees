import os
import psycopg2
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

def optimize_mongo():
    print("🍃 Optimisation de MongoDB...")
    client = MongoClient(os.getenv("MONGO_URI"))
    db = client['football_manager']
    
    # 1. Index sur la nationalité (pour le filtre nationalité)
    db.teams.create_index([("squad.nationality", 1)])
    
    # 2. Index sur le nom du joueur (pour la recherche texte)
    # On crée un index de type 'text' pour des recherches ultra-rapides
    db.teams.create_index([("squad.name", "text")])
    
    # 3. Index sur les IDs pour booster les $lookups (Jointures)
    db.matches.create_index([("homeTeam.id", 1)])
    db.matches.create_index([("awayTeam.id", 1)])
    
    print("✅ Index MongoDB créés.")

def optimize_postgres():
    print("🐘 Optimisation de PostgreSQL...")
    conn = psycopg2.connect(
        host=os.getenv("PG_HOST"),
        port=os.getenv("PG_PORT"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASSWORD"),
        database=os.getenv("PG_DB")
    )
    cursor = conn.cursor()
    
    # 1. Index B-Tree classique sur la nationalité
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_player_nationality ON players(nationality);")
    
    # 2. Index GIN (ou btree avec extension) pour la recherche textuelle ILIKE
    # Pour booster les ILIKE '%nom%', on utilise souvent l'extension pg_trgm
    cursor.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_player_name_trgm ON players USING gin (name gin_trgm_ops);")
    
    # 3. Index sur les clés étrangères (Boost crucial pour les JOINS)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_matches_home_team ON matches(home_team_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_matches_away_team ON matches(away_team_id);")
    
    # 4. Index calculé (Index sur expression) pour le calcul Score > 3
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_total_score ON matches ((score_home + score_away));")
    
    conn.commit()
    cursor.close()
    conn.close()
    print("✅ Index PostgreSQL créés.")

if __name__ == "__main__":
    optimize_mongo()
    optimize_postgres()
    print("\n🚀 Toutes les optimisations sont appliquées. Relance ton benchmark pour voir la différence !")