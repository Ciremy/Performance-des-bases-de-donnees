import psycopg2
import os
import time
import threading
from dotenv import load_dotenv

load_dotenv()

# Configuration du stress
CONCURRENT_THREADS = 15 # On augmente pour saturer les connexions
DURATION = 200000

def heavy_query_task(thread_id):
    try:
        conn = psycopg2.connect(
            host=os.getenv("PG_HOST"),
            port=os.getenv("PG_PORT"),
            database=os.getenv("PG_DB"),
            user=os.getenv("PG_USER"),
            password=os.getenv("PG_PASSWORD")
        )
        cursor = conn.cursor()
        
        # Liste de villes pour varier les requêtes et éviter trop de cache
        cities_to_test = ['Paris', 'Tokyo', 'New York', 'Bayonne', 'Madrid', 'Jakarta']
        
        start_time = time.time()
        count = 0
        while time.time() - start_time < DURATION:
            # Cette requête est parfaite pour l'index : 
            # Sans index : Scan de 500 000 lignes à chaque fois.
            # Avec index : Accès instantané aux lignes de la ville.
            city = cities_to_test[count % len(cities_to_test)]
            cursor.execute("""
                SELECT 
                    city, 
                    AVG(temp), 
                    MAX(humidity), 
                    COUNT(*) 
                FROM weather_data 
                WHERE city = %s
                GROUP BY city;
            """, (city,))
            cursor.fetchall()
            count += 1
            
        cursor.close()
        conn.close()
        print(f"🧵 Thread {thread_id} terminé ({count} requêtes traitées)")
    except Exception as e:
        print(f"💥 Erreur Thread {thread_id}: {e}")

def run_violent_stress():
    print(f"🔥 Lancement du stress-test COMPARATIF ({CONCURRENT_THREADS} threads)...")
    threads = []
    for i in range(CONCURRENT_THREADS):
        t = threading.Thread(target=heavy_query_task, args=(i,))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()

if __name__ == "__main__":
    run_violent_stress()