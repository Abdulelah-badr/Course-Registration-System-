"""Test which Gemini models answer right now with your key. Run: python check_models.py"""
import time
from pathlib import Path

from google import genai
from google.genai import types

key = (Path(__file__).parent / "api_key.txt").read_text().strip()
client = genai.Client(
    api_key=key,
    http_options=types.HttpOptions(timeout=15_000, retry_options=types.HttpRetryOptions(attempts=1)),
)

names = [
    m.name.removeprefix("models/")
    for m in client.models.list()
    if "generateContent" in (m.supported_actions or []) and "flash" in m.name
]
print(f"Found {len(names)} Flash models. Testing each one (max 15 s each)...\n")

working = []
for name in names:
    start = time.time()
    try:
        client.models.generate_content(model=name, contents="Say OK")
        print(f"  OK     {name:40s} {time.time() - start:5.1f}s")
        working.append(name)
    except Exception as e:
        print(f"  FAILED {name:40s} {str(e)[:70]}")

print("\nCopy this line into agent.py (replace the MODELS line):")
print("MODELS =", working[:3])
