#!/bin/sh
# install.sh node|python: jupyterlab_sql_editor and the lakehouse's IPython extension, at image build time.
#   node    (as root) sql-language-server, which jupyter-lsp starts for SQL cells (needs node and npm on PATH)
#   python  (as the user that owns Python's site-packages) the JupyterLab extension, the magics' clients and
#           lakehouse_sql, loaded into every kernel by a system-wide IPython config; NOTEBOOK_HOME is the notebook
#           user's home (the language servers read the schema files the magics write to <home>/.local)
set -eux
HERE=$(cd "$(dirname "$0")" && pwd)
case "$1" in
  node)
    # npm's global folder: jupyterlab_sql_editor's language servers only look there (npm root -g), not in
    # jupyter-lsp's extra_node_roots. A throwaway npm cache: as root in a Jupyter image $HOME is the notebook user's,
    # and a root-owned ~/.npm there breaks the image's fix-permissions.
    export npm_config_update_notifier=false
    npm install -g --cache /tmp/npm-cache sql-language-server@1.7.1
    chmod -R a+rX "$(npm root -g --cache /tmp/npm-cache)/sql-language-server"
    # every npm command also writes logs to ~/.npm: remove it (and the throwaway cache) before the user steps run
    rm -rf /tmp/npm-cache "${HOME:?}/.npm"
    ;;
  python)
    PY=${PYTHON:-python3}
    # the SQL editor (%%trino, %%sparksql) and the Database sidebar: jupyterlab-sql-explorer with Trino and the
    # "lakehouse" connection, from github.com/Pradeep39/lakehouse-explorer (installing it enables its server extension)
    # JupyterLab >= 4.5.6: jupyterlab-lsp 5.3's frontend needs it (on 4.5.0 it never leaves "Initializing...", so SQL
    # cells get neither highlighting nor completion); Notebook moves with it
    "$PY" -m pip install --no-cache-dir "jupyterlab>=4.5.6,<5" "notebook>=7.5,<8" \
      "jupyterlab_sql_editor[trino]==1.10.0" "pyspark-client>=4.1,<4.2" pandas pyarrow \
      "lakehouse-explorer @ https://github.com/Pradeep39/lakehouse-explorer/archive/refs/tags/v0.1.0.tar.gz"
    PREFIX=$("$PY" -c 'import sys; print(sys.prefix)')
    SITE=$("$PY" -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')
    install -m 644 "$HERE/lakehouse_sql.py" "$SITE/lakehouse_sql.py"
    install -d "$PREFIX/etc/ipython" "$PREFIX/etc/jupyter/jupyter_server_config.d"
    install -m 644 "$HERE/ipython_config.py" "$PREFIX/etc/ipython/ipython_config.py"
    install -m 644 "$HERE/ipython_config.py" "$PREFIX/etc/ipython/ipython_kernel_config.py"
    # the extension's own settings overrides point the Trino and Spark language servers at /home/jovyan/.local;
    # rewrite them with this image's home so autocomplete reads the schema files the magics actually write
    HOME_DIR=${NOTEBOOK_HOME:?set NOTEBOOK_HOME to the home of the notebook user}
    OVR="$PREFIX/share/jupyter/lab/settings/overrides.d"
    for k in trino sparksql; do
      db=$([ "$k" = trino ] && echo trinodb || echo sparkdb)
      cat > "$OVR/$k-lsp.json" <<JSON
{"@jupyter-lsp/jupyterlab-lsp:plugin": {"language_servers": {"$k-language-server": {"serverSettings": {
  "sqlLanguageServer.connections": [{"name": "$k-conf", "adapter": "json", "filename": "$HOME_DIR/.local/$db.schema.json"}]}}}}}
JSON
    done
    ;;
  *) echo "usage: install.sh node|python" >&2; exit 2 ;;
esac
