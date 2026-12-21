# The Standard and Large notebook servers (Raspberry Pis, arm64): the stock Manim image plus the SQL editor.
#   manimcommunity/manim:v0.19.1   Manim + LaTeX + ffmpeg + JupyterLab, Python 3.11, user manimuser
#   + jupyterlab_sql_editor        %%trino and %%sparksql cells with autocomplete (sql-editor/, shared with pytorch-manim)
#   + jupyterhub 5.5.4             the single-user server (the hub used to pip-install it into each home on first start)
# Build context: the repository root (docker build -f manim-notebook/Dockerfile .).
FROM manimcommunity/manim:v0.19.1

LABEL org.opencontainers.image.source="https://github.com/Pradeep39/jupyter-images" \
      org.opencontainers.image.description="Manim 0.19.1 + JupyterLab SQL editor (Trino, Spark Connect) for notebooks.pradeepr.cloud"

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends nodejs npm \
 && apt-get clean && rm -rf /var/lib/apt/lists/*
COPY sql-editor /tmp/sql-editor
ENV NOTEBOOK_HOME=/manim
RUN sh /tmp/sql-editor/install.sh node \
 && sh /tmp/sql-editor/install.sh python \
 && python3 -m pip install --no-cache-dir "jupyterhub==5.5.4" \
 && rm -rf /tmp/sql-editor
USER manimuser
