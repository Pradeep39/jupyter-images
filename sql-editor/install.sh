#!/bin/sh
# install.sh node|python: jupyterlab_sql_editor and the lakehouse's IPython extension, at image build time.
#   node    (as root) sql-language-server, which jupyter-lsp starts for SQL cells (needs node and npm on PATH)
#   python  (as the user that owns Python's site-packages) the JupyterLab extension, the magics' clients and
#           lakehouse_sql, loaded into every kernel by a system-wide IPython config
set -eux
HERE=$(cd "$(dirname "$0")" && pwd)
case "$1" in
  node)
    # a throwaway npm cache: as root in a Jupyter image $HOME is the notebook user's, and a root-owned ~/.npm there
    # breaks the image's fix-permissions
    npm install -g --prefix /opt/sql-language-server --cache /tmp/npm-cache sql-language-server@1.7.1
    rm -rf /tmp/npm-cache
    chmod -R a+rX /opt/sql-language-server
    ;;
  python)
    PY=${PYTHON:-python3}
    "$PY" -m pip install --no-cache-dir "jupyterlab_sql_editor[trino]==1.10.0" "pyspark-client>=4.1,<4.2" pandas pyarrow
    PREFIX=$("$PY" -c 'import sys; print(sys.prefix)')
    SITE=$("$PY" -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')
    install -m 644 "$HERE/lakehouse_sql.py" "$SITE/lakehouse_sql.py"
    install -d "$PREFIX/etc/ipython" "$PREFIX/etc/jupyter/jupyter_server_config.d"
    install -m 644 "$HERE/ipython_config.py" "$PREFIX/etc/ipython/ipython_config.py"
    install -m 644 "$HERE/ipython_config.py" "$PREFIX/etc/ipython/ipython_kernel_config.py"
    install -m 644 "$HERE/jupyter-lsp-node-root.json" \
      "$PREFIX/etc/jupyter/jupyter_server_config.d/lakehouse-sql-language-server.json"
    ;;
  *) echo "usage: install.sh node|python" >&2; exit 2 ;;
esac
