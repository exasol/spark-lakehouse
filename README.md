# spark-lakehouse

Apache Spark Docker images with the Iceberg or Delta Lake jars baked in. Use them instead of `apache/spark` with
`--packages`, which downloads the jars from Maven Central on every container start, e.g. as Spark Connect server in
integration tests.

| Image | Directory | Contents |
|---|---|---|
| `exadockerci4/spark-lakehouse:spark<spark>-iceberg<iceberg>-r<revision>` | [`iceberg/`](iceberg) | Iceberg, S3, ADLS |
| `exadockerci4/spark-lakehouse:spark<spark>-delta<delta>-uc<uc>-r<revision>` | [`delta/`](delta) | Delta Lake, Unity Catalog Spark connector, S3 |

The packages and their versions are build arguments in each `Dockerfile`. Iceberg and Delta Lake have separate images
because they depend on different versions of shared libraries.

## How the Jars Are Added

* A build stage resolves the packages with `spark-submit --packages`, so the image contains exactly the jars
  `--packages` would download at runtime.
* The jars are in `/opt/spark/lakehouse-jars/` and are loaded through `spark.jars` in
  `/opt/spark/conf/spark-defaults.conf`. As with `--packages`, Spark's own jars take precedence over other versions of
  the same libraries.
* `--jars` and `--packages` given at submit time are added to them. Replacing `/opt/spark/conf` or setting
  `spark.jars` removes them.

## Usage

Use the image like `apache/spark`, without `--packages`:

```yaml
spark:
  image: exadockerci4/spark-lakehouse:<tag>
  command:
    - /opt/spark/bin/spark-submit
    - --conf
    - spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions
    # ... catalog and storage configuration ...
    - --class
    - org.apache.spark.sql.connect.service.SparkConnectServer
```

## Building and Testing

From the repository root, with [uv](https://docs.astral.sh/uv/) installed:

```bash
for format in iceberg delta; do
  docker build -t "exadockerci4/spark-lakehouse:$(scripts/image-tag.sh "$format")" "$format"
  (cd tests && uv run pytest "test_$format.py")
done
```

[`image-tag.sh`](scripts/image-tag.sh) prints the image's current tag. The [end-to-end tests](tests) start the image as a
Spark Connect server with Docker Compose, next to SeaweedFS as S3 storage and the format's catalog: an Iceberg REST
catalog, or Unity Catalog with credentials vended from the SeaweedFS STS. They create, modify and query tables through
the catalog and on S3A paths, without `--packages`. Set `IMAGE` to test another image than the current tag.

## Publishing

The [Spark Images workflow](.github/workflows/spark-images.yml) runs for pull requests and pushes to `main`. It builds
each image for `linux/amd64` and `linux/arm64`, runs the end-to-end tests and, on `main` only, pushes the image to Docker Hub
with the organization secrets `CI4_DOCKERHUB_USERNAME` and `CI4_DOCKERHUB_TOKEN`.

An existing tag is never overwritten: the push is skipped with a warning.

## Versioning

Tags name the version of each component, e.g. `spark4.1.4-iceberg1.12.0-r1` or
`spark4.1.4-delta4.4.1-uc0.7.0-r1`. The versions and the revision are the `ARG` defaults at the top of the image's
`Dockerfile`, and each image has its own:

* **A change to a version in the tag restarts the revision at 1**, e.g. a new Delta Lake release turns
  `spark4.1.4-delta4.4.1-uc0.7.0-r2` into `spark4.1.4-delta4.5.0-uc0.7.0-r1`.
* **Any other change to an image must increase its revision by one**, e.g. a new Hadoop or AWS SDK version or a change
  to `spark-defaults.conf` turns `spark4.1.4-iceberg1.12.0-r1` into `spark4.1.4-iceberg1.12.0-r2`.

When updating versions:

* `HADOOP_VERSION` must match the `hadoop-client-api` jar in the `apache/spark` base image.
* The Iceberg, Delta Lake and Unity Catalog releases must publish artifacts for the Spark minor version, e.g.
  `iceberg-spark-runtime-4.1_2.13`, `delta-spark_4.1_2.13` and `unitycatalog-spark_4.1_2.13` for Spark 4.1.
