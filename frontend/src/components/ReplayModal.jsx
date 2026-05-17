import React, { useState } from "react";
import api from "../utils/api";

function ReplayModal({ capture, onClose }) {
  const [targetUrl, setTargetUrl] = useState("http://localhost:");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleReplay = async () => {
    if (!targetUrl.trim()) return;
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const res = await api.post(`/api/replay/${capture.id}`, {
        target_url: targetUrl,
      });
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Replay failed");
    } finally {
      setLoading(false);
    }
  };

  if (!capture) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h3>Replay Request</h3>
        <p>
          Re-send this{" "}
          <span className={`method-badge method-${capture.method}`}>
            {capture.method}
          </span>{" "}
          request to a URL of your choice.
        </p>

        <div className="form-group">
          <label>Target URL</label>
          <input
            type="url"
            className="form-input"
            placeholder="https://your-server.com/webhook-handler"
            value={targetUrl}
            onChange={(e) => setTargetUrl(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleReplay()}
            autoFocus
          />
        </div>

        {error && <div className="auth-error">{error}</div>}

        {result && (
          <div className="replay-result">
            {result.success ? (
              <>
                <div className="status-ok">
                  ✓ {result.status_code} — {result.elapsed_ms?.toFixed(0)}ms
                </div>
                <pre style={{ marginTop: "8px", fontSize: "12px", maxHeight: "150px", overflow: "auto", whiteSpace: "pre-wrap", color: "var(--text-secondary)" }}>
                  {typeof result.body === "string" ? result.body : JSON.stringify(result.body, null, 2)}
                </pre>
              </>
            ) : (
              <div className="status-error">✗ {result.error}</div>
            )}
          </div>
        )}

        <div className="modal-actions">
          <button className="btn" onClick={onClose}>Close</button>
          <button className="btn btn-primary" onClick={handleReplay} disabled={loading}>
            {loading ? "Sending..." : "Replay"}
          </button>
        </div>
      </div>
    </div>
  );
}

export default ReplayModal;
