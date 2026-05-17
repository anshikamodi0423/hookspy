/**
 * JsonTree — Recursive collapsible JSON viewer.
 *
 * This renders JSON as a syntax-highlighted, collapsible tree
 * (similar to Chrome DevTools or Postman).
 *
 * HOW THE RECURSION WORKS:
 * - If the value is an object/array → render a collapsible section
 *   that recursively renders each child
 * - If the value is a string/number/boolean/null → render as a leaf node
 *
 * This is a good interview talking point — recursive component rendering
 * is something most students don't implement from scratch.
 */

import React, { useState } from "react";

function JsonTree({ data, depth = 0 }) {
  if (data === null || data === undefined) {
    return <span className="json-null">null</span>;
  }

  if (typeof data === "string") {
    return <span className="json-string">"{data}"</span>;
  }

  if (typeof data === "number") {
    return <span className="json-number">{data}</span>;
  }

  if (typeof data === "boolean") {
    return <span className="json-boolean">{data.toString()}</span>;
  }

  // Object or Array
  if (typeof data === "object") {
    return <JsonObject data={data} depth={depth} />;
  }

  return <span>{String(data)}</span>;
}

function JsonObject({ data, depth }) {
  const isArray = Array.isArray(data);
  const entries = isArray
    ? data.map((val, i) => [i, val])
    : Object.entries(data);
  const [collapsed, setCollapsed] = useState(depth > 2); // Auto-collapse deep levels

  const openBracket = isArray ? "[" : "{";
  const closeBracket = isArray ? "]" : "}";

  if (entries.length === 0) {
    return (
      <span className="json-bracket">
        {openBracket}
        {closeBracket}
      </span>
    );
  }

  return (
    <span>
      <span
        className="json-toggle"
        onClick={() => setCollapsed(!collapsed)}
      >
        {collapsed ? "▶" : "▼"}
      </span>
      <span className="json-bracket">{openBracket}</span>

      {collapsed ? (
        <span
          style={{ color: "var(--text-muted)", cursor: "pointer" }}
          onClick={() => setCollapsed(false)}
        >
          {" "}...{entries.length} items{" "}
        </span>
      ) : (
        <div style={{ paddingLeft: "20px" }}>
          {entries.map(([key, value], index) => (
            <div key={key} className="json-line" style={{ paddingLeft: 0 }}>
              {!isArray && (
                <>
                  <span className="json-key">"{key}"</span>
                  <span className="json-bracket">: </span>
                </>
              )}
              <JsonTree data={value} depth={depth + 1} />
              {index < entries.length - 1 && (
                <span className="json-bracket">,</span>
              )}
            </div>
          ))}
        </div>
      )}

      <span className="json-bracket">{closeBracket}</span>
    </span>
  );
}

export default JsonTree;
