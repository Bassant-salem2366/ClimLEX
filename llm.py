import os
import socket
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo
load_dotenv()
MODEL_NAME = "gemini-3.5-flash-lite"
def ask_gemini(prompt):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("[Error] GEMINI_API_KEY Not found.env")
        return None
    try:
        client = genai.Client(
            api_key=api_key,
            http_options={"timeout": 15000},
        )
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=800,
            ),
        )
        text = response.text
        return text.strip() if text and text.strip() else None
    except Exception as e:
        print(f"[Gemini failed, using fallback] {e}")
        return None

if __name__ == "__main__":
    start = time.time()
    reply = ask_gemini("Say hello in one short sentence")
    print (reply)