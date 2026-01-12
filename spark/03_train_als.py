#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator

HDFS_CURATED = "hdfs://namenode:8020/data/movielens/curated"


def main():
    spark = (
        SparkSession.builder
        .appName("03_train_als")
        # configs utiles mémoire (driver local)
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.default.parallelism", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    ratings_path = f"{HDFS_CURATED}/ratings_parquet"
    ratings_raw = spark.read.parquet(ratings_path)

    # ✅ tes colonnes sont: user_id, movie_id, rating
    ratings = (
        ratings_raw.select(
            F.col("user_id").cast("int").alias("userId"),
            F.col("movie_id").cast("int").alias("movieId"),
            F.col("rating").cast("float").alias("rating")
        )
        .na.drop(subset=["userId", "movieId", "rating"])
        .repartition(8)   # réduit la pression mémoire (au lieu de partitions énormes)
    )

    train, test = ratings.randomSplit([0.8, 0.2], seed=42)

    # ✅ ALS plus léger (rank ↓, partitions ↓)
    als = ALS(
        userCol="userId",
        itemCol="movieId",
        ratingCol="rating",
        coldStartStrategy="drop",
        nonnegative=True,
        implicitPrefs=False,
        rank=10,          # ↓
        maxIter=5,        # ↓
        regParam=0.1,
        numUserBlocks=8,  # ↓ taille des blocks
        numItemBlocks=8
    )

    model = als.fit(train)

    preds = model.transform(test)
    rmse = RegressionEvaluator(
        metricName="rmse",
        labelCol="rating",
        predictionCol="prediction"
    ).evaluate(preds)

    print(f"✅ ALS OK | RMSE={rmse}")

    # ✅ save factors
    model.userFactors.write.mode("overwrite").parquet(f"{HDFS_CURATED}/als_user_factors")
    model.itemFactors.write.mode("overwrite").parquet(f"{HDFS_CURATED}/als_item_factors")
    print("✅ Saved: als_user_factors + als_item_factors")

    spark.stop()


if __name__ == "__main__":
    main()
