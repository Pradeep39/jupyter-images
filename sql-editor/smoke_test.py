"""Smoke test for the SQL layer, run in CI inside each image before it is pushed (no cluster there, so the Trino
connection itself is not checked):
1. a real kernel starts with lakehouse_sql loaded: JupySQL's %sql / %%sql and %lakehouse_spark registered;
2. JupyterLab has jupysql-plugin and jupyterlab-sql-explorer enabled, and lakehouse_explorer as a server extension;
3. lakehouse_explorer adds Trino and the "lakehouse" connection to the explorer."""
import json
import os
import subprocess

import nbformat
from nbclient import NotebookClient

os.environ.setdefault("SPARK_REMOTE", "sc://localhost:15002")      # %lakehouse_spark is registered only with a server
nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(
    "ip = get_ipython(); m = ip.magics_manager.magics; print(sorted(ip.extension_manager.loaded)); "
    "print('sql' in m['cell'], 'sql' in m['line'], 'lakehouse_spark' in m['line'])")])
NotebookClient(nb, timeout=180, kernel_name="python3").execute()
out = "".join(o.get("text", "") for o in nb.cells[0].outputs)
print("kernel:", out.strip().replace("\n", " | "))
assert "lakehouse_sql" in out and "True True True" in out, out

ext = subprocess.run(["jupyter", "labextension", "list"], capture_output=True, text=True)
listing = ext.stdout + ext.stderr
# jupysql-plugin 0.4.5 is marked "X" (JupyterLab's dependency-version warning) on 4.5.x, yet its %%sql highlighting
# works (checked in a browser, 2026-12-21): require it enabled, and ipywidgets' extension, which it needs, OK
for name, need_ok in (("jupysql-plugin", False), ("jupyterlab-sql-explorer", True), ("@jupyter-widgets/jupyterlab-manager", True)):
    line = next((l for l in listing.splitlines() if name in l), "")
    print("labextension:", line.strip())
    assert "enabled" in line and ("OK" in line or not need_ok), listing
srv = subprocess.run(["jupyter", "server", "extension", "list"], capture_output=True, text=True)
srv_listing = srv.stdout + srv.stderr
for name in ("jupyterlab_sql_explorer", "lakehouse_explorer"):
    line = next((l for l in srv_listing.splitlines() if l.strip().startswith(name)), "")
    print("server extension:", line.strip())
    assert "enabled" in line, srv_listing

import lakehouse_explorer
lakehouse_explorer._patch()
from jupyterlab_sql_explorer import engine
conns = engine.getDBlist()
print("explorer connections:", conns)
assert any(c["name"] == "lakehouse" and c["subtype"] == 7 for c in conns), conns
print("SQL smoke test: ok")
