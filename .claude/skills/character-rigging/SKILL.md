---
name: character-rigging
description: Build and solve skeletal rigs: FK chains, FABRIK IK, verlet ropes, springs, skin outlines. Use when a limb, tentacle, tail, fin or antenna must move.
---

# character-rigging

**Purpose.** Build and solve skeletal rigs: FK chains, FABRIK IK, verlet ropes, springs, skin outlines.

**Trigger.** Use when a limb, tentacle, tail, fin or antenna must move.

**Inputs.** joint counts, lengths, driving curves or IK targets

**Outputs.** joint positions per frame

## Execution
1. FKChain(n, length).solve(root, base_angle, curvature)
2. fabrik(points, target) to reach/touch
3. Rope(anchor, n, length).step(...) for passive tentacles
4. outline(pts, widths) to skin a chain

**Tools.** studio/rig.py (NumPy)

**Errors.** IK target out of reach -> chain straightens toward it (handled).

**Quality standard.** No stretching: segment lengths preserved (FABRIK/verlet constraints).

## Example
```bash
python -c "from studio.rig import FKChain,fabrik; import numpy as np; p=FKChain(10,100).solve((0,0),0,np.zeros(10)); q=fabrik(p,(50,50)); print(np.linalg.norm(q[-1]-(50,50))<1)"
```

## Test
```bash
python -c "from studio.rig import FKChain,fabrik; import numpy as np; p=FKChain(10,100).solve((0,0),0,np.zeros(10)); q=fabrik(p,(50,50)); assert np.linalg.norm(q[-1]-np.array((50,50)))<1; assert abs(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()-100)<1e-6"
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
