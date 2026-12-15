#!/bin/bash
# 쪽 머리(위 18%)만 120dpi로 정밀 판독 → hdr/책/쪽.txt
b=$1; pdf=$2; n=$3; mkdir -p /home/claude/m/hdr/$b
seq 1 $n | xargs -P 2 -I{} bash -c 'p={}; o=/home/claude/m/hdr/'$b'/$(printf %04d $p).txt; [ -s "$o" ] && exit 0
pdftoppm -f $p -l $p -r 120 -gray -y 0 -H 520 -W 4000 '$pdf' /tmp/h_'$b'_$p; f=$(ls /tmp/h_'$b'_${p}*.pgm|head -1)
tesseract "$f" stdout -l mya --psm 6 2>/dev/null > $o.tmp && mv $o.tmp $o; rm -f "$f"'
