#!/bin/sh
# The checks for this repo ("Checks" in the project skill). Run from the
# repository root:
#   sh .agents/skills/project/check.sh
# Looks at every file git tracks or would add (not the ignored ones) and fails when:
#   - a file is over 50 MB (GitHub rejects files over 100 MB, and notebooks
#     grow with their outputs);
#   - a notebook is not valid JSON with an nbformat version;
#   - a raw data file (.nc, .grib, .grb) would be committed.
# Prints nothing and exits 0 when all hold.
limit=$((50 * 1024 * 1024))
status=0
files=$(git ls-files -co --exclude-standard)

old_ifs=$IFS
IFS='
'
for f in $files; do
  [ -f "$f" ] || continue
  size=$(wc -c <"$f" | tr -d ' ')
  if [ "$size" -gt "$limit" ]; then
    echo "too big: $f ($((size / 1024 / 1024)) MB): clear its outputs or keep it out of git"
    status=1
  fi
  case $f in
    *.nc | *.grib | *.grb)
      echo "raw data: $f: keep raw data outside git"
      status=1
      ;;
  esac
done
IFS=$old_ifs

notebooks=$(printf '%s\n' "$files" | grep '\.ipynb$')
if [ -n "$notebooks" ]; then
  printf '%s\n' "$notebooks" | python3 -c '
import json, sys
bad = 0
for path in sys.stdin.read().splitlines():
    try:
        with open(path, encoding="utf-8") as f:
            nb = json.load(f)
        if "nbformat" not in nb or "cells" not in nb:
            raise ValueError("no nbformat or cells")
    except FileNotFoundError:
        continue
    except Exception as e:
        print(f"broken notebook: {path}: {e}")
        bad = 1
sys.exit(bad)
' || status=1
fi
exit "$status"
