/**
 * useSSE — Custom hook for Server-Sent Events.
 *
 * Connects to the backend's SSE endpoint and calls onMessage
 * whenever a new capture arrives.
 *
 * HOW SSE WORKS IN THE BROWSER:
 * The browser has a built-in EventSource API that:
 * 1. Opens a persistent HTTP connection to the server
 * 2. Automatically parses the SSE text format
 * 3. Fires events when data arrives
 * 4. AUTO-RECONNECTS if the connection drops (WebSocket doesn't do this!)
 *
 * Usage:
 *   useSSE(endpointId, (newCapture) => {
 *     setCaptures(prev => [newCapture, ...prev]);
 *   });
 */

import { useEffect, useRef } from "react";
import { API_BASE_URL } from "../utils/api";

export function useSSE(endpointId, onMessage) {
  // Use a ref to store the onMessage callback
  // This prevents the effect from re-running when the callback changes
  const callbackRef = useRef(onMessage);
  callbackRef.current = onMessage;

  useEffect(() => {
    // Don't connect if there's no endpoint selected
    if (!endpointId) return;

    const token = localStorage.getItem("access_token");
    if (!token) return;

    // Create the SSE connection
    // Note: EventSource doesn't support custom headers,
    // so we pass the JWT as a query parameter
    const url = `${API_BASE_URL}/api/stream/${endpointId}?token=${token}`;
    const eventSource = new EventSource(url);

    // Listen for "new_capture" events
    eventSource.addEventListener("new_capture", (event) => {
      try {
        const data = JSON.parse(event.data);
        callbackRef.current(data);
      } catch (err) {
        console.error("Failed to parse SSE data:", err);
      }
    });

    // Connection opened
    eventSource.onopen = () => {
      console.log(`SSE connected for endpoint ${endpointId}`);
    };

    // Error handling
    eventSource.onerror = (err) => {
      console.error("SSE error:", err);
      // EventSource will automatically try to reconnect
    };

    // Cleanup: close the connection when component unmounts
    // or when endpointId changes
    return () => {
      console.log(`SSE disconnected for endpoint ${endpointId}`);
      eventSource.close();
    };
  }, [endpointId]); // Only reconnect when endpointId changes
}
