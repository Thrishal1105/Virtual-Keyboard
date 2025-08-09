import cv2
import mediapipe as mp
import numpy as np
import time
import webbrowser
import urllib.parse
# Optional: for sending keystrokes to external apps
try:
    import pyautogui
except ImportError:
    pyautogui = None

# Hand tracking setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Keyboard layout
KEYS = [
    ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
    ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
    ['Z', 'X', 'C', 'V', 'B', 'N', 'M'],
    ['SPACE', 'BACKSPACE', 'GOOGLE', 'YOUTUBE']  # Removed 'INSTAGRAM'
]

# Set window size and keyboard position
WINDOW_WIDTH = 1600  # Increased width
WINDOW_HEIGHT = 900  # Increased height
KEY_WIDTH = 80      # Smaller keys
KEY_HEIGHT = 80
KEY_SPACING_X = 20  # Adjust spacing if needed
KEY_SPACING_Y = 20
KEYBOARD_TOP = 120
KEYBOARD_LEFT = 80

# UI colors
KEY_COLOR = (245, 245, 245)
KEY_HOVER_COLOR = (255, 200, 100)
KEY_CLICK_COLOR = (255, 100, 100)
KEY_BORDER_COLOR = (50, 50, 50)
TEXT_COLOR = (30, 30, 30)
BG_COLOR = (40, 60, 90)
TYPED_BG_COLOR = (255, 255, 255)
TYPED_TEXT_COLOR = (40, 60, 90)

# Debounce settings
CLICK_DEBOUNCE_TIME = 0.25

# Smooth fingertip movement
SMOOTHING = 0.5

# Typed text
typed_text = ""
last_click_time = 0
last_fingertip = None

# Helper: Draw keyboard

def draw_keyboard(img, hover_idx=None, click_idx=None):
    key_positions = []
    y = KEYBOARD_TOP
    for row_idx, row in enumerate(KEYS):
        # Calculate total row width
        row_width = 0
        for key in row:
            if key == 'SPACE':
                row_width += KEY_WIDTH * 3
            elif key in ['BACKSPACE', 'GOOGLE', 'YOUTUBE']:  # Removed 'INSTAGRAM'
                row_width += KEY_WIDTH * 2
            else:
                row_width += KEY_WIDTH
            row_width += KEY_SPACING_X
        row_width -= KEY_SPACING_X  # Remove last spacing

        # Center row horizontally
        x = (WINDOW_WIDTH - row_width) // 2

        for col_idx, key in enumerate(row):
            if key == 'SPACE':
                box_width = KEY_WIDTH * 3
            elif key in ['BACKSPACE', 'GOOGLE', 'YOUTUBE']:  # Removed 'INSTAGRAM'
                box_width = KEY_WIDTH * 2
            else:
                box_width = KEY_WIDTH
            color = KEY_COLOR
            if hover_idx == (row_idx, col_idx):
                color = KEY_HOVER_COLOR
            if click_idx == (row_idx, col_idx):
                color = KEY_CLICK_COLOR
            cv2.rectangle(img, (x, y), (x+box_width, y+KEY_HEIGHT), color, -1, cv2.LINE_AA)
            cv2.rectangle(img, (x, y), (x+box_width, y+KEY_HEIGHT), KEY_BORDER_COLOR, 3, cv2.LINE_AA)
            font_scale = 2.0 if len(key) < 7 else 1.2
            # Adjust font scale based on key length
            if len(key) <= 2:
                font_scale = 1.0
            elif len(key) <= 7:
                font_scale = 0.7
            else:
                font_scale = 0.5
            text_size = cv2.getTextSize(key, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 3)[0]
            text_x = x + (box_width - text_size[0]) // 2
            text_y = y + (KEY_HEIGHT + text_size[1]) // 2
            cv2.putText(img, key, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, TEXT_COLOR, 3, cv2.LINE_AA)
            key_positions.append(((x, y, x+box_width, y+KEY_HEIGHT), (row_idx, col_idx), key))
            x += box_width + KEY_SPACING_X
        y += KEY_HEIGHT + KEY_SPACING_Y
    return key_positions

# Helper: Find hovered key

def get_hovered_key(fingertip, key_positions):
    x, y = fingertip
    for (x1, y1, x2, y2), idx, key in key_positions:
        if x1 <= x <= x2 and y1 <= y <= y2:
            return idx, key
    return None, None

# Helper: Check pinch gesture (index and thumb)
def is_pinch(hand_landmarks):
    # Thumb tip: 4, Index tip: 8
    thumb = hand_landmarks.landmark[4]
    index = hand_landmarks.landmark[8]
    dist = np.sqrt((thumb.x - index.x)**2 + (thumb.y - index.y)**2)
    return dist < 0.05

# Helper: Smooth fingertip

def smooth_point(pt1, pt2):
    if pt1 is None:
        return pt2
    return (int(pt1[0]*SMOOTHING + pt2[0]*(1-SMOOTHING)), int(pt1[1]*SMOOTHING + pt2[1]*(1-SMOOTHING)))

# Main loop
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, WINDOW_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, WINDOW_HEIGHT)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.resize(frame, (WINDOW_WIDTH, WINDOW_HEIGHT))
    frame = cv2.flip(frame, 1)
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    key_positions = draw_keyboard(frame)
    hover_idx = None
    click_idx = None
    fingertip = None
    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        h, w, _ = frame.shape
        ix = hand_landmarks.landmark[8]
        fingertip = (int(ix.x * w), int(ix.y * h))
        fingertip = smooth_point(last_fingertip, fingertip)
        last_fingertip = fingertip
        cv2.circle(frame, fingertip, 18, (255, 255, 0), -1, cv2.LINE_AA)
        hover_idx, hovered_key = get_hovered_key(fingertip, key_positions)
        if hover_idx:
            draw_keyboard(frame, hover_idx=hover_idx)
        if is_pinch(hand_landmarks):
            now = time.time()
            if now - last_click_time > CLICK_DEBOUNCE_TIME and hover_idx:
                click_idx = hover_idx
                last_click_time = now
                # Handle key press
                if hovered_key == 'SPACE':
                    typed_text += ' '
                elif hovered_key == 'BACKSPACE':
                    typed_text = typed_text[:-1]
                elif hovered_key == 'GOOGLE':
                    if typed_text.strip():
                        s = urllib.parse.quote_plus(typed_text.strip())
                        url = f"https://www.google.com/search?q={s}"
                        webbrowser.open(url)
                elif hovered_key == 'YOUTUBE':
                    if typed_text.strip():
                        s = urllib.parse.quote_plus(typed_text.strip())
                        url = f"https://www.youtube.com/results?search_query={s}"
                        webbrowser.open(url)
                # Removed Instagram block
                else:
                    typed_text += hovered_key
                if pyautogui:
                    if hovered_key == 'SPACE':
                        pyautogui.press('space')
                    elif hovered_key == 'BACKSPACE':
                        pyautogui.press('backspace')
                    elif hovered_key == 'ENTER':
                        pyautogui.press('enter')
                    else:
                        pyautogui.press(hovered_key.lower())
    # Draw typed text area
    cv2.rectangle(frame, (KEYBOARD_LEFT, WINDOW_HEIGHT-160), (WINDOW_WIDTH-KEYBOARD_LEFT, WINDOW_HEIGHT-60), TYPED_BG_COLOR, -1, cv2.LINE_AA)
    cv2.rectangle(frame, (KEYBOARD_LEFT, WINDOW_HEIGHT-160), (WINDOW_WIDTH-KEYBOARD_LEFT, WINDOW_HEIGHT-60), KEY_BORDER_COLOR, 2, cv2.LINE_AA)
    cv2.putText(frame, typed_text, (KEYBOARD_LEFT+20, WINDOW_HEIGHT-90), cv2.FONT_HERSHEY_SIMPLEX, 2.5, TYPED_TEXT_COLOR, 5, cv2.LINE_AA)
    cv2.imshow('Gesture Virtual Keyboard', frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break
cap.release()
cv2.destroyAllWindows()
