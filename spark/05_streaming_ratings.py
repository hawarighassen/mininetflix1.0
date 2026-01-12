from pyspark.sql.types import StructType, StructField, IntegerType, LongType
from pyspark.sql.functions import col, from_unixtime, to_timestamp, window, count, avg
from common import build_spark, POSTGRES_URL, jdbc_props, HDFS_CURATED

def main():
    spark = build_spark("05_streaming_ratings")

    schema = StructType([
        StructField("user_id", IntegerType(), True),
        StructField("movie_id", IntegerType(), True),
        StructField("rating", IntegerType(), True),
        StructField("ts", LongType(), True),
    ])

    movies = spark.read.parquet(f"{HDFS_CURATED}/movies_parquet")

    # Stream source: new CSV files arriving in /opt/data/streaming_in
    stream = (
        spark.readStream
        .schema(schema)
        .option("sep", ",")
        .csv("/opt/data/streaming_in")
        .withColumn("event_time", to_timestamp(from_unixtime(col("ts"))))
        .filter((col("rating") >= 1) & (col("rating") <= 5))
    )

    # 1) ratings per minute
    per_min = (
        stream
        .groupBy(window(col("event_time"), "1 minute").alias("w"))
        .agg(count("*").alias("cnt"))
        .select(col("w.start").alias("minute"), col("cnt"))
    )

    def write_per_min(batch_df, epoch_id):
        batch_df.write.jdbc(POSTGRES_URL, "streaming_ratings_per_min", mode="append", properties=jdbc_props())

    q1 = (
        per_min.writeStream
        .foreachBatch(write_per_min)
        .outputMode("update")
        .start()
    )

    # 2) top movies live (window 10 minutes, slide 1 minute)
    top_live = (
        stream
        .groupBy(window(col("event_time"), "10 minutes", "1 minute").alias("w"), col("movie_id"))
        .agg(avg("rating").alias("avg_rating"), count("*").alias("n_ratings"))
        .join(movies, "movie_id", "left")
        .select(col("w.start").alias("window_start"),
                col("w.end").alias("window_end"),
                col("movie_id"),
                col("title"),
                col("avg_rating"),
                col("n_ratings"))
    )

    def write_top_live(batch_df, epoch_id):
        # overwrite table each micro-batch for simplicity
        batch_df.write.jdbc(POSTGRES_URL, "top_movies_live", mode="overwrite", properties=jdbc_props())

    q2 = (
        top_live.writeStream
        .foreachBatch(write_top_live)
        .outputMode("complete")
        .start()
    )

    # await
    spark.streams.awaitAnyTermination()

if __name__ == "__main__":
    main()
