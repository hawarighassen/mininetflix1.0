import psycopg2

# Configuration
CONN_STR = "host=127.0.0.1 port=5433 dbname=mininetflix user=postgres password=postgres"

def generate_hybrid():
    conn = psycopg2.connect(CONN_STR)
    cur = conn.cursor()
    
    print("🚀 Génération de recommandations hybrides (ALS + Popularité)...")
    
    # 1. Créer la table hybride
    cur.execute("DROP TABLE IF EXISTS public.hybrid_recommendations")
    cur.execute("""
        CREATE TABLE public.hybrid_recommendations AS
        WITH max_pop AS (
            SELECT MAX(n_ratings) as max_v FROM top_movies_volume
        ),
        scored_recos AS (
            SELECT 
                r.user_id, 
                r.movie_id, 
                r.title, 
                r.score as als_score,
                COALESCE(v.n_ratings, 0) as n_ratings,
                (r.score * 0.7 + (COALESCE(v.n_ratings, 0)::float / (SELECT max_v FROM max_pop) * 5) * 0.3) as hybrid_score
            FROM recommendations r
            LEFT JOIN top_movies_volume v ON r.movie_id = v.movie_id
        )
        SELECT user_id, movie_id, title, hybrid_score as score
        FROM scored_recos
        ORDER BY user_id, hybrid_score DESC
    """)
    
    conn.commit()
    print("✅ Table 'hybrid_recommendations' créée avec succès.")
    
    cur.close()
    conn.close()

if __name__ == "__main__":
    generate_hybrid()
