# medicare-research-chatbot
An AI-powered research chatbot that uses Retrieval-Augmented Generation (RAG) and agentic AI to answer Medicare coverage and claim denial questions using official CMS policy documents.

## 1. Problem Statement
Medicare coverage policies are distributed across numerous official CMS documents, including National Coverage Determinations (NCDs), Local Coverage Determinations (LCDs), and associated billing and coding articles. Finding, interpreting, and connecting the relevant policy information can be time-consuming and challenging for healthcare providers, medical billing professionals, medical coders, and healthcare researchers.

The Medicare Research Chatbot addresses this challenge by providing an AI-powered research assistant that enables users to ask questions about Medicare Fee-for-Service coverage policies and receive structured, evidence-based responses grounded in official CMS documentation. The system combines Retrieval-Augmented Generation (RAG) with an agentic AI workflow to retrieve relevant policies, analyze supporting evidence, generate answers, and verify their accuracy. It helps users understand coverage criteria, medical necessity requirements, documentation guidelines, billing and coding information, and policy limitations, while providing references to the supporting CMS sources.


## 2. Tools and Frameworks Selection

The following technologies form the technical foundation of the **Medicare Research Chatbot**. The selection prioritizes semantic retrieval, evidence-grounded generation, agent orchestration, structured outputs, and local testing.

### A. Backend and AI Technologies

| **Technology** | **Purpose** | **Why It Is Used** |
|---|---|---|
| **Python** | Main programming language | Supports AI development, data processing, and backend integration. |
| **FastAPI** | Backend API framework | Provides REST endpoints for chatbot interactions and history management. |
| **LangGraph** | Agent orchestration | Coordinates the multi-step research workflow, including evidence analysis, answer generation, verification, and revision. |
| **Google Gemini** | Primary LLM | Generates natural-language answers from retrieved CMS evidence. |
| **Ollama (Qwen3 8B)** | Local LLM fallback | Provides an alternative generation provider when Gemini is unavailable. |
| **ChromaDB** | Vector database | Stores CMS policy embeddings and enables semantic retrieval. |
| **Sentence Transformers** | Embedding generation | Converts policy documents and user questions into vector representations. |
| **BGE Reranker v2-m3** | Document reranking | Reorders retrieved documents based on their relevance to the user's question. |
| **Pydantic** | Data validation | Validates API requests, responses, and structured data. |
| **SQLite** | Database | Stores conversation history and associated responses. |

### B. Frontend Technologies

| **Technology** | **Purpose** |
|---|---|
| **React** | Builds the interactive chatbot interface. |
| **JavaScript** | Handles frontend application logic and API communication. |
| **CSS** | Provides application styling and responsive layouts. |

### C. Testing and Development Tools

| **Technology** | **Purpose** |
|---|---|
| **Pytest** | Backend unit and integration testing. |
| **HTTPX** | HTTP communication with external APIs and Ollama. |
| **Git** | Version control and source-code management. |
| **GitHub** | Repository hosting and project collaboration. |
| **Visual Studio Code** | Development environment. |

### D. Overall AI Architecture

The project implements two complementary research workflows:

#### 1. Quick RAG

**Retrieval-based workflow**

1. Receive the user's question.
2. Retrieve relevant CMS policy documents.
3. Rerank retrieved documents.
4. Generate an evidence-grounded answer.
5. Return the answer with supporting sources.

#### 2. Deep Research (Agentic AI)

**Multi-step agentic workflow**

1. Analyze the user's question.
2. Retrieve and rerank CMS documents.
3. Analyze and structure supporting evidence.
4. Generate a structured answer.
5. Verify claims against retrieved evidence.
6. Revise the answer if verification identifies issues.
7. Return the final answer with CMS references.
