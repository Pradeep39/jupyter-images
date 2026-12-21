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

## SQL in the notebooks (`sql-editor/`)

Both notebook images carry [JupySQL](https://github.com/ploomber/jupysql) with
[jupysql-plugin](https://github.com/ploomber/jupysql-plugin) (highlighting and formatting of `%%sql` cells), set up by
`lakehouse_sql`, an IPython extension every kernel loads:

```
%%sql                                   -- Trino, catalog "lake" (the default connection), as your JupyterHub user
SELECT * FROM noaa_gold.central_park_daily ORDER BY tmax DESC LIMIT 10

%sqlcmd tables --schema noaa_gold       -- browse: tables, then columns
%sqlcmd columns --table dim_station --schema noaa_gold

%lakehouse_spark                        -- connect your own Spark Connect server (SPARK_REMOTE) as "spark"
%%sql spark
SELECT state, avg(tavg_anomaly_f) FROM lake.noaa_gold.state_annual GROUP BY state
%sql lake                               -- back to Trino
```

`r = %sql SELECT ...` keeps a result; `r.DataFrame()` turns it into pandas. `lakehouse_sql` also names the columns of
Spark Connect results before display (JupySQL draws their table before it knows the names, so they showed as
"Field 1, Field 2").

**Lakehouse sidebar.** [lakehouse-explorer](https://github.com/Pradeep39/lakehouse-explorer) adds a tree of Trino's
catalog `lake` on the left, read as your JupyterHub user: schemas, then Tables / Views, then each table's columns with
their types (partition columns marked **P**), loaded as you expand them. Double-click a table for a `%%sql` cell in
the notebook; right-click it to preview its first 100 rows.

`install.sh` is run by both Dockerfiles; `smoke_test.py` checks each image.
