import os
import time
import requests
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def init_db():
    # Connexion via le .env
    conn = psycopg2.connect(
        host=os.getenv("PG_HOST"),
        port=os.getenv("PG_PORT"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASSWORD"),
        database=os.getenv("PG_DB")
    )
    cur = conn.cursor()

    # Vérification de l'existence de la table
    cur.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'weather_data'
        );
    """)
    exists = cur.fetchone()[0]

    if not exists:
        print("🆕 Table 'weather_data' inexistante. Création...")
        cur.execute("""
            CREATE TABLE weather_data (
                id SERIAL PRIMARY KEY,
                city VARCHAR(100),
                temp DECIMAL,
                humidity INT,
                pressure INT,
                description VARCHAR(255),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
    else:
        print("✅ La table 'weather_data' existe déjà. Saut de l'initialisation.")
    
    return conn, cur

def fetch_and_store():
    conn, cur = init_db()
    api_key = os.getenv("WEATHER_API_KEY")
    cities = [
        "Paris", "London", "New York", "Tokyo", "Sydney", "Dakar", "Mumbai", "Rio de Janeiro", "Madrid", "Jakarta", 
        "Bayonne", "Rabat", "Berlin", "Rome", "Amsterdam", "Brussels", "Lisbon", "Vienna", "Prague", "Budapest", 
        "Warsaw", "Dublin", "Copenhagen", "Stockholm", "Oslo", "Helsinki", "Athens", "Istanbul", "Moscow", "Zurich", 
        "Geneva", "Barcelona", "Milan", "Munich", "Lyon", "Marseille", "Los Angeles", "Chicago", "Houston", "Toronto", 
        "Montreal", "Vancouver", "Mexico City", "Miami", "San Francisco", "Boston", "Washington", "Las Vegas", "Seattle", "Atlanta", 
        "Buenos Aires", "Santiago", "Lima", "Bogota", "Sao Paulo", "Caracas", "Quito", "Montevideo", "Beijing", "Shanghai", 
        "Hong Kong", "Seoul", "Bangkok", "Singapore", "Kuala Lumpur", "Hanoi", "Manila", "Delhi", "Bangalore", "Dubai", 
        "Abu Dhabi", "Tehran", "Riyadh", "Cairo", "Lagos", "Nairobi", "Cape Town", "Johannesburg", 
        "Casablanca", "Tunis", "Algiers", "Addis Ababa", "Accra", "Melbourne", "Auckland", "Brisbane", "Perth", "Adelaide",
        "Kyoto", "Osaka", "Taipei", "Ho Chi Minh City", "Phnom Penh", "Yangon", "Kathmandu", "Colombo", "Dhaka"
        ]    
    try:
        while True:
            for city in cities:
                url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
                try:
                    response = requests.get(url, timeout=5)
                    
                    # DEBUG : On affiche tout ce qui n'est pas un succès
                    if response.status_code != 200:
                        print(f"❌ Erreur API pour {city} (Code {response.status_code}): {response.text}")
                        continue
                    
                    data = response.json()
                    cur.execute("""
                        INSERT INTO weather_data (city, temp, humidity, pressure, description)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (city, data['main']['temp'], data['main']['humidity'], 
                          data['main']['pressure'], data['weather'][0]['description']))
                    conn.commit()
                    print(f"🌡️ {city}: {data['main']['temp']}°C enregistré.")
                    
                except Exception as e:
                    print(f"💥 Erreur lors du traitement de {city}: {e}")
            
            print("--- Attente de 5 secondes avant la prochaine vague ---") 
    except KeyboardInterrupt:
        print("\n🛑 Arrêt.")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    fetch_and_store()