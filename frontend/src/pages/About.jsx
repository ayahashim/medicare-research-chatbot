
import WorkflowDiagram from "../components/WorkflowDiagram";

function About() {
  return (
    <div className="about-page">

      <section className="about-hero">
        <h1>About Medicare Research</h1>

        <p>
          An AI-powered Medicare research assistant
          that helps users explore, understand, and
          interpret Medicare Fee-for-Service coverage
          policies using official CMS documentation.
        </p>
      </section>

      <section className="about-card">
        <h2>Project Overview</h2>

        <p>
          Medicare Research Chatbot is designed to simplify
          Medicare policy research by making official
          CMS coverage information easier to find,
          understand, and interpret.
        </p>

        <p>
          Users can ask questions about Medicare
          coverage criteria, covered services,
          documentation requirements, billing and
          coding guidance, and policy limitations.
        </p>

        <p>
          The system retrieves and analyzes official
          CMS policy documents, including National
          Coverage Determinations (NCDs), Local
          Coverage Determinations (LCDs), and
          associated Medicare billing and coding
          articles.
        </p>

        <p>
          By combining information retrieval with
          generative AI, Medicare Research Chatbot provides
          structured, evidence-based responses with
          references to supporting CMS documents.
        </p>
      </section>

      <section className="about-card">
        <WorkflowDiagram />
      </section>

      <section className="about-card">
        <h2>Research Capabilities</h2>

        <ul>
          <li>
            Search and retrieve relevant Medicare
            coverage policies.
          </li>

          <li>
            Explore national and local coverage
            determinations.
          </li>

          <li>
            Understand Medicare coverage criteria
            and policy limitations.
          </li>

          <li>
            Identify documentation and medical
            necessity requirements supported by
            CMS evidence.
          </li>

          <li>
            Explore billing and coding guidance
            from associated CMS articles.
          </li>

          <li>
            Receive structured answers with
            supporting CMS references.
          </li>

          <li>
            Verify generated answers against
            retrieved evidence through the
            Deep Research workflow.
          </li>
        </ul>
      </section>

      <section className="about-card">
        <h2>Research Modes</h2>

        <h3>Quick RAG</h3>
        <p>
          Retrieves relevant CMS documents and
          generates a concise answer grounded in
          the retrieved policy information.
        </p>

        <h3>Deep Research (Agentic AI)</h3>
        <p>
          Uses a multi-agent workflow to analyze
          the user's question, retrieve relevant
          policies, evaluate supporting evidence,
          generate an answer, and verify its
          accuracy. If necessary, the answer
          undergoes a revision cycle before
          the final response is returned.
        </p>
      </section>

      <section className="about-card">
        <h2>Technology Stack</h2>

        <div className="tech-grid">

          <div className="tech-item">
            <h3>Frontend</h3>
            <p>React · JavaScript · CSS</p>
          </div>

          <div className="tech-item">
            <h3>Backend</h3>
            <p>Python · FastAPI</p>
          </div>

          <div className="tech-item">
            <h3>AI Workflow</h3>
            <p>LangGraph · Gemini · Ollama</p>
          </div>

          <div className="tech-item">
            <h3>Retrieval</h3>
            <p>ChromaDB · Embeddings · Reranking</p>
          </div>

        </div>
      </section>

      <section className="about-card">
        <h2>Important Note</h2>

        <p>
          Medicare Research Chatbot is an AI-powered research
          assistance tool, not an official Medicare
          decision-making system. Its responses
          should be reviewed against the applicable
          official CMS documentation and the
          circumstances of the individual case.
        </p>

        <p>
          National Coverage Determinations (NCDs),
          Local Coverage Determinations (LCDs), and
          associated articles have different scopes
          and applicability. The chatbot aims to
          preserve these distinctions when presenting
          research findings.
        </p>
      </section>

    </div>
  );
}

export default About;
