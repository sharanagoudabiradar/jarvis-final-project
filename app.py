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
import re

try:
    from config import apikey
except ImportError:
    print("Warning: 'apikey' not found. Using placeholder.")
    apikey = "YOUR_GEMINI_API_KEY_HERE"

try:
    from weather_config import weather_api_keyC:
except ImportError:
    print("Warning: 'weather_api_key' not found. Using placeholder.")
    weather_api_key = "YOUR_OPENWEATHERMAP_API_KEY_HERE"

JOKES = [
    "Why don't scientists trust atoms? Because they make up everything!",
    "Why did the math book look sad? Because it had too many problems.",
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the computer go to the doctor? Because it had a virus!",
    "Why was the cell phone wearing glasses? Because it lost its contacts!",
]

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class JarvisApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("J.A.R.V.I.S. - Professional AI Assistant")
        self.geometry("800x600")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        if voices:
            self.engine.setProperty('voice', voices[0].id)
        self.chatStr = ""

        main_frame = ctk.CTkFrame(self)
        main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=0)

        self.log_textbox = ctk.CTkTextbox(main_frame, wrap="word", height=450, state="disabled")
        self.log_textbox.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="nsew")
        self.log_message("Jarvis: Hello, I am your personal AI assistant. How can I help you today? Press the 'Listen' button to start speaking.")

        control_frame = ctk.CTkFrame(main_frame)
        control_frame.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="ew")
        control_frame.grid_columnconfigure((0, 2), weight=1)
        control_frame.grid_columnconfigure(1, weight=0)

        self.status_label = ctk.CTkLabel(control_frame, text="STATUS: IDLE", font=ctk.CTkFont(size=16, weight="bold"))
        self.status_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.listen_button = ctk.CTkButton(control_frame, text="🎤 Listen to Command", command=self.listen_button_callback, height=40, fg_color="#1F6AA5")
        self.listen_button.grid(row=0, column=1, padx=20, pady=10)

        self.clear_button = ctk.CTkButton(control_frame, text="🗑 Clear Log", command=self.clear_log, width=100)
        self.clear_button.grid(row=0, column=2, padx=10, pady=10, sticky="e")

    def log_message(self, text):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert(ctk.END, f"{text}\n")
        self.log_textbox.configure(state="disabled")
        self.log_textbox.see(ctk.END)
        print(text)

    def clear_log(self):
        self.log_textbox.configure(state="normal")
        self.log_textbox.delete("1.0", ctk.END)
        self.log_textbox.configure(state="disabled")
        self.log_message("Jarvis: Log cleared. Ready for new commands.")

    def _say(self, text):
        self.log_message(f"Jarvis: {text}")
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            self.log_message(f"Error in speech: {e}")

    def _takeCommand(self):
        r = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                self.status_label.configure(text="STATUS: ADJUSTING NOISE...")
                r.adjust_for_ambient_noise(source, duration=1.5)
                self.status_label.configure(text="STATUS: LISTENING...")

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

    def _play_youtube(self, song):
        try:
            from youtubesearchpython import VideosSearch
            vs = VideosSearch(song, limit=1)
            result = vs.result()
            items = result.get("result") or []
            if items:
                link = items[0].get("link")
                if link:
                    sep = "&" if "?" in link else "?"
                    webbrowser.open(f"{link}{sep}autoplay=1")
                    return
        except Exception:
            pass

        q = requests.utils.quote(song)
        url = f"https://www.youtube.com/results?search_query={q}"
        try:
            r = requests.get(url, timeout=10)
            m = re.findall(r"\/watch\?v=[\w-]+", r.text)
            if not m:
                m = re.findall(r"href=\"(\/watch\?v=[^\"]+)\"", r.text)
            if m:
                path = m[0]
                if not path.startswith("http"):
                    path = "https://www.youtube.com" + path
                sep = "&" if "?" in path else "?"
                webbrowser.open(f"{path}{sep}autoplay=1")
            else:
                webbrowser.open(url)
        except Exception:
            webbrowser.open(url)

    def _tell_joke(self):
        joke = random.choice(JOKES)
        self._say(joke)

    def _toggle_windows_theme(self):
        try:
            registry_path = r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, registry_path, 0, winreg.KEY_READ) as key:
                apps_use_light_theme = winreg.QueryValueEx(key, "AppsUseLightTheme")[0]
            new_value = 0 if apps_use_light_theme == 1 else 1
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, registry_path, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, new_value)
                winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, new_value)
            mode = "Light mode" if new_value == 1 else "Dark mode"
            self._say(f"Switched to {mode}.")
        except Exception as e:
            self._say("Failed to toggle Windows theme. This feature only works on Windows.")

    def _enable_focus_mode(self):
        try:
            subprocess.run(["powershell", "New-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Notifications\\Settings -Name NOC_GLOBAL_SETTING_TOASTS_ENABLED -Value 0 -PropertyType DWORD -Force"], check=True)
            subprocess.run(["powershell", "New-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Notifications\\Settings -Name FocusAssist -Value 1 -PropertyType DWORD -Force"], check=True)
            self._say("Focus mode enabled. Notifications are set to priority only.")
        except Exception as e:
            self._say("Failed to enable focus mode. This feature only works on Windows.")

    def _get_weather(self, city="Bangalore"):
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

    def _handle_command(self, query):
        q = query.lower()

        if "send message" in q:
            try:
                import pywhatkit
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

        elif "play" in q and ("on youtube" in q or "open youtube and play" in q):
            song = q.replace("play", "").replace("on youtube", "").replace("open youtube and play", "").strip()
            if song:
                self._say(f"Searching for '{song}' on YouTube and playing it.")
                self.log_message(f"Debug: Extracted song name: {song}")
                try:
                    self._play_youtube(song)  # Use the play_youtube function instead of pywhatkit
                except Exception as e:
                    self._say(f"An error occurred while trying to play the song: {e}")
                    self.log_message(f"Error: {e}")
            else:
                self._say("I couldn't understand the song name. Please try again.")
                self.log_message("Debug: Song name extraction failed.")

        else:
            self._say("Processing your request with the AI model.")
            self._chat(query)

    def listen_button_callback(self):
        self.listen_button.configure(state="disabled", text="🎤 Listening...")
        self.status_label.configure(text="STATUS: ACTIVE LISTENING")
        threading.Thread(target=self._run_command_cycle, daemon=True).start()

    def _run_command_cycle(self):
        try:
            query = self._takeCommand()
            if query:
                self._handle_command(query)
        finally:
            self.listen_button.configure(state="normal", text="🎤 Listen to Command")
            self.status_label.configure(text="STATUS: IDLE")

if __name__ == "__main__":
    app = JarvisApp()
    app.mainloop()