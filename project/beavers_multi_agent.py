import os
from dotenv import load_dotenv

load_dotenv("config.env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_BASE_URL = os.getenv(
    "OPENAI_BASE_URL",
    "https://openai.vocareum.com/v1"
)

print("OPENAI_API_KEY loaded:", bool(OPENAI_API_KEY))
print("OPENAI_BASE_URL:", OPENAI_BASE_URL)