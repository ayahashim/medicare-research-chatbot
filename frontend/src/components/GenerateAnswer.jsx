function GeneratedAnswer({ answer }) {
  if (!answer) return null;

  return (


      <div className="answer-card">
        <h3>Generated answer</h3>

        {/* Summary */}
        <section className="answer-section">
          <h4>Summary</h4>
          <p>{answer.summary || "No summary provided."}</p>
        </section>

        {/* Relevant Medicare Policy */}
        <section className="answer-section">
          <h4>Relevant Medicare Policy</h4>

          {answer.relevant_medicare_policy?.length > 0 ? (
            answer.relevant_medicare_policy.map((policy, index) => (
              <div key={index} className="answer-item">
                <h5>{policy.policy_name}</h5>

                <p>{policy.explanation}</p>

                <small>
                  {policy.document_type} · {policy.jurisdiction}
                </small>

                <p>
                  Sources: {policy.source_ids?.join(", ") || "None"}
                </p>
              </div>
            ))
          ) : (
            <p>No relevant Medicare policy was identified.</p>
          )}
        </section>

        {/* Documentation and Requirements */}
        <section className="answer-section">
          <h4>Documentation and Requirements</h4>

          {answer.documentation_and_requirements?.length > 0 ? (
            answer.documentation_and_requirements.map((item, index) => (
              <div key={index} className="answer-item">
                <h5>{item.requirement}</h5>
                <p>{item.explanation}</p>

                <small>
                  Sources: {item.source_ids?.join(", ") || "None"}
                </small>
              </div>
            ))
          ) : (
            <p>No specific documentation requirements were identified.</p>
          )}
        </section>

        {/* Limitations and Uncertainties */}
        <section className="answer-section">
          <h4>Limitations or Uncertainties</h4>

          {answer.limitations_or_uncertainties?.length > 0 ? (
            <ul>
              {answer.limitations_or_uncertainties.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          ) : (
            <p>No additional limitations were reported.</p>
          )}
        </section>

        {/* Recommended Next Steps */}
        <section className="answer-section">
          <h4>Recommended Next Steps</h4>

          {answer.recommended_next_steps?.length > 0 ? (
            <ul>
              {answer.recommended_next_steps.map((step, index) => (
                <li key={index}>{step}</li>
              ))}
            </ul>
          ) : (
            <p>No next steps were provided.</p>
          )}
        </section>

        {/* Sources */}
        <section className="answer-section">
          <h4>Sources</h4>

          {answer.sources?.length > 0 ? (
            answer.sources.map((source, index) => (
              <div key={index} className="answer-item">
                <h5>
                  [{source.source_id}] {source.title}
                </h5>

                <small>
                  {source.document_type}
                </small>

                {source.source_url && (
                  <p>
                    <a
                      href={`https://api.coverage.cms.gov/v1${source.source_url}`}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      View CMS source
                    </a>
                  </p>
                )}
              </div>
            ))
          ) : (
            <p>No sources were provided.</p>
          )}
        </section>
      </div>
  );
}

export default GeneratedAnswer;
