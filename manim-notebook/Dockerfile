# The Standard and Large notebook servers (Raspberry Pis, arm64): the stock Manim image plus the SQL editor.
#   manimcommunity/manim:v0.19.1   Manim + LaTeX + ffmpeg + JupyterLab, Python 3.11, user manimuser
#   + JupySQL, jupysql-plugin       %%sql on the lakehouse's Trino and Spark Connect, and the Lakehouse sidebar
#                                  (sql-editor/, shared with pytorch-manim)
#   + jupyterhub 5.5.4             the single-user server (the hub used to pip-install it into each home on first start)
# Build context: the repository root (docker build -f manim-notebook/Dockerfile .).
FROM manimcommunity/manim:v0.19.1

LABEL org.opencontainers.image.source="https://github.com/Pradeep39/jupyter-images" \
      org.opencontainers.image.description="Manim 0.19.1 + JupySQL and a Lakehouse sidebar (Trino, Spark Connect) for notebooks.pradeepr.cloud"

USER root
COPY sql-editor /tmp/sql-editor
RUN sh /tmp/sql-editor/install.sh \
 && python3 -m pip install --no-cache-dir "jupyterhub==5.5.4" \
 && rm -rf /tmp/sql-editor
USER manimuser
