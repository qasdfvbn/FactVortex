#!/usr/bin/env bash
set -e
cd "$(git rev-parse --show-toplevel)"
python -c "from studio.storyboard import sentences,choose; s=sentences('Imagine having three hearts. Two hearts pump blood through its gills, while the third sends blood around its body.'); assert [choose('octopus',x,i,len(s))[0] for i,x in enumerate(s)][1:]==['xray_branchial','outro_wide']"
echo PASS
