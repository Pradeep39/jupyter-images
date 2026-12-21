# Loaded by every IPython kernel in the image (system-wide config in <sys.prefix>/etc/ipython): JupySQL's %sql and
# %%sql are ready, connected to the lakehouse's Trino, with no setup cell. See lakehouse_sql.py.
c = get_config()  # noqa: F821
c.InteractiveShellApp.extensions = ["lakehouse_sql"]
