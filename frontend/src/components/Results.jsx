
import GeneratedAnswer from "./GenerateAnswer";
import EvidenceAnalysis from "./EvidenceAnalysis";
import VerificationDetails from "./VerificationDetails";

function Results({ result }) {
  if (!result) return null;

  const isAgentic = result.research_mode === "agentic";

  return (
    <section className="results">

      <div className="result-heading">
        <h2>Research results</h2>

        <span>
          {result.retrieval_count} policy chunks retrieved
        </span>
      </div>

      <GeneratedAnswer answer={result.answer} />

      {/* Evidence Analysis - Agentic only */}
      {isAgentic && (
        <details className="detail-panel">
          <summary>Evidence analysis</summary>

          <EvidenceAnalysis
            analysis={result.evidence_analysis}
          />
        </details>
      )}

      {/* Retrieved CMS Documents */}
      <details className="detail-panel">
        <summary>
          Retrieved CMS documents (
          {result.retrieved_chunks?.length ?? 0}
          )
        </summary>

        {result.retrieved_chunks?.map((chunk, index) => (
          <div
            className="source-card"
            key={chunk.id ?? index}
          >
            <h4>
              Source {index + 1}:{" "}
              {chunk.metadata?.document_title ??
                "CMS policy document"}
            </h4>

            <p>
              {chunk.text ??
                chunk.content ??
                JSON.stringify(chunk)}
            </p>

            <small>
              Document type:{" "}
              {chunk.metadata?.document_type ?? "Not provided"}
              {" · "}
              Jurisdiction:{" "}
              {chunk.metadata?.jurisdiction ?? "Not provided"}
            </small>
          </div>
        ))}
      </details>

      {/* Verification Details - Agentic only */}
      {isAgentic && (
        <details className="detail-panel">
          <summary>Verification details</summary>

          <VerificationDetails
            verification={result.verification_result}
            result={result}
          />
        </details>
      )}

    </section>
  );
}

export default Results;
