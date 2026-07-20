import os
from dotenv import load_dotenv

load_dotenv()

# --- AI / Chatbot ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
VECTOR_DB_PATH = "vector_store"

# --- Twilio ---
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
# Set to "false" to disable signature validation during local testing (e.g. with curl).
# Should always be "true" in production.
VERIFY_TWILIO_SIGNATURE = os.getenv("VERIFY_TWILIO_SIGNATURE", "true").lower() == "true"

# --- Admin Dashboard ---
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "change-me")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")

print("API Key Loaded:", GOOGLE_API_KEY is not None)
print("Twilio Auth Token Loaded:", TWILIO_AUTH_TOKEN is not None)
print("Embedding Model:", EMBEDDING_MODEL)
print("Vector DB Path:", VECTOR_DB_PATH)
