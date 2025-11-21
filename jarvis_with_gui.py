import cv2
import threading
import tkinter as tk
from PIL import Image, ImageTk
import speech_recognition as sr
import pyttsx3

def listen_for_commands():
    recognizer = sr.Recognizer()
    engine = pyttsx3.init()
    engine.say("Hi, I am Jarvis, your AI assistant.")
    engine.runAndWait()

    with sr.Microphone() as source:
        print("Jarvis is listening...")
        while True:
            try:
                print("Adjusting for ambient noise...")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Listening for a command...")
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)
                print("Recognizing...")
                command = recognizer.recognize_google(audio)
                print(f"You said: {command}")
            except sr.UnknownValueError:
                print("Sorry, I could not understand your voice.")
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
            except Exception as e:
                print(f"An error occurred: {e}")

def play_video():
    try:
        print("Initializing tkinter window for video playback.")
        # Create a tkinter window
        root = tk.Tk()
        root.title("Hailuo Video")
        root.geometry("800x600")

        # Load the video using OpenCV
        video_path = "C:\\Users\\Sharanagouda\\Desktop\\JarvisAI-YouTube-main\\Hailuo_Video_covert image to video_434695964046524423 (1).mp4"
        print(f"Attempting to open video file: {video_path}")
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            print(f"Error: Unable to open video file {video_path}. Please check the file path and format.")
            return

        print("Video file opened successfully.")

        # Create a label to display the video frames
        label = tk.Label(root)
        label.pack(fill="both", expand=True)

        def update_frame():
            ret, frame = cap.read()
            if ret:
                # Get the current window size
                window_width = root.winfo_width()
                window_height = root.winfo_height()

                # Convert the frame to RGB (tkinter-compatible)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame = cv2.resize(frame, (window_width, window_height))
                img = ImageTk.PhotoImage(Image.fromarray(frame))
                label.config(image=img)
                label.image = img

                # Update the frame
                root.after(30, update_frame)
            else:
                print("Video playback finished.")
                cap.release()

        update_frame()
        print("Starting tkinter main loop.")
        root.mainloop()
    except Exception as e:
        print(f"An error occurred while opening the tkinter window: {e}")

def start_video_thread():
    video_thread = threading.Thread(target=play_video, daemon=True)
    video_thread.start()

if __name__ == "__main__":
    # Start the voice command listener in a separate thread
    print("Starting voice command listener.")
    listener_thread = threading.Thread(target=listen_for_commands, daemon=True)
    listener_thread.start()

    # Start the video playback in the main thread
    print("Opening video window.")
    play_video()

    # Keep the main thread alive
    listener_thread.join()