
import { useEffect, useState } from "react";
import axios from "axios";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import {
  RefreshCw,
  Activity,
  CheckCircle2,
  Clock,
  Coins,
  Wrench,
  AlertCircle,
  AlertTriangle,
} from "lucide-react";

const API = "http://127.0.0.1:8000";

const formatNumber = (value) =>
  Number(value || 0).toLocaleString("en-IN", {
    maximumFractionDigits: 2,
  });

function MetricCard({ icon: Icon, label, value, subtitle, color }) {
  return (
    <div className="benchmark-metric">
      <div className={`benchmark-metric-icon ${color}`}>
        <Icon size={21} />
      </div>
      <div>
        <p>{label}</p>
        <h2>{value}</h2>
        <small>{subtitle}</small>
      </div>
    </div>
  );
}

function ChartCard({ title, description, children }) {
  return (
    <section className="benchmark-chart-card">
      <div className="benchmark-chart-heading">
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
      {children}
    </section>
  );
}

export default function Benchmark() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadBenchmark = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await axios.get(`${API}/api/benchmark`);
      setData(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to retrieve benchmark results."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBenchmark();
  }, []);

  if (loading) {
    return (
      <div className="page-content">
        <p>Loading benchmark results...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="page-content">
        <h1>Benchmark</h1>
        <div className="benchmark-error">
          <AlertCircle size={20} />
          <p>{error}</p>
          <button onClick={loadBenchmark}>Try again</button>
        </div>
      </div>
    );
  }

  const results = data?.results || [];
  const summary = data?.summary || {};

  const traditional = summary.traditional || {};
  const codeMode = summary.code_mode || {};

  const totalRuns = data?.count || 0;

  const successfulRuns =
    (traditional.successful_runs || 0) +
    (codeMode.successful_runs || 0);

  const evaluatedRuns =
    (traditional.evaluated_runs || 0) +
    (codeMode.evaluated_runs || 0);

  const providerErrors =
    (traditional.provider_errors || 0) +
    (codeMode.provider_errors || 0);

  const executionErrors =
    (traditional.execution_errors || 0) +
    (codeMode.execution_errors || 0);

  const evaluatedSuccessRate = evaluatedRuns
    ? (successfulRuns / evaluatedRuns) * 100
    : null;

  const successfulResults = results.filter(
    (item) => item.status === "success"
  );

  const overallLatency = successfulResults.length
    ? successfulResults.reduce(
        (total, item) =>
          total + Number(item.latency_seconds || 0),
        0
      ) / successfulResults.length
    : 0;

  const overallTokens = successfulResults.length
    ? successfulResults.reduce(
        (total, item) =>
          total + Number(item.total_tokens || 0),
        0
      ) / successfulResults.length
    : 0;

  // Do not plot Code Mode as zero performance when it
  // has no evaluated runs.
  const chartData = [
    {
      metric: "Latency (sec)",
      traditional: Number(traditional.average_latency || 0),
      codeMode:
        codeMode.evaluated_runs > 0
          ? Number(codeMode.average_latency || 0)
          : null,
    },
    {
      metric: "Tokens",
      traditional: Number(traditional.average_tokens || 0),
      codeMode:
        codeMode.evaluated_runs > 0
          ? Number(codeMode.average_tokens || 0)
          : null,
    },
  ];

  const outcomeData = [
    {
      mode: "Traditional MCP",
      successful: traditional.successful_runs || 0,
      executionErrors: traditional.execution_errors || 0,
      providerErrors: traditional.provider_errors || 0,
    },
    {
      mode: "Code Mode",
      successful: codeMode.successful_runs || 0,
      executionErrors: codeMode.execution_errors || 0,
      providerErrors: codeMode.provider_errors || 0,
    },
  ];

  const maxToolCalls = Math.max(
    Number(traditional.total_tool_calls || 0),
    Number(codeMode.total_tool_calls || 0),
    1
  );

  const modeLabel = (mode) => {
    const normalized = mode?.trim().toLowerCase();

    if (
      normalized === "traditional" ||
      normalized === "traditional mcp" ||
      normalized === "traditional_mcp"
    ) {
      return "Traditional MCP";
    }

    return "Code Mode";
  };

  const statusLabel = (result) => {
    if (result.status === "provider_error") {
      return "Provider Error";
    }

    if (result.status === "api_error") {
      return "Provider Error";
    }

    if (result.status === "execution_error") {
      return "Execution Error";
    }

    if (result.status === "success" || result.success) {
      return "Success";
    }

    return "Failed";
  };

  const statusClass = (result) => {
    if (result.status === "success" || result.success) {
      return "status-success";
    }

    if (
      result.status === "provider_error" ||
      result.status === "api_error"
    ) {
      return "status-api-error";
    }

    return "status-failed";
  };

  if (results.length === 0) {
    return (
      <div className="page-content benchmark-page">
        <div className="page-heading">
          <div>
            <p className="eyebrow">PERFORMANCE ANALYTICS</p>
            <h1>Benchmark Dashboard</h1>
          </div>

          <button className="refresh-button" onClick={loadBenchmark}>
            <RefreshCw size={15} />
            Refresh results
          </button>
        </div>

        <div className="benchmark-empty">
          <Activity size={30} />
          <h2>No benchmark results yet</h2>
          <p>
            Run your benchmark script to generate results.
            They will automatically appear here.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="page-content benchmark-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">PERFORMANCE ANALYTICS</p>
          <h1>Benchmark Dashboard</h1>
          <p className="page-description">
            Compare execution performance between Traditional MCP
            and Code Mode.
          </p>
        </div>

        <button className="refresh-button" onClick={loadBenchmark}>
          <RefreshCw size={15} />
          Refresh results
        </button>
      </div>

      {/* Summary metrics */}
      <div className="benchmark-summary-grid">
        <MetricCard
          icon={Activity}
          label="Total Runs"
          value={totalRuns}
          subtitle="Recorded benchmark attempts"
          color="purple"
        />

        <MetricCard
          icon={CheckCircle2}
          label="Evaluated Success Rate"
          value={
            evaluatedSuccessRate !== null
              ? `${formatNumber(evaluatedSuccessRate)}%`
              : "N/A"
          }
          subtitle={`${evaluatedRuns} of ${totalRuns} runs evaluated`}
          color="green"
        />

        <MetricCard
          icon={AlertTriangle}
          label="Provider Errors"
          value={providerErrors}
          subtitle="Runs blocked by provider issues"
          color="orange"
        />

        <MetricCard
          icon={Clock}
          label="Average Latency"
          value={`${formatNumber(overallLatency)}s`}
          subtitle="Successful runs only"
          color="blue"
        />

        <MetricCard
          icon={Coins}
          label="Average Tokens"
          value={formatNumber(overallTokens)}
          subtitle="Successful runs only"
          color="orange"
        />
      </div>

      {/* Performance comparison */}
      <div className="benchmark-section-heading">
        <div>
          <p className="eyebrow">PERFORMANCE COMPARISON</p>
          <h2>Execution Metrics</h2>
        </div>
      </div>

      <div className="benchmark-charts-grid">
        <ChartCard
          title="Average Latency"
          description="Average execution time per successful run"
        >
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={[chartData[0]]}>
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />
              <XAxis dataKey="metric" />
              <YAxis />
              <Tooltip />
              <Legend />

              <Bar
                dataKey="traditional"
                name="Traditional MCP"
                fill="#4389dc"
                radius={[5, 5, 0, 0]}
              />

              <Bar
                dataKey="codeMode"
                name="Code Mode"
                fill="#7565dc"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>

          {codeMode.evaluated_runs === 0 && (
            <p className="benchmark-chart-note">
              Code Mode latency is unavailable because no runs
              were evaluated.
            </p>
          )}
        </ChartCard>

        <ChartCard
          title="Average Token Usage"
          description="Average total tokens per successful run"
        >
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={[chartData[1]]}>
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />
              <XAxis dataKey="metric" />
              <YAxis />
              <Tooltip />
              <Legend />

              <Bar
                dataKey="traditional"
                name="Traditional MCP"
                fill="#4389dc"
                radius={[5, 5, 0, 0]}
              />

              <Bar
                dataKey="codeMode"
                name="Code Mode"
                fill="#7565dc"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>

          {codeMode.evaluated_runs === 0 && (
            <p className="benchmark-chart-note">
              Code Mode token usage is unavailable because no
              runs were evaluated.
            </p>
          )}
        </ChartCard>

        <ChartCard
          title="Run Outcome Comparison"
          description="Successful runs, execution errors and provider errors"
        >
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={outcomeData}>
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />
              <XAxis dataKey="mode" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Legend />

              <Bar
                dataKey="successful"
                name="Successful"
                stackId="outcome"
                fill="#20a777"
              />

              <Bar
                dataKey="executionErrors"
                name="Execution Errors"
                stackId="outcome"
                fill="#e58b86"
              />

              <Bar
                dataKey="providerErrors"
                name="Provider Errors"
                stackId="outcome"
                fill="#e5a13a"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Tool calls */}
        <section className="benchmark-chart-card">
          <div className="benchmark-chart-heading">
            <h2>MCP Tool Calls</h2>
            <p>Total tool calls recorded for each approach</p>
          </div>

          <div className="tool-call-comparison">
            <div className="tool-call-item">
              <div className="tool-call-top">
                <span>Traditional MCP</span>
                <strong>
                  {traditional.total_tool_calls || 0}
                </strong>
              </div>

              <div className="tool-call-track">
                <div
                  className="tool-call-fill traditional-fill"
                  style={{
                    width: `${
                      (Number(traditional.total_tool_calls || 0) /
                        maxToolCalls) *
                      100
                    }%`,
                  }}
                />
              </div>
            </div>

            <div className="tool-call-item">
              <div className="tool-call-top">
                <span>Code Mode</span>
                <strong>
                  {codeMode.total_tool_calls || 0}
                </strong>
              </div>

              <div className="tool-call-track">
                <div
                  className="tool-call-fill code-fill"
                  style={{
                    width: `${
                      (Number(codeMode.total_tool_calls || 0) /
                        maxToolCalls) *
                      100
                    }%`,
                  }}
                />
              </div>
            </div>
          </div>

          <div className="tool-call-note">
            <Wrench size={15} />
            Tool calls recorded during benchmark execution.
            Provider errors may prevent tool calls from starting.
          </div>
        </section>
      </div>

      {/* Detailed results */}
      <div className="benchmark-section-heading">
        <div>
          <p className="eyebrow">RUN HISTORY</p>
          <h2>Detailed Benchmark Results</h2>
        </div>

        <span className="count-badge">
          {results.length} records
        </span>
      </div>

      <section className="benchmark-table-card">
        <div className="benchmark-table-wrap">
          <table className="benchmark-table">
            <thead>
              <tr>
                <th>Mode</th>
                <th>Task</th>
                <th>Run</th>
                <th>Status</th>
                <th>Latency</th>
                <th>Tool Calls</th>
                <th>Total Tokens</th>
              </tr>
            </thead>

            <tbody>
              {results.map((result, index) => (
                <tr
                  key={`${result.mode}-${result.task}-${result.repetition}-${index}`}
                >
                  <td>{modeLabel(result.mode)}</td>
                  <td>{result.task}</td>
                  <td>{result.repetition}</td>

                  <td>
                    <span
                      className={`benchmark-status ${statusClass(result)}`}
                      title={result.error_message || ""}
                    >
                      {statusLabel(result) === "Success" ? (
                        <CheckCircle2 size={12} />
                      ) : (
                        <AlertCircle size={12} />
                      )}

                      {statusLabel(result)}
                    </span>
                  </td>

                  <td>
                    {result.status === "provider_error"
                      ? "N/A"
                      : `${formatNumber(result.latency_seconds)}s`}
                  </td>

                  <td>{formatNumber(result.mcp_tool_calls)}</td>

                  <td>{formatNumber(result.total_tokens)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Interpretation notice */}
      <div className="benchmark-disclaimer">
        <AlertCircle size={17} />

        <div>
          <strong>How to interpret these results</strong>

          <p>
            Success rate is calculated using evaluated runs only.
            Provider errors are excluded because they prevent
            execution from being evaluated.
          </p>

          <p>
            Latency and token averages use successful runs only.
            Provider errors, such as API quota limits, are reported
            separately and must not be interpreted as MCP
            execution failures.
          </p>

          <p>
            Current dataset: {successfulRuns} successful runs,
            {` ${executionErrors} execution errors and `}
            {providerErrors} provider errors across {totalRuns} attempts.
          </p>
        </div>
      </div>
    </div>
  );
}
