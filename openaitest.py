
import requests
import json
from config import apikey

# Gemini API endpoint for text generation (update if needed)
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"

headers = {
    "Content-Type": "application/json"
}

data = {
    "contents": [
        {"parts": [{"text": "Write an email to my boss for resignation?"}]}
    ]
}

params = {
    "key": apikey  # Store your Gemini API key in config.py as 'apikey'
}

response = requests.post(GEMINI_API_URL, headers=headers, params=params, data=json.dumps(data))

if response.status_code == 200:
    result = response.json()
    # Gemini's response format may differ; adjust as needed
    print(result["candidates"][0]["content"]["parts"][0]["text"])
    print(result)
else:
    print(f"Error: {response.status_code}")
    print(response.text)
