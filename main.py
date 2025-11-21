from flask import Flask, render_template, request, jsonify
import subprocess
import winreg
import speech_recognition as sr
import os
import webbrowser
import pyautogui
import time
import json
from config import apikey
from weather_config import weather_api_key
import datetime
import random
import numpy as np
import pyttsx3
import requests

app = Flask(__name__)

# Function to enable Windows Focus Assist (Priority on
def enable_focus_mode():
    try:
        # 1 = Priority only, 2 = Alarms only, 0 = Off
        subprocess.run(["powershell", "New-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Notifications\\Settings -Name NOC_GLOBAL_SETTING_TOASTS_ENABLED -Value 0 -PropertyType DWORD -Force"], check=True)
        subprocess.run(["powershell", "New-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Notifications\\Settings -Name FocusAssist -Value 1 -PropertyType DWORD -Force"], check=True)
        say("Focus mode enabled. Notifications are set to priority only.")
    except Exception as e:
        say("Failed to enable focus mode.")
        print(f"Focus mode error: {e}")

# List of jokes
jokes = [
    "Why don't scientists trust atoms? Because they make up everything!",
    "Why did the math book look sad? Because it had too many problems.",
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the computer go to the doctor? Because it had a virus!",
    "Why was the cell phone wearing glasses? Because it lost its contacts!",

]

def takeCommand():
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Adjusting for ambient noise...")
            r.adjust_for_ambient_noise(source, duration=2)  # Increased duration for better noise adjustment
            print("Listening...")
            try:
                # Increased timeout and phrase_time_limit for better responsiveness
                audio = r.listen(source, timeout=10, phrase_time_limit=15)
                print("Audio captured. Recognizing...")
                query = r.recognize_google(audio, language="en-in")
                print(f"User said: {query}")
                return query
            except sr.UnknownValueError:
                say("Sorry, I could not understand your voice. Please speak clearly.")
                print("Speech Recognition could not understand audio.")
                return ""
            except sr.RequestError as e:
                say("Sorry, there was a problem with the speech recognition service. Please check your internet connection.")
                print(f"Could not request results; {e}")
                return ""
            except Exception as e:
                say("An unexpected error occurred while recognizing your voice.")
                print(f"Recognition error: {e}")
                return ""
    except sr.MicrophoneUnavailableError:
        say("Microphone not detected or not accessible. Please check your microphone settings.")
        print("Microphone is unavailable.")
        return ""
    except Exception as mic_error:
        say("An error occurred with the microphone. Please try again.")
        print(f"Microphone error: {mic_error}")
        return ""

# Function to tell a random joke
def tell_joke():
    import random
    joke = random.choice(jokes)
    say(joke)
    print(f"Jarvis: {joke}")

# Function to toggle Windows dark/light mode
def toggle_windows_theme():
    try:
        registry_path = r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, registry_path, 0, winreg.KEY_READ) as key:
            apps_use_light_theme = winreg.QueryValueEx(key, "AppsUseLightTheme")[0]
        # Toggle value: 1 (light mode), 0 (dark mode)
        new_value = 0 if apps_use_light_theme == 1 else 1
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, registry_path, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, new_value)
            winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, new_value)
        mode = "Light mode" if new_value == 1 else "Dark mode"
        say(f"Switched to {mode}.")
        print(f"Switched to {mode}.")
    except Exception as e:
        say("Failed to toggle Windows theme.")
        print(f"Theme toggle error: {e}")

def list_gemini_models():
    url = "https://generativelanguage.googleapis.com/v1/models"
    params = {"key": apikey}
    response = requests.get(url, params=params)
    if response.status_code == 200:
        print("Available Gemini models:")
        print(response.json())
    else:
        print(f"Error listing models: {response.status_code}")
        print(response.text)

# Function to get weather info using OpenWeatherMap API
def get_weather(city="Bangalore"):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api_key}&units=metric"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            weather = data["weather"][0]["description"].capitalize()
            temp = data["main"]["temp"]
            humidity = data["main"]["humidity"]
            wind = data["wind"]["speed"]
            result = f"Current weather in {city}: {weather}, temperature {temp}°C, humidity {humidity}%, wind speed {wind} m/s."
            say(result)  # Speak the weather condition
            print(result)  # Print the weather condition
            return result
        else:
            say("Sorry, I couldn't fetch the weather information.")
            print(f"Weather API error: {response.status_code}")
            return ""
    except Exception as e:
        say("Error occurred while getting weather information.")
        print(f"Weather error: {e}")
        return ""

engine=pyttsx3.init()
chatStr = ""
# https://youtu.be/Z3ZAJoi4x6Q
def chat(query):
    global chatStr
    print(chatStr)
    chatStr += f"Harry: {query}\n Jarvis: "

    GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1/models/gemini-2.5-pro:generateContent"
    headers = {"Content-Type": "application/json"}
    data = {
        "contents": [
            {"parts": [{"text": chatStr}]}
        ]
    }
    params = {"key": apikey}

    for attempt in range(3):  # Retry up to 3 times
        try:
            response = requests.post(GEMINI_API_URL, headers=headers, params=params, data=json.dumps(data))
            if response.status_code == 200:
                result = response.json()
                try:
                    reply = result["candidates"][0]["content"]["parts"][0]["text"]
                except Exception:
                    reply = "Sorry, I couldn't get a response from Gemini."
                say(reply)
                chatStr += f"{reply}\n"
                return reply
            else:
                print(f"Error contacting Gemini API: {response.status_code}")
                print(response.text)
        except Exception as e:
            print(f"An error occurred while contacting the API: {e}")

        say("The model is currently overloaded. Retrying...")
        time.sleep(2)  # Wait before retrying

    # Fallback message after retries
    say("Sorry, the model is currently unavailable. Please try again later.")

def ai(prompt):
    GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1/models/gemini-2.5-pro:generateContent"
    headers = {"Content-Type": "application/json"}
    data = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }
    params = {"key": apikey}
    text = f"Gemini response for Prompt: {prompt} \n *************************\n\n"
    response = requests.post(GEMINI_API_URL, headers=headers, params=params, data=json.dumps(data))
    if response.status_code == 200:
        result = response.json()
        try:
            text += result["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            text += "Sorry, I couldn't get a response from Gemini."
    else:
        text += f"Error: {response.status_code}\n{response.text}"
    if not os.path.exists("Openai"):
        os.mkdir("Openai")
    # Save response to file
    with open(f"Openai/prompt-{random.randint(1, 2343434356)}.txt", "w", encoding="utf-8") as f:
        f.write(text)

# Ensure pyttsx3 engine is initialized with a valid voice
engine = pyttsx3.init()
voices = engine.getProperty('voices')
if voices:
    engine.setProperty('voice', voices[0].id)  # Set the first available voice
else:
    print("No voices available for pyttsx3.")

# Update the `say` function to include both speaking and printing the text
def say(text):
    try:
        print(f"Speaking: {text}")  # Debugging: Log the text to be spoken
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Error in text-to-speech: {e}")
        say("Sorry, I am unable to speak right now.")

# Function to open WhatsApp
import webbrowser

def open_whatsapp():
    try:
        # Open WhatsApp Web in the default browser
        webbrowser.open("https://web.whatsapp.com")
        say("Opening WhatsApp Web.")
        print("WhatsApp Web opened successfully.")
    except Exception as e:
        say("Failed to open WhatsApp.")
        print(f"Error opening WhatsApp: {e}")

# Function to handle commands
def handle_command():
    while True:
        query = takeCommand()  # Use takeCommand to capture voice input
        if not query:
            print("No command detected. Please try again.")
            continue

        print(f"Processing command: {query}")  # Debugging: Log the recognized command

        # Process the command
        if "send message" in query.lower():
            try:
                import pywhatkit
                import datetime

                # Define the phonebook
                phonebook = {
                    "Shweta": "+916360765028",  # Replace with actual phone numbers
                    "Supriya": "+919902289079",
                    "Gollal": "+916363178966"
                }

                # Extract recipient and message
                command_parts = query.lower().split("send message to")
                if len(command_parts) > 1:
                    recipient_and_message = command_parts[1].strip()
                    if "saying" in recipient_and_message:
                        recipient, message = recipient_and_message.split("saying", 1)
                        recipient = recipient.strip().capitalize()
                        message = message.strip()

                        if recipient in phonebook:
                            phone_number = phonebook[recipient]

                            # Get current time and schedule the message
                            now = datetime.datetime.now()
                            hour = now.hour
                            minute = now.minute + 2  # Schedule 2 minutes later

                            say(f"Sending message '{message}' to {recipient}.")
                            print(f"Sending message '{message}' to {recipient} at {hour}:{minute}.")

                            # Send the message
                            try:
                                pywhatkit.sendwhatmsg(phone_number, message, hour, minute)
                                say(f"Message '{message}' sent to {recipient}.")
                                print(f"Message '{message}' sent to {recipient}.")
                            except Exception as e:
                                say("I encountered an issue while sending the message. Please try again.")
                                print(f"Error during pywhatkit execution: {e}")
                        else:
                            say(f"I don't have the phone number for {recipient}.")
                            print(f"Phone number for {recipient} not found.")
                    else:
                        say("I couldn't understand the message. Please try again.")
                        print("Message not properly extracted.")
                else:
                    say("I couldn't understand the recipient and message. Please try again.")
                    print("Recipient and message not properly extracted.")
            except Exception as e:
                say("I couldn't send the message. Please try again later.")
                print(f"Error sending WhatsApp message: {e}")
        elif "open youtube" in query.lower():
            print("Command recognized: Open YouTube")
            say("Opening YouTube.")
            import webbrowser
            webbrowser.open("https://www.youtube.com")
        elif "play a song" in query.lower():
            print("Command recognized: Play a song")
            say("Playing a song for you.")
            try:
                # Open Spotify (or any other music service)
                import webbrowser
                webbrowser.open("https://open.spotify.com")
            except Exception as e:
                say("I couldn't open Spotify. Please check your internet connection.")
                print(f"Error opening Spotify: {e}")
        elif "say hi to" in query.lower():
            name = query.lower().replace("say hi to", "").strip().capitalize()
            if name:
                response = f"Hi {name}, it's a pleasure to meet you! I hope you're having a great day."
                say(response)
                print(response)
            else:
                say("I didn't catch the name. Could you please repeat?")
                print("Name not recognized in the command.")
        elif "joke" in query.lower():
            print("Command recognized: Tell a joke")
            say("Here is a joke for you.")
            tell_joke()
        elif "weather" in query.lower():
            print("Command recognized: Get weather")
            say("Let me check the weather for you.")
            get_weather()
        elif "shutdown" in query.lower():
            try:
                print("Command recognized: Shutdown")
                say("Shutting down your laptop. Please save your work.")
                os.system("shutdown /s /t 1")
            except Exception as e:
                say("Failed to shut down the laptop. Please try again later.")
                print(f"Shutdown error: {e}")
        elif "focus mode" in query.lower():
            print("Command recognized: Enable focus mode")
            say("Enabling focus mode.")
            enable_focus_mode()
        elif "toggle theme" in query.lower():
            print("Command recognized: Toggle theme")
            say("Toggling the Windows theme.")
            toggle_windows_theme()
        elif "stop listening" in query.lower():
            print("Command recognized: Stop listening")
            say("Stopping Jarvis. Goodbye!")
            print("Stopping Jarvis. Goodbye!")
            break
        else:
            try:
                print(f"Command not explicitly matched. Passing to chat: {query}")
                say("Let me think about that.")
                chat(query)
            except Exception as e:
                say("An error occurred while processing your request. Please try again later.")
                print(f"Chat error: {e}")

# Ensure pyttsx3 engine is initialized at the top of the script
engine = pyttsx3.init()

# Add a greeting message when the script starts


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/interaction")
def interaction():
    return render_template("interaction.html")

@app.route("/process-voice", methods=["POST"])
def process_voice():
    try:
        # Simulate voice recognition and response
        user_input = request.json.get("user_input", "")
        if "weather" in user_input.lower():
            response = get_weather()
        elif "time" in user_input.lower():
            response = f"The current time is {datetime.datetime.now().strftime('%H:%M:%S')}"
        else:
            response = "I am here to assist you with anything you need!"
        return jsonify({"response": response})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/send-message", methods=["POST"])
def send_message():
    recipient = request.form.get("recipient")
    message = request.form.get("message")
    try:
        # Simulate sending a WhatsApp message
        say(f"Sending message to {recipient}: {message}")
        return jsonify({"status": "success", "message": f"Message sent to {recipient}"})
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)})

@app.route("/play-youtube", methods=["POST"])
def play_youtube():
    video = request.form.get("video")
    try:
        # Simulate playing a YouTube video
        say(f"Playing YouTube video: {video}")
        return jsonify({"status": "success", "message": f"Playing video: {video}"})
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)