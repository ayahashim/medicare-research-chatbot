
function QuestionForm({
  question,
  setQuestion,
  onSubmit,
  loading
}) {
  return (
    <form className="question-form" onSubmit={onSubmit}>

      <label htmlFor="question">
        Your question
      </label>

      <textarea
        id="question"
        value={question}
        onChange={(event) =>
          setQuestion(event.target.value)
        }
        placeholder="Example: What are the Medicare coverage requirements for non-invasive vascular studies?"
        rows={4}
      />

      <button
        type="submit"
        disabled={loading || !question.trim()}
      >
        {loading
          ? "Researching CMS policies..."
          : "Ask Denial Chatbot"}
      </button>

    </form>
  );
}

export default QuestionForm;
