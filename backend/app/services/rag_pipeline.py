
from typing import Any, Literal
import json
from json import JSONDecodeError
import logging
import re
from app.services.answer_generation import AnswerGenerationService
from app.services.policy_retrieval import PolicyRetrievalService
from app.services.prompt_builder import PolicyPromptBuilder




logger = logging.getLogger(__name__)
class RAGPipeline:
    """
    Coordinates the complete retrieval-augmented generation workflow.

    1. Retrieve relevant CMS policy chunks.
    2. Build a prompt using the retrieved evidence.
    3. Generate an answer using Gemini or Ollama.
    4. Return the answer with its supporting sources.
    """

    def __init__(
        self,
        retrieval_service: PolicyRetrievalService,
        prompt_builder: PolicyPromptBuilder,
        answer_generation_service: AnswerGenerationService,
    ):
        self.retrieval_service = retrieval_service
        self.prompt_builder = prompt_builder
        self.answer_generation_service = answer_generation_service

    def run(
        self,
        question: str,
        n_results: int = 5,
        candidate_k: int = 20,
        rerank: bool = True,
        where: dict[str, Any] | None = None,
        document_type: Literal["NCD", "LCD", "ARTICLE"] | None = None,
        jurisdiction: Literal["NATIONAL", "LOCAL"] | None = None,
        state_id: int | None = None,
        contractor: str | None = None,
    ) -> dict[str, Any]:
        """
        Execute the complete RAG workflow.
        """

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Retrieve relevant policy chunks.
        retrieved_chunks = self.retrieval_service.retrieve(
            question=question,
            n_results=n_results,
            candidate_k=candidate_k,
            rerank=rerank,
            where=where,
            document_type=document_type,
            jurisdiction=jurisdiction,
            state_id=state_id,
            contractor=contractor,
        )

        # Step 2: Build a prompt using the retrieved evidence.
        prompt = self.prompt_builder.build_prompt(
            question=question,
            retrieved_chunks=retrieved_chunks,
        )

        # Step 3: Generate the answer.
        generation_result = self.answer_generation_service.generate(
            prompt=prompt
        )


        # Step 4: Return generated result.
        
        answer = self._parse_json(generation_result["answer"])
        
        if not isinstance(answer, dict):
            raise ValueError(
                "The generated answer must be a JSON object."
            )

        # Step 5: Prepare source information.
        sources = self._build_sources(retrieved_chunks)

        # Use the retrieved CMS source metadata in the answer.
        answer["sources"] = sources


        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "retrieved_chunks": retrieved_chunks,
            "retrieval_count": len(retrieved_chunks),
            "provider": generation_result["provider"],
            "model": generation_result["model"],
            "fallback_reason": generation_result.get("fallback_reason"),
        }

    @staticmethod
    def _build_sources(
        retrieved_chunks: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Create source references matching the [S1], [S2], etc.
        identifiers used by PolicyPromptBuilder.
        """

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

        return sources

    @staticmethod
    def _parse_json(answer: str) -> dict[str, Any]:
        cleaned = answer.strip()

        # Remove Markdown JSON fences if present
        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )

        cleaned = re.sub(r"\s*```$", "", cleaned)

        try:
            structured_answer = json.loads(cleaned)

        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Answer Generation Agent returned invalid JSON: {exc}"
            ) from exc

        # Ensure the generated response is a JSON object
        if not isinstance(structured_answer, dict):
            raise ValueError(
                "Generated answer must be a JSON object."
            )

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

        logger.info("Generated answer passed JSON validation.")

        return structured_answer
