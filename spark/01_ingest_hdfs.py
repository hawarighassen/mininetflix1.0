from common import build_spark, HDFS_RAW

def main():
    spark = build_spark("01_ingest_hdfs")
    sc = spark.sparkContext

    raw_local = "/opt/data/raw"
    ratings_local = f"{raw_local}/ratings.csv"
    movies_local = f"{raw_local}/movies.csv"

    hconf = sc._jsc.hadoopConfiguration()
    fs = sc._jvm.org.apache.hadoop.fs.FileSystem.get(hconf)

    def put(local_path: str, hdfs_path: str):
        src = sc._jvm.org.apache.hadoop.fs.Path(local_path)
        dst = sc._jvm.org.apache.hadoop.fs.Path(hdfs_path)
        fs.mkdirs(dst.getParent())
        if fs.exists(dst):
            fs.delete(dst, True)
        fs.copyFromLocalFile(False, True, src, dst)

    put(ratings_local, f"{HDFS_RAW}/ratings.csv")
    put(movies_local, f"{HDFS_RAW}/movies.csv")

    print("✅ Ingestion terminée :", HDFS_RAW)
    spark.stop()

if __name__ == "__main__":
    main()
