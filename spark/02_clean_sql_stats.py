from pyspark.sql.functions import col, count, avg, to_timestamp, desc
from common import build_spark, HDFS_RAW, HDFS_CURATED, POSTGRES_URL, jdbc_props

def main():
    spark = build_spark("02_clean_sql_stats")

    # ratings.csv: userId,movieId,rating,timestamp
    ratings = (
        spark.read
        .option("header", "true")
        .option("inferSchema", "true")
        .csv(f"{HDFS_RAW}/ratings.csv")
        .select(
            col("userId").cast("int").alias("user_id"),
            col("movieId").cast("int").alias("movie_id"),
            col("rating").cast("double").alias("rating"),
            col("timestamp").cast("long").alias("ts")
        )
    )

    # movies.csv: movieId,title,genres
    movies = (
        spark.read
        .option("header", "true")
        .option("inferSchema", "true")
        .csv(f"{HDFS_RAW}/movies.csv")
        .select(
            col("movieId").cast("int").alias("movie_id"),
            col("title").cast("string").alias("title")
        )
    )

    # CLEANING
    clean = (
        ratings.dropna()
        .filter((col("rating") >= 0.5) & (col("rating") <= 5.0))
        .withColumn("event_time", to_timestamp(col("ts")))
    )

    # Save curated
    clean.write.mode("overwrite").parquet(f"{HDFS_CURATED}/ratings_parquet")
    movies.write.mode("overwrite").parquet(f"{HDFS_CURATED}/movies_parquet")

    # STATS 1: distribution ratings
    dist = clean.groupBy("rating").agg(count("*").alias("cnt")).orderBy("rating")
    dist.write.jdbc(POSTGRES_URL, "ratings_distribution", mode="overwrite", properties=jdbc_props())

    # STATS 2: top movies avg (min 200 ratings pour ml-32m)
    joined = clean.join(movies, "movie_id")
    top_avg = (
        joined.groupBy("movie_id", "title")
        .agg(avg("rating").alias("avg_rating"), count("*").alias("n_ratings"))
        .filter(col("n_ratings") >= 200)
        .orderBy(desc("avg_rating"), desc("n_ratings"))
        .limit(50)
    )
    top_avg.write.jdbc(POSTGRES_URL, "top_movies_avg", mode="overwrite", properties=jdbc_props())

    # STATS 3: top movies volume
    top_vol = (
        joined.groupBy("movie_id", "title")
        .agg(count("*").alias("n_ratings"))
        .orderBy(desc("n_ratings"))
        .limit(50)
    )
    top_vol.write.jdbc(POSTGRES_URL, "top_movies_volume", mode="overwrite", properties=jdbc_props())

    print("✅ Cleaning + Stats OK (ml-32m)")
    spark.stop()

if __name__ == "__main__":
    main()
