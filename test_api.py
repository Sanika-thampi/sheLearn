import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")

url = "https://openrouter.ai/api/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

data = {
    "model": "google/gemma-3-4b-it:free",
    "messages": [
        {
            "role": "user",
            "content": "ഡാറ്റാബേസ് എന്താണ്? 1 sentence മാത്രം മലയാളത്തിൽ പറയുക."
        }
    ]
}

response = requests.post(url, headers=headers, json=data)

print(response.json()["choices"][0]["message"]["content"])