import customtkinter as ctk
import threading
import subprocess
import winreg
import speech_recognition as sr
import os
import webbrowser
import time
import json
import datetime
import random
import pyttsx3
import requests
# Assuming these imports contain your actual keys
# from config import apikey
# from weather_config import weather_api_key

# --- PLACEHOLDER CONFIGURATION (Replace with your actual imports/keys) ---
# NOTE: The original code imported these from config/weather_config.
# For this example to be runnable, we assume they are defined here.
try:
    from config import apikey
except ImportError:
    print("Warning: 'apikey' not found. Using placeholder.")
    # Use a placeholder if config.py is not available
    apikey = "YOUR_GEMINI_API_KEY_HERE"

try:
    from weather_config import weather_api_key
except ImportError:
    print("Warning: 'weather_api_key' not found. Using placeholder.")
    # Use a placeholder if weather_config.py is not available
    weather_api_key = "YOUR_OPENWEATHERMAP_API_KEY_HERE"
# --- END PLACEHOLDER CONFIGURATION ---

# List of jokes
JOKES = [
    "Why don't scientists trust atoms? Because they make up everything!",
    "Why did the math book look sad? Because it had too many problems.",
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the computer go to the doctor? Because it had a virus!",
    "Why was the cell phone wearing glasses? Because it lost its contacts!",
]

# Set the appearance mode for CustomTkinter
ctk.set_appearance_mode("System")  # Options: "Light", "Dark", "System"
ctk.set_default_color_theme("blue")

class JarvisApp(ctk.CTk):
    """The main Jarvis GUI application."""

    def __init__(self):
        super().__init__()

        # --- Initial Setup ---
        self.title("J.A.R.V.I.S. - Professional AI Assistant")
        self.geometry("800x600")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Jarvis State ---
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        if voices:
            self.engine.setProperty('voice', voices[0].id)
        self.chatStr = "" # Holds the conversation history for context

        # --- UI Elements ---
        
        # Main Frame for padding and structure
        main_frame = ctk.CTkFrame(self)
        main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=0)

        # Conversation Log (Large Text Box)
        self.log_textbox = ctk.CTkTextbox(main_frame, wrap="word", height=450, state="disabled")
        self.log_textbox.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="nsew")
        self.log_message("Jarvis: Hello, I am your personal AI assistant. How can I help you today? Press the 'Listen' button to start speaking.")

        # Status and Control Frame
        control_frame = ctk.CTkFrame(main_frame)
        control_frame.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="ew")
        control_frame.grid_columnconfigure((0, 2), weight=1) # Status label and space
        control_frame.grid_columnconfigure(1, weight=0) # Button

        # Status Label
        self.status_label = ctk.CTkLabel(control_frame, text="STATUS: IDLE", font=ctk.CTkFont(size=16, weight="bold"))
        self.status_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        # Listen Button
        self.listen_button = ctk.CTkButton(control_frame, text="🎤 Listen to Command", command=self.listen_button_callback, height=40, fg_color="#1F6AA5")
        self.listen_button.grid(row=0, column=1, padx=20, pady=10)

        # Clear Chat Button
        self.clear_button = ctk.CTkButton(control_frame, text="🗑️ Clear Log", command=self.clear_log, width=100)
        self.clear_button.grid(row=0, column=2, padx=10, pady=10, sticky="e")


    # --- Utility Methods ---

    def log_message(self, text):
        """Writes text to the GUI log and prints to console."""
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert(ctk.END, f"{text}\n")
        self.log_textbox.configure(state="disabled")
        self.log_textbox.see(ctk.END) # Auto-scroll to the bottom
        print(text)

    def clear_log(self):
        """Clears the conversation log."""
        self.log_textbox.configure(state="normal")
        self.log_textbox.delete("1.0", ctk.END)
        self.log_textbox.configure(state="disabled")
        self.log_message("Jarvis: Log cleared. Ready for new commands.")

    def _say(self, text):
        """Handles text-to-speech and logs the output."""
        self.log_message(f"Jarvis: {text}")
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            self.log_message(f"Error in speech: {e}")

    # --- Core Jarvis Logic (Modified to be class methods) ---

    def _takeCommand(self):
        """Captures voice input using speech_recognition."""
        r = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                self.status_label.configure(text="STATUS: ADJUSTING NOISE...")
                r.adjust_for_ambient_noise(source, duration=1.5)
                self.status_label.configure(text="STATUS: LISTENING...")

                # Increased timeout and phrase_time_limit for better responsiveness
                audio = r.listen(source, timeout=5, phrase_time_limit=10)

                self.status_label.configure(text="STATUS: RECOGNIZING...")
                query = r.recognize_google(audio, language="en-in")
                self.log_message(f"User: {query}")
                return query.strip()

        except sr.UnknownValueError:
            self._say("Sorry, I could not understand your voice. Please speak clearly.")
            return ""
        except sr.RequestError as e:
            self._say("Sorry, there was a problem with the speech recognition service. Please check your internet connection.")
            return ""
        except sr.MicrophoneUnavailableError:
            self._say("Microphone not detected or not accessible. Please check your microphone settings.")
            return ""
        except Exception as e:
            self._say("An unexpected error occurred while recognizing your voice.")
            return ""

    def _tell_joke(self):
        """Tells a random joke."""
        joke = random.choice(JOKES)
        self._say(joke)

    def _toggle_windows_theme(self):
        """Toggles Windows dark/light mode."""
        try:
            registry_path = r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize"
            # Read current theme
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, registry_path, 0, winreg.KEY_READ) as key:
                apps_use_light_theme = winreg.QueryValueEx(key, "AppsUseLightTheme")[0]
            
            # Toggle value: 1 (light mode), 0 (dark mode)
            new_value = 0 if apps_use_light_theme == 1 else 1
            
            # Set new theme
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, registry_path, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, new_value)
                winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, new_value)
            
            mode = "Light mode" if new_value == 1 else "Dark mode"
            self._say(f"Switched to {mode}.")
        except Exception as e:
            self._say("Failed to toggle Windows theme. This feature only works on Windows.")

    def _enable_focus_mode(self):
        """Enables Windows Focus Assist (Priority only)."""
        try:
            # 1 = Priority only, 2 = Alarms only, 0 = Off
            subprocess.run(["powershell", "New-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Notifications\\Settings -Name NOC_GLOBAL_SETTING_TOASTS_ENABLED -Value 0 -PropertyType DWORD -Force"], check=True)
            subprocess.run(["powershell", "New-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Notifications\\Settings -Name FocusAssist -Value 1 -PropertyType DWORD -Force"], check=True)
            self._say("Focus mode enabled. Notifications are set to priority only.")
        except Exception as e:
            self._say("Failed to enable focus mode. This feature only works on Windows.")

    def _get_weather(self, city="Bangalore"):
        """Fetches weather information using OpenWeatherMap API."""
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api_key}&units=metric"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                weather = data["weather"][0]["description"].capitalize()
                temp = data["main"]["temp"]
                humidity = data["main"]["humidity"]
                wind = data["wind"]["speed"]
                result = f"Current weather in {city}: {weather}, temperature {temp}°C, humidity {humidity}%, wind speed {wind} meters per second."
                self._say(result)
                return result
            else:
                self._say("Sorry, I couldn't fetch the weather information. The city might be wrong or the API key is invalid.")
                return ""
        except requests.exceptions.Timeout:
            self._say("The request to the weather service timed out. Please try again.")
            return "Timeout error."
        except Exception as e:
            self._say("Error occurred while getting weather information.")
            return str(e)

    def _chat(self, query):
        """Engages in a multi-turn conversation using the Gemini API."""
        self.chatStr += f"Harry: {query}\n Jarvis: "

        GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1/models/gemini-2.5-pro:generateContent"
        headers = {"Content-Type": "application/json"}
        data = {
            "contents": [
                {"parts": [{"text": self.chatStr}]}
            ]
        }
        params = {"key": apikey}

        try:
            response = requests.post(GEMINI_API_URL, headers=headers, params=params, data=json.dumps(data), timeout=15)
            if response.status_code == 200:
                result = response.json()
                try:
                    reply = result["candidates"][0]["content"]["parts"][0]["text"]
                except Exception:
                    reply = "Sorry, I couldn't get a response from Gemini."

                self._say(reply)
                self.chatStr += f"{reply}\n"
                return reply
            else:
                error_msg = f"Error contacting Gemini API: {response.status_code}."
                self._say(error_msg)
                return error_msg
        except requests.exceptions.Timeout:
            self._say("The request to the AI model timed out. Please try again.")
            return "Timeout error."
        except Exception as e:
            self._say("An error occurred while contacting the AI API.")
            return str(e)

    def _ai(self, prompt):
        """Generates a response to a single prompt (similar to chat, but without context)."""
        GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1/models/gemini-2.5-pro:generateContent"
        headers = {"Content-Type": "application/json"}
        data = {
            "contents": [
                {"parts": [{"text": prompt}]}
            ]
        }
        params = {"key": apikey}
        
        try:
            response = requests.post(GEMINI_API_URL, headers=headers, params=params, data=json.dumps(data), timeout=15)
            if response.status_code == 200:
                result = response.json()
                try:
                    text = result["candidates"][0]["content"]["parts"][0]["text"]
                except Exception:
                    text = "Sorry, I couldn't get a response from Gemini."
                
                # Save response to file
                if not os.path.exists("Openai"):
                    os.mkdir("Openai")
                file_name = f"Openai/prompt-{random.randint(1, 100000)}.txt"
                with open(file_name, "w", encoding="utf-8") as f:
                    f.write(f"Gemini response for Prompt: {prompt} \n *************************\n\n{text}")
                
                self._say(f"I've generated a detailed response and saved it to {file_name}.")
                return text
            else:
                self._say(f"Error generating AI response: {response.status_code}.")
                return ""
        except Exception as e:
            self._say("An error occurred while running the AI command.")
            return ""

    # --- Command Processing and GUI Integration ---

    def _handle_command(self, query):
        """Processes the recognized voice command."""
        q = query.lower()

        if "send message" in q:
            try:
                import pywhatkit
                
                # Define the phonebook (add your contacts here)
                phonebook = {
                    "shweta": "+916360765028", 
                    "supriya": "+919902289079",
                    "gollal": "+916363178966"
                }

                command_parts = q.split("send message to")
                if len(command_parts) > 1:
                    recipient_and_message = command_parts[1].strip()
                    if "saying" in recipient_and_message:
                        recipient, message = recipient_and_message.split("saying", 1)
                        recipient = recipient.strip().lower()
                        message = message.strip()

                        if recipient in phonebook:
                            phone_number = phonebook[recipient]

                            # Get current time and schedule the message 1 minute later
                            now = datetime.datetime.now()
                            hour = now.hour
                            minute = now.minute + 1

                            self._say(f"Sending WhatsApp message '{message}' to {recipient.capitalize()} in a moment.")

                            pywhatkit.sendwhatmsg(phone_number, message, hour, minute)
                            self._say(f"Message scheduled and sent to {recipient.capitalize()}. A WhatsApp window should open shortly.")
                        else:
                            self._say(f"I don't have the phone number for {recipient.capitalize()} in my contacts.")
                    else:
                        self._say("I couldn't understand the message format. Please say 'send message to [name] saying [your message]'.")
                else:
                    self._say("Please specify the recipient and the message.")
            except ImportError:
                self._say("The 'pywhatkit' library is not installed, so I cannot send messages.")
            except Exception as e:
                self._say(f"I couldn't send the message. Please ensure WhatsApp Web is logged in. Error: {e}")

        elif "open whatsapp" in q:
            self._say("Right away, Sir. Opening WhatsApp now.")
            try:
                webbrowser.open("https://web.whatsapp.com")
                self._say("WhatsApp is now open, Sir.")
            except Exception as e:
                self._say("I encountered an issue while opening WhatsApp. Please try again.")
                self.log_message(f"Error: {e}")

        elif "open youtube" in q:
            self._say("Of course, Sir. Opening YouTube for you.")
            try:
                webbrowser.open("https://www.youtube.com")
            except Exception as e:
                self._say("I couldn't open YouTube. Please check your internet connection.")
                self.log_message(f"Error: {e}")

        elif "play a song" in q or "open spotify" in q:
            self._say("Opening Spotify to play music.")
            webbrowser.open("https://open.spotify.com/")

        elif "say hi to" in q:
            name = q.replace("say hi to", "").strip().capitalize()
            if name:
                response = f"Hi {name}, it's a pleasure to meet you! I hope you're having a great day."
                self._say(response)
            else:
                self._say("I didn't catch the name. Could you please repeat?")

        elif "joke" in q:
            self._tell_joke()

        elif "weather" in q:
            # Extract city if possible
            if "in" in q:
                city = q.split("in")[-1].strip()
                self._get_weather(city.capitalize())
            else:
                self._get_weather()

        elif "shutdown" in q:
            self._say("Shutting down your laptop in 1 second. Please save your work immediately.")
            os.system("shutdown /s /t 1")
            
        elif "focus mode" in q:
            self._enable_focus_mode()

        elif "toggle theme" in q:
            self._toggle_windows_theme()

        elif "stop listening" in q or "exit jarvis" in q:
            self._say("Stopping Jarvis. Goodbye!")
            self.quit()

        # Catch-all for conversational queries
        else:
            self._say("Processing your request with the AI model.")
            self._chat(query)

    # --- Threading and Button Logic ---

    def listen_button_callback(self):
        """Starts the command handling process in a non-blocking thread."""
        
        # Disable the button to prevent multiple simultaneous calls
        self.listen_button.configure(state="disabled", text="🎤 Listening...")
        self.status_label.configure(text="STATUS: ACTIVE LISTENING")
        
        # Start a new thread for the blocking voice recognition and command handling
        threading.Thread(target=self._run_command_cycle, daemon=True).start()

    def _run_command_cycle(self):
        """The main sequence of voice input and command processing."""
        try:
            # 1. Take Command (this is the blocking part)
            query = self._takeCommand()

            # 2. Process Command (non-blocking logic)
            if query:
                self._handle_command(query)

        finally:
            # 3. Update Status and re-enable the button once the cycle is complete
            self.listen_button.configure(state="normal", text="🎤 Listen to Command")
            self.status_label.configure(text="STATUS: IDLE")


if __name__ == "__main__":
    app = JarvisApp()
    app.mainloop()