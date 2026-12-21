#!/bin/sh
# install.sh: SQL in the notebook images, at build time (as the user that owns Python's site-packages):
#   JupySQL (%sql / %%sql) with jupysql-plugin (highlighting and formatting of %%sql cells; its frontend needs
#   ipywidgets' widget registry, or it fails to activate), set up for the lakehouse
#   by lakehouse_sql, an IPython extension every kernel loads (Trino's catalog "lake" as the default connection,
#   %lakehouse_spark for the user's own Spark Connect server); and the Database sidebar, jupyterlab-sql-explorer with
#   Trino and the "lakehouse" connection from github.com/Pradeep39/lakehouse-explorer (it enables its own extension).
set -eux
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PYTHON:-python3}
"$PY" -m pip install --no-cache-dir "jupyterlab>=4.5.6,<5" "notebook>=7.5,<8" \
  "jupysql==0.11.1" "jupysql-plugin==0.4.5" "ipywidgets>=8" "trino[sqlalchemy]" "pyspark-client>=4.1,<4.2" pandas pyarrow \
  "lakehouse-explorer @ https://github.com/Pradeep39/lakehouse-explorer/archive/refs/tags/v0.1.0.tar.gz"
PREFIX=$("$PY" -c 'import sys; print(sys.prefix)')
SITE=$("$PY" -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')
install -m 644 "$HERE/lakehouse_sql.py" "$SITE/lakehouse_sql.py"
install -d "$PREFIX/etc/ipython"
install -m 644 "$HERE/ipython_config.py" "$PREFIX/etc/ipython/ipython_config.py"
install -m 644 "$HERE/ipython_config.py" "$PREFIX/etc/ipython/ipython_kernel_config.py"
