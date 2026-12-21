"""Smoke test for the SQL editor layer, run in CI inside each image before it is pushed (no cluster there):
1. a real kernel starts with lakehouse_sql loaded and the %%trino and %%sparksql cell magics registered;
2. JupyterLab has the jupyterlab-sql-editor and jupyterlab-lsp extensions enabled;
3. jupyterlab_sql_editor's Trino and Spark SQL language servers load, pointed at the schema files in the user's home;
4. the Database sidebar (jupyterlab-sql-explorer) is on, with Trino and the "lakehouse" connection;
5. the DuckDB kernel runs SQL."""
import json
import os
import subprocess
import sys

import nbformat
from nbclient import NotebookClient

os.environ.setdefault("SPARK_REMOTE", "sc://localhost:15002")      # %%sparksql loads only with a Spark Connect server
nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(
    "ip = get_ipython(); print(sorted(ip.extension_manager.loaded)); "
    "print(sorted(set(ip.magics_manager.magics['cell']) & {'trino', 'sparksql'}))")])
NotebookClient(nb, timeout=120, kernel_name="python3").execute()
out = nb.cells[0].outputs[0]["text"]
print("kernel:", out.strip().replace("\n", " | "))
assert "lakehouse_sql" in out and "'sparksql', 'trino'" in out, out

ext = subprocess.run(["jupyter", "labextension", "list"], capture_output=True, text=True)
listing = ext.stdout + ext.stderr
for name in ("jupyterlab-sql-editor", "@jupyter-lsp/jupyterlab-lsp"):
    line = next((l for l in listing.splitlines() if name in l), "")
    print("labextension:", line.strip())
    assert "enabled" in line and "OK" in line, listing

# 3. jupyterlab_sql_editor's own language servers (Trino and Spark SQL cells) find node and sql-language-server, and
#    their settings point at the schema files in the notebook user's home
import importlib
for mod in ("trino", "sparksql"):
    spec = importlib.import_module(f"jupyterlab_sql_editor.ipython_magic.{mod}.main").load(None)
    print("language server:", sorted(spec))
home = os.environ["NOTEBOOK_HOME"]
for k, db in (("trino", "trinodb"), ("sparksql", "sparkdb")):
    path = os.path.join(sys.prefix, "share/jupyter/lab/settings/overrides.d", f"{k}-lsp.json")
    conn = json.load(open(path))["@jupyter-lsp/jupyterlab-lsp:plugin"]["language_servers"][f"{k}-language-server"]
    filename = conn["serverSettings"]["sqlLanguageServer.connections"][0]["filename"]
    print("schema file for", k, "->", filename)
    assert filename == os.path.join(home, ".local", f"{db}.schema.json"), filename

# 4. the Database sidebar: jupyterlab-sql-explorer on, lakehouse_explorer enabled as a server extension, Trino patched in
srv = subprocess.run(["jupyter", "server", "extension", "list"], capture_output=True, text=True)
srv_listing = srv.stdout + srv.stderr
for name in ("jupyterlab_sql_explorer", "lakehouse_explorer"):
    line = next((l for l in srv_listing.splitlines() if l.strip().startswith(name)), "")
    print("server extension:", line.strip())
    assert "enabled" in line, srv_listing
line = next((l for l in listing.splitlines() if "jupyterlab-sql-explorer" in l), "")
print("labextension:", line.strip())
assert "enabled" in line and "OK" in line, listing
import lakehouse_explorer
lakehouse_explorer._patch()
from jupyterlab_sql_explorer import engine
conns = engine.getDBlist()
print("explorer connections:", conns)
assert any(c["name"] == "lakehouse" and c["subtype"] == 7 for c in conns), conns
assert engine.check_pass("lakehouse") == (True, None)

# 5. the DuckDB kernel runs SQL
nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell("SELECT 6 * 7 AS answer;")])
NotebookClient(nb, timeout=120, kernel_name="duckdb").execute()
outs = json.dumps(nb.cells[0].outputs)
print("duckdb kernel:", outs[:160])
assert "42" in outs, outs
print("SQL editor smoke test: ok")
