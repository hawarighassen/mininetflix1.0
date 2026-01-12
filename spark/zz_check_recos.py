from pyspark.sql import SparkSession
from pyspark.sql.functions import col

HDFS = "hdfs://namenode:8020"
PATH = f"{HDFS}/data/movielens/curated/als_recos"

spark = SparkSession.builder.appName("zz_check_recos").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print("📦 Reading:", PATH)
df = spark.read.parquet(PATH)

print("✅ Schema:")
df.printSchema()

print("✅ Count:", df.count())

print("✅ Sample (top 20):")
# adapte selon tes colonnes: user_id/movie_id/title/score
order_cols = []
if "user_id" in df.columns: order_cols.append(col("user_id"))
elif "userId" in df.columns: order_cols.append(col("userId"))

if "score" in df.columns: order_cols.append(col("score").desc())
elif "rating" in df.columns: order_cols.append(col("rating").desc())

df.orderBy(*order_cols).show(20, truncate=False)

spark.stop()
