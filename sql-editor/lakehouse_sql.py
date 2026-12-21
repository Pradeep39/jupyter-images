"""IPython extension: jupyterlab_sql_editor's %%trino and %%sparksql magics, set up for the lakehouse.

    %%trino      Trino (trino.lakehouse.svc:8080), catalog "lake", as the JupyterHub user
    %%sparksql   your own Spark Connect server (SPARK_REMOTE), connected on first use

The image loads it into every kernel (IPython's ipython_config.py), so the magics are there with no setup.
%%sparksql needs a small shim: the extension expects classic PySpark (a local JVM) and these notebooks use Spark Connect.
"""
import os

TRINO = {"host": "trino.lakehouse.svc", "port": 8080, "httpScheme": "http"}
# jupyterlab_sql_editor only honours a list with a comma in it (a single catalog falls back to the default), so two
CATALOGS_TRINO = "lake,system"
CATALOGS_SPARK = "lake,spark_catalog"


def _spark_connect_shim():
    """Make %%sparksql work on a Spark Connect session (pyspark-client, no JVM)."""
    from pyspark.sql import SparkSession
    import jupyterlab_sql_editor.ipython_magic.sparksql.sparksql as sq
    import jupyterlab_sql_editor.ipython_magic.sparksql.sparkdf as sdf

    def session(self, *args, **kwargs):
        # connect on first use, to the user's own server (SPARK_REMOTE), not at kernel start
        spark = SparkSession.builder.getOrCreate()
        SparkSession._instantiatedSession = spark           # where the magic looks for the session
        object.__setattr__(spark, "_jconf", None)           # its call site reads spark._jconf (JVM-only under Connect)
        return spark

    sq.SparkSql.session = session
    sq.to_pandas = lambda df, jconf: df.toPandas()           # its own to_pandas reads JVM settings: use Connect's
    sdf.display_link = lambda: None                          # the Spark UI link needs a SparkContext


def load_ipython_extension(ip):
    ip.run_line_magic("load_ext", "jupyterlab_sql_editor.ipython_magic.trino")
    user = os.environ.get("JUPYTERHUB_USER", "notebook")
    for k, v in {**TRINO, "user": user, "catalog": "lake", "catalogs": CATALOGS_TRINO}.items():
        ip.run_line_magic("config", f"Trino.{k} = {v!r}")
    if os.environ.get("SPARK_REMOTE"):
        _spark_connect_shim()
        ip.run_line_magic("load_ext", "jupyterlab_sql_editor.ipython_magic.sparksql")
        ip.run_line_magic("config", f"SparkSql.catalogs = {CATALOGS_SPARK!r}")
