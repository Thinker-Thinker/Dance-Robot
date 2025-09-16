import sys, time, serial
import cv2
import mediapipe as mp
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QTextEdit, QPushButton, QHBoxLayout, QGroupBox
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer, Qt

# --- Arduino Config ---
ARDUINO_COM_PORT = "COM5"
ARDUINO_BAUD_RATE = 115200

arduino = None
try:
    arduino = serial.Serial(ARDUINO_COM_PORT, ARDUINO_BAUD_RATE, timeout=2)
    time.sleep(2)
    print("Arduino connected.")
except Exception as e:
    print(f"Could not connect to Arduino: {e}")
    arduino = None

# --- Mediapipe Pose Setup ---
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils


class RobotGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Robot Gesture Control (PyQt5)")
        self.setGeometry(100, 100, 950, 700)

        # --- Layout ---
        layout = QVBoxLayout()

        # Camera feed
        self.video_label = QLabel(self)
        self.video_label.setFixedSize(900, 500)
        layout.addWidget(self.video_label, alignment=Qt.AlignCenter)

        # Log box
        self.log_box = QTextEdit(self)
        self.log_box.setReadOnly(True)
        layout.addWidget(self.log_box)

        # Override buttons
        override_box = QGroupBox("Manual Overrides")
        override_layout = QHBoxLayout()

        # Eyelids
        self.btn_lids_open = QPushButton("Eyelids Open")
        self.btn_lids_close = QPushButton("Eyelids Close")
        self.btn_lids_open.clicked.connect(lambda: self.send_command("EYELIDS_OPEN"))
        self.btn_lids_close.clicked.connect(lambda: self.send_command("EYELIDS_CLOSED"))
        override_layout.addWidget(self.btn_lids_open)
        override_layout.addWidget(self.btn_lids_close)

        # Eyes (Left/Center/Right)
        self.btn_eyes_left = QPushButton("Eyes Left")
        self.btn_eyes_center = QPushButton("Eyes Center")
        self.btn_eyes_right = QPushButton("Eyes Right")
        self.btn_eyes_left.clicked.connect(lambda: self.send_command("EYES_LEFT"))
        self.btn_eyes_center.clicked.connect(lambda: self.send_command("EYES_CENTER"))
        self.btn_eyes_right.clicked.connect(lambda: self.send_command("EYES_RIGHT"))
        override_layout.addWidget(self.btn_eyes_left)
        override_layout.addWidget(self.btn_eyes_center)
        override_layout.addWidget(self.btn_eyes_right)

        override_box.setLayout(override_layout)
        layout.addWidget(override_box)

        # Reset & Exit buttons
        control_box = QGroupBox("System Controls")
        control_layout = QHBoxLayout()

        self.btn_reset = QPushButton("Reset")
        self.btn_exit = QPushButton("Exit")

        # Reset button action
        self.btn_reset.clicked.connect(self.reset_robot)

        # Exit button action
        self.btn_exit.clicked.connect(self.close)  # Calls closeEvent()

        control_layout.addWidget(self.btn_reset)
        control_layout.addWidget(self.btn_exit)
        control_box.setLayout(control_layout)

        layout.addWidget(control_box)

        self.setLayout(layout)

        # Open camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.log("ERROR: Could not open camera. Camera feed will not run.")
            # do not start timer; still allow GUI interactions
            self.timer = None
        else:
            # Timer for updating frames
            self.timer = QTimer()
            self.timer.timeout.connect(self.update_frame)
            self.timer.start(30)  # ~33fps

        # State memory to avoid flooding Arduino
        self.last_left_arm_state = ""
        self.last_right_arm_state = ""
        self.last_head_tilt_state = ""
        self.last_eyelids_state = ""
        self.last_eye_pan_state = ""
        self.last_eye_tilt_state = ""

        self.log("GUI initialized.")

    def reset_robot(self):
        """Reset all states to default"""
        self.send_command("L_ARM_MID")
        self.send_command("R_ARM_MID")
        self.send_command("EYES_CENTER")
        self.send_command("EYELIDS_CLOSED")
        self.send_command("HEAD_MID")

        # update local state trackers
        self.last_left_arm_state = "L_ARM_MID"
        self.last_right_arm_state = "R_ARM_MID"
        self.last_eye_pan_state = "EYES_CENTER"
        self.last_eye_tilt_state = "EYES_CENTER"
        self.last_eyelids_state = "EYELIDS_CLOSED"
        self.last_head_tilt_state = "HEAD_MID"

        self.log("Robot reset to neutral state.")

    def log(self, message):
        # safe logging even during init
        try:
            self.log_box.append(message)
            self.log_box.verticalScrollBar().setValue(self.log_box.verticalScrollBar().maximum())
        except Exception:
            print("LOG:", message)

    def send_command(self, command):
        global arduino
        if arduino and getattr(arduino, "is_open", False):
            try:
                arduino.write(f"{command};".encode())
                self.log(f"Sent: {command}")
            except Exception as e:
                self.log(f"Error sending {command}: {e}")
        else:
            self.log(f"[Simulated send] {command} (Arduino not connected)")

    def update_frame(self):
        """Main camera -> mediapipe -> command loop. Exceptions are caught and logged."""
        try:
            ret, frame = self.cap.read()
            if not ret or frame is None:
                # If frame fail, stop trying to spam logs; do a single log and return
                self.log("Warning: Empty frame captured.")
                return

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb_frame)

            if results.pose_landmarks:
                mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

                landmarks = results.pose_landmarks.landmark

                left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
                right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
                left_wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST]
                right_wrist = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]
                nose = landmarks[mp_pose.PoseLandmark.NOSE]
                left_eye = landmarks[mp_pose.PoseLandmark.LEFT_EYE]
                right_eye = landmarks[mp_pose.PoseLandmark.RIGHT_EYE]

                # --- Left Arm Logic ---
                if left_wrist.visibility > 0.5:
                    if left_wrist.y < left_shoulder.y - 0.1:
                        current_left_arm_state = "L_ARM_UP"
                    elif left_wrist.y > left_shoulder.y + 0.1:
                        current_left_arm_state = "L_ARM_DOWN"
                    else:
                        current_left_arm_state = "L_ARM_MID"

                    if current_left_arm_state != self.last_left_arm_state:
                        self.send_command(current_left_arm_state)
                        self.last_left_arm_state = current_left_arm_state

                # --- Right Arm Logic ---
                if right_wrist.visibility > 0.5:
                    if right_wrist.y < right_shoulder.y - 0.1:
                        current_right_arm_state = "R_ARM_UP"
                    elif right_wrist.y > right_shoulder.y + 0.1:
                        current_right_arm_state = "R_ARM_DOWN"
                    else:
                        current_right_arm_state = "R_ARM_MID"

                    if current_right_arm_state != self.last_right_arm_state:
                        self.send_command(current_right_arm_state)
                        self.last_right_arm_state = current_right_arm_state

                # --- Head Tilt + Turn Logic ---
                if nose.visibility > 0.5:
                    eye_mid_y = (left_eye.y + right_eye.y) / 2
                    if nose.y < eye_mid_y - 0.03:
                        current_head_tilt_state = "HEAD_UP"
                    elif nose.y > eye_mid_y + 0.03:
                        current_head_tilt_state = "HEAD_DOWN"
                    else:
                        current_head_tilt_state = "HEAD_MID"

                    # Override with HEAD_LEFT / HEAD_RIGHT if arm positions match
                    if (left_wrist.visibility > 0.5 and right_wrist.visibility > 0.5):
                        # Right hand up, left hand down -> HEAD_RIGHT
                        if right_wrist.y < right_shoulder.y - 0.1 and left_wrist.y > left_shoulder.y + 0.1:
                            current_head_tilt_state = "HEAD_RIGHT"
                        # Left hand up, right hand down -> HEAD_LEFT
                        elif left_wrist.y < left_shoulder.y - 0.1 and right_wrist.y > right_shoulder.y + 0.1:
                            current_head_tilt_state = "HEAD_LEFT"

                    if current_head_tilt_state != self.last_head_tilt_state:
                        self.send_command(current_head_tilt_state)
                        self.last_head_tilt_state = current_head_tilt_state

                # --- Eyelid Logic ---
                if right_wrist.visibility > 0.5 and nose.visibility > 0.0:
                    if right_wrist.y < nose.y:
                        current_eyelids_state = "EYELIDS_CLOSED"
                    else:
                        current_eyelids_state = "EYELIDS_OPEN"

                    if current_eyelids_state != self.last_eyelids_state:
                        self.send_command(current_eyelids_state)
                        self.last_eyelids_state = current_eyelids_state

                # --- Eye Control Logic ---
                if left_wrist.visibility > 0.5:
                    # Eye Pan
                    shoulder_mid_x = (left_shoulder.x + right_shoulder.x) / 2
                    if left_wrist.x < shoulder_mid_x - 0.2:
                        current_eye_pan_state = "EYES_LEFT"
                    elif left_wrist.x > shoulder_mid_x + 0.2:
                        current_eye_pan_state = "EYES_RIGHT"
                    else:
                        current_eye_pan_state = "EYES_CENTER"

                    if current_eye_pan_state != self.last_eye_pan_state:
                        self.send_command(current_eye_pan_state)
                        self.last_eye_pan_state = current_eye_pan_state

                    # Eye Tilt
                    if left_wrist.y < left_shoulder.y - 0.1:
                        current_eye_tilt_state = "EYES_UP"
                    elif left_wrist.y > left_shoulder.y + 0.1:
                        current_eye_tilt_state = "EYES_DOWN"
                    else:
                        current_eye_tilt_state = "EYES_CENTER"

                    if current_eye_tilt_state != self.last_eye_tilt_state:
                        self.send_command(current_eye_tilt_state)
                        self.last_eye_tilt_state = current_eye_tilt_state

            # Convert frame to Qt format (use RGB888)
            try:
                rgb_for_qt = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_for_qt.shape
                bytes_per_line = ch * w
                qt_img = QImage(rgb_for_qt.data, w, h, bytes_per_line, QImage.Format_RGB888)
                self.video_label.setPixmap(QPixmap.fromImage(qt_img))
            except Exception as e:
                self.log(f"Error converting frame to Qt image: {e}")

        except Exception as e_main:
            self.log(f"Exception in update_frame: {e_main}")

    def closeEvent(self, event):
        """Cleanup on exit"""
        try:
            if self.timer:
                self.timer.stop()
            if hasattr(self, "cap") and self.cap is not None:
                try:
                    self.cap.release()
                except Exception:
                    pass
            if arduino and getattr(arduino, "is_open", False):
                try:
                    arduino.close()
                except Exception:
                    pass
            self.log("Program terminated.")
        except Exception:
            pass
        event.accept()
        QApplication.quit()  # Ensure PyQt fully exits


# --- Run App ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = RobotGUI()
    gui.show()
    sys.exit(app.exec_())
