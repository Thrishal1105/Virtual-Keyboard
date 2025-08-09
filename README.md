# Gesture Virtual Keyboard Search

This project is a gesture-based virtual keyboard that allows users to type using hand gestures and perform search queries on Google or YouTube.

## Features

- Finger gesture detection using MediaPipe
- Virtual keyboard rendered with OpenCV
- Type by pinching your index finger and thumb over a key
- Special keys: SPACE, BACKSPACE, GOOGLE, YOUTUBE
- Typed text area displayed on screen
- Optional: Send keystrokes to other applications using pyautogui

## Installation

Install the required Python packages:

```sh
pip install opencv-python mediapipe numpy pyautogui
```

## Usage

Run the main application:

```sh
python gesture_virtual_keyboard.py
```

- The webcam window will open and display the virtual keyboard.
- Move your hand in front of the webcam.
- Hover your index finger over a key to highlight it.
- Pinch your thumb and index finger together to "press" the key.
- Typed text will appear in the text bar at the bottom.
- Press special keys:
  - **SPACE**: Adds a space.
  - **BACKSPACE**: Deletes the last character.
  - **GOOGLE**: Opens a Google search for the typed text.
  - **YOUTUBE**: Opens a YouTube search for the typed text.
- Press `Esc` to exit the application.

## File Structure

- `gesture_virtual_keyboard.py`: Main application logic.

## Notes

- Ensure your webcam is connected and working. The app uses your webcam to detect hand gestures.
- For best results, use the application in a well-lit environment with a plain background.
- The Instagram button and related functionality have been removed for simplicity.

## Customization

- To change the keyboard layout or add/remove keys, edit the `KEYS` variable in `gesture_virtual_keyboard.py`.
- You can adjust window and key sizes by modifying `WINDOW_WIDTH`, `WINDOW_HEIGHT`, `KEY_WIDTH`, and `KEY_HEIGHT`.

## License

MIT License

## Credits