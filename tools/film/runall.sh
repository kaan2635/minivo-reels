#!/bin/bash
cd /home/claude/film
for s in s1 s2 s3 s4 s5 s6 s7 s8; do python3 shots.py $s anim > logs_$s.txt 2>&1; echo "FINISHED $s" >> progress.txt; done
echo ALLDONE >> progress.txt
