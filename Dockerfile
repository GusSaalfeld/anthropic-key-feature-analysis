# The analysis environment of the Anthropic corpus study: R and Quarto only. Everything the pipeline runs (_targets.R)
# is R. The upstream steps are run once, by hand, and their output is the pipeline's input (REPRODUCING.md): collecting and
# extracting the texts (Python, requirements.txt), MAT 1.3.3 (Windows) and MFTE 1.6.0.2 (WSL,
# scripts/mfte/requirements_mfte.txt). The image holds the software only; the project folder is mounted at run time,
# so no texts are copied into it.
#
# Build (from the project folder):  docker build -t anthropic-corpus .
# Reproduce the analysis from the shared tables (what a clone contains), e.g. in PowerShell from the project folder:
#   docker run --rm -e FROM_TABLES=1 -v "${PWD}:/work" anthropic-corpus Rscript -e "targets::tar_make()"
# in bash:  docker run --rm -e FROM_TABLES=1 -v "$PWD:/work" anthropic-corpus Rscript -e "targets::tar_make()"
# With the texts and tagged files present, leave out "-e FROM_TABLES=1" to rebuild everything. Shell: ... bash
#
# Versions: R 4.6.2 (Rocker image, pinned by digest below) with the packages in renv.lock from a dated Posit Package
# Manager snapshot; Quarto 1.11.9. Inside the image the packages are installed system-wide, so the project's renv
# library (used on the author's machine) is switched off: RENV_ACTIVATE_PROJECT=FALSE.

# rocker/r-ver:4.6.2 as of 2026-12-02 (a tag can move; the digest cannot)
FROM rocker/r-ver:4.6.2@sha256:b344cf44c8cfb787d9e091cb88a9694fbc771e7600edaa7b545030babfc05bf3

ENV DEBIAN_FRONTEND=noninteractive \
    RENV_ACTIVATE_PROJECT=FALSE

# system libraries for packages built from source (fonts and graphics for ggplot2/svglite; libuv for fs; glpk/gmp for igraph)
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl ca-certificates libxml2-dev libssl-dev libcurl4-openssl-dev libfontconfig1-dev libharfbuzz-dev \
        libfribidi-dev libfreetype6-dev libpng-dev libtiff5-dev libjpeg-dev libuv1-dev libglpk-dev libgmp-dev \
    && rm -rf /var/lib/apt/lists/*

# Quarto (renders misc/writing/results.qmd)
RUN curl -fsSL -o /tmp/quarto.deb https://github.com/quarto-dev/quarto-cli/releases/download/v1.11.9/quarto-1.11.9-linux-amd64.deb \
    && apt-get update && apt-get install -y /tmp/quarto.deb && rm /tmp/quarto.deb && rm -rf /var/lib/apt/lists/*

# R packages at the versions in renv.lock. Rocker images point R at Posit Package Manager's binary packages for their
# own Ubuntu release ("latest"); the snapshot of 2026-12-02 is used instead, so the same binaries are installed later.
COPY renv.lock /tmp/renv.lock
RUN R -q -e 'options(repos = sub("/latest$", "/2026-12-02", getOption("repos"))); print(getOption("repos")); install.packages("renv")' \
    && R -q -e 'options(repos = sub("/latest$", "/2026-12-02", getOption("repos"))); renv::restore(lockfile = "/tmp/renv.lock", library = .Library.site[1], prompt = FALSE, repos = getOption("repos"))'

WORKDIR /work
CMD ["bash"]
