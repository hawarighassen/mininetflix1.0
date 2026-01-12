from pyspark.sql import SparkSession
from pyspark.sql.functions import count

HDFS = "hdfs://namenode:8020"
PATH = f"{HDFS}/data/movielens/curated/als_recos"

spark = SparkSession.builder.appName("zz_verify_topn").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

df = spark.read.parquet(PATH)

check = df.groupBy("user_id").agg(count("*").alias("n")).orderBy("n", ascending=False)
check.show(20, truncate=False)

spark.stop()
