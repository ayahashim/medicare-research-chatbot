
import { useState } from "react";
import {
  askQuestionRAG,
  askQuestionAgentic,
} from "../services/api";

import QuestionForm from "../components/QuestionForm";
import Loading from "../components/Loading";
import Results from "../components/Results";

function Home() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Selected research mode
  const [researchMode, setResearchMode] = useState("rag");

  async function handleSubmit(event) {
    event.preventDefault();

    if (!question.trim() || loading) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      let data;

      if (researchMode === "rag") {
        data = await askQuestionRAG(question.trim());
      } else {
        data = await askQuestionAgentic(question.trim());
      }

      setResult(data);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="home-page">

      <section className="intro">
        <h1>Medicare policy research.</h1>

        <p>
          Ask questions about Medicare coverage policies,
          documentation requirements, and claim denials.
        </p>
      </section>

      {/* Research mode selection */}
      <section className="research-mode">
        <h2>Choose your research mode</h2>

        <p>
          Select how you want Denial Chatbot to research
          your Medicare question.
        </p>

        <div className="mode-options">

          <button
            type="button"
            className={`mode-card ${
              researchMode === "rag" ? "active" : ""
            }`}
            onClick={() => {
              setResearchMode("rag");
              setResult(null);
              setError("");
            }}
            disabled={loading}
          >
            <span className="mode-icon">⚡</span>

            <span className="mode-title">Quick RAG</span>

            <span className="mode-description">
              Retrieve relevant CMS policies and generate
              an answer using an LLM.
            </span>

            <span className="mode-label">
              Faster response
            </span>
          </button>

          <button
            type="button"
            className={`mode-card ${
              researchMode === "agentic" ? "active" : ""
            }`}
            onClick={() => {
              setResearchMode("agentic");
              setResult(null);
              setError("");
            }}
            disabled={loading}
          >
            <span className="mode-icon">🔍</span>

            <span className="mode-title">
              Deep Research
            </span>

            <span className="mode-description">
              Analyze policy evidence, verify generated
              answers, and revise when necessary.
            </span>

            <span className="mode-label">
              Multi-agent research
            </span>
          </button>

        </div>
      </section>

      <QuestionForm
        question={question}
        setQuestion={setQuestion}
        onSubmit={handleSubmit}
        loading={loading}
      />

      {loading && <Loading />}

      {error && (
        <div className="error">
          <strong>Request failed</strong>
          <p>{error}</p>
        </div>
      )}

      {result && <Results result={result} />}

    </div>
  );
}

export default Home;
