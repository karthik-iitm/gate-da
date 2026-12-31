// Compact drawings use a 360-unit viewBox. Keep wide charts at their natural size.
const compactCharts = new Set([
  "2024-Q9", "2024-Q51", "2024-Q64",
  "2025-Q43", "2025-Q58", "2025-Q62",
  "2026-Q30", "2026-Q41", "2026-Q43",
]);
const wideCharts = new Set(["2025-Q10", "2025-Q44"]);

export function pyqFigure(id) {
  const compact = compactCharts.has(id);
  return {
    file: id + (compact || wideCharts.has(id) ? "-chart.svg" : "-fig.webp"),
    compact,
  };
}
