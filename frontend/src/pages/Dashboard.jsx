
import { useEffect, useState } from "react";
import axios from "axios";
import {
  Star,
  GitFork,
  CircleDot,
  GitCommit,
  ExternalLink,
  RefreshCw,
  Code2,
} from "lucide-react";

const API = "http://127.0.0.1:8000";

function StatCard({ icon: Icon, label, value, color }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${color}`}>
        <Icon size={21} />
      </div>
      <div>
        <p>{label}</p>
        <h2>{value ?? 0}</h2>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDashboard = async () => {
    try {
      setLoading(true);
      setError("");
      const response = await axios.get(`${API}/api/dashboard`);
      setData(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load GitHub dashboard."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  if (loading) {
    return <div className="page-content"><p>Loading GitHub dashboard...</p></div>;
  }

  if (error) {
    return (
      <div className="page-content">
        <h1>Dashboard</h1>
        <div className="error-card">
          <p>{error}</p>
          <button onClick={loadDashboard}>Try again</button>
        </div>
      </div>
    );
  }

  const repo = data.repository;

  return (
    <div className="page-content">
      <div className="page-heading">
        <div>
          <p className="eyebrow">GITHUB MCP ASSISTANT</p>
          <h1>Dashboard</h1>
          <p className="page-description">
            Monitor your GitHub repository and development activity.
          </p>
        </div>

        <button className="refresh-button" onClick={loadDashboard}>
          <RefreshCw size={15} />
          Refresh
        </button>
      </div>

      <section className="repository-card">
        <div className="repo-title-row">
          <div className="repo-icon"><Code2 size={23} /></div>
          <div>
            <span className="repo-label">CONNECTED REPOSITORY</span>
            <h2>{repo.name}</h2>
          </div>
          <a href={repo.url} target="_blank" rel="noreferrer" className="external-link">
            View on GitHub <ExternalLink size={14} />
          </a>
        </div>

        <p className="repo-description">
          {repo.description || "No repository description available."}
        </p>

        <div className="repo-language">
          <span className="language-dot"></span>
          {repo.language || "Unknown language"}
        </div>
      </section>

      <div className="stats-grid">
        <StatCard icon={Star} label="Stars" value={repo.stars} color="purple" />
        <StatCard icon={GitFork} label="Forks" value={repo.forks} color="blue" />
        <StatCard icon={CircleDot} label="Open Issues" value={repo.open_issues} color="orange" />
        <StatCard icon={GitCommit} label="Recent Commits" value={data.commit_count_returned} color="green" />
      </div>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Recent Commits</h2>
            <p>Latest changes in your repository</p>
          </div>
          <span className="count-badge">{data.recent_commits.length} commits</span>
        </div>

        {data.recent_commits.length === 0 ? (
          <p className="empty-state">No commits found.</p>
        ) : (
          <div className="commit-list">
            {data.recent_commits.map((commit) => (
              <div className="commit-item" key={commit.sha}>
                <div className="commit-icon"><GitCommit size={18} /></div>
                <div className="commit-details">
                  <h3>{commit.message}</h3>
                  <p>{commit.author} · <code>{commit.sha}</code></p>
                </div>
                <a href={commit.url} target="_blank" rel="noreferrer" aria-label="View commit">
                  <ExternalLink size={16} />
                </a>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
