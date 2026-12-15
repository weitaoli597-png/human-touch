---
name: human-touch
description: Human-like touch trajectories (Bezier swipe paths, ease-in-out speed, landing jitter, random pauses, variable tap hold) for operating the owner's own Android phone via ADB. Use instead of raw `adb shell input tap/swipe` whenever Muse operates li's phones (Redmi / OPPO / Xiaomi 9) so gestures resemble a real finger.
---

# Human Touch

用途：li 自有手机的正常操作拟人化。替代裸 `input tap/swipe` 的直线匀速轨迹。

## 原理

- **贝塞尔曲线滑动**：三次贝塞尔路径，控制点带垂直偏移，轨迹自然弯曲而非直线
- **加减速**：smoothstep 缓动，起手慢、中间快、落点慢
- **落点偏移**：高斯分布抖动（默认 tap ±8px、swipe ±6px），每次落点不同
- **手指微颤**：路径中段叠加小幅随机抖动，端点衰减
- **按压时长**：tap 接触 45–140ms 随机，带落点漂移
- **随机停顿**：动作后 0.15–0.7 秒思考停顿
- **速度拟人**：滑动速度 800–1600 px/s 随机，总时长随距离变化

## 用法

```bash
# 点击（坐标为目标中心，自动抖动）
python3 ~/workspace/custom-skills/human-touch/scripts/human_touch.py tap 540 1200 --serial <serial>

# 滑动
python3 ~/workspace/custom-skills/human-touch/scripts/human_touch.py swipe 540 1600 540 600 --serial <serial>

# 只看将执行的命令，不真点
python3 ~/workspace/custom-skills/human-touch/scripts/human_touch.py swipe 540 1600 540 600 --dry-run

# 指定 adb 路径（如 PC 上的 adb 经 MuseLink 执行时）
python3 ... tap 540 1200 --adb D:\\platform-tools\\adb.exe
```

参数：`--duration` 指定滑动总毫秒；`--jitter` 抖动半径（精细操作调小到 2–3，点小按钮时尤其注意）；`--seed` 复现轨迹（调试用，正式操作不要固定 seed）。

## 实现说明

- 无 root：分段 `input swipe` 串联贝塞尔采样点（4–24 段），段间时长随机分配。段与段之间有极小间隔，绝大多数 App 无感知。
- root 后（小米9）：可升级为 `/dev/input/eventX` 注入原始触摸事件（ABS_MT_POSITION + 压力/接触面积），轨迹生成逻辑不变，只换执行层。届时在本 skill 内加 `sendevent` 执行器。
- 注意：拟人轨迹降低的是行为特征，不改变 root/ADB 本身的可检测性；微信/支付宝/银行类 App 仍可能因 root 限制功能。

## 测试

```bash
python3 ~/workspace/custom-skills/human-touch/tests/test_human_touch.py
```

覆盖：端点精确、路径弯曲、缓动间距、抖动有界且多变、滑动段链式衔接与总时长、tap 时长范围、跨运行随机性。
