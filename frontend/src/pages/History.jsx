
import { useEffect, useState } from "react";
import Results from "../components/Results";

import {
  getHistory,
  getHistoryDetail,
  deleteHistory,
} from "../services/api";


function History() {
  const [history, setHistory] = useState([]);
  const [selectedConversation, setSelectedConversation] =
    useState(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");


  // Load all conversations when the page opens
  useEffect(() => {
    loadHistory();
  }, []);


  async function loadHistory() {
    try {
      setLoading(true);
      setError("");

      const data = await getHistory();

      setHistory(data);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  }


  // Open one conversation
  async function openConversation(historyId) {
    try {
      setError("");

      const data = await getHistoryDetail(historyId);

      setSelectedConversation(data);

    } catch (err) {
      setError(err.message);
    }
  }


  // Delete one conversation
  async function handleDelete(historyId) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this conversation?"
    );

    if (!confirmed) return;

    try {
      await deleteHistory(historyId);

      setHistory((previousHistory) =>
        previousHistory.filter(
          (item) => item.id !== historyId
        )
      );

      if (selectedConversation?.id === historyId) {
        setSelectedConversation(null);
      }

    } catch (err) {
      setError(err.message);
    }
  }


  return (
    <div className="history-page">

      <h1>Conversation History</h1>

      <p className="history-description">
        View your previous Medicare questions and answers.
      </p>


      {error && (
        <div className="error-message">
          {error}
        </div>
      )}


      <div className="history-layout">

        {/* Left side: conversation list */}

        <div className="history-list">

          {/* <h2>Previous Questions</h2> */}

          {loading && <p>Loading history...</p>}

          {!loading && history.length === 0 && (
            <p>No previous conversations found.</p>
          )}

          {history.map((item) => {
            const researchMode =
              item?.research_mode === "agentic"
                ? "Deep Research"
                : "Quick RAG";

            return (
              <div
                className={`history-item ${
                  selectedConversation?.id === item.id
                    ? "selected"
                    : ""
                }`}
                key={item.id}
              >

                <button
                  className="history-question"
                  onClick={() => openConversation(item.id)}
                >
                  {item.question}
                </button>

                <span className={`history-mode ${
                  researchMode === "Deep Research"
                    ? "deep-research"
                    : "quick-rag"
                }`}>
                  {researchMode}
                </span>

                <small>
                  {new Date(item.created_at).toLocaleString()}
                </small>

                <button
                  className="delete-history"
                  onClick={() => handleDelete(item.id)}
                >
                  Delete
                </button>

              </div>
            );
          })}

          

        </div>


        {/* Right side: selected conversation */}

        <div className="history-detail">

          {!selectedConversation && (
            <p>
              Select a previous question to view its answer.
            </p>
          )}

          {selectedConversation && (


            <Results
              result={{
                research_mode:
                  selectedConversation.research_mode,
                answer: selectedConversation.response.answer,
                retrieval_count:
                  selectedConversation.response.retrieval_count,
                evidence_analysis:
                  selectedConversation.response.evidence_analysis,
                retrieved_chunks:
                  selectedConversation.response.retrieved_chunks,
                verification_result:
                  selectedConversation.response.verification_result,
                revision_count:
                  selectedConversation.response.revision_count,
              }}
            />
            
            )}

          {/* {selectedConversation && (
            <>
              <h2>Question</h2>

              <p>
                {selectedConversation.question}
              </p>


              <h2>Answer</h2>

              <p>
                {selectedConversation.response.answer}
              </p>


              <h2>Evidence Analysis</h2>

              <pre>
                {JSON.stringify(
                  selectedConversation.response.evidence_analysis,
                  null,
                  2
                )}
              </pre>


              <h2>Retrieved CMS Documents</h2>

              {selectedConversation.response.retrieved_chunks?.map(
                (chunk, index) => (
                  <div
                    className="source-card"
                    key={chunk.id ?? index}
                  >
                    <pre>
                      {JSON.stringify(chunk, null, 2)}
                    </pre>
                  </div>
                )
              )}


              <h2>Verification Result</h2>

              <pre>
                {JSON.stringify(
                  selectedConversation.response.verification_result,
                  null,
                  2
                )}
              </pre>

            </>
          )} */}

        </div>

      </div>

    </div>
  );
}

export default History;
