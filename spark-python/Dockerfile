# Spark 4.1.4 for the notebooks' Spark Connect servers, with the notebook images' Pythons for the executors.
# With Spark Connect a notebook pickles each Python UDF and an executor's Python runs it, and PySpark refuses to
# run it unless both share a minor version. The stock image's Python is 3.10 (Ubuntu 22.04); the notebook images
# run 3.11 (manimcommunity/manim, the Pi servers) and 3.14 (pytorch-manim, the GPU server). Each user's Connect
# server picks the one that matches through spark.pyspark.python.
FROM spark:4.1.4-scala2.13-java21-python3-ubuntu

USER root
# uv's Python builds are self-contained and relocatable, so no PPA or compiler is needed
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_PYTHON_INSTALL_DIR=/opt/python
RUN set -eux; \
    uv python install 3.11 3.14; \
    for v in 3.11 3.14; do \
      uv venv --python "$v" "/opt/py$v"; \
      uv pip install --python "/opt/py$v/bin/python" --no-cache numpy pandas pyarrow; \
    done; \
    chmod -R a+rX /opt/python /opt/py3.11 /opt/py3.14; \
    /opt/py3.11/bin/python --version; /opt/py3.14/bin/python --version
USER spark
