FORMAT = "iceberg"


def test_rest_catalog_table_on_s3(spark):
    """Iceberg REST catalog with S3FileIO."""
    spark.sql("CREATE NAMESPACE IF NOT EXISTS rest.db")
    spark.sql("CREATE TABLE rest.db.t (id INT, name STRING) USING iceberg")
    spark.sql("INSERT INTO rest.db.t VALUES (1, 'a'), (2, 'b')")
    spark.sql("DELETE FROM rest.db.t WHERE id = 1")
    assert [tuple(r) for r in spark.sql("SELECT id, name FROM rest.db.t").collect()] == [(2, "b")]


def test_parquet_on_s3a(spark):
    """Hadoop S3A file system."""
    spark.range(3).write.parquet("s3a://warehouse/s3a/parquet")
    assert sorted(r.id for r in spark.read.parquet("s3a://warehouse/s3a/parquet").collect()) == [0, 1, 2]
