
function EvidenceAnalysis({ analysis }) {
  if (!analysis) return null;

  const sections = [
    {
      key: "coverage_criteria",
      title: "Coverage Criteria",
      type: "findings",
    },
    {
      key: "documentation_requirements",
      title: "Documentation Requirements",
      type: "list",
    },
    {
      key: "limitations",
      title: "Limitations",
      type: "list",
    },
    {
      key: "exclusions",
      title: "Exclusions",
      type: "list",
    },
    {
      key: "coding_guidance",
      title: "Coding Guidance",
      type: "list",
    },
    {
      key: "uncertainties",
      title: "Uncertainties",
      type: "list",
    },
    {
      key: "contradictions",
      title: "Contradictions",
      type: "list",
    },
  ];

  return (
    <div className="answer-card">
      {/* <h3>Evidence Analysis</h3> */}

      {sections.map((section) => {
        const items = analysis[section.key];

        return (
          <section className="answer-section" key={section.key}>
            <h4>{section.title}</h4>

            {items?.length > 0 ? (
              section.type === "findings" ? (
                items.map((item, index) => (
                  <div className="answer-item" key={index}>
                    <p>
                      {typeof item === "object"
                        ? item.finding
                        : item}
                    </p>

                    {item.source_ids?.length > 0 && (
                      <small>
                        Sources: {item.source_ids.join(", ")}
                      </small>
                    )}
                  </div>
                ))
              ) : (
                <ul>
                  {items.map((item, index) => (
                    <li key={index}>
                      {typeof item === "string"
                        ? item
                        : JSON.stringify(item)}
                    </li>
                  ))}
                </ul>
              )
            ) : (
              <p>No findings identified.</p>
            )}
          </section>
        );
      })}

      {/* Evidence Sufficiency */}
      <section className="answer-section">
        <h4>Evidence Sufficiency</h4>

        <div className="answer-item">
          <p>
            {analysis.evidence_sufficient
              ? "Sufficient evidence was retrieved for analysis."
              : "The available evidence is insufficient for analysis."}
          </p>
        </div>
      </section>

      
    </div>
  );
}

export default EvidenceAnalysis;
