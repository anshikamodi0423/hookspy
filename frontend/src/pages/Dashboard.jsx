/**
 * Dashboard — The main three-panel layout.
 *
 * Layout:
 * ┌─────────────┬──────────────────┬───────────────┐
 * │  Endpoints   │  Capture Timeline │  Payload      │
 * │  (left)      │  (middle)         │  Viewer       │
 * │              │                   │  (right)      │
 * └─────────────┴──────────────────┴───────────────┘
 *
 * This component orchestrates:
 * 1. Loading endpoints from the API
 * 2. Loading captures when an endpoint is selected
 * 3. SSE connection for real-time updates
 * 4. Diff and replay modal state
 */

import React, { useState, useEffect, useCallback } from "react";
import api from "../utils/api";
import { useSSE } from "../hooks/useSSE";
import EndpointList from "../components/EndpointList";
import CaptureTimeline from "../components/CaptureTimeline";
import PayloadViewer from "../components/PayloadViewer";
import DiffViewer from "../components/DiffViewer";
import ReplayModal from "../components/ReplayModal";

function Dashboard() {
  // --- State ---
  const [endpoints, setEndpoints] = useState([]);
  const [selectedEndpoint, setSelectedEndpoint] = useState(null);
  const [captures, setCaptures] = useState([]);
  const [filteredCaptures, setFilteredCaptures] = useState([]);
  const [selectedCapture, setSelectedCapture] = useState(null);
  const [selectedForDiff, setSelectedForDiff] = useState([]); // array of capture IDs (max 2)
  const [showDiff, setShowDiff] = useState(false);
  const [replayCapture, setReplayCapture] = useState(null); // capture being replayed
  const [filters, setFilters] = useState({ search: "", method: "" });
  const [loadingCaptures, setLoadingCaptures] = useState(false);

  // --- Load endpoints on mount ---
  const loadEndpoints = useCallback(async () => {
    try {
      const res = await api.get("/api/endpoints");
      setEndpoints(res.data);
    } catch (err) {
      console.error("Failed to load endpoints:", err);
    }
  }, []);

  useEffect(() => {
    loadEndpoints();
  }, [loadEndpoints]);

  // --- Load captures when endpoint changes ---
  const loadCaptures = useCallback(async (endpointId) => {
    setLoadingCaptures(true);
    try {
      const res = await api.get(`/api/captures/${endpointId}`, {
        params: { limit: 200 },
      });
      setCaptures(res.data.captures);
    } catch (err) {
      console.error("Failed to load captures:", err);
    } finally {
      setLoadingCaptures(false);
    }
  }, []);

  useEffect(() => {
    if (selectedEndpoint) {
      loadCaptures(selectedEndpoint.id);
      setSelectedCapture(null);
      setSelectedForDiff([]);
    }
  }, [selectedEndpoint, loadCaptures]);

  // --- Filter captures ---
  useEffect(() => {
    let result = [...captures];

    if (filters.method) {
      result = result.filter((c) => c.method === filters.method);
    }

    if (filters.search) {
      const searchLower = filters.search.toLowerCase();
      result = result.filter((c) =>
        JSON.stringify(c.body || {})
          .toLowerCase()
          .includes(searchLower)
      );
    }

    setFilteredCaptures(result);
  }, [captures, filters]);

  // --- SSE: Real-time capture updates ---
  useSSE(
    selectedEndpoint?.id,
    useCallback((newCapture) => {
      // Add the new capture to the top of the list
      setCaptures((prev) => [newCapture, ...prev]);
      // Also refresh endpoint list to update capture counts
      loadEndpoints();
    }, [loadEndpoints])
  );

  // --- Handlers ---

  const handleSelectEndpoint = (endpoint) => {
    setSelectedEndpoint(endpoint);
  };

  const handleSelectCapture = (capture) => {
    setSelectedCapture(capture);
  };

  const handleToggleDiff = (captureId) => {
    setSelectedForDiff((prev) => {
      if (prev.includes(captureId)) {
        // Deselect
        return prev.filter((id) => id !== captureId);
      }
      if (prev.length >= 2) {
        // Replace the oldest selection
        return [prev[1], captureId];
      }
      return [...prev, captureId];
    });
  };

  const handleDiff = () => {
    if (selectedForDiff.length === 2) {
      setShowDiff(true);
    }
  };

  const handleReplay = (capture) => {
    setReplayCapture(capture);
  };

  // --- Copy webhook URL ---
  const [copied, setCopied] = useState(false);
  const handleCopyUrl = () => {
    if (selectedEndpoint) {
      navigator.clipboard.writeText(selectedEndpoint.webhook_url);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  // --- Find captures for diff ---
  const diffCapture1 = captures.find((c) => c.id === selectedForDiff[0]);
  const diffCapture2 = captures.find((c) => c.id === selectedForDiff[1]);

  return (
    <div className="page-content" style={{ padding: "16px" }}>
      {/* Webhook URL display */}
      {selectedEndpoint && (
        <div className="webhook-url" style={{ margin: "0 0 12px 0" }}>
          <span style={{ color: "var(--text-secondary)", fontSize: "12px" }}>
            Webhook URL:
          </span>
          <code>{selectedEndpoint.webhook_url}</code>
          <button
            className={`copy-btn ${copied ? "copied" : ""}`}
            onClick={handleCopyUrl}
          >
            {copied ? "✓ Copied" : "Copy"}
          </button>
        </div>
      )}

      {/* Three-panel dashboard */}
      <div className="dashboard">
        {/* Left panel: Endpoint list */}
        <EndpointList
          endpoints={endpoints}
          selectedId={selectedEndpoint?.id}
          onSelect={handleSelectEndpoint}
          onRefresh={loadEndpoints}
        />

        {/* Middle panel: Capture timeline */}
        {selectedEndpoint ? (
          <CaptureTimeline
            captures={filteredCaptures}
            selectedId={selectedCapture?.id}
            onSelect={handleSelectCapture}
            selectedForDiff={selectedForDiff}
            onToggleDiff={handleToggleDiff}
            filters={filters}
            onFilterChange={setFilters}
          />
        ) : (
          <div className="dashboard-panel">
            <div className="payload-empty">
              <span style={{ fontSize: "24px" }}>👈</span>
              <p>Select an endpoint to see captures</p>
            </div>
          </div>
        )}

        {/* Right panel: Payload viewer */}
        <PayloadViewer
          capture={selectedCapture}
          onReplay={handleReplay}
          onDiff={handleDiff}
          canDiff={selectedForDiff.length === 2}
        />
      </div>

      {/* Modals */}
      {showDiff && diffCapture1 && diffCapture2 && (
        <DiffViewer
          capture1={diffCapture1}
          capture2={diffCapture2}
          onClose={() => setShowDiff(false)}
        />
      )}

      {replayCapture && (
        <ReplayModal
          capture={replayCapture}
          onClose={() => setReplayCapture(null)}
        />
      )}
    </div>
  );
}

export default Dashboard;
