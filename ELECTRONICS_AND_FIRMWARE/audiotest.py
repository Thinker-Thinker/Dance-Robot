import speech_recognition as sr
import pyttsx4

def live_listen_and_playback():
    # Speech recognizer + mic
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    # Text-to-Speech engine
    tts = pyttsx4.init()
    tts.setProperty("rate", 160)  # speed
    tts.setProperty("volume", 1.0)  # volume 0.0–1.0

    # Calibrate mic
    with mic as source:
        print("Calibrating microphone… Please wait")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print("Ready! Start speaking.")

    while True:
        try:
            with mic as source:
                print("\nListening...")
                audio = recognizer.listen(source, phrase_time_limit=5)

            print("Transcribing...")
            text = recognizer.recognize_google(audio)

            print(f"You said: {text}")
            
            # Play it back
            tts.say(text)
            tts.runAndWait()

        except sr.UnknownValueError:
            print("Sorry, I didn’t catch that.")
        except sr.RequestError as e:
            print(f"API error: {e}")
        except KeyboardInterrupt:
            print("\nStopped by user.")
            break


if __name__ == "__main__":
    live_listen_and_playback()