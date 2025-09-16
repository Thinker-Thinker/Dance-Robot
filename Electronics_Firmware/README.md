
# Real-Time Gesture and Voice Controlled Animatronic Robot

## 1. Project Overview

This document provides a comprehensive guide to building and programming a desktop animatronic robot. The robot's movements are controlled in real-time by a human operator through two distinct, simultaneous methods:
*   **Gesture Control:** A PC webcam tracks the operator's body posture, arm movements, and head position using the MediaPipe pose estimation library. These gestures are translated into commands for the robot.
*   **Voice Control:** A microphone continuously listens for spoken commands (e.g., "arms up"), which are also translated into commands.

The system is built on a robust two-part architecture:
*   **The "Brain" (PC):** A multi-threaded Python application with a PyQt5 GUI handles all the complex processing, including video capture, pose estimation, voice recognition, and user interface.
*   **The "Body" (Arduino):** An Arduino Mega acts as a simple but reliable slave device. Its sole purpose is to receive text commands from the PC and move the robot's servos to pre-calibrated positions.

This documentation covers hardware selection, software setup, assembly, final code implementation, and a critical section on troubleshooting based on real-world challenges encountered during development.

---

## 2. System Architecture

The project relies on a stable, one-way command flow with acknowledgment to ensure reliability and prevent system crashes.

1.  **Input:** A webcam and microphone are connected to the PC.
2.  **Processing:** The Python application runs two parallel threads:
    *   **Main Thread (Gesture):** Captures video, analyzes the operator's pose, and if a gesture state changes (e.g., arm moves from "middle" to "up"), it generates a command string like `"L_ARM_UP"`.
    *   **Voice Thread:** Continuously listens to the microphone. If a recognized phrase matches a key in its command dictionary, it generates the corresponding command string (e.g., `"arms up"` becomes `"ARMS_UP"`).
3.  **Communication:** The script sends the command string over a USB serial connection to the Arduino (e.g., `"L_ARM_UP;"`). A semicolon acts as a terminator.
4.  **Flow Control (Acknowledgment):** After sending a command, the Python script enters a "blocking" state, waiting to read a response from the Arduino.
5.  **Actuation & Response:** The Arduino receives the command, calls the appropriate function to move its servos, and once complete, sends the string `"OK\n"` back to the PC.
6.  **Loop:** Upon receiving the `"OK"` acknowledgment, the Python script is "unblocked" and is ready to process the next gesture or voice command. This prevents the PC from overwhelming the Arduino.

---

## 3. Hardware Bill of Materials (BOM)

#### Core Electronics
| Component | Quantity | Notes |
| :--- | :--- | :--- |
| Arduino Mega 2560 | 1 | Required for its large number of PWM pins. |
| High-Torque Digital Servos | ~11 | Model RDS3115 or similar. |
| Windows PC/Laptop | 1 | The "brain" of the operation. |
| USB Webcam | 1 | Any standard UVC-compliant webcam. Integrated cameras work. |
| Microphone | 1 | Any standard USB or integrated microphone. |

#### Power System
| Component | Quantity | Notes |
| :--- | :--- | :--- |
| **5V DC Power Supply** | 1 | **Must be rated for 10 Amps or more.** This is a critical requirement. |
| Arduino Mega Sensor Shield V5 | 1 | Used for safe and clean power distribution to all servos. |
| **Electrolytic Capacitor** | 1 | **1000µF - 4700µF, rated for 10V or higher.** This is mandatory. |
| USB A-to-B Cable | 1 | For connecting the PC to the Arduino. |

> ### **Project Pitfall Note: Power is Critical**
> The most significant challenges in this project were electrical. A standard USB port or the Arduino's onboard 5V regulator **cannot** power high-torque servos. A separate, high-current (10A) power supply is **mandatory**. Furthermore, a large capacitor must be installed across the servo power rails to handle the instantaneous current spikes from servo movements. Failure to do so will result in "brownouts" that crash the Arduino and cause communication to fail.

---

## 4. Software & Environment Setup

#### Arduino IDE
1.  Install the latest **Arduino IDE**.
2.  Connect the Arduino Mega and select the correct Board (`Arduino Mega or Mega 2560`) and `Port` from the `Tools` menu.

#### Python Environment (on Windows)
1.  **Install Python:** Download and install a stable Python version. **Python 3.11** is strongly recommended. During installation, you **must** check the box for **"Add Python to PATH"**.
2.  **Create a Virtual Environment:** Open a Command Prompt (`cmd`) and run the following commands, replacing `path\to\your\project` with your project's folder location.
    ```cmd
    cd path\to\your\project
    python -m venv venv
    venv\Scripts\activate
    ```
3.  **Install Libraries:** With the virtual environment active, install all required packages:
    ```cmd
    pip install opencv-python mediapipe pyserial SpeechRecognition PyAudio PyQt5
    ```

---

## 5. Hardware Assembly & Wiring
1.  Mount the **Sensor Shield** firmly onto the Arduino Mega.
2.  **With all power off**, connect the `+5V` and `GND` wires from your **10A Power Supply** to the blue screw terminal on the Sensor Shield.
3.  Install the **Capacitor** into the same blue screw terminal, ensuring the **negative leg (marked with a stripe)** is connected to `GND`.
4.  Plug all servos into the 3-pin headers on the Sensor Shield, matching them to the pins defined in the Arduino sketch. Pay close attention to the G-V-S (Ground-Voltage-Signal) order.
5.  Connect the Arduino Mega to your PC with the USB A-to-B cable.

> ### **Project Pitfall Note: Common Ground**
> Even with a separate servo power supply, you must provide a common 0V reference for the control signals. The Sensor Shield handles this by connecting the Arduino's ground to the external power supply's ground. If building without a shield, a jumper wire must connect the Arduino's `GND` pin to the `GND` rail of the servo power.

---

## 6. Software Implementation

The project consists of two main code files that work together.

#### Arduino Sketch (`.ino` file)
*   **Role:** The "Body."
*   **Functionality:**
    1.  Initializes all servos to a known-safe middle position on startup to prevent mechanical damage.
    2.  Continuously listens on the serial port (`115200` baud) for commands ending in a semicolon (`;`).
    3.  When a valid command is received (e.g., `"L_ARM_UP"`), it calls a corresponding function (`move_L_ARM_UP()`).
    4.  These functions contain the pre-calibrated, safe angle limits for each servo.
    5.  After executing any command, it sends the string `"OK\n"` back to the PC to signal that it is ready for the next command.

#### Python GUI Script (`.py` file)
*   **Role:** The "Brain."
*   **Functionality:**
    1.  Creates a **PyQt5 GUI** with a live camera feed, a log box for messages, and manual override buttons.
    2.  On startup, it launches a background **Voice Listener Thread** that continuously listens for spoken commands.
    3.  The **Main Thread** handles the GUI and runs a loop that captures video from the webcam and processes it with MediaPipe.
    4.  Both threads (Gesture and Voice) use a shared, thread-safe `send_command_and_wait` function.
    5.  This function sends a command to the Arduino and then **blocks** (waits) until it receives the `"OK"` acknowledgment, ensuring a stable, synchronized operation.

---

## 7. How to Run the System

1.  **Connect Hardware:** Ensure all hardware is connected as described above. Power on the 10A servo power supply.
2.  **Upload Arduino Code:** Open your final, calibrated sketch in the Arduino IDE and upload it to the Arduino Mega. Then, **close the Arduino IDE** to free the COM port.
3.  **Run Python Script:**
    *   Open a Command Prompt.
    *   Navigate to your project directory.
    *   Activate your virtual environment: `venv\Scripts\activate`
    *   Run the main Python script: `python your_script_name.py`
4.  **Calibrate & Control:** The GUI window will appear. Hold a neutral posture for a few seconds for the gesture system to calibrate. The robot is now ready to be controlled by your gestures and voice commands.

---

## 8. Troubleshooting & Key Lessons Learned

This section details the major issues encountered during development and their solutions. **Understanding these is key to successfully running this project.**

*   **Symptom:** The Python script works once, then fails with a `PermissionError: Access is denied` on the COM port.
    *   **Root Cause:** A faulty USB-to-serial driver on the Arduino clone board fails to release the COM port handle when the Python script closes the connection.
    *   **Solution:** The most reliable manual fix is to **unplug and replug the Arduino's USB cable between each run**. An automated software solution involves using a "Launcher" script architecture where the main Python script is run as a disposable subprocess, forcing the OS to clean up the port handle upon termination.

*   **Symptom:** The Python script crashes with a `SerialTimeoutException: Write timeout`.
    *   **Root Cause:** The Python script sends commands much faster than the Arduino can process them, overflowing the serial buffer.
    *   **Solution:** Implement a **two-way acknowledgment ("ACK") protocol**. The Arduino *must* send a response (e.g., `"OK\n"`) after completing a command, and the Python script *must* wait for this response (`arduino.readline()`) before sending the next one.

*   **Symptom:** The robot works for a few seconds, then the Arduino freezes, disconnects from USB, and requires a power cycle. This often happens when both arms move at once.
    *   **Root Cause:** A **power supply brownout**. The simultaneous movement of multiple powerful servos causes a massive current spike that the power supply cannot handle, causing its voltage to sag and crashing the Arduino's microcontroller.
    *   **Solution:**
        1.  **Hardware (Mandatory):** Install a large **electrolytic capacitor (1000µF+)** across the main servo power rails. This acts as a local reservoir to service sudden current demands.
        2.  **Software (Recommended):** Add a small staggering delay (`time.sleep(0.1)`) in the Python script between sending commands to different servo groups (e.g., between the left arm and right arm logic).

*   **Symptom:** A servo "jumps" to a dangerous position on startup and grinds against a mechanical limit.
    *   **Root Cause:** The `servo.attach()` command in the Arduino's `setup()` function defaults the servo to a 90-degree position, which may be unsafe for the robot's design.
    *   **Solution:** In the `setup()` function, immediately after attaching each servo, command it to a known-safe middle position: `servo.attach(PIN); servo.write(SAFE_ANGLE);`.

*   **Symptom:** `pip install mediapipe` fails with `No matching distribution found`.
    *   **Root Cause:** Using a version of Python that is too new (e.g., 3.12+) for which the `mediapipe` library has not yet released a compatible compiled version.
    *   **Solution:** Uninstall the new Python version and install a proven, stable Long-Term Support (LTS) version, such as **Python 3.11**.