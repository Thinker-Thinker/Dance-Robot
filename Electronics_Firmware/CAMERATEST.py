import cv2

print("--- Camera Test Script ---")
print("Attempting to initialize VideoCapture...")

# The script will likely freeze on this next line
cap = cv2.VideoCapture(0)

# If you see the message below, the camera was opened successfully
print("VideoCapture object created. Checking if camera is open...")

if cap.isOpened():
    print("[SUCCESS] Camera is open and ready.")
    
    # Try to read one frame to be sure
    success, frame = cap.read()
    if success:
        print("[SUCCESS] Successfully read one frame from the camera.")
    else:
        print("[FAIL] Could not read a frame from the open camera.")
else:
    print("[FAIL] Camera is NOT open. Check permissions and other applications.")

# Cleanup
print("Releasing camera...")
cap.release()
print("--- Test Finished ---")