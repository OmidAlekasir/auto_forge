import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("HILINKUP_API_KEY")

BASE_URL = "https://api.hilinkup.com/v1"

MODEL = "deepseek/deepseek-flash"

if not API_KEY:
    raise ValueError("HILINKUP_API_KEY is missing from .env")

url = f"{BASE_URL}/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

payload = {
    "model": MODEL,
    "messages": [{"role": "user", "content": "Reply with exactly: API WORKS"}],
    "stream": False,
}

print(f"Testing endpoint: {url}")
print(f"Testing model: {MODEL}")

try:
    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60,
    )

    print("\nHTTP Status:", response.status_code)
    print("Response:")

    try:
        print(response.json())
    except ValueError:
        print(response.text)

    response.raise_for_status()

    print("\nSUCCESS: API request completed!")

except requests.exceptions.RequestException as e:
    print("\nFAILED:", e)
