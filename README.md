# Industrial AI Eye-Mouse

**Move your head to point. Wink to click.** Each eye controls the button on its side.

<p align="center">
  <a href="gesture_recognition_eye_patch.py#L119-L174" title="Read the tracking and click logic"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://cdn.jsdelivr.net/gh/supermeipork/eye-simulation-mouse@dfaaa6da2c72fb9a1a5d12829110a5b11bcd1ceb/docs/still/wink.svg"><img width="100%" src="https://cdn.jsdelivr.net/gh/supermeipork/eye-simulation-mouse@a2824d0ab419c1fa39c356c5eb3a71b561e5fad1/docs/wink.svg" alt="Illustrated demo. A robot moves its head, selects a star with a left wink and opens a menu with a right wink."></picture></a>
  <br>
  <sub>Illustrated demo · 动作示意图</sub>
</p>

The gold dot marks the spot between your eyes. MediaPipe tracks [landmark 168](gesture_recognition_eye_patch.py#L41-L53) and the script moves the pointer [one seventh of the remaining distance](gesture_recognition_eye_patch.py#L126-L148) each frame. A quick wink sends a real mouse click.

## Try it on a desktop

Use a webcam and a fresh Python 3.11 environment. [Download the project](https://github.com/supermeipork/eye-simulation-mouse/archive/refs/heads/main.zip), unzip it and run these commands in the project folder.

```sh
python -m pip install numpy==1.26.4 opencv-contrib-python==4.11.0.86
python -m pip install mediapipe==0.10.21 pyautogui==0.9.54
```

**Start over an empty desktop.** The script [disables PyAutoGUI’s corner fail-safe](gesture_recognition_eye_patch.py#L34-L37). Keep the camera preview focused and press **q** to quit. If the preview loses focus, interrupt the process from the terminal with **Ctrl+C**.

```sh
python gesture_recognition_eye_patch.py
```

Center your face in the preview. Move the yellow dot inside the purple rectangle. Try a short wink once the pointer settles. Holding one eye shut can trigger another click after half a second.

## What counts as a wink?

The script measures the [eye aspect ratio (EAR)](gesture_recognition_eye_patch.py#L61-L74) of each eye. A smaller value means the eyelids are closer together. The default [click rule](gesture_recognition_eye_patch.py#L154-L174) requires one value below `0.18` and a gap greater than `0.04` between the two eyes.

| Example input | Left EAR | Right EAR | Output |
| --- | ---: | ---: | --- |
| Both eyes shut | 0.12 | 0.12 | No click |
| Left wink | 0.12 | 0.30 | Left click |
| Right wink | 0.29 | 0.11 | Right click |

These examples use synthetic landmarks and assume the corresponding button is off cooldown. Camera position, lighting and head angle can all affect the measurements.

## 中文使用指南

这是一个基于 MediaPipe Face Mesh 的虚拟眼控鼠标。**头部微动控制光标，左眼单眨触发左键，右眼单眨触发右键。** 程序用眉心位置控制方向，视线单独移动时光标不会跟随。

1. 准备摄像头和独立的 Python 3.11 环境，在项目目录运行上面的安装命令。
2. 先切到空白桌面，再启动脚本。程序会直接移动和点击系统鼠标，已关闭移到屏幕角落停止的功能。让预览窗口保持焦点，按 **q** 退出，也可以回到终端按 **Ctrl+C** 中断。
3. 正对摄像头，观察紫色框里的黄色眉心点。先试移动，再短暂单眨一侧眼睛。持续闭眼可能每隔半秒再次点击。

### 参数微调

看预览窗口右上角的左右眼 EAR 数值，再调整[脚本开头的参数](gesture_recognition_eye_patch.py#L20-L32)。

| 参数 | 默认值 | 调整效果 |
| --- | --- | --- |
| `SMOOTHENING` | 7.0 | 越大越平稳，跟随也越慢 |
| `EAR_THRESHOLD` | 0.18 | 眨眼没反应可略微调高，误触多可调低 |
| `FRAME_MARGIN_X` / `FRAME_MARGIN_Y` | 150 / 120 | 增大边距会缩小紫色框，移动相同距离时光标走得更远 |
| `CLICK_COOLDOWN` | 0.5 秒 | 左右键分别计时，调大可延长同一侧的点击间隔 |
