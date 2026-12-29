
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """
    Generates semantic embeddings for policy passages and user queries.
    """

    MODEL_NAME = "intfloat/multilingual-e5-small"

    def __init__(
        self,
        model_name: str = MODEL_NAME,
        device: str = "cuda",
        model=None,
    ):
        # Allow model injection for testing.
        if model is not None:
            self.model = model
        else:
            self.model = SentenceTransformer(
                model_name,
                device=device,
            )

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """
        Generate embeddings for policy passages.
        """

        if not texts:
            return []

        prepared_texts = [
            f"passage: {text}" for text in texts
        ]

        embeddings = self.model.encode(
            prepared_texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        return embeddings.tolist()

    def embed_query(self, query: str) -> list[float]:
        """
        Generate an embedding for a user's question.
        """

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        prepared_query = f"query: {query}"

        embedding = self.model.encode(
            [prepared_query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        return embedding[0].tolist()
