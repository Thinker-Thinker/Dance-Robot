# =============================================================================
#
#         Python Serial Communication "Blink" Test Sender
#
# Description:
# This is a minimal Python script to test the serial connection to an
# Arduino running the "LED_Blink_Test" sketch.
# It sends a '1' to turn the LED on, waits, and then a '0' to turn it off.
#
# =============================================================================

import serial
import time

# --- 1. CONFIGURATION ---
# IMPORTANT: Change this to the COM port your Arduino is on.
# Find this in the Arduino IDE under Tools -> Port.
ARDUINO_COM_PORT = "COM5"  # <--- CHANGE THIS TO YOUR ARDUINO'S PORT
ARDUINO_BAUD_RATE = 9600


# --- 2. CONNECT TO ARDUINO ---
try:
    arduino = serial.Serial(port=ARDUINO_COM_PORT, baudrate=ARDUINO_BAUD_RATE, timeout=0.1)
    print(f"Attempting to connect to Arduino on {ARDUINO_COM_PORT}...")
    # It's crucial to wait for the Arduino to reset after a new serial connection is made.
    time.sleep(2)
    print("Connection successful.")
except Exception as e:
    print(f"FAILED to connect to Arduino: {e}")
    print("Please check the COM port and ensure no other program (like the Serial Monitor) is using it.")
    exit() # Exit the script if we can't connect.


# --- 3. THE BLINKING LOOP ---
print("Now blinking the Arduino's onboard LED... (Press Ctrl+C to stop)")

try:
    while True:
        # --- Turn the LED ON ---
        print("Sending '1'... Turning LED ON.")
        # We must .encode() the string into bytes before sending
        arduino.write('1'.encode())
        # Wait for one second
        time.sleep(1)

        # --- Turn the LED OFF ---
        print("Sending '0'... Turning LED OFF.")
        arduino.write('0'.encode())
        # Wait for one second
        time.sleep(1)

except KeyboardInterrupt:
    # This block runs when you press Ctrl+C to stop the script
    print("\nProgram stopped by user.")

finally:
    # This block runs no matter how the script exits, ensuring cleanup
    if arduino and arduino.is_open:
        # Turn the LED off for a clean exit
        arduino.write('0'.encode())
        arduino.close()
        print("Arduino connection closed. LED turned OFF.")