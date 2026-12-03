
import { useLocation, NavLink, Navigate, Routes, Route } from "react-router-dom";
import {
  LayoutDashboard,
  Bot,
  GitCompareArrows,
  ChartNoAxesCombined,
  History,
  GitBranch,
  PanelTop,
} from "lucide-react";
import "./App.css";
import Dashboard from "./pages/Dashboard";
import Assistant from "./pages/Assistant";
import Comparison from "./pages/Comparison";
import Benchmark from "./pages/Benchmark";
import ActivityHistory from "./pages/ActivityHistory";

const navItems = [
  { name: "Dashboard", path: "/", icon: LayoutDashboard },
  { name: "AI Assistant", path: "/assistant", icon: Bot },
  { name: "MCP Comparison", path: "/comparison", icon: GitCompareArrows },
  { name: "Benchmark", path: "/benchmark", icon: ChartNoAxesCombined },
  { name: "Activity History", path: "/activity", icon: History },
];

function PagePlaceholder({ title, description }) {
  return (
    <div className="page-content">
      <div className="page-heading">
        <div>
          <p className="eyebrow">GITHUB MCP ASSISTANT</p>
          <h1>{title}</h1>
          <p className="page-description">{description}</p>
        </div>
      </div>

      <div className="placeholder-card">
        <div className="placeholder-icon">
          <PanelTop size={26} />
        </div>
        <h2>{title}</h2>
        <p>This page is being built. Its features will appear here.</p>
      </div>
    </div>
  );
}

export default function App() {
  const location = useLocation();
  const activePage =
    navItems.find((item) => item.path === location.pathname) || navItems[0];

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <GitBranch size={23} />
          </div>
          <div>
            <h2>GitHub Assistant</h2>
            <span>MCP PLATFORM</span>
          </div>
        </div>

        <div className="nav-section-label">WORKSPACE</div>

        <nav className="navigation">
          {navItems.map((item) => {
            const Icon = item.icon;

            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === "/"}
                className={({ isActive }) =>
                  `nav-link ${isActive ? "active" : ""}`
                }
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="connection-indicator">
            <span className="status-dot"></span>
            <span>API connection</span>
            <span className="online-label">Online</span>
          </div>
          <p>GitHub MCP Assistant</p>
          <small>Version 1.0.0</small>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> <strong>{activePage.name}</strong>
          </div>
          <div className="topbar-right">
            <span className="environment-label">LOCAL ENVIRONMENT</span>
            <div className="avatar">A</div>
          </div>
        </header>

        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/assistant" element={<Assistant />} />
          <Route path="/comparison" element={<Comparison />} />
          <Route path="/benchmark" element={<Benchmark />} />
          <Route path="/activity" element={<ActivityHistory />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
}
