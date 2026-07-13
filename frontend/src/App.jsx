import { useRef, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/chat";

function createConversationId() {
  return `conversation-${Date.now()}-${Math.random()
    .toString(36)
    .slice(2, 10)}`;
}

function App() {
  const conversationId = useRef(createConversationId());

  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const [messages, setMessages] = useState([
    {
      id: "welcome",
      role: "assistant",
      text: "Hello! How can I help you today?",
    },
  ]);

  async function sendMessage() {
    const trimmedMessage = message.trim();

    if (!trimmedMessage || loading) {
      return;
    }

    setMessages((current) => [
      ...current,
      {
        id: crypto.randomUUID(),
        role: "user",
        text: trimmedMessage,
      },
    ]);

    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          conversation_id: conversationId.current,
          message: trimmedMessage,
        }),
      });

      if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
      }

      const data = await response.json();

      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          text: data.reply,
          ticketId: data.ticket_id,
          sources: data.sources ?? [],
        },
      ]);
    } catch (error) {
      console.error(error);

      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          text: "Could not connect to the backend. Check that FastAPI is running.",
          isError: true,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  }

  function startNewChat() {
    conversationId.current = createConversationId();

    setMessages([
      {
        id: crypto.randomUUID(),
        role: "assistant",
        text: "A new conversation has started. How can I help you?",
      },
    ]);

    setMessage("");
  }

  return (
    <main className="page">
      <section className="chat-container">
        <header className="chat-header">
          <div>
            <h1>Customer Support Assistant</h1>
            <p>Powered by LangGraph, RAG and OpenAI</p>
          </div>

          <button
            type="button"
            className="new-chat-button"
            onClick={startNewChat}
          >
            New chat
          </button>
        </header>

        <div className="messages">
          {messages.map((item) => (
            <div
              key={item.id}
              className={`message-row ${item.role}`}
            >
              <div
                className={`message-bubble ${
                  item.isError ? "error" : ""
                }`}
              >
                <p>{item.text}</p>

                {item.ticketId && (
                  <div className="ticket">
                    Ticket ID: <strong>{item.ticketId}</strong>
                  </div>
                )}

                {item.sources?.length > 0 && (
                  <div className="sources">
                    <span>Sources:</span>

                    {item.sources.map((source, index) => (
                      <span
                        className="source-item"
                        key={`${source.filename}-${index}`}
                      >
                        {source.filename}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="message-row assistant">
              <div className="message-bubble typing">
                <span />
                <span />
                <span />
              </div>
            </div>
          )}
        </div>

        <footer className="chat-input-area">
          <textarea
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type your message..."
            rows="1"
            disabled={loading}
          />

          <button
            type="button"
            onClick={sendMessage}
            disabled={loading || !message.trim()}
          >
            {loading ? "Sending..." : "Send"}
          </button>
        </footer>
      </section>
    </main>
  );
}

export default App;