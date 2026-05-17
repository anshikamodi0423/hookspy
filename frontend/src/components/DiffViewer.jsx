/**
 * DiffViewer — Shows side-by-side comparison of two captured payloads.
 *
 * Highlights:
 * - ADDED keys (green) — exists in capture 2 but not capture 1
 * - REMOVED keys (red) — exists in capture 1 but not capture 2
 * - CHANGED keys (yellow) — exists in both but values differ
 * - UNCHANGED keys (gray) — same in both
 */

import React from "react";
import { diffJson } from "../utils/diff";

function DiffViewer({ capture1, capture2, onClose }) {
  if (!capture1 || !capture2) return null;

  const bodyDiff = diffJson(capture1.body || {}, capture2.body || {});
  const headerDiff = diffJson(capture1.headers || {}, capture2.headers || {});

  const formatTime = (iso) =>
    new Date(iso).toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: false,
    });

  const renderDiffLine = (item) => {
    const className =
      item.type === "added"
        ? "diff-added"
        : item.type === "removed"
        ? "diff-removed"
        : item.type === "changed"
        ? "diff-added"
        : "diff-unchanged";

    return (
      <div key={item.key} className={className}>
        <span style={{ color: "var(--purple)" }}>"{item.key}"</span>:{" "}
        <span>
          {item.type === "changed" ? (
            <>
              <span style={{ textDecoration: "line-through", color: "var(--red)" }}>
                {JSON.stringify(item.oldValue)}
              </span>{" "}
              →{" "}
              <span style={{ color: "var(--green)" }}>
                {JSON.stringify(item.newValue)}
              </span>
            </>
          ) : item.type === "removed" ? (
            <span>{JSON.stringify(item.oldValue)}</span>
          ) : (
            <span>{JSON.stringify(item.newValue ?? item.oldValue)}</span>
          )}
        </span>
      </div>
    );
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="modal"
        style={{ maxWidth: "800px" }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "16px" }}>
          <h3>Payload Diff</h3>
          <button className="btn btn-small" onClick={onClose}>
            ✕ Close
          </button>
        </div>

        <div
          style={{
            display: "flex",
            gap: "16px",
            marginBottom: "16px",
            fontSize: "13px",
          }}
        >
          <div>
            <span className={`method-badge method-${capture1.method}`}>
              {capture1.method}
            </span>{" "}
            <span style={{ color: "var(--text-muted)" }}>
              {formatTime(capture1.received_at)}
            </span>
          </div>
          <span style={{ color: "var(--text-muted)" }}>vs</span>
          <div>
            <span className={`method-badge method-${capture2.method}`}>
              {capture2.method}
            </span>{" "}
            <span style={{ color: "var(--text-muted)" }}>
              {formatTime(capture2.received_at)}
            </span>
          </div>
        </div>

        {/* Body diff */}
        <h4
          style={{
            fontSize: "12px",
            color: "var(--text-secondary)",
            textTransform: "uppercase",
            letterSpacing: "0.5px",
            marginBottom: "8px",
          }}
        >
          Body
        </h4>
        <div
          style={{
            background: "var(--bg-primary)",
            borderRadius: "var(--radius)",
            padding: "12px",
            fontFamily: "var(--font-mono)",
            fontSize: "13px",
            marginBottom: "16px",
            maxHeight: "300px",
            overflow: "auto",
          }}
        >
          {bodyDiff.map(renderDiffLine)}
        </div>

        {/* Header diff */}
        <h4
          style={{
            fontSize: "12px",
            color: "var(--text-secondary)",
            textTransform: "uppercase",
            letterSpacing: "0.5px",
            marginBottom: "8px",
          }}
        >
          Headers
        </h4>
        <div
          style={{
            background: "var(--bg-primary)",
            borderRadius: "var(--radius)",
            padding: "12px",
            fontFamily: "var(--font-mono)",
            fontSize: "13px",
            maxHeight: "200px",
            overflow: "auto",
          }}
        >
          {headerDiff.map(renderDiffLine)}
        </div>
      </div>
    </div>
  );
}

export default DiffViewer;
