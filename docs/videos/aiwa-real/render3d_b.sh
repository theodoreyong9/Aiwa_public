#!/bin/sh
# the four shots that replace the planet and the 2D opening (1280x720, 12 images a second)
cd "$(dirname "$0")"
for s in recruit sell notbot each; do python3.13 shots.py -- --shot $s --out shots3d/$s --width 1280 --height 720 --samples 28; done
