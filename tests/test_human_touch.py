import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from human_touch import bezier_points, build_swipe_commands, build_tap_commands, jitter


def test_endpoints_exact():
    pts = bezier_points(100, 200, 500, 900, 12, random.Random(1))
    assert pts[0] == (100, 200) and pts[-1] == (500, 900)
    assert len(pts) == 13


def test_path_curves_not_straight():
    pts = bezier_points(0, 0, 1000, 0, 20, random.Random(2))
    assert max(abs(y) for _, y in pts) > 20  # bends off the straight line


def test_ease_in_out_spacing():
    pts = bezier_points(0, 0, 1000, 0, 20, random.Random(3))
    d = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(20)]
    assert d[10] > d[0] and d[10] > d[-1]  # faster in the middle


def test_jitter_bounded_and_varies():
    rng = random.Random(4)
    pts = [jitter(500, 500, 8, rng) for _ in range(50)]
    assert all(abs(x - 500) <= 8 and abs(y - 500) <= 8 for x, y in pts)
    assert len(set(pts)) > 10


def test_swipe_commands_chain_and_duration():
    cmds = build_swipe_commands(100, 1500, 100, 400, rng=random.Random(5))
    assert len(cmds) >= 4
    for a, b in zip(cmds, cmds[1:]):
        assert a[4:6] == b[2:4]  # segments chain end-to-start
    total = sum(int(c[6]) for c in cmds)
    assert 100 <= total <= 1000


def test_tap_hold_human_range():
    for seed in range(20):
        cmd = build_tap_commands(300, 600, rng=random.Random(seed))[0]
        assert 45 <= int(cmd[6]) <= 140


def test_randomness_across_runs():
    a = build_swipe_commands(0, 0, 800, 800, rng=random.Random(10))
    b = build_swipe_commands(0, 0, 800, 800, rng=random.Random(11))
    assert a != b


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
    print("all tests passed")
