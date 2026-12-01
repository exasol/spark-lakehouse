FORMAT = "delta"


def test_path_table_on_s3a(spark):
    """Delta table by path on the Hadoop S3A file system."""
    path = "s3a://warehouse/delta/path"
    spark.createDataFrame([(1, "a"), (2, "b")], "id INT, name STRING").write.format("delta").save(path)
    spark.sql(f"DELETE FROM delta.`{path}` WHERE id = 1")
    assert [tuple(r) for r in spark.read.format("delta").load(path).collect()] == [(2, "b")]


def test_unity_catalog_table_on_s3(spark):
    """Unity Catalog table, read and written with credentials vended by the catalog."""
    spark.sql(
        "CREATE TABLE unity.default.t (id INT, name STRING) USING delta LOCATION 's3://warehouse/delta/unity'"
    )
    spark.sql("INSERT INTO unity.default.t VALUES (1, 'a'), (2, 'b')")
    spark.sql("DELETE FROM unity.default.t WHERE id = 1")
    assert [tuple(r) for r in spark.sql("SELECT id, name FROM unity.default.t").collect()] == [(2, "b")]
