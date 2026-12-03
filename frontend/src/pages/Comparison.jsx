
import {
  Wrench,
  Zap,
  Search,
  ShieldCheck,
  Code2,
  ArrowDown,
  CheckCircle2,
  XCircle,
  GitBranch,
  Lock,
  Layers,
} from "lucide-react";

const comparisons = [
  ["Architecture", "Individual MCP tools", "Search + Execute"],
  ["Tool discovery", "Tools exposed directly", "Operations discovered using search()"],
  ["Execution", "Direct tool invocation", "Validated operation dispatch"],
  ["Number of MCP tools", "7 read-only tools", "2 tools: search and execute"],
  ["Operation registry", "Not required", "Allowlisted registry"],
  ["Argument validation", "Tool input schemas", "Strict custom validation"],
  ["Permissions", "Tool-level access", "Operation-level permissions"],
  ["Write protection", "Not exposed in current server", "Requires explicit confirmation"],
  ["Arbitrary code execution", "Not supported", "Not supported"],
];

function ArchitectureCard({
  title,
  subtitle,
  icon: Icon,
  type,
  steps,
  description,
}) {
  return (
    <section className={`architecture-card ${type}`}>
      <div className="architecture-header">
        <div className="architecture-icon">
          <Icon size={24} />
        </div>
        <div>
          <h2>{title}</h2>
          <p>{subtitle}</p>
        </div>
      </div>

      <p className="architecture-description">{description}</p>

      <div className="architecture-flow">
        {steps.map((step, index) => (
          <div className="architecture-step-wrapper" key={step.title}>
            <div className="architecture-step">
              <span className="step-number">{index + 1}</span>
              <div>
                <strong>{step.title}</strong>
                <small>{step.detail}</small>
              </div>
            </div>

            {index !== steps.length - 1 && (
              <div className="flow-arrow">
                <ArrowDown size={17} />
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="architecture-footer">
        <CheckCircle2 size={15} />
        {type === "traditional"
          ? "Seven predefined read-only MCP tools"
          : "Two MCP tools with controlled operation execution"}
      </div>
    </section>
  );
}

export default function Comparison() {
  return (
    <div className="page-content">
      <div className="page-heading">
        <div>
          <p className="eyebrow">ARCHITECTURE ANALYSIS</p>
          <h1>MCP Comparison</h1>
          <p className="page-description">
            Explore the architecture, execution flow, and security
            differences between both MCP approaches.
          </p>
        </div>
      </div>

      <div className="comparison-intro">
        <div className="intro-icon"><GitBranch size={24} /></div>
        <div>
          <h2>One GitHub API. Two MCP approaches.</h2>
          <p>
            This project compares traditional individual MCP tools
            with a Code Mode-style architecture using operation
            discovery, validation, and controlled execution.
          </p>
        </div>
      </div>

      <div className="architecture-grid">
        <ArchitectureCard
          title="Traditional MCP"
          subtitle="Individual tool-based architecture"
          icon={Wrench}
          type="traditional"
          description="The AI agent selects and invokes predefined GitHub tools directly through the MCP server."
          steps={[
            { title: "User Request", detail: "Natural-language GitHub question" },
            { title: "AI Agent", detail: "Selects an available MCP tool" },
            { title: "Traditional MCP Server", detail: "Exposes individual tools" },
            { title: "GitHub API", detail: "Performs the requested operation" },
            { title: "Response", detail: "Result returned to the AI agent" },
          ]}
        />

        <ArchitectureCard
          title="Code Mode"
          subtitle="Discovery and execution architecture"
          icon={Zap}
          type="codemode"
          description="The AI agent discovers an allowed operation, submits its arguments, and the server validates and dispatches it."
          steps={[
            { title: "User Request", detail: "Natural-language GitHub question" },
            { title: "AI Agent", detail: "Understands the required operation" },
            { title: "Search", detail: "Discovers operations from the registry" },
            { title: "Execute", detail: "Validates and checks permissions" },
            { title: "GitHub API", detail: "Fixed dispatch to an allowed method" },
            { title: "Response", detail: "Result returned to the AI agent" },
          ]}
        />
      </div>

      <div className="section-title-row">
        <div>
          <p className="eyebrow">FEATURE ANALYSIS</p>
          <h2>Technical Comparison</h2>
        </div>
        <span className="count-badge">9 parameters</span>
      </div>

      <section className="comparison-table-card">
        <div className="comparison-table-wrap">
          <table className="comparison-table">
            <thead>
              <tr>
                <th>Feature</th>
                <th>Traditional MCP</th>
                <th>Code Mode</th>
              </tr>
            </thead>
            <tbody>
              {comparisons.map((row) => (
                <tr key={row[0]}>
                  <td>{row[0]}</td>
                  <td>{row[1]}</td>
                  <td>{row[2]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <div className="section-title-row">
        <div>
          <p className="eyebrow">SECURITY & CONTROL</p>
          <h2>Execution Safety</h2>
        </div>
      </div>

      <div className="security-grid">
        <div className="comparison-info-card">
          <div className="info-icon purple-info"><ShieldCheck size={21} /></div>
          <h3>Allowlisted Operations</h3>
          <p>
            Code Mode only dispatches operations defined in its
            predefined registry. Unknown operations are rejected.
          </p>
        </div>

        <div className="comparison-info-card">
          <div className="info-icon blue-info"><Lock size={21} /></div>
          <h3>Explicit Write Confirmation</h3>
          <p>
            Issue creation requires trusted user confirmation.
            The model cannot approve its own write operation.
          </p>
        </div>

        <div className="comparison-info-card">
          <div className="info-icon green-info"><Code2 size={21} /></div>
          <h3>No Arbitrary Code Execution</h3>
          <p>
            Code Mode uses fixed operation dispatch. It does not
            execute arbitrary Python or shell commands.
          </p>
        </div>
      </div>

      <div className="comparison-note">
        <Layers size={19} />
        <div>
          <strong>Benchmarking is a separate evaluation.</strong>
          <p>
            Fewer exposed MCP tools do not automatically mean lower
            latency or token usage. Actual performance must be
            measured using successful, comparable test runs.
          </p>
        </div>
      </div>
    </div>
  );
}
