import psycopg2
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Configuration
CONN_STR = "host=127.0.0.1 port=5433 dbname=mininetflix user=postgres password=postgres"
OUTPUT_DIR = "reports"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_data():
    conn = psycopg2.connect(CONN_STR)
    
    # top 10 rated (min 100 votes for relevance)
    top_rated = pd.read_sql("""
        SELECT title, avg_rating, n_ratings 
        FROM top_movies_avg 
        WHERE n_ratings >= 100
        ORDER BY avg_rating DESC 
        LIMIT 10
    """, conn)
    
    # top 10 popular
    top_popular = pd.read_sql("""
        SELECT title, n_ratings
        FROM top_movies_volume 
        ORDER BY n_ratings DESC 
        LIMIT 10
    """, conn)
    
    # distribution
    dist = pd.read_sql("SELECT rating, cnt FROM ratings_distribution ORDER BY rating", conn)
    
    conn.close()
    return top_rated, top_popular, dist

def visualize(top_rated, top_popular, dist):
    sns.set_theme(style="whitegrid")
    
    # 1. Top Rated
    plt.figure(figsize=(12, 6))
    sns.barplot(data=top_rated, x='avg_rating', y='title', palette='viridis')
    plt.title('Top 10 des films les mieux notés (min. 100 votes)')
    plt.xlabel('Note moyenne')
    plt.ylabel('Film')
    plt.xlim(4, 5)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/top_rated.png")
    
    # 2. Top Popular
    plt.figure(figsize=(12, 6))
    sns.barplot(data=top_popular, x='n_ratings', y='title', palette='magma')
    plt.title('Top 10 des films les plus populaires')
    plt.xlabel('Nombre de votes')
    plt.ylabel('Film')
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/top_popular.png")

    # 3. Distribution
    plt.figure(figsize=(10, 5))
    plt.bar(dist['rating'], dist['cnt'], width=0.4, color='skyblue', edgecolor='black')
    plt.title('Répartition des scores globaux')
    plt.xlabel('Note')
    plt.ylabel('Nombre d\'avis')
    plt.xticks([0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5])
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/rating_distribution.png")

def generate_report(top_rated, top_popular, dist):
    print("# 🎬 Rapport d'Analyse Mini Netflix")
    print("\n## 1. Statistiques Globales")
    total_votes = dist['cnt'].sum()
    avg_global = (dist['rating'] * dist['cnt']).sum() / total_votes
    print(f"- **Nombre total d'avis** : {total_votes:,}")
    print(f"- **Note moyenne globale** : {avg_global:.2f}/5")
    
    print("\n## 2. Top 10 des films les mieux notés")
    print("| Rang | Titre | Note Moyenne | Votes |")
    print("|------|-------|--------------|-------|")
    for i, row in top_rated.iterrows():
        print(f"| {i+1} | {row['title']} | {row['avg_rating']:.2f} | {row['n_ratings']} |")
        
    print("\n## 3. Top 10 des films les plus populaires")
    print("| Rang | Titre | Votes |")
    print("|------|-------|-------|")
    for i, row in top_popular.iterrows():
        print(f"| {i+1} | {row['title']} | {row['n_ratings']} |")

    print("\n## 4. Répartition des scores")
    for _, row in dist.iterrows():
        stars = "⭐" * int(row['rating'])
        print(f"- **{row['rating']}** {stars} : {row['cnt']:,} avis")

if __name__ == "__main__":
    try:
        tr, tp, ds = get_data()
        visualize(tr, tp, ds)
        generate_report(tr, tp, ds)
    except Exception as e:
        print(f"Erreur lors de l'analyse : {e}")
