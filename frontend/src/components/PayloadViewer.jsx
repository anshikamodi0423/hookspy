/**
 * PayloadViewer — Right panel showing full details of a selected capture.
 *
 * Has tabs for:
 * - Body: the JSON payload (rendered as a collapsible tree)
 * - Headers: all HTTP headers
 * - Query: URL query parameters
 * - Raw: raw JSON string (copyable)
 *
 * Also shows the Replay button and Diff button.
 */

import React, { useState } from "react";
import JsonTree from "./JsonTree";

function PayloadViewer({ capture, onReplay, onDiff, canDiff }) {
  const [activeTab, setActiveTab] = useState("body");

  if (!capture) {
    return (
      <div className="dashboard-panel payload-viewer">
        <div className="panel-header">
          <h3>Details</h3>
        </div>
        <div className="payload-empty">
          <span style={{ fontSize: "24px" }}>👈</span>
          <p>Select a capture to inspect</p>
        </div>
      </div>
    );
  }

  const tabs = [
    { key: "body", label: "Body" },
    { key: "headers", label: "Headers" },
    { key: "query", label: "Query" },
    { key: "raw", label: "Raw" },
  ];

  const renderTabContent = () => {
    switch (activeTab) {
      case "body":
        return (
          <div className="json-tree">
            {capture.body && Object.keys(capture.body).length > 0 ? (
              <JsonTree data={capture.body} />
            ) : (
              <span className="json-null">empty body</span>
            )}
          </div>
        );

      case "headers":
        return (
          <div className="json-tree">
            <JsonTree data={capture.headers || {}} />
          </div>
        );

      case "query":
        return (
          <div className="json-tree">
            {capture.query_params &&
            Object.keys(capture.query_params).length > 0 ? (
              <JsonTree data={capture.query_params} />
            ) : (
              <span className="json-null">no query parameters</span>
            )}
          </div>
        );

      case "raw":
        return (
          <pre
            style={{
              fontFamily: "var(--font-mono)",
              fontSize: "13px",
              whiteSpace: "pre-wrap",
              wordBreak: "break-all",
              color: "var(--text-secondary)",
            }}
          >
            {JSON.stringify(capture.body, null, 2) || "null"}
          </pre>
        );

      default:
        return null;
    }
  };

  return (
    <div className="dashboard-panel payload-viewer">
      <div className="panel-header">
        <h3>Details</h3>
        <div style={{ display: "flex", gap: "6px" }}>
          {canDiff && (
            <button className="btn btn-small" onClick={onDiff}>
              🔀 Diff
            </button>
          )}
          <button className="btn btn-small" onClick={() => onReplay(capture)}>
            🔄 Replay
          </button>
        </div>
      </div>

      {/* Capture summary */}
      <div
        style={{
          padding: "10px 16px",
          borderBottom: "1px solid var(--border)",
          display: "flex",
          gap: "12px",
          alignItems: "center",
          fontSize: "13px",
        }}
      >
        <span className={`method-badge method-${capture.method}`}>
          {capture.method}
        </span>
        <span style={{ color: "var(--text-secondary)" }}>
          {capture.source_ip || "unknown"}
        </span>
        <span style={{ color: "var(--text-muted)" }}>
          {capture.content_length || 0} bytes
        </span>
        <span
          style={{
            marginLeft: "auto",
            fontFamily: "var(--font-mono)",
            color: "var(--text-muted)",
            fontSize: "11px",
          }}
        >
          {new Date(capture.received_at).toLocaleString()}
        </span>
      </div>

      {/* Tabs */}
      <div className="payload-tabs">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            className={`payload-tab ${activeTab === tab.key ? "active" : ""}`}
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="payload-content">{renderTabContent()}</div>
    </div>
  );
}

export default PayloadViewer;
