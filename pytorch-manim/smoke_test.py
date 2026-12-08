"""Smoke test for the pytorch-manim image, run in CI before the image is pushed.

1. PyTorch imports (no GPU on the CI runner, so CUDA is only checked for being built in).
2. Manim renders a MathTex scene (LaTeX + dvisvgm) and a Text scene (Pango), at low quality.
3. One real blog notebook runs top to bottom with nbclient (draft-quality renders), fetched from
   github.com/Pradeep39/hugo_personalsite/notebooks: the notebooks were written for Manim 0.19.1, the image has 0.22.1.
"""
import os
import sys
import tempfile
import time
import urllib.parse
import urllib.request

import torch

print("python", sys.version.split()[0], "| torch", torch.__version__, "| CUDA build", torch.version.cuda)
assert torch.version.cuda, "torch was not built with CUDA"

import manim
from manim import MathTex, Scene, Text, Write, config

print("manim", manim.__version__)
work = tempfile.mkdtemp()
config.media_dir = work
config.quality = "low_quality"
config.disable_caching = True


class MathAndText(Scene):
    def construct(self):
        self.play(Write(MathTex(r"A = P\,\Lambda\,P^{-1} = \begin{bmatrix} 4 & 1 \\ 0 & 3 \end{bmatrix}")))
        self.play(Write(Text("eigenvectors stay on their line")))


MathAndText().render()
print("MathTex + Text render: ok")

NOTEBOOK = "4. Four Fundamental Subspaces.ipynb"
url = ("https://raw.githubusercontent.com/Pradeep39/hugo_personalsite/main/notebooks/"
       + urllib.parse.quote(NOTEBOOK))
path = os.path.join(work, NOTEBOOK)
urllib.request.urlretrieve(url, path)

import nbformat
from nbclient import NotebookClient

nb = nbformat.read(path, as_version=4)
setup = next(i for i, c in enumerate(nb.cells) if c.cell_type == "code")
if "paramQuick" in nb.cells[setup].source:  # draft renders: enough to prove every cell runs
    nb.cells.insert(setup + 1, nbformat.v4.new_code_cell("param = paramQuick"))
t0 = time.time()
NotebookClient(nb, timeout=1800, kernel_name="python3", allow_errors=False,
               resources={"metadata": {"path": work}}).execute()
print(f"blog notebook '{NOTEBOOK}' executed in {time.time() - t0:.0f}s: ok")
