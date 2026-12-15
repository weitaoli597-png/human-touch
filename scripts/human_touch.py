#!/usr/bin/env python3
"""Human-like touch trajectories for operating the owner's own Android phone via ADB.

Features: cubic Bezier swipe paths, ease-in-out speed profile, landing-point
jitter, random pauses, variable tap duration. Executes through
`adb shell input swipe` segments (works without root); with --dry-run it only
prints the commands.
"""
import argparse
import math
import random
import subprocess
import sys
import time


def jitter(x, y, radius, rng):
    """Random landing offset within radius px (gaussian-ish, clamped)."""
    if radius <= 0:
        return x, y
    dx = max(-radius, min(radius, rng.gauss(0, radius / 2)))
    dy = max(-radius, min(radius, rng.gauss(0, radius / 2)))
    return int(round(x + dx)), int(round(y + dy))


def bezier_points(x1, y1, x2, y2, steps, rng, curve=0.18):
    """Cubic Bezier from (x1,y1) to (x2,y2) with perpendicular control offsets."""
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist < 1:
        return [(x1, y1), (x2, y2)]
    # perpendicular unit vector
    px, py = -(y2 - y1) / dist, (x2 - x1) / dist
    bend = dist * curve * rng.uniform(0.4, 1.0) * rng.choice([-1, 1])
    c1 = (x1 + (x2 - x1) * 0.33 + px * bend, y1 + (y2 - y1) * 0.33 + py * bend)
    c2 = (x1 + (x2 - x1) * 0.66 + px * bend * rng.uniform(0.3, 0.8),
          y1 + (y2 - y1) * 0.66 + py * bend * rng.uniform(0.3, 0.8))
    pts = []
    for i in range(steps + 1):
        t = i / steps
        # ease-in-out: slow start, fast middle, slow end (like a finger)
        te = t * t * (3 - 2 * t)
        mt = 1 - te
        x = mt**3 * x1 + 3 * mt**2 * te * c1[0] + 3 * mt * te**2 * c2[0] + te**3 * x2
        y = mt**3 * y1 + 3 * mt**2 * te * c1[1] + 3 * mt * te**2 * c2[1] + te**3 * y2
        # micro tremor, fading at endpoints
        tremor = math.sin(t * math.pi) * 1.5
        x += rng.gauss(0, tremor / 2)
        y += rng.gauss(0, tremor / 2)
        pts.append((int(round(x)), int(round(y))))
    pts[0] = (x1, y1)
    pts[-1] = (x2, y2)
    return pts


def segment_durations(total_ms, n, rng):
    """Split total duration across n segments with random weights."""
    weights = [rng.uniform(0.7, 1.3) for _ in range(n)]
    s = sum(weights)
    return [max(8, int(total_ms * w / s)) for w in weights]


def build_swipe_commands(x1, y1, x2, y2, duration_ms=None, rng=None, jitter_radius=6):
    rng = rng or random.Random()
    x1, y1 = jitter(x1, y1, jitter_radius, rng)
    x2, y2 = jitter(x2, y2, jitter_radius, rng)
    dist = math.hypot(x2 - x1, y2 - y1)
    if duration_ms is None:
        # human swipe speed ~ 800-1600 px/s with variance
        speed = rng.uniform(800, 1600)
        duration_ms = int(max(120, min(900, dist / speed * 1000)))
    steps = max(4, min(24, int(dist / 60)))
    pts = bezier_points(x1, y1, x2, y2, steps, rng)
    durs = segment_durations(duration_ms, steps, rng)
    cmds = []
    for i in range(steps):
        a, b = pts[i], pts[i + 1]
        cmds.append(["input", "swipe", str(a[0]), str(a[1]), str(b[0]), str(b[1]), str(durs[i])])
    return cmds


def build_tap_commands(x, y, rng=None, jitter_radius=8):
    rng = rng or random.Random()
    x, y = jitter(x, y, jitter_radius, rng)
    hold = int(rng.uniform(45, 140))  # finger contact time
    # tiny drift during contact, like a real fingertip
    x2, y2 = jitter(x, y, 3, rng)
    return [["input", "swipe", str(x), str(y), str(x2), str(y2), str(hold)]]


def run(cmds, adb="adb", serial=None, dry_run=False, pause_rng=None):
    for cmd in cmds:
        full = [adb] + (["-s", serial] if serial else []) + ["shell"] + cmd
        if dry_run:
            print(" ".join(full))
        else:
            subprocess.run(full, check=True)
    if pause_rng is not None and not dry_run:
        time.sleep(pause_rng.uniform(0.15, 0.7))  # think/look pause between actions


def main(argv=None):
    p = argparse.ArgumentParser(description="Human-like ADB touch")
    sub = p.add_subparsers(dest="action", required=True)
    for name, nargs in (("tap", 2), ("swipe", 4)):
        sp = sub.add_parser(name)
        sp.add_argument("coords", nargs=nargs, type=int)
        sp.add_argument("--duration", type=int, default=None)
        sp.add_argument("--jitter", type=int, default=8 if name == "tap" else 6)
        sp.add_argument("--adb", default="adb")
        sp.add_argument("--serial", default=None)
        sp.add_argument("--seed", type=int, default=None)
        sp.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)
    rng = random.Random(args.seed)
    if args.action == "tap":
        cmds = build_tap_commands(*args.coords, rng=rng, jitter_radius=args.jitter)
    else:
        cmds = build_swipe_commands(*args.coords, duration_ms=args.duration,
                                    rng=rng, jitter_radius=args.jitter)
    run(cmds, adb=args.adb, serial=args.serial, dry_run=args.dry_run, pause_rng=rng)
    return 0


if __name__ == "__main__":
    sys.exit(main())
