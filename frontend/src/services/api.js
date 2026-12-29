const API_URL = "http://localhost:8000";

export async function askQuestionAgentic(question) {
  const response = await fetch(`${API_URL}/ask/agentic`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ question }),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.detail || "Something went wrong while processing your question."
    );
  }

  return data;
}


export async function askQuestionRAG(question) {
  const response = await fetch(`${API_URL}/ask/rag`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ question }),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.detail || "Something went wrong while processing your question."
    );
  }

  return data;
}


export async function getHistory() {
  const response = await fetch("http://127.0.0.1:8000/history");

  if (!response.ok) {
    throw new Error("Failed to retrieve history.");
  }

  return response.json();
}


export async function getHistoryDetail(historyId) {
  const response = await fetch(
    `http://127.0.0.1:8000/history/${historyId}`
  );

  if (!response.ok) {
    throw new Error("Failed to retrieve conversation.");
  }

  return response.json();
}


export async function deleteHistory(historyId) {
  const response = await fetch(
    `http://127.0.0.1:8000/history/${historyId}`,
    {
      method: "DELETE",
    }
  );

  if (!response.ok) {
    throw new Error("Failed to delete conversation.");
  }

  return response.json();
}
