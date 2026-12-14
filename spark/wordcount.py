from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("dataops-wordcount").getOrCreate()

rows = [
    ("hello",),
    ("world",),
    ("hello",),
    ("dataops",),
    ("world",),
]
df = spark.createDataFrame(rows, ["word"])
counts = df.groupBy("word").count()

counts.write.mode("overwrite").parquet("s3a://curated/wordcount/")
spark.stop()
