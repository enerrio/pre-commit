#!/usr/bin/env python3
"""
llm-check: A pre-commit hook that asks an LLM to review your staged changes.

Requires: pip install anthropic
Set the ANTHROPIC_API_KEY environment variable to enable.
If the key is not set, the hook will skip gracefully.
"""

import os
import subprocess
import sys

try:
    import anthropic
except ImportError:
    print(
        "llm-check: 'anthropic' package not found. "
        "Run 'pre-commit install' to set up the hook environment."
    )
    sys.exit(1)


def get_staged_diff():
    result = subprocess.run(
        ["git", "diff", "--cached"],
        capture_output=True,
        text=True,
    )
    return result.stdout


def main():
    diff = get_staged_diff()
    if not diff:
        print("llm-check: No staged changes to review.")
        sys.exit(0)

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("llm-check: ANTHROPIC_API_KEY not set. Skipping LLM review.")
        sys.exit(0)

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": (
                    "Review the following git diff. Look for obvious bugs, "
                    "security issues, or major code quality problems.\n\n"
                    "Respond with either PASS or FAIL on the first line, "
                    "followed by a brief explanation.\n\n"
                    "Only FAIL for serious issues like bugs, security vulnerabilities, "
                    "or broken logic. Minor style preferences should PASS.\n\n"
                    f"```diff\n{diff}\n```"
                ),
            }
        ],
    )

    response = message.content[0].text
    print(f"llm-check:\n{response}")

    first_line = response.strip().split("\n")[0].upper()
    if "FAIL" in first_line:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
