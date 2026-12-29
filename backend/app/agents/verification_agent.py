
import json
import logging
import re
from typing import Any

from app.services.answer_generation import AnswerGenerationService

logger = logging.getLogger(__name__)


class VerificationAgent:
    """
    Independently verifies a generated answer against
    the original retrieved CMS policy chunks.
    """

    def __init__(
        self,
        generation_service: AnswerGenerationService,
    ):
        self.generation_service = generation_service

    @staticmethod
    def _serialize_answer(generated_answer: Any) -> str:
        """
        Convert a structured answer dictionary into JSON text.
        Also supports string answers for backward compatibility.
        """

        if isinstance(generated_answer, dict):
            return json.dumps(
                generated_answer,
                ensure_ascii=False,
                indent=2,
            )

        if isinstance(generated_answer, str):
            if not generated_answer.strip():
                raise ValueError("Generated answer cannot be empty.")
            return generated_answer

        raise ValueError(
            "Generated answer must be a dictionary or a string."
        )

    @staticmethod
    def _build_prompt(
        question: str,
        generated_answer: str,
        retrieved_chunks: list[dict[str, Any]],
    ) -> str:

        sources = []

        for index, chunk in enumerate(retrieved_chunks, start=1):
            metadata = chunk.get("metadata", {})

            sources.append(
                f"""
[SOURCE S{index}]
Document ID: {metadata.get('document_id', 'unknown')}
Document title: {metadata.get('document_title', 'unknown')}
Document type: {metadata.get('document_type', 'unknown')}
Jurisdiction: {metadata.get('jurisdiction', 'unknown')}
Section: {metadata.get('section_heading', 'unknown')}

Content:
{chunk.get('content', '')}
"""
            )

        source_text = "\n".join(sources)

        return f"""
You are the independent Verification Agent for Denial Chatbot.

Your task is to evaluate whether the generated answer is
factually supported by the supplied CMS policy evidence.

USER QUESTION:
{question}

GENERATED ANSWER:
{generated_answer}

ORIGINAL RETRIEVED CMS EVIDENCE:
{source_text}

VERIFICATION RULES:

1. Evaluate factual claims against the original source text.
2. Do not assume the generated answer is correct.
3. Identify unsupported, contradicted, or overly specific claims.
4. Check whether important qualifications, limitations,
   and uncertainties were omitted.
5. Check whether an LCD is incorrectly presented as national policy.
6. Check whether coding guidance from an Article is incorrectly
   presented as an independent coverage rule.
7. Do not treat practical suggestions as CMS requirements unless
   the evidence explicitly supports them.
8. Check whether each source citation supports its associated claim.
9. Do not invent additional CMS requirements.
10. If evidence is insufficient, the answer must acknowledge it.
11. Check that all six sections of the structured answer are present.
12. Do not consider an answer verified merely because it is valid JSON.

Return valid JSON only. Do not use Markdown code fences.

Use this exact structure:

{{
  "is_supported": true,
  "unsupported_claims": [
    {{
      "claim": "The unsupported statement",
      "explanation": "Why the supplied evidence does not support it"
    }}
  ],
  "missing_citations": [
    {{
      "claim": "A factual statement without an appropriate citation",
      "suggested_source_ids": ["S1"]
    }}
  ],
  "omissions": [
    "Important policy qualification or limitation omitted"
  ],
  "issues": [
    "Other factual or policy interpretation problems"
  ],
  "verification_summary": "Brief explanation of the verification result"
}}

Set is_supported to false if you identify material unsupported
claims, incorrect policy interpretations, or important omissions.

An answer with no relevant evidence must not be considered
verified merely because it avoids making specific claims.
"""

    @staticmethod
    def _parse_json(response: Any) -> dict[str, Any]:
        """Parse and validate the LLM verification response."""

        if isinstance(response, dict):
            result = response

        elif isinstance(response, str):
            cleaned = response.strip()

            cleaned = re.sub(
                r"^```(?:json)?\s*",
                "",
                cleaned,
                flags=re.IGNORECASE,
            )

            cleaned = re.sub(r"\s*```$", "", cleaned)

            try:
                result = json.loads(cleaned)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    "Verification response was not valid JSON."
                ) from exc

        else:
            raise ValueError(
                "Verification response must be a JSON object or string."
            )

        if not isinstance(result, dict):
            raise ValueError(
                "Verification response must be a JSON object."
            )

        required_keys = {
            "is_supported",
            "unsupported_claims",
            "missing_citations",
            "omissions",
            "issues",
            "verification_summary",
        }

        missing_keys = required_keys - result.keys()

        if missing_keys:
            raise ValueError(
                f"Verification response is missing fields: {missing_keys}"
            )

        if not isinstance(result["is_supported"], bool):
            raise ValueError("is_supported must be a boolean.")

        for key in (
            "unsupported_claims",
            "missing_citations",
            "omissions",
            "issues",
        ):
            if not isinstance(result[key], list):
                raise ValueError(f"{key} must be a list.")

        if not isinstance(result["verification_summary"], str):
            raise ValueError(
                "verification_summary must be a string."
            )

        return result

    @staticmethod
    def _find_invalid_citations(
        answer: str,
        retrieved_chunks: list[dict[str, Any]],
    ) -> list[str]:
        """
        Check whether cited source IDs exist in the retrieved chunks.
        This does not establish whether a source supports a claim.
        """

        valid_ids = {
            f"S{index}"
            for index in range(1, len(retrieved_chunks) + 1)
        }

        cited_ids = set(
            re.findall(r"\[(S\d+)\]", answer)
        )

        return sorted(cited_ids - valid_ids)

    def run(
        self,
        question: str,
        generated_answer: Any,
        retrieved_chunks: list[dict[str, Any]],
    ) -> dict[str, Any]:

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Convert the structured answer into text for verification.
        answer_text = self._serialize_answer(generated_answer)

        if not retrieved_chunks:
            return {
                "is_supported": False,
                "unsupported_claims": [],
                "missing_citations": [],
                "omissions": [],
                "issues": [
                    "No retrieved CMS evidence is available for verification."
                ],
                "invalid_citations": [],
                "verification_summary": (
                    "The answer cannot be verified because "
                    "no CMS evidence was retrieved."
                ),
                "provider": None,
                "model": None,
                "fallback_reason": None,
            }

        invalid_citations = self._find_invalid_citations(
            answer=answer_text,
            retrieved_chunks=retrieved_chunks,
        )

        prompt = self._build_prompt(
            question=question,
            generated_answer=answer_text,
            retrieved_chunks=retrieved_chunks,
        )

        response = self.generation_service.generate(prompt)

        result = self._parse_json(response["answer"])

        logger.info("Verification completed successfully.")

        if invalid_citations:
            result["is_supported"] = False

            result["issues"].append(
                "The answer contains citations to nonexistent sources: "
                + ", ".join(invalid_citations)
            )

        return {
            **result,
            "invalid_citations": invalid_citations,
            "provider": response.get("provider"),
            "model": response.get("model"),
            "fallback_reason": response.get("fallback_reason"),
        }
