
import re

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.models.policy_section import PolicySection
from app.models.policy_chunk import PolicyChunk


class PolicyChunker:
    """
    Splits policy sections into searchable chunks
    while preserving complete table rows.
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 150,
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero.")

        if chunk_overlap < 0:
            raise ValueError("chunk_overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be smaller than chunk_size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )

    @staticmethod
    def _is_table_row(text: str) -> bool:
        """
        Identify rows formatted as labeled fields:
        Gene: BCHE
        CPT Code: 81479
        Drug: mivacurium
        """

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        return (
            len(lines) >= 2
            and all(
                re.match(r"^[^:\n]+:\s*.*$", line)
                for line in lines
            )
        )

    def _split_into_units(self, content: str) -> list[str]:
        """
        Separate complete table rows from ordinary text.
        Ordinary text continues to use the LangChain splitter.
        """

        units = []

        # The parser uses --- exclusively as a table-row separator.
        blocks = re.split(
            r"(?m)^\s*---\s*$",
            content,
        )

        for block in blocks:
            block = block.strip()

            if not block:
                continue

            # Remove the table-start marker.
            block = re.sub(
                r"(?m)^TABLE:\s*$",
                "",
                block,
            ).strip()

            if not block:
                continue

            if self._is_table_row(block):
                units.append(block)
            else:
                units.extend(
                    self.splitter.split_text(block)
                )

        return units

    def _build_chunks(self, units: list[str]) -> list[str]:
        """
        Combine units without splitting table rows.
        """

        chunks = []
        current_chunk = ""

        for unit in units:
            if not current_chunk:
                current_chunk = unit
                continue

            candidate = current_chunk + "\n\n" + unit

            if len(candidate) <= self.chunk_size:
                current_chunk = candidate
            else:
                chunks.append(current_chunk)

                # Do not overlap table rows.
                # Overlap is already handled inside ordinary text
                # by RecursiveCharacterTextSplitter.
                current_chunk = unit

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def chunk_section(
        self,
        section: PolicySection,
    ) -> list[PolicyChunk]:
        """
        Split one policy section into searchable chunks.
        """

        units = self._split_into_units(section.content)
        pieces = self._build_chunks(units)

        chunks = []

        for index, piece in enumerate(pieces):
            content = piece.strip()

            if not content:
                continue

            chunk_id = (
                f"{section.document_id}:"
                f"{section.document_version}:"
                f"{section.section_key}:"
                f"{index}"
            )

            chunks.append(
                PolicyChunk(
                    chunk_id=chunk_id,
                    document_id=section.document_id,
                    document_version=section.document_version,
                    display_id=section.display_id,
                    document_title=section.document_title,
                    document_type=section.document_type,
                    jurisdiction=section.jurisdiction,
                    state_id=section.state_id,
                    contractor=section.contractor,
                    source_url=section.source_url,
                    section_key=section.section_key,
                    section_heading=section.heading,
                    chunk_index=index,
                    content=content,
                    effective_date=section.effective_date,
                    effective_end_date=section.effective_end_date,
                )
            )

        return chunks

    def chunk_sections(
        self,
        sections: list[PolicySection],
    ) -> list[PolicyChunk]:
        """
        Split multiple policy sections into chunks.
        """

        all_chunks = []

        for section in sections:
            all_chunks.extend(self.chunk_section(section))

        return all_chunks
