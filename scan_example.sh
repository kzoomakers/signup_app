#!/bin/bash
OUTDIR="/var/scans"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUTFILE="$OUTDIR/scan_$TIMESTAMP.png"

mkdir -p "$OUTDIR"

/usr/bin/scanimage \
  --device-name "$(scanimage -L | sed -n 's/^\(.*\)`.*$/\1/p' | head -n1)" \
  --format=png \
  --resolution 300 \
  > "$OUTFILE"



USB scanners often enumerate late. Fix by adding a wait loop:

until scanimage -L >/dev/null 2>&1; do sleep 2; done

