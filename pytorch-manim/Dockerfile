# PyTorch + CUDA + Manim for the "Extra large" notebook server (RTX 4090 node, amd64).
#
# Base: Jupyter's PyTorch CUDA 12 image (Python 3.14, PyTorch 2.11 + CUDA 12.8, runs as jovyan, uid 1000 / gid 100).
# Added, as root at build time (what pip/conda can't do inside a running server):
#   dvisvgm + texlive-latex-extra  Manim's MathTex: LaTeX -> DVI -> SVG
#   libcairo2-dev + pkg-config     pycairo has no Linux wheels, so pip compiles it against the system Cairo
#   libpango1.0-dev                ManimPango has no Python 3.14 Linux wheels either; it compiles against Pango
# Then Manim 0.22.1 from pip (0.19.x pins PyAV < 14, which has no Python 3.14 wheels), and JupySQL with the Lakehouse sidebar (sql-editor/).
# Build context: the repository root (docker build -f pytorch-manim/Dockerfile .).
ARG BASE=quay.io/jupyter/pytorch-notebook:cuda12-2026-12-07
FROM ${BASE}

LABEL org.opencontainers.image.source="https://github.com/Pradeep39/jupyter-images" \
      org.opencontainers.image.description="Jupyter PyTorch CUDA 12 + Manim 0.22.1 with LaTeX (MathTex) for notebooks.pradeepr.cloud"

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      dvisvgm \
      texlive-latex-extra \
      libcairo2-dev \
      libpango1.0-dev \
      pkg-config \
 && apt-get clean && rm -rf /var/lib/apt/lists/*
# SQL (sql-editor/, shared with manim-notebook): JupySQL's %%sql on the lakehouse and the Lakehouse sidebar
COPY sql-editor /tmp/sql-editor

USER ${NB_UID}
RUN pip install --no-cache-dir "manim==0.22.1" \
 && sh /tmp/sql-editor/install.sh \
 && fix-permissions "${CONDA_DIR}" \
 && fix-permissions "/home/${NB_USER}"
