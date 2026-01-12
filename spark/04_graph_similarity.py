from pyspark.sql.functions import col, explode, sqrt, sum as fsum
from common import build_spark, HDFS_CURATED, POSTGRES_URL, jdbc_props

def cosine_sim_df(df):
    # df: (id, features[array<float>])
    # On calcule norme pour chaque user
    df2 = df.withColumn("feat", col("features"))
    # norme = sqrt(sum(x^2))
    df_norm = df2.select(
        col("id").alias("user_id"),
        col("feat"),
        sqrt(fsum(col("x")*col("x"))).alias("norm")
    )

def main():
    spark = build_spark("04_graph_similarity")

    # userFactors: (id, features)
    uf = spark.read.parquet(f"{HDFS_CURATED}/als_user_factors")

    # --- Construire edges user-user via cosine similarity ---
    # Approche simple (débutant) : on prend un petit sous-ensemble (200 users) pour ne pas exploser.
    uf_small = uf.filter(col("id") <= 200)

    # Convert features array -> columns via explode+posexplode est possible,
    # mais plus simple: UDF cosine serait plus clair. On fait une version simple UDF.

    from pyspark.sql.types import DoubleType
    from pyspark.sql.functions import udf

    def cosine(a, b):
        import math
        dot = 0.0
        na = 0.0
        nb = 0.0
        for x, y in zip(a, b):
            dot += float(x) * float(y)
            na += float(x) * float(x)
            nb += float(y) * float(y)
        if na == 0 or nb == 0:
            return 0.0
        return dot / (math.sqrt(na) * math.sqrt(nb))

    cosine_udf = udf(cosine, DoubleType())

    a = uf_small.select(col("id").alias("src"), col("features").alias("fa"))
    b = uf_small.select(col("id").alias("dst"), col("features").alias("fb"))

    pairs = a.crossJoin(b).filter(col("src") < col("dst"))
    edges = pairs.withColumn("similarity", cosine_udf(col("fa"), col("fb"))).select("src", "dst", "similarity")

    # seuil + top edges
    edges_f = edges.filter(col("similarity") >= 0.7)

    # GraphFrames
    from graphframes import GraphFrame

    vertices = uf_small.select(col("id").alias("id"))
    g = GraphFrame(vertices, edges_f.select(col("src"), col("dst"), col("similarity")))

    # connected components = clusters
    cc = g.connectedComponents()
    clusters = cc.select(col("id").alias("user_id"), col("component").alias("cluster_id"))

    # save to Postgres
    edges_f.write.jdbc(POSTGRES_URL, "user_similarity_edges", mode="overwrite", properties=jdbc_props())
    clusters.write.jdbc(POSTGRES_URL, "user_clusters", mode="overwrite", properties=jdbc_props())

    print("✅ Graph similarity + clusters OK")
    spark.stop()

if __name__ == "__main__":
    main()
