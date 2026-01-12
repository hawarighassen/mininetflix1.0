from pyspark.sql import SparkSession
from pyspark.sql.functions import col, explode
from pyspark.ml.recommendation import ALS

HDFS = "hdfs://namenode:8020"
CURATED = f"{HDFS}/data/movielens/curated"

RATINGS_PATH = f"{CURATED}/ratings_parquet"
MOVIES_PATH  = f"{CURATED}/movies_parquet"
OUT_PATH     = f"{CURATED}/als_recos"

TOP_N = 10

spark = (
    SparkSession.builder
    .appName("04_generate_recos")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

print("📥 Loading data...")

ratings = spark.read.parquet(RATINGS_PATH).select(
    col("user_id").cast("int"),
    col("movie_id").cast("int"),
    col("rating").cast("float")
)

movies = spark.read.parquet(MOVIES_PATH).select(
    col("movie_id").cast("int"),
    col("title")
)

print("🤖 Training ALS...")
als = ALS(
    userCol="user_id",
    itemCol="movie_id",
    ratingCol="rating",
    coldStartStrategy="drop",
    nonnegative=True,
    rank=20,
    maxIter=10,
    regParam=0.1
)

model = als.fit(ratings)

print(f"🎯 Generating Top {TOP_N} recos per user...")
recs = model.recommendForAllUsers(TOP_N)

flat = (
    recs
    .withColumn("rec", explode(col("recommendations")))
    .select(
        col("user_id"),
        col("rec.movie_id").alias("movie_id"),
        col("rec.rating").alias("score")
    )
)

final_df = (
    flat.join(movies, on="movie_id", how="left")
    .select("user_id", "movie_id", "title", "score")
    .orderBy("user_id", col("score").desc())
)

print("💾 Saving to HDFS:", OUT_PATH)
final_df.write.mode("overwrite").parquet(OUT_PATH)

print("✅ Done. Saved:", OUT_PATH)
spark.stop()
