"""IPython extension: JupySQL's %sql / %%sql, set up for the lakehouse.

    %%sql                 Trino, catalog "lake" (the default connection, alias "lake"), as the JupyterHub user
    %lakehouse_spark      connect your own Spark Connect server (SPARK_REMOTE) as a second connection, alias "spark";
                          then %%sql spark runs SQL in memory on your Spark server, and %sql lake switches back

The image loads it into every kernel (IPython's ipython_config.py), so %%sql works with no setup cell.
"""
import os

TRINO_URL = "trino://{user}@trino.lakehouse.svc:8080/lake"


def lakehouse_spark(line=""):
    """Connect the notebook's own Spark Connect server as JupySQL connection "spark" (and the variable `spark`)."""
    from IPython import get_ipython
    from pyspark.sql import SparkSession
    ip = get_ipython()
    spark = SparkSession.builder.getOrCreate()                      # SPARK_REMOTE: the user's own server
    ip.user_ns["spark"] = spark
    ip.run_line_magic("sql", "spark --alias spark")
    print("Spark Connect: connection 'spark' ready (%%sql spark ...); %sql lake switches back to Trino")


def _fix_result_headers():
    """JupySQL builds a result's table before a Spark Connect result knows its column names, so Spark results show
    "Field 1, Field 2" (the data and .DataFrame() have the real names). Name the columns just before display."""
    from sql.run.resultset import ResultSet
    orig_html, orig_str = ResultSet._repr_html_, ResultSet.__str__

    def name_columns(rs):
        try:
            rs.fetch_for_repr_if_needed()
            table, names = rs._pretty_table, list(rs.field_names)
            if names and len(table.field_names) == len(names) and list(table.field_names) != names:
                table.field_names = names
        except Exception:
            pass

    def html(self):
        name_columns(self)
        return orig_html(self)

    def text(self):
        name_columns(self)
        return orig_str(self)

    ResultSet._repr_html_, ResultSet.__str__ = html, text


def load_ipython_extension(ip):
    ip.run_line_magic("load_ext", "sql")
    _fix_result_headers()
    ip.run_line_magic("config", "SqlMagic.displaylimit = 20")
    ip.run_line_magic("config", "SqlMagic.feedback = 0")             # no "Running query in ..." line per cell
    user = os.environ.get("JUPYTERHUB_USER", "notebook")
    try:
        ip.run_line_magic("sql", f"{TRINO_URL.format(user=user)} --alias lake")
    except Exception as e:                                           # never block the kernel on Trino
        print(f"lakehouse: Trino connection not set up ({e}); run %sql {TRINO_URL.format(user=user)} --alias lake")
    if os.environ.get("SPARK_REMOTE"):
        ip.register_magic_function(lambda line: lakehouse_spark(line), magic_kind="line", magic_name="lakehouse_spark")
