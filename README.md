# 视觉交互原型 · 头部与眨眼控制鼠标

用笔记本摄像头捕捉面部关键点。移动头部控制指针，对一侧眼睛做眨眼动作触发单击。

**Python · MediaPipe Face Mesh · OpenCV · PyAutoGUI**

## 信号与操作

| 输入 | 处理 | 输出 |
| --- | --- | --- |
| 眉心位置 | 将校准框内的位置映射到屏幕，并做平滑 | 鼠标移动 |
| 左右眼关键点 | 用眼睛纵横比（EAR）与左右眼差值判定单眼闭合 | 左键或右键点击 |
| 摄像头预览 | 显示有效区域，便于调整坐姿和镜头 | 校准反馈 |

## 运行

以下命令以 Python 3.11 为例，使用保留 `mp.solutions` 的 MediaPipe 版本。

```bash
python -m pip install opencv-python "mediapipe==0.10.21" pyautogui numpy
python gesture_recognition_eye_patch.py
```

面部保持在画面中央，先测试移动，再测试单侧眨眼。阈值、平滑系数与有效区域的配置位于 [主脚本](gesture_recognition_eye_patch.py) 开头。

这是人机交互实验。眼镜反光、逆光、头部角度和镜头帧率会影响效果。
