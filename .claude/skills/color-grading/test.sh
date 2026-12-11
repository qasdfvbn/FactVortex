#!/usr/bin/env bash
set -e
cd "$(git rev-parse --show-toplevel)"
python -c "import numpy as np; from studio.fx import Grade; g=Grade(64,64); a=np.full((64,64,4),128,np.uint8); assert g.apply(a,0).shape==(64,64,4)"
echo PASS
