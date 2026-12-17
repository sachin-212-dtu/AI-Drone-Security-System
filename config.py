import os
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration
MODEL_NAME = "gemini-3.5-flash-lite"
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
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
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

CLAUDE_MODEL = os.getenv(
    "CLAUDE_MODEL",
    "claude-haiku-4-5-20251001"
)

ENABLE_CLAUDE_FALLBACK = (
    os.getenv("ENABLE_CLAUDE_FALLBACK", "false").lower()
    == "true"
)

CLAUDE_MAX_REQUESTS = int(
    os.getenv("CLAUDE_MAX_REQUESTS", "10")
)