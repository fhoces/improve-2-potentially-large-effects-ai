# Improvement of "The Potentially Large Effects of Artificial Intelligence on Economic Growth" (Hatzius, Briggs, Kodnani and Pierdomenico, Goldman Sachs)

Global Economics Analyst, 26 March 2023.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
report by the census project, that computes the share of US work exposed to AI and a first written version of the report's boost to US
labor productivity growth. The project lead ruled that the study scores 4 of 7 in the census, with the marks "our code", "our formula for
the last step" and "fitted to drawn values". It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The report** (PDF, 20 pages): https://www.gspublishing.com/content/research/en/reports/2023/03/27/d64e052b-0f6e-45d7-967b-d7be35fabd16.pdf.
  The site refuses scripts but opens in a browser. The authors published no code and no data. Section 2 of the report lists the places searched.
- **O*NET 27.2**, text files (public, CC BY 4.0): https://www.onetcenter.org/dl_files/database/db_27_2_text.zip.
- **National employment by occupation, May 2021** (public): Bureau of Labor Statistics, https://www.bls.gov/oes/tables.htm, file `national_M2021_dl.xlsx`.
  The site refuses scripts but opens in a browser.

Addresses and checksums are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with pandas, numpy, scipy, openpyxl and PyMuPDF. From `improved/`, after unzipping O*NET and saving the report as a PDF:

    sh run_all.sh <O*NET 27.2 text folder> <national_M2021_dl.xlsx> <report.pdf>

It takes under a minute. The report is needed by one step only, `code/read_figures.py`, which measures the bars of two charts. The
steps after it read the bars from the file it writes, `out/exhibit13_bars.csv`, which is not kept in this repository.
