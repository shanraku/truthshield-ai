(function (root) {
  function filterEvidenceEntries(entries) {
    if (Array.isArray(entries)) {
      const filtered = entries.filter((value) => value !== undefined && value !== null && value !== "");
      return filtered.length ? filtered : null;
    }
    if (!entries || typeof entries !== "object") return null;
    const filtered = Object.fromEntries(
      Object.entries(entries).filter(([, value]) => value !== undefined && value !== null && value !== "")
    );
    return Object.keys(filtered).length ? filtered : null;
  }

  root.TruthShieldReportUtils = { filterEvidenceEntries };
  if (typeof module !== "undefined" && module.exports) {
    module.exports = root.TruthShieldReportUtils;
  }
})(typeof window !== "undefined" ? window : globalThis);
