# Improvement of "The Potentially Large Effects of Artificial Intelligence on Economic Growth"

Code that computes, from public files, the share of US work exposed to generative AI and a first written version of the
report's boost to US labor productivity growth. The authors published no code, no data and no formula for the boost. The
exposure share comes out at 24.1 percent (25 in print). The boost comes out at 1.33 points a year and misses the printed 1.5.
The miss does not show that the report's number is wrong: the formula of the last step is ours, and the report prints none.

Read [the report](../IMPROVEMENT-REPORT.md) first. The files to download are in `inputs/SOURCES.tsv`. The command is at the top of
`run_all.sh`. Order: `code/exposure.py`, `code/read_figures.py`, `code/compare.py`, `code/productivity.py`, then the three scripts in
`test/`. `code/read_figures.py` needs the authors' report as a PDF, which is not in this repository. It stops with a message if the file
is missing. `code/productivity.py` and two of the tests need the bars it measures, which are not kept here either.
