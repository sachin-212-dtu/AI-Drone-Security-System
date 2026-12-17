
from unittest.mock import patch

from llm_provider import (
    invoke_llm,
    get_claude_usage
)

print("Starting fallback test...")

before = get_claude_usage()

print("Claude requests before:", before)

try:

    # Simulate Gemini quota exhaustion
    with patch(
        "llm_provider.get_gemini",
        side_effect=RuntimeError(
            "429 RESOURCE_EXHAUSTED"
        )
    ):

        response = invoke_llm(
            "Reply with only: Claude fallback is working."
        )

        print("\nResponse:")
        print(response.content)

except Exception as error:

    print("Test failed:", type(error).__name__)

finally:

    after = get_claude_usage()

    print("\nClaude requests after:", after)
    print("Requests consumed:", after - before)
