/**
 * JSON Diff Utility
 *
 * Compares two JSON objects and returns the differences.
 * Used by the DiffViewer component to highlight what changed
 * between two captured webhook payloads.
 *
 * HOW IT WORKS:
 * We recursively walk both objects and for each key:
 * - If the key exists only in obj1 → it was REMOVED
 * - If the key exists only in obj2 → it was ADDED
 * - If both exist but values differ → it was CHANGED
 * - If both exist and values match → UNCHANGED
 */

export function diffJson(obj1, obj2) {
  const result = [];

  // Get all unique keys from both objects
  const allKeys = new Set([
    ...Object.keys(obj1 || {}),
    ...Object.keys(obj2 || {}),
  ]);

  for (const key of allKeys) {
    const inObj1 = obj1 && key in obj1;
    const inObj2 = obj2 && key in obj2;

    if (inObj1 && !inObj2) {
      // Key was removed
      result.push({
        key,
        type: "removed",
        oldValue: obj1[key],
        newValue: undefined,
      });
    } else if (!inObj1 && inObj2) {
      // Key was added
      result.push({
        key,
        type: "added",
        oldValue: undefined,
        newValue: obj2[key],
      });
    } else if (inObj1 && inObj2) {
      const val1 = JSON.stringify(obj1[key]);
      const val2 = JSON.stringify(obj2[key]);

      if (val1 !== val2) {
        // Key exists in both but values differ
        result.push({
          key,
          type: "changed",
          oldValue: obj1[key],
          newValue: obj2[key],
        });
      } else {
        // Values are the same
        result.push({
          key,
          type: "unchanged",
          oldValue: obj1[key],
          newValue: obj2[key],
        });
      }
    }
  }

  return result;
}
