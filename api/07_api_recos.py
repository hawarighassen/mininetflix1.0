# -*- coding: utf-8 -*-
"""
API de recommandations de films - Mini Netflix BigData
Endpoints:
  - GET /health              → Vérification santé de l'API
  - GET /reco/{user_id}?n=10 → Recommandations pour un user
  - GET /reco/random?n=10    → Recommandations pour un user aléatoire
  - GET /docs                → Documentation Swagger automatique
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi.staticfiles import StaticFiles
import os
from typing import List, Dict, Any
import random

# ========== CONFIGURATION ==========
app = FastAPI(
    title="Mini Netflix - API Recommandations",
    description="API pour récupérer les recommandations de films générées par ALS (Spark)",
    version="1.0.0"
)

# ✅ CORS : Autoriser les appels depuis le front (localhost:5173, localhost:3000, etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En prod, mettre uniquement les URLs autorisées
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Servir les rapports (images)
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports")
if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)
app.mount("/reports", StaticFiles(directory=REPORTS_DIR), name="reports")

# ✅ Configuration PostgreSQL
# On utilise 127.0.0.1 et le port 5433 pour éviter les conflits avec Postgres local
PG_HOST = os.getenv("PG_HOST", "127.0.0.1")
PG_PORT = int(os.getenv("PG_PORT", "5433"))
PG_DB = os.getenv("POSTGRES_DB", "mininetflix")
PG_USER = os.getenv("POSTGRES_USER", "postgres")
PG_PASS = os.getenv("POSTGRES_PASSWORD", "postgres")


# ========== CONNEXION DATABASE ==========
def get_conn():
    """Crée une connexion PostgreSQL avec encodage UTF-8"""
    try:
        conn = psycopg2.connect(
            host=PG_HOST,
            port=PG_PORT,
            dbname=PG_DB,
            user=PG_USER,
            password=PG_PASS,
            connect_timeout=5
        )
        conn.set_client_encoding("UTF8")
        return conn
    except Exception as e:
        print(f"❌ Erreur de connexion DB: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"Impossible de se connecter à la base de données: {str(e)}"
        )


# ========== ENDPOINTS ==========

@app.get("/", tags=["Root"])
def root():
    """Page d'accueil de l'API"""
    return {
        "message": "🎬 Bienvenue sur l'API Mini Netflix BigData",
        "endpoints": {
            "/health": "Vérifier l'état de l'API",
            "/reco/{user_id}?n=10": "Obtenir des recommandations pour un utilisateur",
            "/reco/random?n=10": "Obtenir des recommandations pour un utilisateur aléatoire",
            "/reco/top-movies?n=10": "Les films les mieux notés",
            "/reco/popular?n=10": "Les films les plus populaires",
            "/reco/performance": "Historique RMSE du modèle ALS",
            "/reco/distribution": "Distribution des notes globales",
            "/reco/streaming": "Activité de streaming en temps réel",
            "/reco/hybrid/{user_id}?n=10": "Recommandations boostées par popularité",
            "/reco/stats": "Statistiques globales",
            "/docs": "Documentation Swagger interactive"
        }
    }


@app.get("/reco/performance", tags=["Stats"])
def get_performance():
    """Récupère l'historique de performance (RMSE) du modèle"""
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT run_time, rmse, rank, reg_param FROM public.als_rmse ORDER BY run_time DESC LIMIT 20")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        return []


@app.get("/reco/distribution", tags=["Stats"])
def get_distribution():
    """Récupère la distribution des notes"""
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT rating, cnt FROM public.ratings_distribution ORDER BY rating ASC")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        return []


@app.get("/reco/streaming", tags=["Stats"])
def get_streaming():
    """Récupère l'activité de streaming (ratings par minute)"""
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT minute, cnt FROM public.streaming_ratings_per_min ORDER BY minute DESC LIMIT 30")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        return []


@app.get("/reco/popular", tags=["Stats"])
def get_popular(n: int = 10):
    """Récupère les films les plus notés (populaires)"""
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT movie_id, title, n_ratings FROM public.top_movies_volume ORDER BY n_ratings DESC LIMIT %s", (n,))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        return []


@app.get("/reco/stats", tags=["Stats"])
def get_stats():
    """
    Récupère des statistiques globales sur le système de recommandations
    """
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Nombre total d'utilisateurs uniques ayant des recos
        cur.execute("SELECT COUNT(DISTINCT user_id) as total_users FROM public.recommendations")
        total_users = cur.fetchone()['total_users']
        
        # Nombre total de films uniques recommandés
        cur.execute("SELECT COUNT(DISTINCT movie_id) as total_movies FROM public.recommendations")
        total_movies = cur.fetchone()['total_movies']
        
        # Score moyen global
        cur.execute("SELECT AVG(score) as avg_score FROM public.recommendations")
        avg_score = cur.fetchone()['avg_score']
        
        cur.close()
        conn.close()
        
        return {
            "total_users": total_users,
            "total_movies": total_movies,
            "avg_score": round(float(avg_score), 4) if avg_score else 0
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des stats: {str(e)}")


@app.get("/reco/top-movies", tags=["Stats"])
def get_top_movies(n: int = 10):
    """
    Récupère les films les mieux notés en moyenne dans les recommandations
    """
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT movie_id, title, avg_rating as avg_score, n_ratings as rec_count
            FROM public.top_movies_avg
            ORDER BY avg_score DESC
            LIMIT %s
        """, (n,))
        
        rows = cur.fetchall()
        cur.close()
        conn.close()
        
        return {
            "n": len(rows),
            "results": rows
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des top films: {str(e)}")


@app.get("/health", tags=["Health"])
def health():
    """Vérifie que l'API et la base de données sont opérationnelles"""
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.close()
        conn.close()
        return {
            "status": "ok",
            "database": "connected"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(e)}"
        )


@app.get("/reco/random", tags=["Recommendations"])
def get_random_recommendations(n: int = 10):
    """
    Récupère les N meilleures recommandations pour un utilisateur aléatoire
    """
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # On récupère un user_id au hasard
        cur.execute("SELECT user_id FROM public.recommendations ORDER BY RANDOM() LIMIT 1")
        result = cur.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="Aucune donnée disponible")
        
        random_user_id = result['user_id']
        
        cur.execute("""
            SELECT user_id, movie_id, title, score
            FROM public.recommendations
            WHERE user_id = %s
            ORDER BY score DESC
            LIMIT %s
        """, (random_user_id, n))
        
        rows = cur.fetchall()
        cur.close()
        conn.close()
        
        return {
            "user_id": random_user_id,
            "n": len(rows),
            "results": rows,
            "is_random": True
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")


@app.get("/reco/{user_id}", tags=["Recommendations"])
def get_recommendations(user_id: int, n: int = 10):
    """
    Récupère les N meilleures recommandations pour un utilisateur donné
    """
    if n <= 0:
        raise HTTPException(status_code=400, detail="Le paramètre 'n' doit être supérieur à 0")
    
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT user_id, movie_id, title, score
            FROM public.recommendations
            WHERE user_id = %s
            ORDER BY score DESC
            LIMIT %s
        """, (user_id, n))
        
        rows = cur.fetchall()
        cur.close()
        conn.close()
        
        if len(rows) == 0:
            raise HTTPException(status_code=404, detail=f"Aucune recommandation trouvée pour l'utilisateur {user_id}")
        
        return {
            "user_id": user_id,
            "n": len(rows),
            "results": rows
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")
@app.get("/reco/hybrid/{user_id}", tags=["Recommendations"])
def get_hybrid_recommendations(user_id: int, n: int = 10):
    """Récupère les recommandations hybrides (ALS + Popularité)"""
    try:
        conn = get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("""
            SELECT user_id, movie_id, title, score
            FROM public.hybrid_recommendations
            WHERE user_id = %s
            ORDER BY score DESC
            LIMIT %s
        """, (user_id, n))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        if not rows:
             raise HTTPException(status_code=404, detail="Utilisateur inconnu ou pas de données hybrides")
        return {"user_id": user_id, "n": len(rows), "results": rows, "mode": "hybrid"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur hybride: {str(e)}")
