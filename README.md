# jupyter-images

Container images for the notebook servers at notebooks.pradeepr.cloud, the JupyterHub from Part 5 of the
"Build a Private Cloud with System on Chips" series on [pradeepr.cloud](https://pradeepr.cloud).

| Image | For | Contents |
|---|---|---|
| [`ghcr.io/pradeep39/spark-python`](https://github.com/Pradeep39/jupyter-images/pkgs/container/spark-python) | Each notebook user's Spark Connect server and its executors (arm64 and amd64) | Spark 4.1.4 with Python 3.11 and 3.14 (numpy, pandas, pyarrow), matching the notebook images, so Python UDFs work over Spark Connect |
| [`ghcr.io/pradeep39/manim-notebook`](https://github.com/Pradeep39/jupyter-images/pkgs/container/manim-notebook) | The "Standard" and "Large" servers on the Raspberry Pis (arm64) | `manimcommunity/manim:v0.19.1` + the SQL editor + JupyterHub 5.5.4 |
| [`ghcr.io/pradeep39/pytorch-manim`](https://github.com/Pradeep39/jupyter-images/pkgs/container/pytorch-manim) | The "Extra large" server on the RTX 4090 node (amd64) | Jupyter's PyTorch CUDA 12 image + Manim 0.22.1 with LaTeX (`MathTex`), `dvisvgm` and Cairo |

The servers on the Raspberry Pis use `manim-notebook`, the stock `manimcommunity/manim` image plus the SQL editor. Their Python is 3.11; `pytorch-manim`'s is 3.14. Spark Connect runs a notebook's Python UDFs on the
executors' Python, which must be the same minor version, so `spark-python` carries both and each server picks one.

## How it's built

`.github/workflows/pytorch-manim.yml` builds `pytorch-manim/Dockerfile` on every change, then runs
`pytorch-manim/smoke_test.py` inside the new image before pushing it: PyTorch imports, a `MathTex` + `Text` scene
renders, and one of the blog's notebooks runs top to bottom. Only images that pass are pushed, tagged
`<date>-<commit>` (pinned by the hub) and `latest`.

Why an image and not `pip install manim` in the server: pycairo has no Linux wheels and needs the system Cairo
library, and `MathTex` needs `dvisvgm`; both come from apt, which needs root, so they have to be added at build time.
Anything installed inside a running server is also lost when it restarts.

## The SQL editor (`sql-editor/`)

Both notebook images carry [jupyterlab_sql_editor](https://github.com/CybercentreCanada/jupyterlab-sql-editor) and a
small IPython extension, `lakehouse_sql`, that every kernel loads:

```
%%trino --schema noaa_gold -l 10          # Trino, catalog "lake", as your JupyterHub user
SELECT * FROM central_park_daily ORDER BY tmax DESC

%%sparksql -l 10 --view hot               # your own Spark Connect server (SPARK_REMOTE), in memory
SELECT obs_date, tmax FROM lake.noaa_gold.central_park_daily WHERE tmax >= 100
```

Autocomplete of catalogs, tables and columns comes from a schema file each magic writes to `~/.local`: run a cell
with `-r all` once (it regenerates the file and shows no rows), then `tab` or `.` completes names. jupyterlab_sql_editor's
language servers look for sql-language-server only in npm's global folder, and its settings overrides assume
`/home/jovyan`; `install.sh` installs it there and rewrites the overrides with the image's `NOTEBOOK_HOME`. `--dataframe NAME` captures the result
(a Spark DataFrame for `%%sparksql`, pandas for `%%trino`), `-o grid` shows an interactive grid.

**Database sidebar.** [jupyterlab-sql-explorer](https://github.com/groupnotes/jupyterlab-sql-explorer) adds a tree of
schemas, tables (and views) and columns, and a SQL console. It knows MySQL, PostgreSQL, Oracle, Hive and SQLite;
`lakehouse_explorer`, a small server extension, adds Trino and presets the connection "lakehouse" (Trino, catalog
`lake`, as your JupyterHub user), so the Iceberg tables are there with nothing to set up.

**DuckDB kernel.** [duckdb_kernel](https://github.com/suyin1203/duckdb_kernel) (kernels "duckdbSQL" and "duckdb
(Connection)") runs SQL on an in-process DuckDB. It does not reach the Iceberg catalog: DuckDB's Iceberg extension
signs requests (SigV4) only for AWS services, and RustFS's catalog requires signing.

`%%sparksql` is written for classic PySpark with a local JVM; `lakehouse_sql` adds a small shim so it runs on a Spark
Connect session (the session is found and connected on first use, results convert with Connect's own `toPandas()`, and
the Spark UI link is skipped). It also lists two catalogs for the schema file, because jupyterlab_sql_editor 1.10
ignores a single catalog without a comma. `install.sh` is run by both Dockerfiles; `smoke_test.py` checks each image.
