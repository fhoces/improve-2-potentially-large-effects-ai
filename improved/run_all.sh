#!/bin/sh
# usage: sh run_all.sh <O*NET 27.2 text folder> <national_M2021_dl.xlsx> <report.pdf>
set -e
cd "$(dirname "$0")"; mkdir -p out
python3 code/exposure.py "$1" "$2" out > out/exposure.txt
python3 code/read_figures.py "$3" out > out/read_figures.txt
python3 code/compare.py "$1" "$2" out > out/compare.txt
python3 code/productivity.py out > out/productivity.txt
python3 test/second_route.py "$1" "$2" out | tee out/second_route.txt
python3 test/coverage.py "$1" "$2" | tee out/coverage.txt
python3 test/what_the_miss_shows.py "$1" "$2" out > out/what_the_miss_shows.txt
tail -1 out/productivity.txt
