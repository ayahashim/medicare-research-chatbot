
import logging
import os
from typing import Any
from pathlib import Path
import httpx
from google import genai
from google.genai.errors import APIError
from dotenv import load_dotenv


logger = logging.getLogger(__name__)

ENV_PATH = Path(__file__).resolve().parent.parent.parent / ".env"


load_dotenv(dotenv_path=ENV_PATH, override=True)

class AnswerGenerationService:
    """
    Uses Gemini as the primary LLM and Ollama as fallback.
    """

    def __init__(
        self,
        gemini_model: str | None = None,
        ollama_model: str | None = None,
        ollama_base_url: str | None = None,
        timeout: float = 300.0,
    ):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")

        self.gemini_model = (
            gemini_model
            or os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
        )

        self.ollama_model = (
            ollama_model
            or os.getenv("OLLAMA_MODEL", "qwen3:8b")
        )

        self.ollama_base_url = (
            ollama_base_url
            or os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434",
            )
        ).rstrip("/")

        self.timeout = timeout

        self.gemini_client = (
            genai.Client(api_key=self.gemini_api_key)
            if self.gemini_api_key
            else None
        )

        
    def generate(self, prompt: str) -> dict[str, Any]:
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        fallback_reason = "Gemini API key is not configured."

        # Step 1: Try Gemini first
        if self.gemini_client is not None:
            try:
                response = self.gemini_client.models.generate_content(
                    model=self.gemini_model,
                    contents=prompt,
                )

                answer = (response.text or "").strip()
                logger.warning("Raw Ollama response: %s", answer)
                

                if not answer:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                
                logger.warning("Raw Ollama response: %s", answer)

                return {
                    "answer": answer,
                    "provider": "gemini",
                    "model": self.gemini_model,
                    "fallback_reason": None,
                }

            except (APIError, httpx.HTTPError, RuntimeError, ValueError) as exc:
                fallback_reason = f"Gemini generation failed: {exc}"

                logger.warning(
                    "%s.",
                    fallback_reason,
                )

        else:
            logger.warning(fallback_reason)

        # Step 2: Try Ollama as fallback
        try:

            logger.warning("Switching to Ollama.")
            answer = self._generate_local(prompt)

            logger.warning(
                "Answer successfully generated using Ollama."
            )

            logger.warning("Raw Ollama response: %s", answer)

            return {
                "answer": answer,
                "provider": "ollama",
                "model": self.ollama_model,
                "fallback_reason": fallback_reason,
            }

        except Exception as exc:
            logger.warning(
                "Ollama fallback failed."
            )

            raise RuntimeError(
                f"Both Gemini and Ollama failed. "
                f"Gemini error: {fallback_reason}. "
                f"Ollama error: {exc}"
            ) from exc



    def _generate_local(self, prompt: str) -> str:
        url = f"{self.ollama_base_url}/api/chat"



        payload = {
            "model": self.ollama_model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "format": "json",
            "stream": False,
        }


    

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()
            result = response.json()

        message = result.get("message", {})
        answer = message.get("content", "").strip()
        logger.warning("Raw Ollama response: %s", answer)
        
        

    

        if not answer:
            raise ValueError("Ollama returned an empty response.")
      

        return answer


    
   

