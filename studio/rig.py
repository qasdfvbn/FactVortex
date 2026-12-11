"""Skeletal rigs for procedural animation.

* FKChain   - forward kinematics: a chain of bones driven by joint angles.
* fabrik    - inverse kinematics (FABRIK) to make a chain reach a target.
* Rope      - verlet rope with gravity/drag/current for passive secondary motion.
* Spring    - critically-damped spring for follow-through and overshoot.
* outline   - turn a centreline + width profile into a closed skin outline.
"""
import math

import numpy as np


class FKChain:
    def __init__(self, n, length):
        self.n = n
        self.seg = length / n

    def solve(self, root, base_angle, curvature, seg_scale=None):
        """root (x, y); base_angle radians; curvature: n relative joint angles (radians).
        Returns (n+1, 2) joint positions."""
        pts = np.zeros((self.n + 1, 2))
        pts[0] = root
        a = base_angle
        for j in range(self.n):
            a += curvature[j]
            L = self.seg * (seg_scale[j] if seg_scale is not None else 1.0)
            pts[j + 1] = pts[j] + (math.cos(a) * L, math.sin(a) * L)
        return pts


def fabrik(points, target, iters=8, tol=0.5):
    """Move chain `points` ((n,2) array, root fixed) so the tip reaches `target`."""
    pts = np.array(points, dtype=float)
    lens = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    root = pts[0].copy()
    target = np.asarray(target, dtype=float)
    if np.linalg.norm(target - root) >= lens.sum():
        d = (target - root) / max(1e-6, np.linalg.norm(target - root))
        for i in range(1, len(pts)):
            pts[i] = pts[i - 1] + d * lens[i - 1]
        return pts
    for _ in range(iters):
        pts[-1] = target
        for i in range(len(pts) - 2, -1, -1):
            d = pts[i] - pts[i + 1]
            pts[i] = pts[i + 1] + d / max(1e-6, np.linalg.norm(d)) * lens[i]
        pts[0] = root
        for i in range(1, len(pts)):
            d = pts[i] - pts[i - 1]
            pts[i] = pts[i - 1] + d / max(1e-6, np.linalg.norm(d)) * lens[i - 1]
        if np.linalg.norm(pts[-1] - target) < tol:
            break
    return pts


class Rope:
    """Verlet rope: point 0 is pinned to an anchor that the caller moves each step."""

    def __init__(self, anchor, n, length, direction=(0, 1)):
        d = np.asarray(direction, float)
        d /= np.linalg.norm(d)
        self.seg = length / n
        self.p = np.array([np.asarray(anchor, float) + d * self.seg * i for i in range(n + 1)])
        self.prev = self.p.copy()

    def step(self, anchor, dt, gravity=(0, 60), drag=0.06, current=(0, 0), stiffness=0.0,
             rest_dir=(0, 1), iters=6):
        acc = np.asarray(gravity, float) + np.asarray(current, float)
        vel = (self.p - self.prev) * (1 - drag)
        self.prev = self.p.copy()
        self.p = self.p + vel + acc * dt * dt
        self.p[0] = anchor
        rd = np.asarray(rest_dir, float)
        rd /= np.linalg.norm(rd)
        for _ in range(iters):
            for i in range(len(self.p) - 1):
                a, b = self.p[i], self.p[i + 1]
                d = b - a
                L = max(1e-6, np.linalg.norm(d))
                corr = (L - self.seg) / L * d
                if i == 0:
                    self.p[i + 1] -= corr
                else:
                    self.p[i] += corr * 0.5
                    self.p[i + 1] -= corr * 0.5
            if stiffness:
                for i in range(1, len(self.p)):  # pull gently toward the rest shape
                    self.p[i] += ((self.p[i - 1] + rd * self.seg) - self.p[i]) * stiffness
            self.p[0] = anchor
        return self.p


class Spring:
    def __init__(self, value=0.0, freq=3.0, damping=0.6):
        self.x, self.v, self.w, self.z = value, 0.0, 2 * math.pi * freq, damping

    def step(self, target, dt):
        a = self.w * self.w * (target - self.x) - 2 * self.z * self.w * self.v
        self.v += a * dt
        self.x += self.v * dt
        return self.x


def normals(pts):
    d = np.gradient(pts, axis=0)
    d /= np.maximum(1e-6, np.linalg.norm(d, axis=1, keepdims=True))
    return np.stack([-d[:, 1], d[:, 0]], axis=1)


def outline(pts, widths):
    """Closed polygon (left side out, right side back) around a centreline."""
    nrm = normals(pts)
    w = np.asarray(widths)[:, None] / 2
    left, right = pts + nrm * w, pts - nrm * w
    return np.concatenate([left, right[::-1]]), left, right, nrm
