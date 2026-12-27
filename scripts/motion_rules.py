"""Deterministic, seekable motion primitives inspired by established motion-design practice.

All functions are pure: a value depends only on explicit time and parameters.
This makes frames reproducible when rendering, scrubbing, or retrying a job.
"""
from __future__ import annotations

import math
from typing import Sequence

Key = tuple[float, float]


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def ease_in(value: float) -> float:
    t = clamp(value)
    return t * t * t


def ease_out(value: float) -> float:
    t = clamp(value)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(value: float) -> float:
    t = clamp(value)
    return 4 * t ** 3 if t < .5 else 1 - ((-2 * t + 2) ** 3) / 2


def segment(t: float, start: float, end: float, curve: str = "out") -> float:
    """An eased 0→1 event window, clamped before and after the interval."""
    if end <= start:
        raise ValueError("segment end must be greater than start")
    p = clamp((t - start) / (end - start))
    if curve == "out":
        return ease_out(p)
    if curve == "in":
        return ease_in(p)
    if curve in {"in_out", "in-out"}:
        return ease_in_out(p)
    if curve == "linear":
        return p
    raise ValueError(f"unsupported curve: {curve}")


def track(t: float, keys: Sequence[Key], curve: str = "in_out") -> float:
    """Piecewise interpolation. Each key is (time, value); times must increase."""
    if not keys:
        raise ValueError("track requires at least one key")
    if any(keys[i][0] >= keys[i + 1][0] for i in range(len(keys) - 1)):
        raise ValueError("track key times must be strictly increasing")
    if t <= keys[0][0]:
        return float(keys[0][1])
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            p = (t - t0) / (t1 - t0)
            p = segment(p, 0, 1, curve)
            return float(v0 + (v1 - v0) * p)
    return float(keys[-1][1])


def flow(t: float, keys: Sequence[Key]) -> float:
    """Monotone cubic interpolation through key poses without stopping at each key."""
    if not keys:
        raise ValueError("flow requires at least one key")
    if any(keys[i][0] >= keys[i + 1][0] for i in range(len(keys) - 1)):
        raise ValueError("flow key times must be strictly increasing")
    n = len(keys)
    if n == 1 or t <= keys[0][0]:
        return float(keys[0][1])
    if t >= keys[-1][0]:
        return float(keys[-1][1])

    slopes = [(keys[i + 1][1] - keys[i][1]) / (keys[i + 1][0] - keys[i][0]) for i in range(n - 1)]

    def tangent(i: int) -> float:
        if i == 0 or i == n - 1:
            return slopes[0] if i == 0 else slopes[-1]
        a, b = slopes[i - 1], slopes[i]
        if a == 0 or b == 0 or a * b <= 0:
            return 0.0
        h0 = keys[i][0] - keys[i - 1][0]
        h1 = keys[i + 1][0] - keys[i][0]
        w0, w1 = 2 * h1 + h0, h1 + 2 * h0
        return (w0 + w1) / (w0 / a + w1 / b)

    i = next(i for i in range(n - 1) if t <= keys[i + 1][0])
    t0, v0 = keys[i]
    t1, v1 = keys[i + 1]
    h = t1 - t0
    p = (t - t0) / h
    p2, p3 = p * p, p * p * p
    return ((2*p3 - 3*p2 + 1) * v0 + (p3 - 2*p2 + p) * h * tangent(i)
            + (-2*p3 + 3*p2) * v1 + (p3 - p2) * h * tangent(i + 1))


def wave(t: float, period: float, phase: float = 0.0) -> float:
    if period <= 0:
        raise ValueError("wave period must be positive")
    return math.sin((t / period + phase) * math.tau)


def loop(t: float, period: float, phase: float = 0.0) -> float:
    if period <= 0:
        raise ValueError("loop period must be positive")
    return (t / period + phase) % 1.0


def bell(progress: float) -> float:
    return math.sin(math.pi * clamp(progress))


def seeded(index: int, salt: int = 0) -> float:
    """Stable pseudo-random value in [0, 1); no process-randomized hash()."""
    x = math.sin(index * 12.9898 + salt * 78.233) * 43758.5453
    return x - math.floor(x)


def spring(progress: float, damping: float = 8.0, frequency: float = 12.0) -> float:
    """Damped, closed-form spring settle; deterministic for any timestamp."""
    if damping <= 0 or frequency <= 0:
        raise ValueError("spring damping and frequency must be positive")
    t = max(0.0, progress)
    return 1.0 - math.exp(-damping * t) * math.cos(frequency * t)


MOTION_RULES = {
    "pop": "Fast entrance with a short scale settle; reserve for emphasis.",
    "grow": "Build from a small scale to full size; use for construction or growth.",
    "rise": "Enter vertically with ease-out; avoid moving every object identically.",
    "float": "Slow continuous drift with phase offsets; keep amplitude restrained.",
    "slide": "Move along a clear path; use follow-through rather than an abrupt stop.",
    "pulse": "Small periodic scale change; do not pulse every layer at once.",
    "orbit": "Move around a stable centre; preserve a coherent orbital radius.",
    "sway": "Small alternating rotation/position around a real pivot.",
    "breathe": "Subtle continuous scale/position change for living or ambient subjects.",
    "drift": "Slow seeded motion with different phases for separate particles.",
    "fall": "Accelerating downward motion; land with a separate settle.",
    "spring": "Damped overshoot used for arrivals, never for every movement.",
}
