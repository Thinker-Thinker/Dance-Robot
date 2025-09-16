// =============================================================================
//
//        Robot Gesture Control - Arduino Receiver Sketch
//        [FINAL SAFE-RANGE VERSION]
//
// =============================================================================

#include <Servo.h>

// --- 1. Servo Pin Configuration ---
const int LEFT_SHOULDER_PIN = 2, LEFT_ELBOW_PIN = 3;
const int RIGHT_SHOULDER_PIN = 4, RIGHT_ELBOW_PIN = 5;
const int RIGHT_HEAD_UP_PIN = 6, LEFT_HEAD_UP_PIN = 7;
const int RIGHT_EYE_PIN = 8, RIGHT_EYELID_PIN = 9;
const int LEFT_EYE_PIN = 10, LEFT_EYELID_PIN = 11;
int pos;

// --- 2. Servo Object Declaration ---
Servo leftShoulder, leftElbow, rightShoulder, rightElbow,
      headRightUp, headLeftUp, rightEye, rightEyelid, leftEye, leftEyelid;

// --- 3. Arduino Setup Function ---
void setup() {
  Serial.begin(115200);
  // Attach all servos and set to safe initial positions
  leftShoulder.attach(LEFT_SHOULDER_PIN);   leftShoulder.write(90);
  leftElbow.attach(LEFT_ELBOW_PIN);       leftElbow.write(90);
  rightShoulder.attach(RIGHT_SHOULDER_PIN);  rightShoulder.write(90);
  rightElbow.attach(RIGHT_ELBOW_PIN);      rightElbow.write(90);
  headRightUp.attach(RIGHT_HEAD_UP_PIN);   headRightUp.write(90);
  headLeftUp.attach(LEFT_HEAD_UP_PIN);     headLeftUp.write(90);
  rightEye.attach(RIGHT_EYE_PIN);        rightEye.write(22);
  leftEye.attach(LEFT_EYE_PIN);          leftEye.write(157);
  rightEyelid.attach(RIGHT_EYELID_PIN);    rightEyelid.write(170);
  leftEyelid.attach(LEFT_EYELID_PIN);      leftEyelid.write(90);
}

// --- 4. Main Arduino Loop ---
void loop() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil(';');
    if (command.equals("L_ARM_UP")) { move_L_ARM_UP(); }
    else if (command.equals("L_ARM_MID")) { move_L_ARM_MID(); }
    else if (command.equals("L_ARM_DOWN")) { move_L_ARM_DOWN(); }
    else if (command.equals("R_ARM_UP")) { move_R_ARM_UP(); }
    else if (command.equals("R_ARM_MID")) { move_R_ARM_MID(); }
    else if (command.equals("R_ARM_DOWN")) { move_R_ARM_DOWN(); }
    else if (command.equals("HEAD_UP")) { move_HEAD_UP(); }
    else if (command.equals("HEAD_MID")) { move_HEAD_MID(); }
    else if (command.equals("HEAD_DOWN")) { move_HEAD_DOWN(); }
    else if (command.equals("HEAD_RIGHT")) { move_HEAD_RIGHT(); }
    else if (command.equals("HEAD_LEFT")) { move_HEAD_LEFT(); }
    else if (command.equals("EYELIDS_OPEN")) { move_EYELIDS_OPEN(); }
    else if (command.equals("EYELIDS_CLOSED")) { move_EYELIDS_CLOSED(); }
    else if (command.equals("EYES_CENTER")) { move_EYES_CENTER(); }
    else if (command.equals("EYES_LEFT")) { move_EYES_LEFT(); }
    else if (command.equals("EYES_RIGHT")) { move_EYES_RIGHT(); }

  }
}

// =============================================================================
// --- 5. Pose Functions [SAFE RANGES IMPLEMENTED] ---
// =============================================================================
// --- Arm Poses ---
void move_L_ARM_UP() { leftShoulder.write(40); leftElbow.write(40); }
void move_L_ARM_MID() { leftShoulder.write(90); leftElbow.write(90); }
void move_L_ARM_DOWN() { leftShoulder.write(140); leftElbow.write(140); }
void move_R_ARM_UP() { rightShoulder.write(140); rightElbow.write(40); }
void move_R_ARM_MID() { rightShoulder.write(90); rightElbow.write(90); }
void move_R_ARM_DOWN() { rightShoulder.write(40); rightElbow.write(140); }

// --- Head Tilt (Up/Down) Poses [CORRECTED WITH SAFETY MARGINS] ---
// Using slightly less than 0 and 180 to prevent stalling.
// LIMITS OF MOTION.RIGHT EYE 10-90, LEFT EYE 80-150,LEFT EYELID 90-140

void move_HEAD_UP() { headRightUp.write(20); headLeftUp.write(160); }
void move_HEAD_DOWN() { headRightUp.write(160); headLeftUp.write(20); }
void move_HEAD_RIGHT() { headRightUp.write(160); headLeftUp.write(160); }
void move_HEAD_LEFT() { headRightUp.write(20); headLeftUp.write(20); }
void move_HEAD_MID() { headRightUp.write(90); headLeftUp.write(90); }

// --- Eyelid Poses ---
void move_EYELIDS_OPEN() { rightEyelid.write(90); leftEyelid.write(90); }
void move_EYELIDS_CLOSED() { rightEyelid.write(20); leftEyelid.write(140); }

// --- Eye Movement Poses ---
void move_EYES_LEFT() { rightEye.write(10); leftEye.write(80); }
void move_EYES_CENTER() { rightEye.write(70); leftEye.write(100); }
void move_EYES_RIGHT() { rightEye.write(90); leftEye.write(150); }
