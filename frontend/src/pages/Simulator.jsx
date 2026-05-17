/**
 * Simulator — Send test webhooks without needing Stripe, GitHub, etc.
 *
 * This page lets users:
 * 1. Pick one of their endpoints
 * 2. Choose an HTTP method
 * 3. Write a custom JSON payload
 * 4. Send it — and watch it appear on the dashboard
 *
 * WHY THIS EXISTS:
 * During development, you don't always have a real webhook source.
 * The simulator lets you test your setup end-to-end without
 * configuring Stripe or GitHub.
 */

import React, { useState, useEffect } from "react";
import api, { API_BASE_URL } from "../utils/api";
import axios from "axios";

function Simulator() {
  const [endpoints, setEndpoints] = useState([]);
  const [selectedSlug, setSelectedSlug] = useState("");
  const [method, setMethod] = useState("POST");
  const [body, setBody] = useState(
    JSON.stringify(
      {
        event: "payment.success",
        data: {
          id: "pay_123abc",
          amount: 4999,
          currency: "usd",
          customer: {
            email: "user@example.com",
            name: "Jane Doe",
          },
        },
        timestamp: new Date().toISOString(),
      },
      null,
      2
    )
  );
  const [headers, setHeaders] = useState(
    JSON.stringify(
      {
        "X-Webhook-Secret": "whsec_test123",
        "X-Event-Type": "payment.success",
      },
      null,
      2
    )
  );
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // Load endpoints
  useEffect(() => {
    api.get("/api/endpoints").then((res) => {
      setEndpoints(res.data);
      if (res.data.length > 0) {
        setSelectedSlug(res.data[0].slug);
      }
    });
  }, []);

  const handleSend = async () => {
    if (!selectedSlug) {
      setError("Select an endpoint first");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      // Parse the custom body and headers
      let parsedBody = {};
      let parsedHeaders = {};

      try {
        parsedBody = JSON.parse(body);
      } catch {
        setError("Invalid JSON in body");
        setLoading(false);
        return;
      }

      try {
        parsedHeaders = JSON.parse(headers);
      } catch {
        setError("Invalid JSON in headers");
        setLoading(false);
        return;
      }

      // Send the webhook to the catch-all endpoint
      // We use raw axios (not our api instance) because this
      // endpoint doesn't need JWT auth — it's the public webhook URL
      const url = `${API_BASE_URL}/hook/${selectedSlug}`;
      const startTime = Date.now();

      const res = await axios({
        method: method,
        url: url,
        data: method !== "GET" ? parsedBody : undefined,
        headers: {
          "Content-Type": "application/json",
          ...parsedHeaders,
        },
      });

      const elapsed = Date.now() - startTime;

      setResult({
        status: res.status,
        elapsed: elapsed,
        data: res.data,
        url: url,
      });
    } catch (err) {
      setError(err.message || "Failed to send webhook");
    } finally {
      setLoading(false);
    }
  };

  // Template payloads for quick testing
  const templates = [
    {
      name: "Stripe Payment",
      method: "POST",
      body: {
        event: "payment_intent.succeeded",
        data: {
          object: {
            id: "pi_3abc123",
            amount: 2000,
            currency: "usd",
            status: "succeeded",
          },
        },
      },
      headers: {
        "Stripe-Signature": "t=1234567890,v1=abcdef...",
      },
    },
    {
      name: "GitHub Push",
      method: "POST",
      body: {
        ref: "refs/heads/main",
        repository: {
          full_name: "user/repo",
          url: "https://github.com/user/repo",
        },
        commits: [
          {
            id: "abc123",
            message: "Fix payment bug",
            author: { name: "Dev", email: "dev@example.com" },
          },
        ],
      },
      headers: {
        "X-GitHub-Event": "push",
        "X-GitHub-Delivery": "72d3162e-cc78-11e3-81ab-4c9367dc0958",
      },
    },
    {
      name: "Custom JSON",
      method: "POST",
      body: {
        event: "custom.event",
        payload: { key: "value" },
        timestamp: new Date().toISOString(),
      },
      headers: {},
    },
  ];

  const applyTemplate = (template) => {
    setMethod(template.method);
    setBody(JSON.stringify(template.body, null, 2));
    setHeaders(JSON.stringify(template.headers, null, 2));
  };

  return (
    <div className="page-content">
      <div className="simulator">
        <h2>Webhook Simulator</h2>
        <p className="subtitle">
          Send test webhooks to your endpoints without needing Stripe, GitHub,
          or any external service.
        </p>

        {/* Templates */}
        <div style={{ display: "flex", gap: "8px", marginBottom: "20px", flexWrap: "wrap" }}>
          <span style={{ color: "var(--text-muted)", fontSize: "13px", lineHeight: "32px" }}>
            Templates:
          </span>
          {templates.map((t) => (
            <button
              key={t.name}
              className="btn btn-small"
              onClick={() => applyTemplate(t)}
            >
              {t.name}
            </button>
          ))}
        </div>

        {/* Endpoint selector + method */}
        <div style={{ display: "flex", gap: "12px", marginBottom: "16px" }}>
          <select
            className="filter-select"
            value={selectedSlug}
            onChange={(e) => setSelectedSlug(e.target.value)}
            style={{ flex: 1 }}
          >
            <option value="">Select endpoint...</option>
            {endpoints.map((ep) => (
              <option key={ep.id} value={ep.slug}>
                {ep.name} (/hook/{ep.slug})
              </option>
            ))}
          </select>

          <select
            className="filter-select"
            value={method}
            onChange={(e) => setMethod(e.target.value)}
          >
            <option value="GET">GET</option>
            <option value="POST">POST</option>
            <option value="PUT">PUT</option>
            <option value="PATCH">PATCH</option>
            <option value="DELETE">DELETE</option>
          </select>
        </div>

        {/* Headers */}
        <div className="form-group">
          <label>Custom Headers (JSON)</label>
          <textarea
            className="form-input"
            style={{
              fontFamily: "var(--font-mono)",
              fontSize: "13px",
              minHeight: "80px",
              resize: "vertical",
            }}
            value={headers}
            onChange={(e) => setHeaders(e.target.value)}
          />
        </div>

        {/* Body */}
        <div className="form-group">
          <label>Request Body (JSON)</label>
          <textarea
            value={body}
            onChange={(e) => setBody(e.target.value)}
            style={{
              width: "100%",
              minHeight: "200px",
              padding: "12px",
              background: "var(--bg-primary)",
              border: "1px solid var(--border)",
              borderRadius: "var(--radius)",
              color: "var(--text-primary)",
              fontFamily: "var(--font-mono)",
              fontSize: "13px",
              resize: "vertical",
            }}
          />
        </div>

        {error && <div className="auth-error">{error}</div>}

        {/* Send button */}
        <button
          className="btn btn-primary"
          onClick={handleSend}
          disabled={loading || !selectedSlug}
          style={{ width: "100%", justifyContent: "center", padding: "10px" }}
        >
          {loading ? "Sending..." : `Send ${method} Request`}
        </button>

        {/* Result */}
        {result && (
          <div className="replay-result" style={{ marginTop: "16px" }}>
            <div className="status-ok">
              ✓ {result.status} — {result.elapsed}ms
            </div>
            <div
              style={{
                fontSize: "12px",
                color: "var(--text-muted)",
                marginTop: "4px",
              }}
            >
              Sent to: {result.url}
            </div>
            <pre
              style={{
                marginTop: "8px",
                fontSize: "12px",
                whiteSpace: "pre-wrap",
                color: "var(--text-secondary)",
              }}
            >
              {JSON.stringify(result.data, null, 2)}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}

export default Simulator;
