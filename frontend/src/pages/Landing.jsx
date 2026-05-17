import React from "react";
import { Link } from "react-router-dom";

function Landing() {
  return (
    <div className="landing">
      <h1>
        Capture. Inspect. <span>Replay.</span>
      </h1>
      <p className="subtitle">
        A real-time webhook inspection tool for developers. Get a unique URL,
        point any webhook at it, and watch every request appear on your
        dashboard instantly.
      </p>

      <div style={{ display: "flex", gap: "12px" }}>
        <Link to="/signup" className="btn btn-primary">
          Get Started — Free
        </Link>
        <Link to="/login" className="btn">
          Login
        </Link>
      </div>

      <div className="landing-features">
        <div className="card feature-card">
          <div className="feature-icon">⚡</div>
          <h3>Real-time Streaming</h3>
          <p>
            Watch webhooks arrive instantly via Server-Sent Events. No
            refreshing, no polling.
          </p>
        </div>

        <div className="card feature-card">
          <div className="feature-icon">🔄</div>
          <h3>Replay Requests</h3>
          <p>
            Re-send any captured webhook to a URL of your choice. Fix your
            handler, then replay to test.
          </p>
        </div>

        <div className="card feature-card">
          <div className="feature-icon">🔍</div>
          <h3>Inspect & Diff</h3>
          <p>
            Drill into headers, body, and query params. Compare two requests
            side-by-side.
          </p>
        </div>

        <div className="card feature-card">
          <div className="feature-icon">🎯</div>
          <h3>Filter & Search</h3>
          <p>
            Filter by HTTP method, content type, or search inside JSONB
            payloads with PostgreSQL.
          </p>
        </div>
      </div>
    </div>
  );
}

export default Landing;
