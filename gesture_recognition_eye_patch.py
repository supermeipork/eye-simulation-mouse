import cv2
import mediapipe as mp
import pyautogui
import time
import math
import numpy as np

# =========================================================
# Industrial Virtual Eye-Mouse - Stable Release
# 眼控模式：
# 1) 转动头部/眼睛移动 -> 鼠标移动
# 2) 单闭左眼 (左侧 Wink) -> 鼠标左键点击
# 3) 单闭右眼 (右侧 Wink) -> 鼠标右键点击
# 按 q 退出
# =========================================================

# -----------------------------
# 摄像头 / UI 参数
# -----------------------------
CAMERA_INDEX = 0
CAM_W = 640
CAM_H = 480
# 眼睛移动的有效映射框。框越小，头转动的幅度要求越小（灵敏度越高）
FRAME_MARGIN_X = 150 
FRAME_MARGIN_Y = 120 

# -----------------------------
# 稳定性与控制参数
# -----------------------------
SMOOTHENING = 7.0         # 移动平滑度（人头微颤大，平滑度需设高，推荐 6-9）
CLICK_COOLDOWN = 0.5      # 点击冷却时间（秒），防止眨一次眼连点好几下
EAR_THRESHOLD = 0.18      # 闭眼判定阈值（Eye Aspect Ratio），小于此值认为闭眼

# PyAutoGUI 安全设置
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False
SCREEN_W, SCREEN_H = pyautogui.size()

# =========================================================
# MediaPipe 初始化
# =========================================================
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True, # 开启瞳孔和精细眼部追踪
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# 眼睛关键点索引
LEFT_EYE = [362, 385, 387, 263, 373, 380]  # 画面左侧的眼
RIGHT_EYE = [33, 160, 158, 133, 153, 144]  # 画面右侧的眼
CURSOR_ANCHOR = 168  # 眉心/鼻梁根部（控制鼠标移动的最稳定基准点）

# =========================================================
# 工具函数
# =========================================================
def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def get_ear(landmarks, eye_indices, w, h):
    """计算眼睛纵横比 (Eye Aspect Ratio)，用于精确判断闭眼"""
    def dist(p1, p2):
        return math.hypot((landmarks[p1].x - landmarks[p2].x) * w, 
                          (landmarks[p1].y - landmarks[p2].y) * h)
    
    # 垂直距离
    v1 = dist(eye_indices[1], eye_indices[5])
    v2 = dist(eye_indices[2], eye_indices[4])
    # 水平距离
    horiz = dist(eye_indices[0], eye_indices[3])
    
    return (v1 + v2) / (2.0 * horiz + 1e-6)

# =========================================================
# 状态变量初始化
# =========================================================
cap = cv2.VideoCapture(CAMERA_INDEX)
cap.set(3, CAM_W)
cap.set(4, CAM_H)

pTime = 0
prev_mouse_x, prev_mouse_y = 0.0, 0.0
curr_mouse_x, curr_mouse_y = 0.0, 0.0

last_left_click = 0.0
last_right_click = 0.0

print("🚀 Industrial AI Eye-Mouse 已启动")
print("👀 转动面部/眼睛：移动鼠标")
print("😉 单闭左眼：左键点击")
print("😉 单闭右眼：右键点击")
print("按 q 退出")
print("-" * 60)

while cap.isOpened():
    success, img = cap.read()
    if not success: break

    # 镜像翻转，符合照镜子直觉
    img = cv2.flip(img, 1)
    h, w, _ = img.shape
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    results = face_mesh.process(img_rgb)

    # 绘制高灵敏度操作映射框
    cv2.rectangle(img, (FRAME_MARGIN_X, FRAME_MARGIN_Y), 
                 (CAM_W - FRAME_MARGIN_X, CAM_H - FRAME_MARGIN_Y), (255, 0, 255), 2)

    status_text = "IDLE"
    status_color = (160, 160, 160)
    l_ear, r_ear = 0.0, 0.0

    if results.multi_face_landmarks:
        for face_lms in results.multi_face_landmarks:
            lms = face_lms.landmark
            
            # 1. 计算双眼的 EAR (闭眼程度)
            # 由于画面已经过 flip 翻转，MediaPipe 的 RIGHT_EYE 对应你的物理左眼
            phys_left_ear = get_ear(lms, RIGHT_EYE, w, h)
            phys_right_ear = get_ear(lms, LEFT_EYE, w, h)
            
            l_ear, r_ear = phys_left_ear, phys_right_ear

            # 2. 提取驱动光标的锚点 (眉心点 168)
            anchor_x = int(lms[CURSOR_ANCHOR].x * w)
            anchor_y = int(lms[CURSOR_ANCHOR].y * h)
            cv2.circle(img, (anchor_x, anchor_y), 8, (0, 255, 255), cv2.FILLED)

            now = time.time()

            # -------------------------
            # 动作 A：防抖平滑移动鼠标
            # -------------------------
            target_x = np.interp(anchor_x, (FRAME_MARGIN_X, CAM_W - FRAME_MARGIN_X), (0, SCREEN_W))
            target_y = np.interp(anchor_y, (FRAME_MARGIN_Y, CAM_H - FRAME_MARGIN_Y), (0, SCREEN_H))

            target_x = clamp(target_x, 0, SCREEN_W - 1)
            target_y = clamp(target_y, 0, SCREEN_H - 1)

            # 低通滤波平滑算法
            curr_mouse_x = prev_mouse_x + (target_x - prev_mouse_x) / SMOOTHENING
            curr_mouse_y = prev_mouse_y + (target_y - prev_mouse_y) / SMOOTHENING

            # 执行移动
            pyautogui.moveTo(curr_mouse_x, curr_mouse_y)
            prev_mouse_x, prev_mouse_y = curr_mouse_x, curr_mouse_y
            
            status_text = "TRACKING"
            status_color = (0, 255, 0)

            # -------------------------
            # 动作 B：眨眼点击判定 (差值判定法，抗角度干扰)
            # -------------------------
            # 闭眼标志：自身 EAR 小于阈值，且比另一只眼睛小 0.04 以上
            is_left_wink = phys_left_ear < EAR_THRESHOLD and (phys_right_ear - phys_left_ear) > 0.04
            is_right_wink = phys_right_ear < EAR_THRESHOLD and (phys_left_ear - phys_right_ear) > 0.04

            if is_left_wink:
                status_text = "LEFT CLICK"
                status_color = (0, 255, 255)
                if now - last_left_click >= CLICK_COOLDOWN:
                    pyautogui.click()
                    print("🖱️ 左眼眨眼 -> 左键点击")
                    last_left_click = now

            elif is_right_wink:
                status_text = "RIGHT CLICK"
                status_color = (0, 0, 255)
                if now - last_right_click >= CLICK_COOLDOWN:
                    pyautogui.rightClick()
                    print("🖲️ 右眼眨眼 -> 右键点击")
                    last_right_click = now

    # =========================================================
    # UI 界面渲染
    # =========================================================
    cTime = time.time()
    fps = 1 / (cTime - pTime) if pTime != 0 else 0
    pTime = cTime

    # 顶部信息栏
    cv2.rectangle(img, (0, 0), (w, 75), (0, 0, 0), -1)
    cv2.putText(img, f"STATUS: {status_text}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
    cv2.putText(img, f"FPS: {int(fps)}", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 0), 2)
    
    # 显示眼睛开合度 (帮助用户微调 EAR_THRESHOLD 阈值)
    cv2.putText(img, f"L-Eye EAR: {l_ear:.2f}", (380, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    cv2.putText(img, f"R-Eye EAR: {r_ear:.2f}", (380, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    cv2.imshow("Industrial AI Eye-Mouse", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()