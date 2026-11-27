
"""
HANDWALL - AI VIRTUAL NEON HANDWRITING SYSTEM

Controls:
    Pinch thumb + index finger  : Start writing
    Release pinch               : Stop writing
    1                            : Cyan
    2                            : Pink
    3                            : Green
    4                            : Blue
    5                            : Yellow
    6                            : Purple
    C                            : Clear canvas
    S                            : Save drawing
    Q                            : Quit
"""

import cv2
import mediapipe as mp
import numpy as np
import math
import os
from datetime import datetime

# ---------------- SETTINGS ----------------

CAM_INDEX = 0
FRAME_W = 1280
FRAME_H = 720

PINCH_ON = 0.30
PINCH_OFF = 0.42

SMOOTHING = 0.35
LINE_THICKNESS = 6
GLOW_BLUR = 31

# Neon colours in BGR format
COLORS = {
    "1": ((255, 255, 0), "CYAN"),
    "2": ((255, 0, 255), "PINK"),
    "3": ((0, 255, 0), "GREEN"),
    "4": ((255, 100, 0), "BLUE"),
    "5": ((0, 255, 255), "YELLOW"),
    "6": ((180, 0, 255), "PURPLE"),
}

current_color = COLORS["1"][0]
color_name = COLORS["1"][1]

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils


# ---------------- FUNCTIONS ----------------

def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def render_strokes(shape, strokes, stroke_colors):

    glow = np.zeros(shape, dtype=np.uint8)
    core = np.zeros(shape, dtype=np.uint8)

    for stroke, color in zip(strokes, stroke_colors):

        if not stroke:
            continue

        if len(stroke) == 1:
            cv2.circle(
                glow, stroke[0],
                LINE_THICKNESS, color, -1,
                cv2.LINE_AA
            )
            cv2.circle(
                core, stroke[0],
                2, (255, 255, 255), -1,
                cv2.LINE_AA
            )
        else:
            points = np.array(
                stroke, dtype=np.int32
            ).reshape(-1, 1, 2)

            cv2.polylines(
                glow, [points], False,
                color, LINE_THICKNESS,
                cv2.LINE_AA
            )

            cv2.polylines(
                core, [points], False,
                (255, 255, 255), 2,
                cv2.LINE_AA
            )

    return glow, core


def create_neon_canvas(shape, strokes, stroke_colors):

    glow, core = render_strokes(
        shape, strokes, stroke_colors
    )

    blurred = cv2.GaussianBlur(
        glow, (GLOW_BLUR, GLOW_BLUR), 0
    )

    canvas = np.zeros(shape, dtype=np.uint8)

    canvas = cv2.addWeighted(
        canvas, 1.0, blurred, 1.5, 0
    )

    canvas = cv2.addWeighted(
        canvas, 1.0, glow, 1.0, 0
    )

    canvas = cv2.add(canvas, core)

    return canvas


def save_drawing(canvas):

    folder = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "drawings"
    )

    os.makedirs(folder, exist_ok=True)

    filename = datetime.now().strftime(
        "HandWall_%Y%m%d_%H%M%S.png"
    )

    filepath = os.path.join(folder, filename)

    if cv2.imwrite(filepath, canvas):
        print("Drawing saved:", filepath)
    else:
        print("Error saving drawing!")


def draw_interface(frame, color_name, writing):

    cv2.rectangle(
        frame, (10, 10), (470, 115),
        (15, 15, 15), -1
    )

    cv2.putText(
        frame, "HANDWALL AI",
        (25, 43),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9, (255, 255, 255), 2
    )

    cv2.putText(
        frame, "COLOR: " + color_name,
        (25, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65, current_color, 2
    )

    status = "WRITING" if writing else "READY"

    status_color = (
        (0, 255, 0) if writing
        else (0, 200, 255)
    )

    cv2.putText(
        frame, status,
        (25, 102),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6, status_color, 2
    )

    cv2.putText(
        frame,
        "1-6 COLORS | C-CLEAR | S-SAVE | Q-QUIT",
        (20, FRAME_H - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55, (255, 255, 255), 1
    )


# ---------------- MAIN PROGRAM ----------------

def main():

    global current_color, color_name

    cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)

    if not cap.isOpened():
        cap = cv2.VideoCapture(CAM_INDEX)

    if not cap.isOpened():
        print("ERROR: Camera not detected!")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)

    print("HANDWALL CAMERA STARTED")

    strokes = []
    stroke_colors = []

    current_stroke = None
    previous_point = None

    writing = False
    smooth_x, smooth_y = None, None

    canvas = np.zeros(
        (FRAME_H, FRAME_W, 3),
        dtype=np.uint8
    )

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )

    try:

        while True:

            success, frame = cap.read()

            if not success:
                print("Camera frame error")
                break

            frame = cv2.resize(
                frame, (FRAME_W, FRAME_H)
            )

            # Mirror camera
            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(
                frame, cv2.COLOR_BGR2RGB
            )

            results = hands.process(rgb)

            pinch_detected = False

            if results.multi_hand_landmarks:

                for hand in results.multi_hand_landmarks:

                    # Draw hand skeleton
                    mp_draw.draw_landmarks(
                        frame,
                        hand,
                        mp_hands.HAND_CONNECTIONS
                    )

                    landmarks = hand.landmark

                    thumb = landmarks[4]
                    index = landmarks[8]

                    # Hand size normalization
                    wrist = landmarks[0]
                    middle = landmarks[9]

                    hand_size = distance(
                        wrist, middle
                    )

                    if hand_size > 0:

                        pinch_distance = (
                            distance(thumb, index)
                            / hand_size
                        )

                        if not writing:
                            pinch_detected = (
                                pinch_distance < PINCH_ON
                            )
                        else:
                            pinch_detected = (
                                pinch_distance < PINCH_OFF
                            )

                    # Index finger coordinates
                    x = int(index.x * FRAME_W)
                    y = int(index.y * FRAME_H)

                    x = max(0, min(FRAME_W - 1, x))
                    y = max(0, min(FRAME_H - 1, y))

                    # Smooth finger movement
                    if smooth_x is None:
                        smooth_x, smooth_y = x, y
                    else:
                        smooth_x = int(
                            smooth_x * (1 - SMOOTHING)
                            + x * SMOOTHING
                        )

                        smooth_y = int(
                            smooth_y * (1 - SMOOTHING)
                            + y * SMOOTHING
                        )

                    point = (smooth_x, smooth_y)

                    # Draw fingertip indicator
                    cv2.circle(
                        frame, point, 10,
                        current_color, -1
                    )

                    cv2.circle(
                        frame, point, 15,
                        (255, 255, 255), 2
                    )

                    # Start writing
                    if pinch_detected and not writing:

                        writing = True

                        current_stroke = [point]

                        strokes.append(current_stroke)
                        stroke_colors.append(current_color)

                        previous_point = point

                    # Continue writing
                    elif pinch_detected and writing:

                        if current_stroke is not None:

                            if previous_point is not None:

                                cv2.line(
                                    canvas,
                                    previous_point,
                                    point,
                                    current_color,
                                    LINE_THICKNESS,
                                    cv2.LINE_AA
                                )

                            current_stroke.append(point)

                        previous_point = point

                    # Stop writing
                    elif not pinch_detected and writing:

                        writing = False
                        current_stroke = None
                        previous_point = None

            else:

                writing = False
                current_stroke = None
                previous_point = None
                smooth_x, smooth_y = None, None

            # Render neon effect
            neon = create_neon_canvas(
                canvas.shape,
                strokes,
                stroke_colors
            )

            # Combine neon drawing with camera
            display = cv2.addWeighted(
                frame, 0.65,
                neon, 1.0, 0
            )

            draw_interface(
                display, color_name, writing
            )

            cv2.imshow("HANDWALL - AI NEON WRITING", display)

            key = cv2.waitKey(1) & 0xFF

            # Change neon colour
            if chr(key) in COLORS if key < 128 else False:

                current_color, color_name = COLORS[
                    chr(key)
                ]

            # Clear canvas
            elif key == ord('c') or key == ord('C'):

                strokes.clear()
                stroke_colors.clear()

                canvas[:] = 0

                current_stroke = None
                previous_point = None
                writing = False

                print("Canvas cleared!")

            # Save drawing
            elif key == ord('s') or key == ord('S'):

                saved_canvas = create_neon_canvas(
                    canvas.shape,
                    strokes,
                    stroke_colors
                )

                save_drawing(saved_canvas)

            # Quit
            elif key == ord('q') or key == ord('Q'):

                break

    finally:

        hands.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
