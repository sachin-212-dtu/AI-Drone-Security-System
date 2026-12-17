
import sqlite3
from pathlib import Path
from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic

from config import (
    MODEL_NAME,
    GOOGLE_API_KEY,
    MAX_TOKENS,
    ANTHROPIC_API_KEY,
    CLAUDE_MODEL,
    ENABLE_CLAUDE_FALLBACK,
    CLAUDE_MAX_REQUESTS
)


# Separate persistent API usage database
USAGE_DB = Path(__file__).parent / "api_usage.db"


# Primary LLM
@lru_cache(maxsize=1)
def get_gemini():

    return ChatGoogleGenerativeAI(
        model=MODEL_NAME,
        google_api_key=GOOGLE_API_KEY,
        max_tokens=MAX_TOKENS,
        max_retries=0,
        timeout=60
    )


# Secondary LLM
@lru_cache(maxsize=1)
def get_claude():

    if not ANTHROPIC_API_KEY:
        raise ValueError("Anthropic API key is missing")

    return ChatAnthropic(
        model=CLAUDE_MODEL,
        api_key=ANTHROPIC_API_KEY,
        max_tokens=min(MAX_TOKENS, 1024),
        max_retries=0,
        timeout=60
    )


# Initialize persistent usage counter
def initialize_usage():

    with sqlite3.connect(USAGE_DB) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS api_usage (
                provider TEXT PRIMARY KEY,
                requests INTEGER NOT NULL DEFAULT 0
            )
        """)

        conn.execute("""
            INSERT OR IGNORE INTO api_usage
            (provider, requests)
            VALUES ('claude', 0)
        """)


# Retrieve Claude request count
def get_claude_usage():

    initialize_usage()

    with sqlite3.connect(USAGE_DB) as conn:

        result = conn.execute("""
            SELECT requests
            FROM api_usage
            WHERE provider = 'claude'
        """).fetchone()

        return result[0]


# Reserve one paid request atomically
def reserve_claude_request():

    initialize_usage()

    with sqlite3.connect(USAGE_DB) as conn:

        cursor = conn.execute("""
            UPDATE api_usage
            SET requests = requests + 1
            WHERE provider = 'claude'
            AND requests < ?
        """, (CLAUDE_MAX_REQUESTS,))

        return cursor.rowcount == 1


# Identify eligible fallback errors
def should_fallback(error):

    message = str(error).lower()

    keywords = [
        "429",
        "500",
        "502",
        "503",
        "504",
        "quota",
        "timeout",
        "resource_exhausted",
        "rate limit",
        "unavailable",
        "deadline_exceeded"
    ]

    return any(
        keyword in message
        for keyword in keywords
    )


# Invoke secondary model
def invoke_claude(prompt, schema=None):

    if not ENABLE_CLAUDE_FALLBACK:
        raise RuntimeError("Claude fallback is disabled")

    model = get_claude()

    if schema is not None:
        model = model.with_structured_output(schema)

    if not reserve_claude_request():
        raise RuntimeError("Claude request limit reached")

    print("Using Claude fallback...")

    return model.invoke(prompt)


# Common LLM invocation
def invoke_llm(prompt, schema=None):

    try:

        model = get_gemini()

        if schema is not None:
            model = model.with_structured_output(schema)

        result = model.invoke(prompt)

        return result

    except Exception as error:

        print(
            "Gemini request failed:",
            type(error).__name__
        )

        if not should_fallback(error):
            raise

        if not ENABLE_CLAUDE_FALLBACK:
            raise

        return invoke_claude(prompt, schema)


# Independent configuration test
if __name__ == "__main__":

    initialize_usage()

    print("LLM provider initialized successfully.")
    print("Primary model:", MODEL_NAME)
    print("Secondary model:", CLAUDE_MODEL)

    print(
        "Anthropic API key configured:",
        bool(ANTHROPIC_API_KEY)
    )

    print(
        "Claude fallback enabled:",
        ENABLE_CLAUDE_FALLBACK
    )

    print(
        "Claude requests used:",
        get_claude_usage()
    )

    print(
        "Claude request limit:",
        CLAUDE_MAX_REQUESTS
    )
