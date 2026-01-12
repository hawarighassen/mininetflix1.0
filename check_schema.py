import psycopg2
import os

PG_HOST = "127.0.0.1"
PG_PORT = 5433
PG_DB = "mininetflix"
PG_USER = "postgres"
PG_PASS = "postgres"

def check_db():
    try:
        conn = psycopg2.connect(
            host=PG_HOST,
            port=PG_PORT,
            dbname=PG_DB,
            user=PG_USER,
            password=PG_PASS
        )
        cur = conn.cursor()
        
        print("--- Tables ---")
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
        tables = cur.fetchall()
        for t in tables:
            print(f"Table: {t[0]}")
            cur.execute(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{t[0]}'")
            cols = cur.fetchall()
            for c in cols:
                print(f"  - {c[0]} ({c[1]})")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_db()
