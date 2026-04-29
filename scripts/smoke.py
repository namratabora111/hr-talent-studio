"""Quick connectivity check: round-trip a tiny prompt to Azure OpenAI."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.llm import chat

if __name__ == "__main__":
    out = chat(
        system="You are a concise assistant.",
        user="Reply with exactly: pong",
        temperature=0.0,
    )
    print(f"Azure OpenAI response: {out!r}")
