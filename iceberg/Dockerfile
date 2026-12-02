# syntax=docker/dockerfile:1

# Apache Spark with the Iceberg, S3 and ADLS jars baked in, so containers start without resolving `--packages` from
# Maven Central on every run.
#
# HADOOP_VERSION must match the hadoop-client-api jar shipped in the base image.
# The Iceberg Spark runtime artifact is derived from SPARK_VERSION (e.g. 4.1.4 -> iceberg-spark-runtime-4.1_2.13).

ARG SPARK_VERSION=4.1.4
ARG ICEBERG_VERSION=1.12.0
# Revision, the last part of the image tag (spark<spark>-iceberg<iceberg>-r<revision>).
# Reset it to 1 when a version in the tag changes; increase it with every other change to this image. See ../README.md.
ARG IMAGE_REVISION=2

# The jars are platform-independent, so they are resolved once on the build platform.
FROM --platform=$BUILDPLATFORM apache/spark:${SPARK_VERSION} AS resolver

ARG SPARK_VERSION
ARG ICEBERG_VERSION
ARG SCALA_VERSION=2.13
ARG HADOOP_VERSION=3.4.2
ARG AWS_SDK_VERSION=2.54.18
ARG AZURE_DATALAKE_VERSION=12.28.0

# Resolve the packages with spark-submit itself (running SparkPi as a no-op job), so the jar set is exactly what
# `spark-submit --packages ...` would produce at container start.
# The AWS SDK v2 `bundle` is excluded in favour of the individual SDK modules listed explicitly.
# apache-client is listed explicitly: the S3A client of hadoop-aws needs it, and no other module pulls it in.
RUN SPARK_MINOR="${SPARK_VERSION%.*}" \
    && /opt/spark/bin/spark-submit \
        --packages "\
org.apache.iceberg:iceberg-spark-runtime-${SPARK_MINOR}_${SCALA_VERSION}:${ICEBERG_VERSION},\
org.apache.iceberg:iceberg-aws:${ICEBERG_VERSION},\
org.apache.iceberg:iceberg-azure:${ICEBERG_VERSION},\
org.apache.spark:spark-hadoop-cloud_${SCALA_VERSION}:${SPARK_VERSION},\
org.apache.hadoop:hadoop-aws:${HADOOP_VERSION},\
org.apache.hadoop:hadoop-azure:${HADOOP_VERSION},\
software.amazon.awssdk:apache-client:${AWS_SDK_VERSION},\
software.amazon.awssdk:s3-transfer-manager:${AWS_SDK_VERSION},\
software.amazon.awssdk:kms:${AWS_SDK_VERSION},\
software.amazon.awssdk:sts:${AWS_SDK_VERSION},\
com.azure:azure-storage-file-datalake:${AZURE_DATALAKE_VERSION}" \
        --exclude-packages software.amazon.awssdk:bundle \
        --conf spark.jars.ivy=/tmp/ivy \
        --class org.apache.spark.examples.SparkPi \
        /opt/spark/examples/jars/spark-examples.jar 1 \
    && test -n "$(ls /tmp/ivy/jars/*.jar)"

FROM apache/spark:${SPARK_VERSION}

ARG SPARK_VERSION
ARG ICEBERG_VERSION
ARG IMAGE_REVISION

LABEL org.opencontainers.image.title="exadockerci4/spark-lakehouse" \
      org.opencontainers.image.version="spark${SPARK_VERSION}-iceberg${ICEBERG_VERSION}-r${IMAGE_REVISION}" \
      org.opencontainers.image.description="Apache Spark ${SPARK_VERSION} with Iceberg ${ICEBERG_VERSION}, S3 and ADLS support" \
      org.opencontainers.image.base.name="docker.io/apache/spark:${SPARK_VERSION}" \
      org.opencontainers.image.licenses="Apache-2.0"

# The jars go into a separate directory, not /opt/spark/jars: many of them (Jackson, Netty, commons-*) also exist in
# /opt/spark/jars in other versions. Listing them in `spark.jars` loads them in Spark's child class loader, the same
# way `--packages` does, so Spark's own jars keep precedence.
COPY --from=resolver /tmp/ivy/jars/ /opt/spark/lakehouse-jars/
COPY spark-defaults.conf /opt/spark/conf/spark-defaults.conf
