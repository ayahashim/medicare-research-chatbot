
const workflowOptions = [
  {
    id: "rag",
    title: "Quick RAG",
    description:
      "A faster retrieval-augmented workflow that retrieves relevant CMS policies and generates an answer.",
    steps: [
      {
        number: "01",
        title: "RAG Retrieval",
        description:
          "Retrieve relevant NCDs, LCDs, and CMS Articles from ChromaDB.",
        type: "rag",
      },
      {
        number: "02",
        title: "Document Reranking",
        description:
          "Rerank retrieved chunks based on semantic relevance.",
        type: "rag",
      },
      {
        number: "03",
        title: "Answer Generation",
        description:
          "Generate an evidence-grounded response using the LLM.",
        type: "agent",
      },
      {
        number: "04",
        title: "Final Response",
        description:
          "Return the answer with supporting CMS references.",
        type: "output",
      },
    ],
  },
  
{
  id: "agentic",
  title: "Deep Research (Agentic)",
  description:
    "A multi-agent workflow that analyzes the question, evaluates evidence, generates answers, and verifies and revises them.",
  steps: [
    // {
    //   number: "01",
    //   title: "Question Analysis",
    //   description:
    //     "Analyze the question and determine relevant search filters.",
    //   type: "agent",
    // },
    {
      number: "01",
      title: "RAG Retrieval",
      description:
        "Retrieve relevant NCDs, LCDs, and CMS Articles from ChromaDB.",
      type: "rag",
    },
    {
      number: "02",
      title: "Document Reranking",
      description:
        "Rerank retrieved chunks based on semantic relevance.",
      type: "rag",
    },
    {
      number: "03",
      title: "Evidence Analysis",
      description:
        "Analyze retrieved policy evidence and identify relevant criteria.",
      type: "agent",
    },
    {
      number: "04",
      title: "Answer Generation",
      description:
        "Generate an evidence-grounded response using the LLM.",
      type: "agent",
    },
    {
      number: "05",
      title: "Answer Verification",
      description:
        "Check generated claims against retrieved evidence and citations.",
      type: "verification",
    },
    {
      number: "06",
      title: "Revision Decision",
      description:
        "Determine whether the answer needs correction or can proceed.",
      type: "decision",
    },
    {
      number: "07",
      title: "Answer Revision",
      description:
        "Revise the answer to address unsupported claims or verification issues. Maximum one revision.",
      type: "revision",
    },
    {
      number: "08",
      title: "Final Response",
      description:
        "Return the verified answer with supporting CMS references.",
      type: "output",
    },
  ],
}

];

function WorkflowDiagram() {
  return (
    <section className="workflow-section">
      <h2>How Medicare Research Chatbot Works</h2>

      <p className="workflow-intro">
        Medicare Research Chatbot offers two research approaches:
        Quick RAG for faster answers and Deep Research
        for more detailed evidence analysis and verification.
      </p>

      {/* Common starting point */}
      <div className="workflow-start">
        <div className="workflow-card input">
          <span className="workflow-number">01</span>
          <div>
            <h3>User Question</h3>
            <p>
              The user submits a Medicare claim or coverage question.
            </p>
          </div>
        </div>
      </div>

      <div className="workflow-branch-label">
        Choose a research approach
      </div>

      {/* Two workflow options */}
      <div className="workflow-options">
        {workflowOptions.map((option) => (
          <div className="workflow-option" key={option.id}>
            <div className={`workflow-option-heading ${option.id}`}>
              <h3>{option.title}</h3>
              <p>{option.description}</p>
            </div>

            <div className="workflow">
              {option.steps.map((step, index) => (
                <div className="workflow-item" key={step.number}>
                  <div className={`workflow-card ${step.type}`}>
                    <span className="workflow-number">
                      {step.number}
                    </span>

                    <div>
                      <h3>{step.title}</h3>
                      <p>{step.description}</p>
                    </div>
                  </div>

                  {index !== option.steps.length - 1 && (
                    <div className="workflow-arrow">↓</div>
                  )}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

export default WorkflowDiagram;
