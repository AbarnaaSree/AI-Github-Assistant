
import { useState } from "react";
import axios from "axios";
import {
  Bot,
  Send,
  Sparkles,
  GitBranch,
  Clock,
  Zap,
  Wrench,
  Coins,
  LoaderCircle,
  AlertCircle,
  User,
  RotateCcw,
} from "lucide-react";

const API = "http://127.0.0.1:8000";

const suggestions = [
  "Show me the details of my repository",
  "List all open issues",
  "Show the latest commits",
  "Find Python repositories related to MCP",
];

export default function Assistant() {
  const [prompt, setPrompt] = useState("");
  const [mode, setMode] = useState("traditional");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([]);
  const [error, setError] = useState("");

  const sendMessage = async (text = prompt) => {
    const question = text.trim();

    if (!question || loading) return;

    setError("");
    setLoading(true);
    setPrompt("");

    const userMessage = {
      role: "user",
      content: question,
      id: Date.now(),
    };

    setMessages((previous) => [...previous, userMessage]);

    try {
      const response = await axios.post(`${API}/api/chat`, {
        prompt: question,
        mode,
      });

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: response.data.response,
          metrics: response.data.metrics,
          mode: response.data.mode,
          id: Date.now() + 1,
        },
      ]);
    } catch (err) {
      const message =
        err.response?.data?.detail ||
        "Unable to communicate with the assistant. Check your backend connection.";

      setError(message);
    } finally {
      setLoading(false);
    }
  };

  const clearConversation = () => {
    if (loading) return;
    setMessages([]);
    setError("");
  };

  return (
    <div className="page-content assistant-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">INTELLIGENT GITHUB WORKSPACE</p>
          <h1>AI Assistant</h1>
          <p className="page-description">
            Ask questions and interact with GitHub using MCP-powered AI.
          </p>
        </div>

        <button
          className="refresh-button"
          onClick={clearConversation}
          disabled={loading || messages.length === 0}
        >
          <RotateCcw size={15} />
          Clear chat
        </button>
      </div>

      <div className="assistant-layout">
        <section className="chat-panel">
          <div className="chat-header">
            <div className="chat-bot-icon">
              <Bot size={22} />
            </div>
            <div>
              <h2>GitHub AI Assistant</h2>
              <p><span className="status-dot"></span> Ready to help</p>
            </div>
          </div>

          <div className="chat-messages">
            {messages.length === 0 && (
              <div className="welcome-message">
                <div className="welcome-icon">
                  <Sparkles size={27} />
                </div>
                <h2>What would you like to know?</h2>
                <p>
                  Ask me about repositories, commits, issues, and pull requests.
                </p>

                <div className="suggestion-list">
                  {suggestions.map((suggestion) => (
                    <button
                      key={suggestion}
                      className="suggestion-button"
                      onClick={() => sendMessage(suggestion)}
                      disabled={loading}
                    >
                      <span>{suggestion}</span>
                      <Send size={14} />
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((message) => (
              <div
                className={`message-row ${message.role}`}
                key={message.id}
              >
                <div className="message-avatar">
                  {message.role === "user" ? (
                    <User size={17} />
                  ) : (
                    <Bot size={17} />
                  )}
                </div>

                <div className="message-content">
                  <span className="message-role">
                    {message.role === "user" ? "You" : "AI Assistant"}
                  </span>

                  <div className="message-bubble">
                    {typeof message.content === "string"
                      ? message.content
                      : JSON.stringify(message.content, null, 2)}
                  </div>

                  {message.metrics && (
                    <div className="message-metrics">
                      <span><Clock size={12} /> {Number(message.metrics.latency_seconds || 0).toFixed(2)}s</span>
                      <span><Wrench size={12} /> {message.metrics.mcp_tool_calls ?? 0} tool calls</span>
                      <span><Coins size={12} /> {message.metrics.total_tokens ?? 0} tokens</span>
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="message-row assistant">
                <div className="message-avatar"><Bot size={17} /></div>
                <div className="message-content">
                  <span className="message-role">AI Assistant</span>
                  <div className="typing-indicator">
                    <LoaderCircle size={17} className="spin-icon" />
                    Processing your request...
                  </div>
                </div>
              </div>
            )}

            {error && (
              <div className="chat-error">
                <AlertCircle size={18} />
                <div>
                  <strong>Request could not be completed</strong>
                  <p>{error}</p>
                </div>
              </div>
            )}
          </div>

          <form
            className="chat-input-area"
            onSubmit={(event) => {
              event.preventDefault();
              sendMessage();
            }}
          >
            <textarea
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  sendMessage();
                }
              }}
              placeholder="Ask something about your GitHub repository..."
              rows={2}
              disabled={loading}
            />

            <div className="input-footer">
              <span>Enter to send · Shift + Enter for new line</span>
              <button
                type="submit"
                className="send-button"
                disabled={!prompt.trim() || loading}
              >
                {loading ? (
                  <LoaderCircle size={17} className="spin-icon" />
                ) : (
                  <Send size={17} />
                )}
                Send
              </button>
            </div>
          </form>
        </section>

        <aside className="assistant-settings">
          <div className="settings-card">
            <div className="settings-heading">
              <GitBranch size={19} />
              <h3>MCP Configuration</h3>
            </div>

            <p className="settings-description">
              Select the execution approach for your GitHub requests.
            </p>

            <button
              className={`mode-option ${mode === "traditional" ? "selected" : ""}`}
              onClick={() => setMode("traditional")}
              disabled={loading}
            >
              <div className="mode-option-icon traditional-icon">
                <Wrench size={19} />
              </div>
              <div>
                <strong>Traditional MCP</strong>
                <small>Individual predefined tools</small>
              </div>
              <span className="mode-radio">
                {mode === "traditional" && <span />}
              </span>
            </button>

            <button
              className={`mode-option ${mode === "code_mode" ? "selected" : ""}`}
              onClick={() => setMode("code_mode")}
              disabled={loading}
            >
              <div className="mode-option-icon code-icon">
                <Zap size={19} />
              </div>
              <div>
                <strong>Code Mode</strong>
                <small>Discover and execute operations</small>
              </div>
              <span className="mode-radio">
                {mode === "code_mode" && <span />}
              </span>
            </button>

            <div className="selected-mode-info">
              <span>ACTIVE MODE</span>
              <strong>
                {mode === "traditional" ? "Traditional MCP" : "Code Mode"}
              </strong>
            </div>
          </div>

          <div className="security-card">
            <div className="security-icon">
              <AlertCircle size={18} />
            </div>
            <h3>Safety controls enabled</h3>
            <p>
              GitHub operations are restricted to predefined tools.
              Write operations require explicit confirmation.
            </p>
          </div>

          <div className="provider-card">
            <Sparkles size={17} />
            <div>
              <strong>AI Provider</strong>
              <p>OpenRouter · Configured model</p>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
