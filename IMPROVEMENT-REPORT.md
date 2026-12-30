# Improvement report: The Potentially Large Effects of Artificial Intelligence on Economic Growth

| | |
|---|---|
| Study | The Potentially Large Effects of Artificial Intelligence on Economic Growth (Briggs/Kodnani) |
| Authors | Jan Hatzius, Joseph Briggs, Devesh Kodnani and Giovanni Pierdomenico, Goldman Sachs, 2023 |
| Version used | Global Economics Analyst, 26 March 2023, PDF edition, https://www.gspublishing.com/content/research/en/reports/2023/03/27/d64e052b-0f6e-45d7-967b-d7be35fabd16.pdf |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: the chain runs from public data and the main number does not match; marks "our code", "our formula for the last step" and "fitted to drawn values". The project lead ruled on 22 December 2026 that the score is 3 and not 4, because the report does not state its last step, so the project had to write it and fit it to the bars of its charts: a run of that is not a run of the study's own chain (section 6) |
| Date | 22 December 2026 |
| Done by | Fable 5.2 (plan, 20 November 2026) and Claude Opus 5.6 (code, checks, report), checked and corrected by a second agent of the same model, under the census project's improvement protocol |
| Cost | 3.99 dollars at API list prices: 2.21 for the code and its checks and 1.78 for the second check |

## 1. Summary
The authors describe how they measure the share of work exposed to AI, but published no code and no data. For their main
number, the boost to US productivity growth, they name three effects and give no formula. This work adds code for both parts:
the exposed share comes close (24.1 percent, 25 in print), and the boost does not match (1.33 points a year, 1.5 in print).

**This does not show that the 1.5 is wrong.** The formula of the last step was written here, and three of its constants were fitted to the
authors' own chart. The miss shows that the report, as published, was not enough for us to get back to its number.

## 2. What the authors published
The report only: 20 pages, with an appendix that lists the 13 kinds of work counted as exposed (page 17). No code, no data
file, no data statement in the PDF. The web edition says "Data available on request" under its exhibits. No request was made.

Places searched for a package:

- 17 to 19 November 2026: the report, all its links, and the publisher's site, which refuses scripts.
- 22 December 2026: GitHub (three searches) and Hugging Face returned nothing. Zenodo returned long lists of loose matches.
  Only the first ten titles of each were read, and none is this report. OSF and Harvard Dataverse answered with errors, so they were not searched.
- Not looked at: the authors' pages at Goldman Sachs, its client portal, and the three Goldman Sachs reports the text links to.
  All are on sites that refuse scripts.

## 3. What was improved
All code is in `code/`.

- **Exposure** (`exposure.py`). For each of 873 US occupations, it takes the 41 work activities of O*NET, the public database of
  the US Department of Labor. It weights each by importance and level, and counts the part AI can do: the 13 exposed activities, up to level 4 of 7. Outdoor
  and physical occupations get zero. It then averages with the employment of May 2021.
- **The three effects** (`productivity.py`). A written version of the sum in Exhibit 13: labor saved, higher productivity of the
  workers who stay, and lower productivity of displaced workers in new jobs. It runs twice, once with printed inputs only
  and once with constants fitted to the authors' bars.
- **The bars** (`read_figures.py`). Exhibits 8 and 13 print few of their values. The PDF holds the bars as shapes, so they can be measured.
- **Comparison** (`compare.py`). Every result beside the printed number.

## 4. How it was checked
The defaults, the six variants of the exposure step, the four forms of the last step and the match rule were written down before any
number was computed (`log/frozen-before-any-number.txt`). The baseline bars of Exhibit 13 were already known then, because
the plan lists them.

**What was fitted, and to what.**

- *The exposure step.* Two of six variants were kept because they brought the result closer to the 22 groups of Exhibit 5 and the five
  other scenarios of Exhibit 7. The agreement with those two exhibits is therefore partly by construction, and so is the agreement
  with the total of 25, which is the employment-weighted average of the groups. The split into 7, 63 and 30 percent was not used. It is the clean test, and it fails.
- *The last step.* Three constants, and the choice among four forms, were fitted to the 24 bars of the eight other scenarios of Exhibit 13.
  Six of those bars are the baseline again: slower adoption over 20 and 30 years is the baseline divided by 2 and by 3. Four more are zero in
  the chart and zero here whatever the constants. That leaves 14 bars that say something new.

**What a match could have shown: little.** With no occupation data at all, the plain average of the eight other sums is 1.40, and twice
the 20-year sum is 1.43. Both are closer to 1.5 than the fitted run. A match would have shown that our exposure shares move across
scenarios roughly as the authors' do. It would not have shown that the formula is theirs.

**Main number: does not match.** The rule was 1.44 to 1.56, which is 4 percent around 1.5.

| Boost to US labor productivity growth, points a year | Labor displacement | Workers who stay | Reemployment | Sum |
|---|---|---|---|---|
| Published (Exhibit 13, page 15; parts read from the bars) | 0.46 | 1.10 | -0.12 | 1.45, printed as 1.5 |
| **Fitted to the bars of the eight other scenarios (deciding run)** | 0.10 | 1.25 | -0.02 | **1.33** |
| Printed constants only, no fit | 0.06 | 1.77 | -0.01 | 1.82 |

- None of the four forms meets the rule: 1.25, 1.33, 1.41 and 1.33. The deciding one has the smallest error on the other
  scenarios, 0.24 points per bar. That is a poor fit. Without the 20- and 30-year scenarios the forms give 1.25, 1.34, 1.43 and 1.34.
- The sum hides larger misses in its parts. The displacement bar is 0.10 against 0.46, and the workers who stay make up for some of it.
- The miss does not depend on the choices of the exposure step. Under all seven exposure runs and all four forms, 28 results in all, the sum runs from 0.80 to
  1.85 and none is inside the rule (`out/miss_by_variant.tsv`).

**Where the miss comes from: both steps.**

- *The displaced share is too small.* It is 0.6 percent of employment here and 7 in print (6.6 in the bar of Exhibit 8). The report counts an occupation as displaced
  when AI can do at least 50 percent of its work (page 9). Here 6 of 873 occupations pass that line. In Exhibit 4 (page 6)
  about 5 percent do, read by eye, and its curve reaches higher than ours, which stops at 63 percent. Another 12.3 percent of employment sits between 40 and 50
  percent, much of it clerical work, so small unstated choices move the share a lot. One is the word "essential" (page 5): it has no effect in the kept version, and keeping only
  activities rated important gives 11.5 percent.
- *The formula is not the authors' either.* With the report's own 7 and 63 percent put in, the sum does not reach 1.5. It overshoots: 2.27 with the
  printed constants, and 1.98 or 2.05 with fitted ones (forms F1 and F2, the two that need no other input). So correcting the displaced share alone would not give the published number.
- *No error of this work was found that explains the miss.* The 13 activities, the two scales, the weights, the items for outdoor and physical work and the
  cut-offs were checked against the report's words (pages 5, 9, 14 and 17) and the O*NET files. The one error found (below) does not move the main number.

**Exposure: close in total, uneven by group.**

| Share of US work exposed, percent | Printed | This work |
|---|---|---|
| Much less powerful AI (level 2) | 14 | 14.3 |
| Slightly less powerful (level 3, our reading) | 20 | 20.3 |
| **Baseline (level 4)** | **25** | **24.1** |
| Slightly more powerful (level 5, our reading) | 26 | 25.7 |
| Much more powerful (level 6) | 27 | 26.0 |
| AI and robotics together | 35 | 35.0 |

- Printed values are from Exhibit 7 (page 9). The first reading of the difficulty rule, which counts an activity only when its level is 4
  or less, gave 13.1 for the baseline. The kept reading counts every exposed activity up to level 4.
- **By occupation group (Exhibit 5, page 7): falls short.** 2 of 22 groups are within 4 percent and 11 are within 3 points. The
  average gap is 4.5 points. The largest: health care support 5 against 26, and farming 10 against 28. The outdoor and
  physical rule causes both. Computer occupations are 38 against 29, with software developers left out for lack of a score.
- **Displaced, complemented, unaffected (page 9): falls short.** 0.6, 68.0 and 31.5 percent, against 7, 63 and 30.
- **Occupations with some exposure (page 6):** 70 percent, against "roughly two-thirds" (about 63 in Exhibit 4, by eye). Of these, 99 percent are
  between 25 and 50 percent exposed, against "most".

**One error found and corrected by the second check.** Three rows of the employment file join several occupations: supervisors of transport workers,
substance abuse and mental health counselors, and electrical assemblers. The code dropped them although their occupations have scores, 1.1 million workers in all.
They now count. The exposed share moved from 24.0 to 24.1 percent, three groups moved slightly away from print, and the main number stayed at 1.33. `test/coverage.py` fails on the
old code and passes now.

**Other checks.**

- **Reading of the bars: passed.** The nine sums of Exhibit 13 round to the nine printed labels, except the baseline: 1.449 is printed as 1.5.
- **A second computation that shares no code with the first: passed.** It gives the same five exposure shares and 1.33 for the main number
  (`test/second_route.py`). Its first version read a wrong scale code for the body items and disagreed. The
  error was in the test, not in the result. The same agent wrote both, and both had the error described above.
- **Runs in a clean copy: passed.** The second agent ran everything again and got every result file as filed. After the correction, two runs gave identical files.
- **The filed version measures the bars at each run.** Earlier, the 27 values of the bars of Exhibit 13 were typed into the code. In this repository they are
  measured from the PDF by `read_figures.py` at each run, because no value of the authors' charts is kept here. The measured values differ from the typed ones by up to
  0.001, so the fitted constants and sums moved in the third decimal. The deciding run gives 1.3304 in place of 1.33, and form F2 on six scenarios gives 1.34 in place of 1.33.
  No form, no ranking and no conclusion changed. The second route and the coverage test pass as before.
- **Files: passed.** Employment by occupation adds up to 140,885,570. The Bureau prints a total of 140,886,310. 93.6 percent of it has an exposure
  score. The rest has no activity scores in O*NET 27.2. The largest are software developers, teaching assistants, sales representatives of services and project managers.

## 5. What it does not do
- It does not reproduce the main number, and it does not show that the number is wrong or badly computed. The formula here is ours.
- It does not test the authors' last step. Only their formula or their file could do that.
- The constants of the fitted run have no meaning of their own. They partly make up for a displaced share that is too small. A fitted 1.33 is not another estimate of the effect of AI.
- It does not make the euro area shares, the world share (18 percent), the 1.4 points for the world or the 7 percent of world GDP.
- Exposure says what AI could do. It does not say what will be adopted.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **The difficulty rule.** "Up to a difficulty of 4" (page 5) is read as the part of each activity up to level 4.
- **Outdoor or physical work.** The report gives no item and no threshold. Here: outdoors nearly every day (4.5 or more on a scale of 1 to 5), or
  climbing, balancing, kneeling or bending about half the time or more.
- **How variants were kept.** Six were tried, one at a time. One was kept only when both the groups of Exhibit 5 and the other
  scenarios of Exhibit 7 came closer. Two were kept: the difficulty rule and the outdoor threshold. All seven runs are in
  `out/variants.tsv`.
- **"Essential" work tasks** (page 5). The report gives no rule. The kept version counts all 41 activities, so the word does nothing. The variant that keeps only activities rated
  important was dropped, because the groups and the scenarios moved away. It gives a displaced share of 11.5 percent and a sum of 1.85, also a miss.
- **The O*NET release.** 27.2 was current at the date of the report, which names none. The report speaks of "over 900 occupations" and 39 activities (page 5). This release has
  scores for 873 and 41. A few example tasks in the report's appendix (page 17) are also worded differently. The authors may have used another file.
- **"Slightly" more or less capable AI.** The report prints levels 2, 4 and 6 only (page 14). Levels 3 and 5 are ours.
- **The three effects.** Displacement is the displaced share spread over 10 years. The workers who stay gain 2.6 percent a year, the median of
  Exhibit 9 (page 11). Displaced workers find jobs that are 10 percent less productive, which is our number for "only slightly less
  productive" (page 14).
- **"More labor displacement"** has no printed setting. A line at 40 percent is used.
- **The match rule** of 4 percent around 1.5. The project lead has not confirmed it for this study.
- **The level.** The project lead ruled on 22 December 2026 that the score is 3 of 6 and not 4. The reason: the report does not state its last step, so the
  project had to write it and fit it to the bars of its charts, and a run of that is not a run of the study's own chain. The facts behind the other
  reading stay here. The census scale gives 4 of 6 when the whole chain runs and misses, and 3 of 6 when new code exists but the chain does not reach the main
  number. Here the chain does run, from public files to the sum of Exhibit 13, so the rule as written would give 5. The project lead had also ruled earlier that a
  match by a formula fitted to the authors' bars would count for this study, with a mark. A miss by the same run would then count as a run that misses. The ruling of 22 December
  rests on the last step instead: the report names the three effects and prints no formula, so the formula is ours and not the study's own.

## 7. How to get the data
The two data files are public. Checksums are in `inputs/SOURCES.tsv`. This repository holds no data.

- O*NET 27.2, text files: https://www.onetcenter.org/dl_files/database/db_27_2_text.zip, no sign-in.
- National employment by occupation, May 2021: Bureau of Labor Statistics, https://www.bls.gov/oes/tables.htm. The site refuses scripts but
  opens in a browser. The copy used came from the replication package of another study (Acemoglu, "The Simple Macroeconomics of AI"). It was not compared with
  the file on the Bureau's site.
- The report itself, as a PDF, for its bars. Its site also refuses scripts.

## 8. How to run it
Python 3 with pandas, numpy, scipy, openpyxl and PyMuPDF. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4, scipy 1.13.1,
openpyxl 3.1.5 and PyMuPDF 1.27.2. It takes under a minute.

From the folder `improved/`:

```
sh run_all.sh <O*NET 27.2 text folder> <national_M2021_dl.xlsx> <report.pdf>
```

The report is the authors' and is not in this repository. Only `code/read_figures.py` opens it. It writes the bars of Exhibits 8 and 13 to
`out/exhibit13_bars.csv` and `out/exhibit8_bars.csv`, which are not kept here, and `code/productivity.py` and two of the tests read the first.
Without the PDF the script stops with a message that says what is missing.

## 9. Files
- The authors published no files, so there are no original materials to point to but the report. This repository holds none of it.
- improved/ (the files of this work): `README.md`; `run_all.sh`; `code/`, the scripts and the numbers printed in the report; `test/`, the second computation, the
  coverage test and the diagnosis of the miss; `out/`, the choices, the variants, the results and the comparisons, without the bars measured from the authors' charts; `inputs/SOURCES.tsv`, the files to download;
  `log/`, the versions and what was fixed before the first number.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
