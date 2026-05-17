/**
 * CaptureTimeline — Middle panel showing captured webhook requests.
 *
 * Features:
 * - Shows each capture with method badge, content type, and timestamp
 * - Filter bar for method, search, and content type
 * - Click a capture to view its details in the right panel
 * - Checkbox selection for diff comparison
 * - Real-time: new captures appear at the top via SSE
 */

import React, { useState } from "react";

function CaptureTimeline({
  captures,
  selectedId,
  onSelect,
  selectedForDiff,
  onToggleDiff,
  filters,
  onFilterChange,
}) {
  const formatTime = (isoString) => {
    const date = new Date(isoString);
    return date.toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: false,
    });
  };

  return (
    <div className="dashboard-panel">
      <div className="panel-header">
        <h3>
          Captures
          {captures.length > 0 && (
            <span style={{ color: "var(--text-muted)", fontWeight: 400 }}>
              {" "}({captures.length})
            </span>
          )}
        </h3>
        <div className="live-dot" title="Live — new captures appear automatically" />
      </div>

      {/* Filter bar */}
      <div className="filter-bar">
        <input
          type="text"
          className="filter-input"
          placeholder="Search body..."
          value={filters.search}
          onChange={(e) => onFilterChange({ ...filters, search: e.target.value })}
        />
        <select
          className="filter-select"
          value={filters.method}
          onChange={(e) => onFilterChange({ ...filters, method: e.target.value })}
        >
          <option value="">All Methods</option>
          <option value="GET">GET</option>
          <option value="POST">POST</option>
          <option value="PUT">PUT</option>
          <option value="PATCH">PATCH</option>
          <option value="DELETE">DELETE</option>
        </select>
      </div>

      {/* Diff action bar */}
      {selectedForDiff.length > 0 && (
        <div
          style={{
            padding: "8px 16px",
            background: "rgba(88,166,255,0.08)",
            borderBottom: "1px solid var(--border)",
            fontSize: "13px",
            color: "var(--accent)",
          }}
        >
          {selectedForDiff.length} selected for diff
          {selectedForDiff.length === 2 && " — click Diff in the right panel"}
        </div>
      )}

      {/* Capture list */}
      {captures.length === 0 && (
        <div className="payload-empty" style={{ padding: "48px 16px" }}>
          <span style={{ fontSize: "24px" }}>📡</span>
          <p>Waiting for webhooks...</p>
          <p style={{ fontSize: "12px" }}>
            Send a request to your endpoint URL to see it here
          </p>
        </div>
      )}

      {captures.map((capture) => (
        <div
          key={capture.id}
          className={`capture-item ${
            selectedId === capture.id ? "active" : ""
          } ${selectedForDiff.includes(capture.id) ? "selected" : ""}`}
        >
          {/* Checkbox for diff selection */}
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <input
              type="checkbox"
              checked={selectedForDiff.includes(capture.id)}
              onChange={() => onToggleDiff(capture.id)}
              onClick={(e) => e.stopPropagation()}
              style={{ accentColor: "var(--accent)" }}
            />
            <span className={`method-badge method-${capture.method}`}>
              {capture.method}
            </span>
          </div>

          {/* Capture info — clickable */}
          <div className="capture-info" onClick={() => onSelect(capture)}>
            <div className="capture-content-type">
              {capture.content_type || "no content type"}
            </div>
          </div>

          <div className="capture-time" onClick={() => onSelect(capture)}>
            {formatTime(capture.received_at)}
          </div>
        </div>
      ))}
    </div>
  );
}

export default CaptureTimeline;
