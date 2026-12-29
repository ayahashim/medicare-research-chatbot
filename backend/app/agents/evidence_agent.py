
import json
import logging
import re
from typing import Any

from app.services.answer_generation import AnswerGenerationService

logger = logging.getLogger(__name__)


class EvidenceAnalysisAgent:
    """
    Analyzes retrieved CMS policy chunks and extracts
    structured evidence without introducing unsupported claims.
    """

    def __init__(
        self,
        generation_service: AnswerGenerationService,
    ):
        self.generation_service = generation_service

    @staticmethod
    def _build_prompt(
        question: str,
        retrieved_chunks: list[dict[str, Any]],
    ) -> str:

        evidence_text = []

        for index, chunk in enumerate(retrieved_chunks, start=1):
            metadata = chunk.get("metadata", {})

            source_id = f"S{index}"

            evidence_text.append(
                f"""
[SOURCE {source_id}]
Chunk ID: {chunk.get('chunk_id', 'unknown')}
Document ID: {metadata.get('document_id', 'unknown')}
Document title: {metadata.get('document_title', 'unknown')}
Document type: {metadata.get('document_type', 'unknown')}
Jurisdiction: {metadata.get('jurisdiction', 'unknown')}
Section: {metadata.get('section_heading', 'unknown')}

Content:
{chunk.get('content', '')}
"""
            )

        sources = "\n".join(evidence_text)

        return f"""
You are the Evidence Analysis Agent for Denial Chatbot.

Your task is to analyze retrieved CMS Medicare policy evidence
and extract information relevant to the user's question.

USER QUESTION:
{question}

RETRIEVED CMS EVIDENCE:
{sources}

INSTRUCTIONS:

1. Use ONLY the supplied retrieved evidence.
2. Do not invent Medicare coverage requirements.
3. Do not assume that missing information means a requirement
   does not exist.
4. Distinguish National Coverage Determinations (NCDs)
   from Local Coverage Determinations (LCDs) and Articles.
5. Preserve important conditions, exceptions, and limitations.
6. Every finding must identify its supporting source, using
   the supplied source labels (S1, S2, etc.).
7. If evidence is insufficient or contradictory, explicitly
   report that.
8. Do not provide a final answer to the user. Extract evidence only.

Return valid JSON only. Do not use Markdown code fences.

Use this exact structure:

{{
  "coverage_criteria": [
    {{
      "finding": "Description of the criterion",
      "source_ids": ["S1"]
    }}
  ],
  "documentation_requirements": [
    {{
      "finding": "Description of the requirement",
      "source_ids": ["S1"]
    }}
  ],
  "limitations": [
    {{
      "finding": "Description of the limitation",
      "source_ids": ["S1"]
    }}
  ],
  "exclusions": [
    {{
      "finding": "Description of the exclusion",
      "source_ids": ["S1"]
    }}
  ],
  "coding_guidance": [
    {{
      "finding": "Description of coding guidance",
      "source_ids": ["S1"]
    }}
  ],
  "uncertainties": [
    "Information that cannot be established from the retrieved evidence"
  ],
  "contradictions": [
    "Any conflicting statements found in the evidence"
  ],
  "evidence_sufficient": true
}}

For categories with no relevant evidence, return an empty list.
Set evidence_sufficient to false when the retrieved evidence
does not adequately address the user's question.
"""

    @staticmethod
    def _parse_json(response: str) -> dict[str, Any]:
        """
        Parse JSON returned by the LLM.
        Also handles responses wrapped in Markdown code fences.
        """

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
            logger.warning("Evidence Analysis successfuly compeleted ")
        except json.JSONDecodeError as exc:
            logger.error("Evidence agent returned invalid JSON.")
            raise ValueError(
                "Evidence analysis response was not valid JSON."
            ) from exc

        if not isinstance(result, dict):
            raise ValueError(
                "Evidence analysis must return a JSON object."
            )

        required_keys = {
            "coverage_criteria",
            "documentation_requirements",
            "limitations",
            "exclusions",
            "coding_guidance",
            "uncertainties",
            "contradictions",
            "evidence_sufficient",
        }

        missing_keys = required_keys - result.keys()

        if missing_keys:
            raise ValueError(
                f"Evidence analysis is missing fields: {missing_keys}"
            )

        return result

    def run(
        self,
        question: str,
        retrieved_chunks: list[dict[str, Any]],
    ) -> dict[str, Any]:

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if not retrieved_chunks:
            return {
                "coverage_criteria": [],
                "documentation_requirements": [],
                "limitations": [],
                "exclusions": [],
                "coding_guidance": [],
                "uncertainties": [
                    "No relevant CMS policy chunks were retrieved."
                ],
                "contradictions": [],
                "evidence_sufficient": False,
            }

        prompt = self._build_prompt(
            question=question,
            retrieved_chunks=retrieved_chunks,
        )

        response = self.generation_service.generate(prompt)

        analysis = self._parse_json(response["answer"])

        return {
            **analysis,
            "provider": response.get("provider"),
            "model": response.get("model"),
            "fallback_reason": response.get("fallback_reason"),
        }
