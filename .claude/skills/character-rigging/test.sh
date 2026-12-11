#!/usr/bin/env bash
set -e
cd "$(git rev-parse --show-toplevel)"
python -c "from studio.rig import FKChain,fabrik; import numpy as np; p=FKChain(10,100).solve((0,0),0,np.zeros(10)); q=fabrik(p,(50,50)); assert np.linalg.norm(q[-1]-np.array((50,50)))<1; assert abs(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()-100)<1e-6"
echo PASS
