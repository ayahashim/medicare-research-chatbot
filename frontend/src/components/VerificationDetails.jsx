
function VerificationDetails({ verification , result}) {
  if (!verification) return null;

  const sections = [
    {
      key: "unsupported_claims",
      title: "Unsupported Claims",
    },
    {
      key: "missing_citations",
      title: "Missing Citations",
    },
    {
      key: "omissions",
      title: "Omissions",
    },
    {
      key: "issues",
      title: "Issues",
    },
    {
      key: "invalid_citations",
      title: "Invalid Citations",
    },
  ];

  return (
    <div className="answer-card">

      {/* <h3>Verification Details</h3> */}

      {/* Verification Summary */}
      <section className="answer-section">
        <h4>Verification Summary</h4>

        <div className="answer-item">
          <p>
            {verification.verification_summary ||
              "No summary provided."}
          </p>
        </div>
      </section>

      {/* Answer Support */}
      <section className="answer-section">
        <h4>Answer Support</h4>

        <div className="answer-item">
          <p>
            {verification.is_supported
              ? "The answer is supported by the available evidence."
              : "The answer is not fully supported by the available evidence."}
          </p>
        </div>
      </section>

      {/* Verification Findings */}
      {sections.map((section) => {
        const items = verification[section.key];

        return (
          <section
            className="answer-section"
            key={section.key}
          >
            <h4>{section.title}</h4>

            {items?.length > 0 ? (
              <div className="answer-item">
                <ul>
                  {items.map((item, index) => (
                    <li key={index}>
                      {typeof item === "string"
                        ? item
                        : JSON.stringify(item)}
                    </li>
                  ))}
                </ul>
              </div>
            ) : (
              <p>No findings identified.</p>
            )}
          </section>
        );
      })}

      {/* Model Details */}
      <section className="answer-section">
        <h4>Model Details</h4>

        <div className="answer-item">
          <p>
            <strong>Provider:</strong>{" "}
            {verification.provider || "Not provided"}
          </p>

          <p>
            <strong>Model:</strong>{" "}
            {verification.model || "Not provided"}
          </p>

          <p>
            <strong>Fallback Reason:</strong>{" "}
            {verification.fallback_reason || "None"}
          </p>

          <p>
          <strong>Revision count:</strong>{" "}  {result.revision_count ?? "None"}
        </p>
        </div>
      </section>

    </div>
  );
}

export default VerificationDetails;
