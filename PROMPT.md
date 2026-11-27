# HandWall – Complete Prompt

You are an expert Python computer-vision developer. Build **HandWall – AI Virtual Handwriting System**.

## Goal
A real-time app that lets a user write in the air with hand gestures using a laptop webcam, rendered as smooth neon handwriting over the live camera feed.

## Tech stack
Python 3.12, OpenCV (`opencv-python`), MediaPipe Hands (`mediapipe==0.10.14`, legacy `mp.solutions.hands` API), NumPy. Works on macOS, Windows, Linux.

## Functional requirements
1. Capture the built-in webcam (index 0), 1280x720, mirror the frame horizontally.
2. Track one hand with MediaPipe Hands (detection confidence 0.7, tracking 0.6).
3. **Write gesture:** pinching thumb tip (landmark 4) and index tip (landmark 8) starts writing. Releasing stops it.
   - Normalise pinch distance by hand size (wrist landmark 0 to middle MCP landmark 9).
   - Use hysteresis (start < 0.28, stop > 0.38) to prevent flicker.
4. The pen point is the midpoint of thumb and index tips, smoothed with an exponential moving average (factor ~0.35).
5. **Multiple strokes:** each pinch creates a new stroke; releasing lets the user reposition and write another word without connecting lines. If the hand leaves the frame, end the stroke.
6. **Neon effect:** draw strokes with anti-aliased polylines, a Gaussian-blurred glow layer, and a thin white core line; dim the camera feed so the neon stands out.
7. Show a cursor circle (orange = hovering, green = writing), hand skeleton, status text ("No hand" / "Hover" / "Writing"), and a controls hint.
8. Keys: `C` clears the canvas, `Q` quits.
9. Handle webcam open failure gracefully and release resources on exit.

## Code quality
- Single file `main.py` with clear constants at the top (thresholds, colour, thickness, smoothing).
- Small helper functions, comments, no global mutable state beyond `main()`.
- Provide `requirements.txt` with pinned versions and a README (overview, features, install, run, controls, future improvements, author, MIT license).

## Future improvements (not implemented)
Multiple neon colours, gesture-based colour selection, virtual keyboard, handwriting recognition, full-screen digital wall interface.

## Deliverables
`main.py`, `requirements.txt`, `README.md`.
