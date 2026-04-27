# Industrial AI Eye-Mouse (基于 MediaPipe 的虚拟眼控鼠标)

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Latest-green.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-Latest-orange.svg)

## 📖 项目简介
本项目是一个高性能、低延迟的视觉交互系统，允许用户通过**头部运动**控制鼠标光标，并通过**单眼眨眼 (Wink)** 实现鼠标的点击功能。该系统专为辅助交互、工业免手操作或极客体验设计。



## ✨ 核心特性
* **高精度追踪**：基于 MediaPipe Face Mesh 468 个面部关键点，开启瞳孔细化追踪。
* **智能点击判定**：采用 EAR (Eye Aspect Ratio) 算法结合差值判定，精准区分正常眨眼与功能性眨眼。
* **极简操作**：
    * **移动**：以眉心 (Landmark 168) 为锚点，通过头部微动控制光标。
    * **左键点击**：闭左眼（物理左眼）。
    * **右键点击**：闭右眼（物理右眼）。
* **平滑系统**：内置一阶低通滤波平滑算法，消除摄像头噪声带来的光标抖动。

## 🛠️ 安装说明

### 1. 环境依赖
确保你已安装 Python 3.8+，然后安装以下库：

bash
pip install opencv-python mediapipe pyautogui numpy

使用指南
启动程序：
直接运行脚本。程序启动后会开启摄像头预览窗口。

校准位置：
确保面部处于画面中心。画面中会出现一个紫色方框，这是你的操作感应区。

参数微调（根据个人情况修改代码开头）：

SMOOTHENING：值越大光标越稳，但延迟感略增。

EAR_THRESHOLD：如果你发现眨眼没反应，尝试调大此值；如果容易误触发，调小此值。

FRAME_MARGIN：方框越小，鼠标灵敏度越高。
