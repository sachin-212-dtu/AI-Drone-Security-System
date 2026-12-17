
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def get_config(key, default=None):

    try:
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass

    return os.getenv(key, default)


# LLM Configuration
MODEL_NAME = get_config(
    "MODEL_NAME", "gemini-3.5-flash-lite"
)

GOOGLE_API_KEY = get_config("GOOGLE_API_KEY")

MAX_TOKENS = 2048

# Database Configuration
DATABASE_NAME = "drone_security.db"

# Security Configuration
NIGHT_START_HOUR = 22
NIGHT_END_HOUR = 6

LOITERING_THRESHOLD_SECONDS = 300
LOW_BATTERY_THRESHOLD = 15

RESTRICTED_AREAS = [
    "Server Room",
    "Restricted Zone",
    "Storage Area"
]

# Simulation Configuration
SIMULATION_DELAY = 1

# API Reliability Configuration
API_REQUEST_DELAY = 5
API_MAX_RETRIES = 3
API_RETRY_DELAY = 10

# Claude fallback configuration
ANTHROPIC_API_KEY = get_config("ANTHROPIC_API_KEY")

CLAUDE_MODEL = get_config(
    "CLAUDE_MODEL",
    "claude-haiku-4-5-20251001"
)

ENABLE_CLAUDE_FALLBACK = (
    get_config("ENABLE_CLAUDE_FALLBACK", "false").lower()
    == "true"
)

CLAUDE_MAX_REQUESTS = int(
    get_config("CLAUDE_MAX_REQUESTS", "10")
)
