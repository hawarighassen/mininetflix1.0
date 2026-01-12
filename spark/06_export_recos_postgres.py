from pyspark.sql import SparkSession
from pyspark.sql.functions import col

HDFS = "hdfs://namenode:8020"
RECO_PATH = f"{HDFS}/data/movielens/curated/als_recos"

# ✅ Option A: utiliser la DB par défaut "postgres"
PG_URL = "jdbc:postgresql://postgres:5432/postgres"
PG_USER = "postgres"
PG_PASS = "postgres"

spark = SparkSession.builder.appName("06_export_recos_postgres").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print("📦 Reading recos:", RECO_PATH)
df = spark.read.parquet(RECO_PATH).select(
    col("user_id").cast("int"),
    col("movie_id").cast("int"),
    col("title").cast("string"),
    col("score").cast("float")
)

print("💾 Writing to Postgres table: public.als_recos")
(
    df.write
    .mode("overwrite")
    .format("jdbc")
    .option("url", PG_URL)
    .option("dbtable", "public.als_recos")
    .option("user", PG_USER)
    .option("password", PG_PASS)
    .option("driver", "org.postgresql.Driver")
    .save()
)

print("✅ Export done")
spark.stop()
