#!/usr/bin/env bash
# Prints the image tag from the ARG defaults in <format>/Dockerfile:
#   iceberg: spark<spark>-iceberg<iceberg>-r<revision>
#   delta:   spark<spark>-delta<delta>-uc<uc>-r<revision>
# Usage: scripts/image-tag.sh iceberg|delta
set -euo pipefail

readonly format="${1:?usage: $0 iceberg|delta}"
readonly dockerfile="$(dirname "$0")/../${format}/Dockerfile"

[[ -f "$dockerfile" ]] || { echo "No Dockerfile for format '$format': $dockerfile" >&2; exit 2; }

arg_default() {
    local value
    value="$(sed -n "s/^ARG $1=//p" "$dockerfile")"
    [[ -n "$value" ]] || { echo "No 'ARG $1=' default in $dockerfile" >&2; exit 1; }
    echo "$value"
}

tag="spark$(arg_default SPARK_VERSION)"
case "$format" in
    iceberg) tag+="-iceberg$(arg_default ICEBERG_VERSION)" ;;
    delta) tag+="-delta$(arg_default DELTA_VERSION)-uc$(arg_default UC_VERSION)" ;;
    *) echo "Unknown format '$format', expected iceberg or delta" >&2; exit 2 ;;
esac
revision="$(arg_default IMAGE_REVISION)"
[[ "$revision" =~ ^[1-9][0-9]*$ ]] || { echo "Invalid 'ARG IMAGE_REVISION=' default in $dockerfile" >&2; exit 1; }

echo "${tag}-r${revision}"
