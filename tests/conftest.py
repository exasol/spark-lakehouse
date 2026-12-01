"""Starts compose.yml for the format of the test module and connects to the image under test with Spark Connect.

The image is $IMAGE, or by default the current tag of the format from scripts/image-tag.sh.
"""

import os
import subprocess
from pathlib import Path

import pytest
from pyspark.sql import SparkSession

TESTS = Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def spark(request):
    fmt = request.module.FORMAT
    image = os.environ.get("IMAGE") or "exadockerci4/spark-lakehouse:" + subprocess.run(
        [TESTS.parent / "scripts" / "image-tag.sh", fmt], check=True, capture_output=True, text=True
    ).stdout.strip()
    compose = ["docker", "compose", "-f", TESTS / "compose.yml", "-p", f"spark-lakehouse-test-{fmt}", "--profile", fmt]
    env = {**os.environ, "IMAGE": image}

    def run(*args):
        return subprocess.run([*compose, *args], env=env, check=True, capture_output=True, text=True).stdout

    try:
        run("up", "--wait", "--quiet-pull")
        port = run("port", f"spark-{fmt}", "15002").strip().rsplit(":", 1)[1]
        session = SparkSession.builder.remote(f"sc://localhost:{port}").getOrCreate()
        try:
            yield session
        finally:
            session.stop()
    except Exception as e:
        print(getattr(e, "stderr", ""), subprocess.run([*compose, "logs"], env=env, capture_output=True, text=True).stdout)
        raise
    finally:
        run("down", "--volumes")
