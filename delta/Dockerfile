# syntax=docker/dockerfile:1

# Apache Spark with the Delta Lake, Unity Catalog Spark connector and S3 jars baked in, so containers start without
# resolving `--packages` from Maven Central on every run.
#
# HADOOP_VERSION must match the hadoop-client-api jar shipped in the base image.
# The Delta Lake and Unity Catalog artifacts are derived from SPARK_VERSION (e.g. 4.1.4 -> delta-spark_4.1_2.13).

ARG SPARK_VERSION=4.1.4
ARG DELTA_VERSION=4.4.1
ARG UC_VERSION=0.7.0
# Revision, the last part of the image tag (spark<spark>-delta<delta>-uc<uc>-r<revision>).
# Reset it to 1 when a version in the tag changes; increase it with every other change to this image. See ../README.md.
ARG IMAGE_REVISION=2

# The jars are platform-independent, so they are resolved once on the build platform.
FROM --platform=$BUILDPLATFORM apache/spark:${SPARK_VERSION} AS resolver

ARG SPARK_VERSION
ARG DELTA_VERSION
ARG UC_VERSION
ARG SCALA_VERSION=2.13
ARG HADOOP_VERSION=3.4.2
ARG AWS_SDK_VERSION=2.54.18

# Resolve the packages with spark-submit itself (running SparkPi as a no-op job), so the jar set is exactly what
# `spark-submit --packages ...` would produce at container start.
# The AWS SDK v2 `bundle` is excluded in favour of the individual SDK modules listed explicitly.
# apache-client is listed explicitly: the S3A client of hadoop-aws needs it, and no other module pulls it in.
RUN SPARK_MINOR="${SPARK_VERSION%.*}" \
    && /opt/spark/bin/spark-submit \
        --packages "\
io.delta:delta-spark_${SPARK_MINOR}_${SCALA_VERSION}:${DELTA_VERSION},\
io.unitycatalog:unitycatalog-spark_${SPARK_MINOR}_${SCALA_VERSION}:${UC_VERSION},\
org.apache.hadoop:hadoop-aws:${HADOOP_VERSION},\
software.amazon.awssdk:apache-client:${AWS_SDK_VERSION},\
software.amazon.awssdk:s3-transfer-manager:${AWS_SDK_VERSION}" \
        --exclude-packages software.amazon.awssdk:bundle \
        --conf spark.jars.ivy=/tmp/ivy \
        --class org.apache.spark.examples.SparkPi \
        /opt/spark/examples/jars/spark-examples.jar 1 \
    && test -n "$(ls /tmp/ivy/jars/*.jar)"

FROM apache/spark:${SPARK_VERSION}

ARG SPARK_VERSION
ARG DELTA_VERSION
ARG UC_VERSION
ARG IMAGE_REVISION

LABEL org.opencontainers.image.title="exadockerci4/spark-lakehouse" \
      org.opencontainers.image.version="spark${SPARK_VERSION}-delta${DELTA_VERSION}-uc${UC_VERSION}-r${IMAGE_REVISION}" \
      org.opencontainers.image.description="Apache Spark ${SPARK_VERSION} with Delta Lake ${DELTA_VERSION}, Unity Catalog ${UC_VERSION} and S3 support" \
      org.opencontainers.image.base.name="docker.io/apache/spark:${SPARK_VERSION}" \
      org.opencontainers.image.licenses="Apache-2.0"

# The jars go into a separate directory, not /opt/spark/jars: many of them (Jackson, Netty, commons-*) also exist in
# /opt/spark/jars in other versions. Listing them in `spark.jars` loads them in Spark's child class loader, the same
# way `--packages` does, so Spark's own jars keep precedence.
COPY --from=resolver /tmp/ivy/jars/ /opt/spark/lakehouse-jars/
COPY spark-defaults.conf /opt/spark/conf/spark-defaults.conf
