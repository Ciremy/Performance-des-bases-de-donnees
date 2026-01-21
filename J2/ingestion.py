import os
import time
import requests
from dotenv import load_dotenv
from pymongo import MongoClient
from datetime import datetime, timedelta

# 1. CHARGEMENT DES CONFIGURATIONS
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
API_KEY = os.getenv("API_KEY")

if not MONGO_URI or not API_KEY:
    raise ValueError("❌ Erreur : MONGO_URI ou API_KEY manquante dans le .env")

# 2. CONNEXION MONGODB
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client['football_manager']
    client.admin.command('ping')
    print("✅ Connexion réussie à MongoDB Atlas")
except Exception as e:
    print(f"❌ Erreur de connexion MongoDB : {e}")
    exit()

# 3. FONCTION : CLASSEMENT ET INFOS LIGUE
def update_standings(league_code="FL1"):
    url = f"https://api.football-data.org/v4/competitions/{league_code}/standings"
    headers = {"X-Auth-Token": API_KEY}

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        data['fetched_at'] = datetime.utcnow()
        db.standings.replace_one({"competition.code": league_code}, data, upsert=True)

        league_info = {
            "api_id": data['competition']['id'],
            "code": data['competition']['code'],
            "name": data['competition']['name'],
            "area": data['area']['name'],
            "emblem": data['competition']['emblem'],
            "current_season": {
                "start": data['season']['startDate'],
                "end": data['season']['endDate']
            },
            "last_updated": datetime.utcnow()
        }
        db.leagues.replace_one({"code": league_code}, league_info, upsert=True)
        print(f"✅ Classement et Infos {league_code} mis à jour.")
        return True
    except Exception as e:
        print(f"❌ Erreur update_standings : {e}")
        return False

# 4. FONCTION : ÉQUIPES ET JOUEURS (SQUAD)
def update_teams_and_players(league_code="FL1"):
    """Récupère les clubs et leurs effectifs complets"""
    url_teams = f"https://api.football-data.org/v4/competitions/{league_code}/teams"
    headers = {"X-Auth-Token": API_KEY}
    
    try:
        response = requests.get(url_teams, headers=headers)
        response.raise_for_status()
        teams_data = response.json().get('teams', [])
        
        print(f"\n👥 Récupération des effectifs pour {len(teams_data)} équipes...")

        for team in teams_data:
            t_id = team['id']
            t_name = team['name']
            
            # Appel spécifique pour avoir le 'squad' (joueurs)
            url_specific = f"https://api.football-data.org/v4/teams/{t_id}"
            res_team = requests.get(url_specific, headers=headers)
            
            if res_team.status_code == 429:
                print("⚠️ Quota atteint, pause de 60s...")
                time.sleep(60)
                res_team = requests.get(url_specific, headers=headers)

            if res_team.status_code == 200:
                full_data = res_team.json()
                db.teams.update_one({"id": t_id}, {"$set": full_data}, upsert=True)
                print(f"  └─ ✅ {t_name} : {len(full_data.get('squad', []))} joueurs.")
            
            # Respect du quota (10 req/min)
            time.sleep(6.1)

    except Exception as e:
        print(f"❌ Erreur update_teams_and_players : {e}")

# 5. FONCTION : RÉCUPÉRATION HISTORIQUE MATCHS
def update_matches_history():
    url = "https://api.football-data.org/v4/matches"
    headers = {"X-Auth-Token": API_KEY}
    
    start_date = datetime(2025, 1, 1)
    end_year = datetime(2025, 12, 31)
    current_start = start_date
    
    print(f"\n📅 Lancement de la récupération des matchs pour 2025...")

    while current_start <= end_year:
        current_end = current_start + timedelta(days=10)
        if current_end > end_year: current_end = end_year

        params = {
            "dateFrom": current_start.strftime('%Y-%m-%d'),
            "dateTo": current_end.strftime('%Y-%m-%d')
        }

        try:
            response = requests.get(url, headers=headers, params=params)
            
            if response.status_code == 429:
                print("⚠️ Quota atteint. Pause de 60s...")
                time.sleep(60)
                continue

            response.raise_for_status()
            matches = response.json().get('matches', [])

            if matches:
                for m in matches:
                    db.matches.update_one({"id": m["id"]}, {"$set": m}, upsert=True)
                print(f"✅ {params['dateFrom']} au {params['dateTo']} : {len(matches)} matchs.")
            
            time.sleep(6.1)

        except Exception as e:
            print(f"❌ Erreur matchs {params['dateFrom']} : {e}")
            break

        current_start = current_end + timedelta(days=1)

# 6. FONCTION : LECTURE
def get_league_info(league_code="FL1"):
    league = db.leagues.find_one({"code": league_code})
    if league:
        print(f"\n🏆 RÉSUMÉ : {league['name']}")
        print(f"📍 Zone : {league['area']}")
        print(f"📅 Mise à jour : {league['last_updated'].strftime('%d/%m/%Y %H:%M')}\n")

# --- EXÉCUTION ---
if __name__ == "__main__":
# Tous les codes de ligues disponibles dans le plan gratuit
    leagueTable = [
        "CL",   # Ligue des Champions
        "EC",   # Championnat d'Europe (Euro)
        "FL1",  # Ligue 1 (France)
        "PL",   # Premier League (Angleterre)
        "ELC",  # Championship (Angleterre D2)
        "PD",   # La Liga (Espagne)
        "SA",   # Serie A (Italie)
        "BL1",  # Bundesliga (Allemagne)
        "DED",  # Eredivisie (Pays-Bas)
        "PPL",  # Primeira Liga (Portugal)
        "BSA"   # Série A (Brésil)
    ]
    for league in leagueTable:
        update_standings(league)
        update_teams_and_players(league)

        update_matches_history()
        get_league_info(league)
    print("🏁 Toutes les données sont en base.")