
import { useEffect, useState } from "react";
import axios from "axios";
import {
  RefreshCw,
  History,
  Clock,
  MessageSquare,
  ChevronDown,
  ChevronUp,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";

const API = "http://127.0.0.1:8000";

function formatDate(value) {
  if (!value) return "Unknown date";

  return new Date(value).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export default function ActivityHistory() {
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [expanded, setExpanded] = useState(null);
  const [filter, setFilter] = useState("all");

  const loadActivities = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await axios.get(`${API}/api/activity`);
      setActivities(response.data.activities || []);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to retrieve activity history."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadActivities();
  }, []);

  const filteredActivities = activities.filter((item) => {
    if (filter === "all") return true;
    return item.mode === filter;
  });

  const toggleExpanded = (index) => {
    setExpanded(expanded === index ? null : index);
  };

  return (
    <div className="page-content activity-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">INTERACTION RECORDS</p>
          <h1>Activity History</h1>
          <p className="page-description">
            Review your previous GitHub assistant interactions and execution details.
          </p>
        </div>

        <button className="refresh-button" onClick={loadActivities}>
          <RefreshCw size={15} />
          Refresh
        </button>
      </div>

      <div className="activity-overview">
        <div className="activity-overview-icon">
          <History size={23} />
        </div>
        <div>
          <p>Total recorded activities</p>
          <h2>{activities.length}</h2>
          <small>Recent assistant interactions</small>
        </div>
      </div>

      <div className="activity-toolbar">
        <div>
          <h2>Recent Activities</h2>
          <p>View prompts, responses and execution metrics.</p>
        </div>

        <select
          value={filter}
          onChange={(event) => setFilter(event.target.value)}
          className="activity-filter"
        >
          <option value="all">All modes</option>
          <option value="traditional">Traditional MCP</option>
          <option value="code_mode">Code Mode</option>
        </select>
      </div>

      {loading ? (
        <div className="activity-empty">Loading activity history...</div>
      ) : error ? (
        <div className="activity-error">
          <AlertCircle size={20} />
          <span>{error}</span>
          <button onClick={loadActivities}>Try again</button>
        </div>
      ) : filteredActivities.length === 0 ? (
        <div className="activity-empty">
          <MessageSquare size={30} />
          <h3>No activities found</h3>
          <p>Your assistant interactions will appear here.</p>
        </div>
      ) : (
        <div className="activity-list">
          {filteredActivities.map((item, index) => {
            const metrics = item.metrics || {};
            const isExpanded = expanded === index;
            const isFailed = item.status === "failed";

            return (
              <section
                className="activity-card"
                key={`${item.timestamp}-${index}`}
              >
                <div className="activity-card-main">
                  <div className="activity-icon">
                    <MessageSquare size={19} />
                  </div>

                  <div className="activity-content">
                    <div className="activity-card-top">
                      <span
                        className={`activity-mode ${
                          item.mode === "code_mode"
                            ? "code-mode"
                            : "traditional-mode"
                        }`}
                      >
                        {item.mode === "code_mode"
                          ? "Code Mode"
                          : "Traditional MCP"}
                      </span>

                      <span className="activity-time">
                        <Clock size={12} />
                        {formatDate(item.timestamp)}
                      </span>
                    </div>

                    <h3>{item.prompt}</h3>

                    <div className="activity-card-bottom">
                      <span
                        className={`activity-status ${
                          isFailed ? "status-failed" : "status-success"
                        }`}
                      >
                        {isFailed ? (
                          <AlertCircle size={13} />
                        ) : (
                          <CheckCircle2 size={13} />
                        )}
                        {isFailed ? "Failed" : "Success"}
                      </span>

                      <span>
                        {metrics.mcp_tool_calls ?? 0} tool calls
                      </span>

                      <span>
                        {metrics.latency_seconds
                          ? `${Number(metrics.latency_seconds).toFixed(2)}s`
                          : "Latency unavailable"}
                      </span>

                      <button
                        className="activity-expand"
                        onClick={() => toggleExpanded(index)}
                      >
                        {isExpanded ? "Hide details" : "View details"}
                        {isExpanded ? (
                          <ChevronUp size={14} />
                        ) : (
                          <ChevronDown size={14} />
                        )}
                      </button>
                    </div>
                  </div>
                </div>

                {isExpanded && (
                  <div className="activity-details">
                    <h4>Execution Status</h4>
                    <p className={isFailed ? "status-failed" : "status-success"}>
                      {isFailed ? "Request failed" : "Request completed successfully"}
                    </p>

                    {isFailed && item.error_message && (
                      <>
                        <h4>Error Details</h4>
                        <div className="activity-error-message">
                          {item.error_message}
                        </div>
                      </>
                    )}

                    <h4>Assistant Response</h4>
                    <div className="activity-response">
                      {typeof item.response === "string"
                        ? item.response
                        : item.response
                          ? JSON.stringify(item.response, null, 2)
                          : "No assistant response was recorded."}
                    </div>

                    <h4>Execution Metrics</h4>

                    <div className="activity-metrics-grid">
                      <div>
                        <small>Latency</small>
                        <strong>
                          {Number(metrics.latency_seconds || 0).toFixed(2)}s
                        </strong>
                      </div>

                      <div>
                        <small>MCP Tool Calls</small>
                        <strong>{metrics.mcp_tool_calls ?? 0}</strong>
                      </div>

                      <div>
                        <small>Successful Tools</small>
                        <strong>{metrics.tool_successes ?? 0}</strong>
                      </div>

                      <div>
                        <small>Tool Errors</small>
                        <strong>{metrics.tool_errors ?? 0}</strong>
                      </div>

                      <div>
                        <small>LLM Rounds</small>
                        <strong>{metrics.llm_rounds ?? 0}</strong>
                      </div>

                      <div>
                        <small>Total Tokens</small>
                        <strong>{metrics.total_tokens ?? 0}</strong>
                      </div>
                    </div>
                  </div>
                )}
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
