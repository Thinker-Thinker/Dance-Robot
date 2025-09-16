import serial
import time
import cv2
import mediapipe as mp

# --- 1. CONFIGURATION ---
ARDUINO_COM_PORT = "COM5"  # Your confirmed COM port
ARDUINO_BAUD_RATE = 115200

# --- 2. CORRECTED HELPER FUNCTION (Fire-and-Forget) ---
# This function now ONLY sends data and does NOT wait for a reply,
# perfectly matching your new Arduino sketch.
def send_command(arduino_port, command):
    if arduino_port and arduino_port.is_open:
        print(f"Sending command: {command}")
        arduino_port.write(f"{command};".encode())

# --- 3. INITIALIZATION ---
print("Initializing MediaPipe and Camera...")
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("FATAL ERROR: Could not open camera."); exit()
print("MediaPipe and Camera initialized.")

arduino = None
try:
    print(f"Connecting to Arduino on {ARDUINO_COM_PORT}...")
    arduino = serial.Serial(port=ARDUINO_COM_PORT, baudrate=ARDUINO_BAUD_RATE, timeout=2)
    time.sleep(2)
    print("Connection successful.")
except Exception as e:
    print(f"Error: Could not connect to Arduino. {e}")

# State variables to prevent command flooding
last_left_arm_state = ""
last_right_arm_state = ""
last_head_tilt_state = ""
last_eyelids_state = ""
last_eye_pan_state = ""
last_eye_tilt_state = ""

# --- 4. MAIN LOOP ---
try:
    while cap.isOpened():
        success, frame = cap.read()
        if not success: continue

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb_frame)

        if results.pose_landmarks and arduino:
            landmarks = results.pose_landmarks.landmark

            # Get key landmarks for gestures
            left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
            left_wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST]
            right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
            right_wrist = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]
            nose = landmarks[mp_pose.PoseLandmark.NOSE]
            left_eye = landmarks[mp_pose.PoseLandmark.LEFT_EYE]
            right_eye = landmarks[mp_pose.PoseLandmark.RIGHT_EYE]

            # --- Left Arm Logic ---
            if left_wrist.visibility > 0.5:
                if left_wrist.y < left_shoulder.y - 0.2: current_left_arm_state = "L_ARM_UP"
                elif left_wrist.y > left_shoulder.y + 0.2: current_left_arm_state = "L_ARM_DOWN"
                else: current_left_arm_state = "L_ARM_MID"

                if current_left_arm_state != last_left_arm_state:
                    send_command(arduino, current_left_arm_state)
                    last_left_arm_state = current_left_arm_state
            
            # Staggering delay to prevent power spikes and buffer overflow
            time.sleep(0.1) 
            
            # --- Right Arm Logic ---
            if right_wrist.visibility > 0.5:
                if right_wrist.y < right_shoulder.y - 0.2: current_right_arm_state = "R_ARM_UP"
                elif right_wrist.y > right_shoulder.y + 0.2: current_right_arm_state = "R_ARM_DOWN"
                else: current_right_arm_state = "R_ARM_MID"

                if current_right_arm_state != last_right_arm_state:
                    send_command(arduino, current_right_arm_state)
                    last_right_arm_state = current_right_arm_state

            # --- Head Tilt Logic (Up/Down) ---
            if nose.visibility > 0.5:
                eye_mid_y = (left_eye.y + right_eye.y) / 2
                if nose.y < eye_mid_y - 0.03: current_head_tilt_state = "HEAD_UP"
                elif nose.y > eye_mid_y + 0.03: current_head_tilt_state = "HEAD_DOWN"
                else: current_head_tilt_state = "HEAD_MID" 

                if current_head_tilt_state != last_head_tilt_state:
                    send_command(arduino, current_head_tilt_state)
                    last_head_tilt_state = current_head_tilt_state

            # --- Eyelid Logic (Using Right Hand Height as a Switch) ---
            if right_wrist.visibility > 0.5:
                if right_wrist.y < nose.y: current_eyelids_state = "EYELIDS_CLOSED"
                else: current_eyelids_state = "EYELIDS_OPEN"
                
                if current_eyelids_state != last_eyelids_state:
                    send_command(arduino, current_eyelids_state)
                    last_eyelids_state = current_eyelids_state

            # --- Eye Control Logic (Using Left Hand as a Virtual Joystick) ---
            if left_wrist.visibility > 0.5:
                # Eye Pan (Left/Right)
                shoulder_mid_x = (left_shoulder.x + right_shoulder.x) / 2
                if left_wrist.x < shoulder_mid_x - 0.2: current_eye_pan_state = "EYES_LEFT"
                elif left_wrist.x > shoulder_mid_x + 0.2: current_eye_pan_state = "EYES_RIGHT"
                else: current_eye_pan_state = "EYES_CENTER"

                if current_eye_pan_state != last_eye_pan_state:
                    send_command(arduino, current_eye_pan_state)
                    last_eye_pan_state = current_eye_pan_state
                
                # Eye Tilt (Up/Down)
                if left_wrist.y < left_shoulder.y - 0.1: current_eye_tilt_state = "EYES_UP"
                elif left_wrist.y > left_shoulder.y + 0.1: current_eye_tilt_state = "EYES_DOWN"
                else: current_eye_tilt_state = "EYES_CENTER"

                if current_eye_tilt_state != last_eye_tilt_state:
                    send_command(arduino, current_eye_tilt_state)
                    last_eye_tilt_state = current_eye_tilt_state

        # Visualization
        mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        cv2.imshow('Robot Control', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'): break
finally:
    # Cleanup
    print("\nShutting down...")
    if arduino and arduino.is_open: arduino.close()
    cap.release()
    cv2.destroyAllWindows()