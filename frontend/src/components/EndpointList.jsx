/**
 * EndpointList — Left sidebar showing all webhook endpoints.
 *
 * Features:
 * - Lists all endpoints with their name, slug, and capture count
 * - "New Endpoint" button to create a new one
 * - Click an endpoint to select it and see its captures
 * - Shows active/inactive status
 */

import React, { useState } from "react";
import api from "../utils/api";

function EndpointList({ endpoints, selectedId, onSelect, onRefresh }) {
  const [creating, setCreating] = useState(false);
  const [newName, setNewName] = useState("");

  const handleCreate = async () => {
    if (!newName.trim()) return;
    try {
      await api.post("/api/endpoints", { name: newName.trim() });
      setNewName("");
      setCreating(false);
      onRefresh(); // Reload the endpoint list
    } catch (err) {
      console.error("Failed to create endpoint:", err);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleCreate();
    if (e.key === "Escape") {
      setCreating(false);
      setNewName("");
    }
  };

  return (
    <div className="dashboard-panel">
      <div className="panel-header">
        <h3>Endpoints</h3>
        <button
          className="btn btn-primary btn-small"
          onClick={() => setCreating(true)}
        >
          + New
        </button>
      </div>

      {/* Create new endpoint form */}
      {creating && (
        <div style={{ padding: "12px 16px", borderBottom: "1px solid var(--border)" }}>
          <input
            type="text"
            className="form-input"
            placeholder="Endpoint name (e.g. Stripe Webhooks)"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            onKeyDown={handleKeyDown}
            autoFocus
          />
          <div style={{ display: "flex", gap: "8px", marginTop: "8px" }}>
            <button className="btn btn-primary btn-small" onClick={handleCreate}>
              Create
            </button>
            <button
              className="btn btn-small"
              onClick={() => {
                setCreating(false);
                setNewName("");
              }}
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {/* Endpoint list */}
      {endpoints.length === 0 && !creating && (
        <div style={{ padding: "24px 16px", textAlign: "center", color: "var(--text-muted)" }}>
          <p style={{ marginBottom: "8px" }}>No endpoints yet</p>
          <p style={{ fontSize: "13px" }}>Create one to start capturing webhooks</p>
        </div>
      )}

      {endpoints.map((ep) => (
        <div
          key={ep.id}
          className={`endpoint-item ${selectedId === ep.id ? "active" : ""}`}
          onClick={() => onSelect(ep)}
        >
          <div className="endpoint-name">{ep.name}</div>
          <div className="endpoint-slug">/hook/{ep.slug}</div>
          <div className="endpoint-meta">
            <div
              className={`endpoint-status ${ep.is_active ? "" : "inactive"}`}
            />
            <span className="endpoint-count">
              {ep.capture_count} capture{ep.capture_count !== 1 ? "s" : ""}
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}

export default EndpointList;
