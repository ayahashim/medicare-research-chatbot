
from typing import Any
import re
from app.services.answer_generation import AnswerGenerationService

import logging

logger = logging.getLogger(__name__)


class AnswerGenerationAgent:
    """
    Generates a user-facing answer using structured CMS evidence.
    Can also revise an answer using verification feedback.
    """

    def __init__(
        self,
        generation_service: AnswerGenerationService,
    ):
        self.generation_service = generation_service

    
    @staticmethod
    def _build_prompt(
        question: str,
        evidence_analysis: dict[str, Any],
        retrieved_chunks: list[dict[str, Any]],
        verification_feedback: dict[str, Any] | None = None,
    ) -> str:

        sources = []

        for index, chunk in enumerate(retrieved_chunks, start=1):
            metadata = chunk.get("metadata", {})

            sources.append({
                "source_id": f"S{index}",
                "document_id": metadata.get("document_id"),
                "display_id": metadata.get("display_id"),
                "title": metadata.get("document_title"),
                "document_type": metadata.get("document_type"),
                "jurisdiction": metadata.get("jurisdiction"),
                "section": metadata.get("section_heading"),
                "source_url": metadata.get("source_url"),
            })

        feedback = (
            verification_feedback
            if verification_feedback is not None
            else "No previous verification feedback. Generate the initial answer."
        )

        return f"""
            You are the Answer Generation Agent for Denial Chatbot.

            Your task is to generate an accurate, evidence-grounded answer
            to a Medicare Fee-for-Service coverage or claim-denial question.

            USER QUESTION:
            {question}

            STRUCTURED CMS EVIDENCE:
            {evidence_analysis}

            AVAILABLE SOURCES:
            {sources}

            VERIFICATION FEEDBACK:
            {feedback}

            INSTRUCTIONS:

            1. Base all Medicare policy-related claims ONLY on the supplied
            structured CMS evidence and available sources.

            2. Return ONLY valid JSON.
            Do not include Markdown code fences, introductions,
            explanations outside JSON, or text after the JSON object.

            3. Use double quotes for all JSON keys and string values.
            Do not use trailing commas.
            Ensure the output can be parsed using Python json.loads().

            4. Follow the exact JSON structure and field names specified below.

            5. Cite supporting sources using their exact identifiers,
            for example ["S1"] or ["S1", "S2"].

            6. Never invent source identifiers, URLs, policy titles,
            Medicare coverage rules, requirements, exclusions,
            or appeal deadlines.

            7. Distinguish NCD, LCD, and Article documents accurately.

            8. Do not present an LCD as a nationwide coverage policy.

            9. Explain relevant coverage criteria and documentation
            requirements in plain language.

            10. If evidence is insufficient, explicitly communicate
                that limitation. Do not fill gaps with assumptions.

            11. Do not claim to know the reason for an individual claim
                denial unless the user supplied the denial information
                and the evidence supports that explanation.

            12. Distinguish official CMS requirements from practical
                recommendations.

            13. Use only supplied source identifiers.

            14. Address every relevant issue identified in verification
                feedback. Do not resolve verification issues by inventing facts.

            15. Include only sources that actually support the answer.
                Do not list every retrieved source automatically.

            16. If a section has no supported information, return an empty
                array for array fields. For summary, use a clear statement
                that available evidence is insufficient.

            REQUIRED JSON STRUCTURE:

            {{
                "summary": "A concise answer to the user's question.",

                "relevant_medicare_policy": [
                    {{
                        "policy_name": "Exact policy title",
                        "document_type": "NCD, LCD, or ARTICLE",
                        "jurisdiction": "NATIONAL or LOCAL",
                        "explanation": "Evidence-grounded explanation.",
                        "source_ids": ["S1"]
                    }}
                ],

                "documentation_and_requirements": [
                    {{
                        "requirement": "Requirement supported by CMS evidence.",
                        "explanation": "Explanation in plain language.",
                        "source_ids": ["S1"]
                    }}
                ],

                "limitations_or_uncertainties": [
                    "Specific evidence limitation or uncertainty."
                ],

                "recommended_next_steps": [
                    "Practical next step, clearly distinguished from CMS requirements."
                ],

                "sources": [
                    {{
                        "source_id": "S1",
                        "title": "Exact source title",
                        "document_type": "NCD, LCD, or ARTICLE",
                        "source_url": "Exact supplied source URL or null"
                    }}
                ]
            }}

            JSON VALIDATION RULES:

            - All six top-level keys are required.
            - Array fields must always be arrays, even when empty.
            - source_ids must contain only identifiers from AVAILABLE SOURCES.
            - document_type must be NCD, LCD, or ARTICLE.
            - jurisdiction must be NATIONAL or LOCAL when a policy object is included.
            - source_url must use the supplied URL or null.
            - Do not output Python dictionaries, None, True, or False.
            - Output valid JSON only.
            """

    def run(
        self,
        question: str,
        evidence_analysis: dict[str, Any],
        retrieved_chunks: list[dict[str, Any]],
        verification_feedback: dict[str, Any] | None = None,
    ) -> dict[str, Any]:

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if not evidence_analysis:
            raise ValueError("Evidence analysis cannot be empty.")

        prompt = self._build_prompt(
            question=question,
            evidence_analysis=evidence_analysis,
            retrieved_chunks=retrieved_chunks,
            verification_feedback=verification_feedback,
        )



        import json

        logger.info("Calling Answer Generation Agent...")
        logger.info("Answer Generation prompt:\n%s", prompt)

        # Generate the answer
        response = self.generation_service.generate(prompt)

        raw_answer = response["answer"]
        cleaned = raw_answer.strip()
        
        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )

        cleaned = re.sub(r"\s*```$", "", cleaned)

        try:
            structured_answer = json.loads(cleaned)
            logger.info("Answer successfuly compeleted ")

        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Answer Generation Agent returned invalid JSON: {exc}"
            ) from exc

        required_fields = {
            "summary",
            "relevant_medicare_policy",
            "documentation_and_requirements",
            "limitations_or_uncertainties",
            "recommended_next_steps",
            "sources",
        }

        missing_fields = required_fields - structured_answer.keys()

        if missing_fields:
            raise ValueError(
                f"Generated answer is missing fields: {missing_fields}"
            )

        return {
            "answer": structured_answer,
            "provider": response.get("provider"),
            "model": response.get("model"),
            "fallback_reason": response.get("fallback_reason"),
        }


        
