import os

import requests
from dotenv import load_dotenv

load_dotenv()
CHAVE = os.environ["GEMINI_API_KEY"]
MODELO = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"

texto = input("Cole o texto da discussão (em uma linha): ")
payload = {
    "systemInstruction": {
        "parts": [{"text": "Extraia de 5 a 8 palavras-chave do texto e escreva um resumo de até 20 palavras. Responda em português."}]
    },
    "contents": [{"role": "user", "parts": [{"text": texto}]}],
}

resposta = requests.post(URL, headers={"x-goog-api-key": CHAVE}, json=payload, timeout=90)
resposta.raise_for_status()
print(resposta.json()["candidates"][0]["content"]["parts"][0]["text"])