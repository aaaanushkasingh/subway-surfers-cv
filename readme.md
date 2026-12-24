# Subway Surfers CV Controller

Control browser-based Subway Surfers games (tested on Subway Crackers) in real time using hand gestures tracked through your webcam. Built with **Python**, **OpenCV**, **MediaPipe Tasks (`HandLandmarker`)**, and **PyAutoGUI**.

## Features
- **Sliding-Window Swipe Detection:** Tracks index fingertip movement across a short time window (~280 ms) for crisp lane switches, jumps, and rolls—reducing horizontal drift errors on downward rolls.
- **Neon Finger Trail:** Renders a fading cyan-to-magenta motion trail on the webcam feed using a `deque`.
- **Hoverboard Gesture:** Pinch thumb and index finger together to trigger `Space`.
- **Pause Gesture:** Hold up a peace sign (index + middle up, ring + pinky curled) to trigger `P`.
- **Low-Latency Input:** Zeroed PyAutoGUI pauses and dedicated cooldown timers per action so gestures don't double-fire.

## Controls
| Gesture | Key Pressed | Action |
| :--- | :--- | :--- |
| Swipe Left / Right | `Left` / `Right` | Switch lane |
| Swipe Up | `Up` | Jump |
| Swipe Down | `Down` | Roll |
| Thumb–Index Pinch | `Space` | Activate Hoverboard |
| Peace Sign | `P` | Pause / Resume |
| Press `q` (in CV window) | — | Quit controller |

## Tech Stack
- **Python 3.14**
- **OpenCV** (`opencv-python`) – webcam capture and HUD/trail rendering
- **MediaPipe Tasks API** (`mediapipe`) – real-time single-hand landmark detection (`hand_landmarker.task`)
- **PyAutoGUI** (`pyautogui`) – OS-level keyboard input injection

## Setup & Installation

1. **Clone the repository**
   ```bash
   git clone [https://github.com/aaaanushkasingh/subway-surfers-cv.git](https://github.com/aaaanushkasingh/subway-surfers-cv.git)
   cd subway-surfers-cv

2. Create and activate a virtual environment
py -3.14 -m venv venv
.\venv\Scripts\Activate.ps1

3.Install dependencies
pip install -r requirements.txt

4. Download the MediaPipe Hand Landmarker model
curl.exe -L -o hand_landmarker.task [https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task)

Usage
Run the controller:
python subway_cv.py
Open a browser-based Subway Surfers game (e.g., Subway Crackers) side-by-side with the webcam window.
Click inside the game canvas so OS keyboard focus stays on the browser.
Use hand gestures to play. Press q while the webcam window is focused to exit.

Troubleshooting
Inputs aren't reaching the game: Click directly inside the game canvas (exit fullscreen if needed) or swap pyautogui for pynput if a specific website ignores synthetic key presses.
Pause key doesn't work: Some browser clones use Escape instead of P—update pyautogui.press("p") in subway_cv.py to match the game's keybind.
Sensitivity tweaks: Adjust MIN_SWIPE_PX, AXIS_DOMINANCE, DOWN_BIAS, or SWIPE_COOLDOWN near the top of subway_cv.py.