
import { useState } from "react";
import {
  ArrowUpRight,
  Search,
  ShieldCheck,
  AlertTriangle,
  CircleHelp,
  LoaderCircle,
} from "lucide-react";
import "./index.css";

const API_URL = import.meta.env.VITE_API_BASE_URL;

function getRiskIcon(level) {
  if (level === "high_risk") return <AlertTriangle size={19} />;
  if (level === "suspicious") return <AlertTriangle size={19} />;
  return <CircleHelp size={19} />;
}

function App() {
  const [url, setUrl] = useState("");
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function investigate(event) {
    event.preventDefault();

    if (!url.trim()) return;

    setLoading(true);
    setError("");
    setReport(null);

    try {
      const response = await fetch(
        `${API_URL}/investigations/`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ url: url.trim() }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Unable to investigate this link. Please try again."
        );
      }

      setReport(data);
    } catch (err) {
      setError(
        err.message || "Could not connect to the investigation server."
      );
    } finally {
      setLoading(false);
    }
  }

  const verdict = report?.quick_verdict;
  const details = report?.detailed_report;

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="/">
          <span className="brand-mark">
            <ShieldCheck size={21} strokeWidth={1.8} />
          </span>
          <span>scamradar</span>
        </a>

        <div className="topbar-right">
          <span className="system-status">
            <span className="status-dot" />
            Intelligence system
          </span>
          <span className="version-label">BETA</span>
        </div>
      </header>

      <main className="main-content">
        <section className="intro-section">
          <p className="eyebrow">LINK INTELLIGENCE PLATFORM</p>
          <h1>
            Before you trust
            <br />
            a link, <span>investigate it.</span>
          </h1>
          <p className="intro-description">
            Examine suspicious links through multiple intelligence sources.
            Understand the evidence before you decide what to do.
          </p>

          <form className="search-form" onSubmit={investigate}>
            <Search size={19} className="search-icon" />
            <input
              type="text"
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              placeholder="Paste a link to investigate..."
              aria-label="URL to investigate"
              disabled={loading}
            />
            <button type="submit" disabled={loading || !url.trim()}>
              {loading ? (
                <>
                  <LoaderCircle className="spin" size={17} />
                  Investigating
                </>
              ) : (
                <>
                  Investigate
                  <ArrowUpRight size={17} />
                </>
              )}
            </button>
          </form>

          <p className="privacy-note">
            <ShieldCheck size={14} />
            Links are analyzed using external intelligence sources.
          </p>

          {error && (
            <div className="error-message" role="alert">
              {error}
            </div>
          )}
        </section>

        {!report && !loading && (
          <section className="empty-state">
            <div className="empty-line" />
            <p>YOUR INVESTIGATION STARTS HERE</p>
            <span>
              Submit a link to receive an evidence-based investigation report.
            </span>
          </section>
        )}

        {loading && (
          <section className="loading-state">
            <LoaderCircle className="spin" size={23} />
            <p>Examining the link</p>
            <span>Collecting and analyzing available evidence...</span>
          </section>
        )}

        {report && verdict && details && (
          <section className="report-section">
            <div className="report-heading">
              <div>
                <p className="eyebrow">INVESTIGATION REPORT</p>
                <h2>Analysis results</h2>
              </div>
              <span className="report-id">
                REPORT #{String(report.id).padStart(4, "0")}
              </span>
            </div>

            <div className={`verdict-panel ${verdict.risk_level}`}>
              <div className="verdict-topline">
                <span className="verdict-icon">
                  {getRiskIcon(verdict.risk_level)}
                </span>
                <span className="verdict-label">
                  {verdict.display_status}
                </span>
                <span className="domain-label">{report.domain}</span>
              </div>

              <h3>{verdict.headline}</h3>
              <p>{verdict.recommended_action}</p>
            </div>

            <div className="metrics-row">
              <div className="metric">
                <strong>
                  {String(verdict.metrics.sources_checked).padStart(2, "0")}
                  <span> / {String(verdict.metrics.total_sources).padStart(2, "0")}</span>
                </strong>
                <small>Sources checked</small>
              </div>
              <div className="metric">
                <strong>
                  {String(verdict.metrics.evidence_items).padStart(2, "0")}
                </strong>
                <small>Evidence items</small>
              </div>
              <div className="metric">
                <strong>
                  {String(verdict.metrics.strong_indicators).padStart(2, "0")}
                </strong>
                <small>Strong indicators</small>
              </div>
            </div>

            <div className="report-block">
              <div className="section-heading">
                <h3>Source analysis</h3>
                <span>{details.source_findings.length} sources</span>
              </div>

              <div className="source-list">
                {details.source_findings.map((source, index) => (
                  <div className="source-item" key={source.source}>
                    <span className="source-number">
                      {String(index + 1).padStart(2, "0")}
                    </span>
                    <div className="source-content">
                      <div className="source-title-row">
                        <h4>{source.source}</h4>
                        <span className={`source-status ${source.status}`}>
                          {source.status.replace("_", " ")}
                        </span>
                      </div>
                      <strong>{source.title}</strong>
                      <p>{source.explanation}</p>
                    </div>
                    <span className="source-count">
                      {source.evidence_count}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <div className="report-block summary-block">
              <p className="eyebrow">ASSESSMENT</p>
              <h3>What the evidence tells us</h3>
              <p className="summary-text">{details.overall_summary}</p>

              {details.important_observations.length > 0 && (
                <div className="detail-subsection">
                  <h4>Important observations</h4>
                  <ul>
                    {details.important_observations.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="detail-subsection">
                <h4>Recommended actions</h4>
                <ul>
                  {details.recommended_actions.map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>
              </div>

              {details.limitations.length > 0 && (
                <div className="limitations">
                  <h4>Limitations</h4>
                  <ul>
                    {details.limitations.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <button
              className="new-investigation"
              onClick={() => {
                setReport(null);
                setUrl("");
                setError("");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              Start a new investigation
              <ArrowUpRight size={16} />
            </button>
          </section>
        )}
      </main>

      <footer className="footer">
        <span>SCAMRADAR</span>
        <span>Evidence-based link intelligence</span>
        <span>© 2026</span>
      </footer>
    </div>
  );
}

export default App;
