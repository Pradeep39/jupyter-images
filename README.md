# jupyter-images

Container images for the notebook servers at notebooks.pradeepr.cloud, the JupyterHub from Part 5 of the
"Build a Private Cloud with System on Chips" series on [pradeepr.cloud](https://pradeepr.cloud).

| Image | For | Contents |
|---|---|---|
| [`ghcr.io/pradeep39/spark-python`](https://github.com/Pradeep39/jupyter-images/pkgs/container/spark-python) | Each notebook user's Spark Connect server and its executors (arm64 and amd64) | Spark 4.1.4 with Python 3.11 and 3.14 (numpy, pandas, pyarrow), matching the notebook images, so Python UDFs work over Spark Connect |
| [`ghcr.io/pradeep39/pytorch-manim`](https://github.com/Pradeep39/jupyter-images/pkgs/container/pytorch-manim) | The "Extra large" server on the RTX 4090 node (amd64) | Jupyter's PyTorch CUDA 12 image + Manim 0.22.1 with LaTeX (`MathTex`), `dvisvgm` and Cairo |

The servers on the Raspberry Pis use the stock `manimcommunity/manim` image. Their Python is 3.11; `pytorch-manim`'s is 3.14. Spark Connect runs a notebook's Python UDFs on the
executors' Python, which must be the same minor version, so `spark-python` carries both and each server picks one.

## How it's built

`.github/workflows/pytorch-manim.yml` builds `pytorch-manim/Dockerfile` on every change, then runs
`pytorch-manim/smoke_test.py` inside the new image before pushing it: PyTorch imports, a `MathTex` + `Text` scene
renders, and one of the blog's notebooks runs top to bottom. Only images that pass are pushed, tagged
`<date>-<commit>` (pinned by the hub) and `latest`.

Why an image and not `pip install manim` in the server: pycairo has no Linux wheels and needs the system Cairo
library, and `MathTex` needs `dvisvgm`; both come from apt, which needs root, so they have to be added at build time.
Anything installed inside a running server is also lost when it restarts.
