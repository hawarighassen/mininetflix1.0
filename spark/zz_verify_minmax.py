from pyspark.sql import SparkSession
from pyspark.sql.functions import count, min, max

HDFS = "hdfs://namenode:8020"
PATH = f"{HDFS}/data/movielens/curated/als_recos"

spark = SparkSession.builder.appName("zz_verify_minmax").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

g = spark.read.parquet(PATH).groupBy("user_id").agg(count("*").alias("n"))
g.agg(min("n").alias("min_n"), max("n").alias("max_n")).show()

spark.stop()
