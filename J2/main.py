import os
from dotenv import load_dotenv
from pymongo import MongoClient

# 1. CHARGEMENT DES CONFIGURATIONS
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise ValueError("❌ Erreur : MONGO_URI manquante dans le .env")
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client['football_manager']
    # Test de connexion
    client.admin.command('ping')
    print("✅ Connexion réussie à MongoDB Atlas")
except Exception as e:
    print(f"❌ Erreur de connexion MongoDB : {e}")
    exit()

def show_stats():
    """Affiche le nombre total d'entrées dans chaque collection"""
    print("\n" + "="*35)
    print("📊 ÉTAT DE TA BASE DE DONNÉES")
    print("="*35)
    
    collections = {
        "leagues": "Championnats",
        "standings": "Classements",
        "teams": "Équipes & Clubs",
        "matches": "Matchs (Archives)"
    }
    
    total_docs = 0
    for coll_name, display_name in collections.items():
        count = db[coll_name].count_documents({})
        print(f"🔹 {display_name:<20} : {count:>6} entrées")
        total_docs += count

    print("-" * 35)
    try:
        pipeline = [
            {"$unwind": "$squad"},
            {"$count": "total_players"}
        ]
        player_stats = list(db.teams.aggregate(pipeline))
        
        if player_stats:
            num_players = player_stats[0]['total_players']
            print(f"🏃 Joueurs total détectés  : {num_players:>6}")
        else:
            print(f"🏃 Joueurs total détectés  :      0")
    except Exception:
        print(f"🏃 Joueurs total détectés  :  (N/A)")

    print("="*35)
    print(f"📈 TOTAL DES DOCUMENTS      : {total_docs:>6}")
    print("="*35 + "\n")

if __name__ == "__main__":
    show_stats()