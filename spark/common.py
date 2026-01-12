import os
from pyspark.sql import SparkSession

HDFS_NAMENODE = "hdfs://namenode:8020"
HDFS_BASE = f"{HDFS_NAMENODE}/data/movielens"
HDFS_RAW = f"{HDFS_BASE}/raw"
HDFS_CURATED = f"{HDFS_BASE}/curated"

POSTGRES_URL = "jdbc:postgresql://postgres:5432/mininetflix"
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")

def build_spark(app_name: str) -> SparkSession:
    return (
        SparkSession.builder
        .appName(app_name)
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )

def jdbc_props():
    return {
        "user": POSTGRES_USER,
        "password": POSTGRES_PASSWORD,
        "driver": "org.postgresql.Driver",
    }
