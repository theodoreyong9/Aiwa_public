#!/bin/sh
# renders the four 3D shots (1280x720, 12 images a second) one after the other; frames already made are kept
cd "$(dirname "$0")"
for s in hook give aiwa want; do python3.13 shots.py -- --shot $s --out shots3d/$s --width 1280 --height 720 --samples 28; done
