# human-touch

Human-like touch trajectories for operating your own Android phone via ADB — a drop-in replacement for raw `adb shell input tap/swipe`, whose straight-line, constant-speed gestures look nothing like a real finger.

## What it does

- **Bezier swipe paths** — cubic Bezier curve with perpendicular control-point offset, so swipes bend naturally instead of running ruler-straight
- **Ease-in-out speed** — smoothstep easing: slow start, fast middle, slow landing
- **Landing jitter** — Gaussian-distributed endpoint offset (tap ±8px, swipe ±6px by default), different every time
- **Finger tremor** — small random wobble mid-path, fading at the endpoints
- **Variable tap hold** — 45–140ms random contact time with landing drift
- **Random pauses** — 0.15–0.7s "thinking" pause after each action
- **Human swipe speed** — 800–1600 px/s randomized, duration scales with distance

No root required: the executor chains segmented `input swipe` calls along the sampled curve. On a rooted device the same trajectory logic can drive raw `/dev/input` touch injection (with pressure / contact area) by swapping only the execution layer.

## Usage

```bash
# Tap (coordinates are the target center; jitter is applied automatically)
python3 scripts/human_touch.py tap 540 1200 --serial <serial>

# Swipe
python3 scripts/human_touch.py swipe 540 1600 540 600 --serial <serial>

# Preview the commands without touching the device
python3 scripts/human_touch.py swipe 540 1600 540 600 --dry-run
```

Options: `--duration` total swipe time in ms; `--jitter` jitter radius (use 2–3 for small buttons); `--seed` reproduce a trajectory (debugging only — don't fix the seed in real use); `--adb` path to the adb binary.

## Tests

```bash
python3 tests/test_human_touch.py
```

Covers endpoint accuracy, path curvature, easing spacing, bounded/varied jitter, segment chaining and total duration, tap hold range, and cross-run randomness.

## Notes

- This is also packaged as an agent skill (`SKILL.md`) so an AI assistant operating the phone uses human-like gestures by default.
- Human-like trajectories only reduce behavioral fingerprints; they don't change the detectability of root/ADB itself. Banking/payment apps may still restrict features on rooted devices.
- Intended for automating your own devices.
