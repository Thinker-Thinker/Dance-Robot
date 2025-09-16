
# Project Paul: The Dancing Robot
**A Real-Time Gesture & Voice Controlled Robot by Low Budget Engineers**

**Official Website:** [lowbudgetengineers.com](https://lowbudgetengineers.com/)

## 1. Introduction

Welcome to the official repository for **Project Paul**, an advanced animatronic robot designed to dance and interact with a human operator in real-time. This project is a flagship demonstration from **Low Budget Engineers**, showcasing our commitment to inspiring innovation by creating sophisticated technology with accessible, low-cost hardware.

Paul is brought to life through a powerful, custom-built software suite that translates human gestures and voice commands into fluid, expressive movements. This repository contains the complete open-source guide to building Paul's electronics, firmware, and control software.


*(Insert a link to a GIF of Paul the Dancing Robot in action)*

## 2. About Low Budget Engineers

At **Low Budget Engineers**, our mission is to spark the light of creativity and a deep appreciation for engineering in everyone. We believe in showcasing technology with a sprinkle of creativity and fun, proving that cutting-edge innovation is within everyone's reach.

Project Paul is the embodiment of this philosophy. By leveraging powerful, free, open-source software, we have unlocked the full potential of affordable, off-the-shelf components to create a high-performance robotics platform. Our goal is to inspire you, whatever your background, to dive into a world of excitement and discovery.

Learn more about our mission and events at [lowbudgetengineers.com](https://lowbudgetengineers.com/).

## 3. Features

*   **Real-Time Gesture Control:** Using a standard webcam, Paul tracks the operator's body in real-time.
    *   **Arm Mimicry:** The robot's left and right arms follow the up, down, and middle positions of the operator's arms.
    *   **Posture-Based Control:** Paul's head tilt, eye movement, and eyelids are dynamically controlled by the operator's body posture (leaning forward/backward and tilting the head).
*   **Interactive Voice Control(Future updates):** Paul understands a dictionary of natural language commands, allowing for hands-free control of all his functions.
*   **Advanced Animatronics:**  Paul is capable of expressive and lifelike motion.
*   **Robust Graphical User Interface (GUI):** A control panel provides a live camera feed with a skeleton overlay, a real-time log of commands and system status, and manual override buttons for testing and direct control.

*(Insert a high-quality photo of the finished Paul)*

## 4. How It Works (High-Level)

The system is built on a clean and powerful two-part architecture:

1.  **The "Brain" (PC):** A multi-threaded Python application serves as the central processing unit, handling all complex tasks.
2.  **The "Body" (Arduino):** The Arduino acts as a dedicated hardware controller, receiving simple text commands and translating them into physical servo movements.

A stable, two-way communication protocol with command acknowledgment (`ACK`) is used to ensure the PC never overwhelms the Arduino, preventing crashes and timeouts.

## 5. Technology Stack

| Category | Technology Used | Low-Budget Advantage |
| :--- | :--- | :--- |
| **Microcontroller** | Arduino Mega 2560 | Inexpensive, widely available, and powerful enough for the task. |
| **Actuators** | 11x RDS3115 Servos | High torque-to-cost ratio. |
| **Power** | 5V 10A DC Power Supply | Commodity hardware used for LEDs and 3D printers; very cost-effective. |
| **GUI** | Python with PyQt5 | Free, open-source, and professional-grade. |
| **Computer Vision** | OpenCV & Google MediaPipe | Free, state-of-the-art libraries that run on any modern CPU. |
| **Voice Recognition**| SpeechRecognition | Free library that leverages powerful cloud-based APIs. |

---

## 6. Getting Started

To build your own version of Paul, please refer to our detailed documentation guides. The general process is:

1.  **Mechanical Assembly:** Follow the guide to 3D print and assemble the physical robot frame.
2.  **Electronics & Wiring:** Follow the guide to connect the servos, power supply, and Arduino.
3.  **Firmware:** Calibrate the servo limits and upload the final `.ino` sketch to the Arduino Mega.
4.  **Software Setup:** Install Python and all required libraries on your PC.
5.  **Run:** Launch the main Python GUI application to bring Paul to life!

### Detailed Documentation


This project is broken down into two main technical documents:

*   **[Electronics and Firmware Guide](./ELECTRONICS_AND_FIRMWARE/):** The complete technical manual for the hardware, wiring, software, and final code. Includes a critical troubleshooting guide based on our development process.
*   **[Mechanical Assembly Guide](./MECHANICAL_ASSEMBLY/):** The complete guide for 3D printing, sourcing parts, and assembling the physical robot chassis.




## 7. Contributors

This project was proudly developed by **Low Budget Engineers**.

*   **Jokomba Quyum** - Lead Engineer, Software & Electronics

*   **Asiwaju Oluwaferanmi** - Mechanical Design & Assembly

We welcome contributions and feedback from the community. Feel free to open an issue or submit a pull request