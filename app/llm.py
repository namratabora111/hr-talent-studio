"""Azure OpenAI client using AAD token (no API key).

Mirrors the MIDAS pattern: relies on `az login` for credentials and reads
deployment / endpoint config from environment variables.
"""

from __future__ import annotations

import os
from functools import lru_cache

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()


@lru_cache(maxsize=1)
def get_client() -> AzureOpenAI:
    service = os.environ["AZURE_OPENAI_SERVICE"]
    api_version = os.environ["AZURE_OPENAI_API_VERSION"]

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(),
        "https://cognitiveservices.azure.com/.default",
    )

    return AzureOpenAI(
        azure_endpoint=f"https://{service}.openai.azure.com",
        api_version=api_version,
        azure_ad_token_provider=token_provider,
    )


def get_deployment() -> str:
    return os.environ["AZURE_OPENAI_CHATGPT_DEPLOYMENT"]


def chat(
    system: str,
    user: str,
    *,
    temperature: float = 0.3,
    response_format: dict | None = None,
) -> str:
    client = get_client()
    kwargs: dict = {
        "model": get_deployment(),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
    }
    if response_format is not None:
        kwargs["response_format"] = response_format

    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message.content or ""
