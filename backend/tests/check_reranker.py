from app.services.reranker_service import RerankerService

reranker = RerankerService()

print("Reranker loaded successfully.")
print("Device:", reranker.model.device)