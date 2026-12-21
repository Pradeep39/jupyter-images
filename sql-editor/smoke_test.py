"""Smoke test for the SQL editor layer, run in CI inside each image before it is pushed (no cluster there):
1. a real kernel starts with lakehouse_sql loaded and the %%trino and %%sparksql cell magics registered;
2. JupyterLab has the jupyterlab-sql-editor and jupyterlab-lsp extensions enabled;
3. jupyter-lsp finds sql-language-server for autocomplete."""
import json
import os
import subprocess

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

from jupyter_lsp import LanguageServerManager
cfg = json.load(open(os.path.join(os.sys.prefix, "etc/jupyter/jupyter_server_config.d/lakehouse-sql-language-server.json")))
m = LanguageServerManager(extra_node_roots=cfg["LanguageServerManager"]["extra_node_roots"])
m.initialize()
print("language servers:", sorted(m.language_servers))
assert "sql-language-server" in m.language_servers, m.language_servers
print("SQL editor smoke test: ok")
