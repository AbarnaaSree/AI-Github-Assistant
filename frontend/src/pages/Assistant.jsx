
import { useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  Bot, Send, Sparkles, GitBranch, Clock, Zap, Wrench,
  Coins, LoaderCircle, AlertCircle, User, RotateCcw,
  CheckCircle2, ShieldCheck, Copy, ExternalLink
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

    setMessages((previous) => [
      ...previous,
      { role: "user", content: question, id: Date.now() },
    ]);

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
      setError(
        err.response?.data?.detail ||
        "Unable to communicate with the assistant. Check your backend connection."
      );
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
            Explore repositories, commits, issues and pull requests using MCP-powered AI.
          </p>
        </div>
        <button
          className="refresh-button"
          onClick={clearConversation}
          disabled={loading || messages.length === 0}
        >
          <RotateCcw size={15} /> Clear chat
        </button>
      </div>

      <div className="assistant-layout">
        <section className="chat-panel redesigned-chat-panel">
          <div className="chat-header">
            <div className="chat-bot-icon"><Bot size={22} /></div>
            <div>
              <h2>GitHub AI Assistant</h2>
              <p><span className="status-dot" /> Ready to help</p>
            </div>
            <div className="chat-header-mode">
              {mode === "traditional" ? "Traditional MCP" : "Code Mode"}
            </div>
          </div>

          <div className="chat-messages redesigned-chat-messages">
            {messages.length === 0 && (
              <div className="welcome-message">
                <div className="welcome-icon"><Sparkles size={27} /></div>
                <h2>What would you like to explore?</h2>
                <p>
                  Ask your GitHub assistant to retrieve repository information
                  and analyze project activity.
                </p>
                <div className="suggestion-list">
                  {suggestions.map((suggestion) => (
                    <button
                      key={suggestion}
                      className="suggestion-button"
                      onClick={() => sendMessage(suggestion)}
                      disabled={loading}
                    >
                      <span>{suggestion}</span><Send size={14} />
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((message) => (
              <div className={`message-row ${message.role}`} key={message.id}>
                <div className="message-avatar">
                  {message.role === "user" ? <User size={17} /> : <Bot size={17} />}
                </div>

                <div className="message-content redesigned-message-content">
                  <div className="message-role">
                    {message.role === "user" ? "You" : "AI Assistant"}
                    {message.role === "assistant" && (
                      <span className="response-mode">
                        {message.mode === "code_mode" ? "CODE MODE" : "TRADITIONAL MCP"}
                      </span>
                    )}
                  </div>

                  <div className={`message-bubble redesigned-bubble ${message.role}`}>
                    {message.role === "assistant" ? (
                      <div className="markdown-response">
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                          components={{
                            a: ({ children, ...props }) => (
                              <a {...props} target="_blank" rel="noreferrer">
                                {children} <ExternalLink size={12} />
                              </a>
                            ),
                            table: ({ children }) => (
                              <div className="markdown-table-wrap">
                                <table>{children}</table>
                              </div>
                            ),
                          }}
                        >
                          {typeof message.content === "string"
                            ? message.content
                            : JSON.stringify(message.content, null, 2)}
                        </ReactMarkdown>
                      </div>
                    ) : (
                      message.content
                    )}
                  </div>

                  {message.metrics && (
                    <div className="message-metrics redesigned-metrics">
                      <span><Clock size={13} /> {Number(message.metrics.latency_seconds || 0).toFixed(2)}s</span>
                      <span><Wrench size={13} /> {message.metrics.mcp_tool_calls ?? 0} tool calls</span>
                      <span><Coins size={13} /> {message.metrics.total_tokens ?? 0} tokens</span>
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
                    Analyzing your GitHub request...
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
            className="chat-input-area redesigned-input"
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
                {loading ? <LoaderCircle size={17} className="spin-icon" /> : <Send size={17} />}
                Send
              </button>
            </div>
          </form>
        </section>

        <aside className="assistant-settings">
          <div className="settings-card">
            <div className="settings-heading">
              <GitBranch size={19} /><h3>MCP Configuration</h3>
            </div>
            <p className="settings-description">
              Choose how the AI agent accesses GitHub operations.
            </p>

            <button
              className={`mode-option ${mode === "traditional" ? "selected" : ""}`}
              onClick={() => setMode("traditional")}
              disabled={loading}
            >
              <div className="mode-option-icon traditional-icon"><Wrench size={19} /></div>
              <div><strong>Traditional MCP</strong><small>Individual predefined tools</small></div>
              <span className="mode-radio">{mode === "traditional" && <span />}</span>
            </button>

            <button
              className={`mode-option ${mode === "code_mode" ? "selected" : ""}`}
              onClick={() => setMode("code_mode")}
              disabled={loading}
            >
              <div className="mode-option-icon code-icon"><Zap size={19} /></div>
              <div><strong>Code Mode</strong><small>Discover and execute operations</small></div>
              <span className="mode-radio">{mode === "code_mode" && <span />}</span>
            </button>

            <div className="selected-mode-info">
              <span>ACTIVE EXECUTION MODE</span>
              <strong>{mode === "traditional" ? "Traditional MCP" : "Code Mode"}</strong>
            </div>
          </div>

          <div className="security-card redesigned-security">
            <div className="security-icon"><ShieldCheck size={19} /></div>
            <h3>Safety controls enabled</h3>
            <p>
              Operations are restricted to predefined tools.
              Write operations require explicit confirmation.
            </p>
          </div>

          <div className="provider-card">
            <Sparkles size={17} />
            <div><strong>AI Provider</strong><p>OpenRouter · Configured model</p></div>
          </div>
        </aside>
      </div>
    </div>
  );
}
