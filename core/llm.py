# core/llm.py

import os
import time
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")

# 🔹 Initialize client safely
client = None
if HF_TOKEN:
    client = InferenceClient(
        model="mistralai/Mistral-7B-Instruct-v0.2",
        token=HF_TOKEN,
        timeout=60  # prevents hanging forever
    )


class LLMProvider:

    DEFAULT_SYSTEM_PROMPT = "You are a wise and calm Vedic astrologer."

    @staticmethod
    def generate(
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.7,
        system_prompt: str = None
    ) -> str:
        """
        Generates response from LLM with retry + graceful fallback.
        """

        if not client:
            return "LLM service is not configured."

        retries = 2
        system_message = system_prompt or LLMProvider.DEFAULT_SYSTEM_PROMPT

        for attempt in range(retries):
            try:
                response = client.chat_completion(
                    messages=[
                        {"role": "system", "content": system_message},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_tokens,
                    temperature=temperature
                )

                content = response.choices[0].message.content

                if content:
                    return content.strip()
                else:
                    return "No response generated."

            except Exception as e:
                print(f"⚠️ LLM error (attempt {attempt+1}): {e}")

                if attempt < retries - 1:
                    time.sleep(1)
                else:
                    return (
                        "I'm experiencing a temporary issue while accessing astrological insights. "
                        "Please try again shortly."
                    )