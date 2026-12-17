#!/bin/bash
# line-drawing versions of the recordings, for the blueprint redraw between before and after
cd "$(dirname "$0")"
VF="scale=1920:-1,format=gray,gblur=sigma=1.2,edgedetect=low=0.02:high=0.07,gblur=sigma=0.5,lut=y='min(255,val*2.4)',format=gray"
one() { local c=$1 s=${2:-1} n=$3; mkdir -p edges/$c; if [ -n "$n" ]; then ffmpeg -loglevel error -y -start_number $s -i frames/$c/%05d.jpg -frames:v $n -vf "$VF" -q:v 4 -start_number $s edges/$c/%05d.jpg; else ffmpeg -loglevel error -y -start_number 0 -i frames/$c/%05d.jpg -vf "$VF" -q:v 4 -start_number 0 edges/$c/%05d.jpg; fi; echo "edges $c $(ls edges/$c | wc -l)"; }
for c in o5-landing o5-issue o5-feed o5-home o5-tension o5-upgrade n6-issue cab4 n6-board n6-country n6-plans; do one $c & done
one home 361 150 &
wait
echo ALLDONE
