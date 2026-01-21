import os
import time
import psycopg2
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# --- CONNEXIONS ---
mongo_client = MongoClient(os.getenv("MONGO_URI"))
mongo_db = mongo_client['football_manager']

pg_conn = psycopg2.connect(
    host=os.getenv("PG_HOST"),
    port=os.getenv("PG_PORT"),
    user=os.getenv("PG_USER"),
    password=os.getenv("PG_PASSWORD"),
    database=os.getenv("PG_DB")
)
pg_cursor = pg_conn.cursor()

def measure_time(func):
    """Décorateur pour mesurer le temps d'exécution"""
    start = time.perf_counter()
    func()
    end = time.perf_counter()
    return (end - start) * 1000  # Retourne en millisecondes

# --- TEST 1 : Compter tous les joueurs ---
def query_1_mongo():
    list(mongo_db.teams.aggregate([{"$unwind": "$squad"}, {"$count": "total"}]))

def query_1_pg():
    pg_cursor.execute("SELECT COUNT(*) FROM players;")
    pg_cursor.fetchone()

# --- TEST 2 : Trouver les joueurs d'une nationalité (France) ---
def query_2_mongo():
    list(mongo_db.teams.find({"squad.nationality": "France"}))

def query_2_pg():
    pg_cursor.execute("SELECT * FROM players WHERE nationality = 'France';")
    pg_cursor.fetchall()

# --- TEST 3 : Matchs avec plus de 3 buts (Calcul sur colonnes) ---
def query_3_mongo():
    list(mongo_db.matches.find({
        "$expr": { "$gt": [{ "$add": ["$score.fullTime.home", "$score.fullTime.away"] }, 3] }
    }))

def query_3_pg():
    pg_cursor.execute("SELECT * FROM matches WHERE (score_home + score_away) > 3;")
    pg_cursor.fetchall()

# --- TEST 4 : Joindre Matchs et Équipes (Noms des clubs) ---
def query_4_mongo():
    # Simulation de jointure via $lookup
    pipeline = [
        {"$lookup": {
            "from": "teams",
            "localField": "homeTeam.id",
            "foreignField": "id",
            "as": "details"
        }}
    ]
    list(mongo_db.matches.aggregate(pipeline))

def query_4_pg():
    pg_cursor.execute("""
        SELECT m.*, t.name FROM matches m 
        JOIN teams t ON m.home_team_id = t.id;
    """)
    pg_cursor.fetchall()

# --- TEST 5 : Recherche textuelle (Regex vs LIKE) ---
def query_5_mongo():
    list(mongo_db.players.find({"name": {"$regex": "Striker", "$options": "i"}}))

def query_5_pg():
    pg_cursor.execute("SELECT * FROM players WHERE name ILIKE '%Striker%';")
    pg_cursor.fetchall()

# --- EXÉCUTION DU BENCHMARK ---
results = []

tests = [
    ("Compter Joueurs", query_1_mongo, query_1_pg),
    ("Filtrer Nationalité", query_2_mongo, query_2_pg),
    ("Calcul Score > 3", query_3_mongo, query_3_pg),
    ("Jointure Match/Team", query_4_mongo, query_4_pg),
    ("Recherche Texte", query_5_mongo, query_5_pg)
]

print(f"{'Requête':<25} | {'MongoDB (ms)':<15} | {'Postgres (ms)':<15}")
print("-" * 60)

for name, m_func, p_func in tests:
    m_time = measure_time(m_func)
    p_time = measure_time(p_func)
    print(f"{name:<25} | {m_time:>12.2f} | {p_time:>12.2f}")

pg_cursor.close()
pg_conn.close()