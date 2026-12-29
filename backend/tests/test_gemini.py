from pathlib import Path
from dotenv import load_dotenv
import os
from app.services.answer_generation import AnswerGenerationService
from dotenv import load_dotenv


# ENV_PATH = Path(__file__).resolve().parent.parent / ".env"

# print("Looking for .env at:", ENV_PATH)
# print(".env exists:", ENV_PATH.exists())

# load_dotenv(dotenv_path=ENV_PATH, override=True)

# print("Gemini key loaded:", bool(os.getenv("GEMINI_API_KEY")))
# print("Gemini model:", os.getenv("GEMINI_MODEL"))


load_dotenv()


service = AnswerGenerationService()

print("Gemini client initialized:", service.gemini_client is not None)
print("Configured Gemini model:", service.gemini_model)

result = service.generate(
    "Explain in one sentence what Medicare NCD means."
)

print("\nProvider:", result["provider"])
print("Model:", result["model"])
print("Answer:", result["answer"])

if result["provider"] != "gemini":
    raise RuntimeError(
        f"Expected Gemini, but received {result['provider']}. "
        f"Fallback reason: {result.get('fallback_reason')}"
    )

print("\nSUCCESS: AnswerGenerationService used Gemini.")