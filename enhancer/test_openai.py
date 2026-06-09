import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

key = os.getenv("OPENAI_API_KEY")

print("KEY FOUND:", bool(key))

client = OpenAI(api_key=key)

try:
    models = client.models.list()
    print("OPENAI SUCCESS")
except Exception as e:
    print("OPENAI ERROR:", e)