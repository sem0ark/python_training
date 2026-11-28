export interface BenchmarkDataset {
  label?: unknown;
  [key: string]: unknown;
}

export function getBenchmarkEntrypoints(code: string): string[] {
  return [...code.matchAll(/^\s*def\s+(task_[A-Za-z0-9_]*)\s*\(/gm)].map(
    (match) => match[1],
  );
}

export function filterBenchmarkDatasets(
  datasets: unknown[],
  entrypoints: Iterable<string>,
): BenchmarkDataset[] {
  const allowedEntrypoints = new Set(entrypoints);
  return datasets.filter(
    (dataset): dataset is BenchmarkDataset =>
      typeof dataset === "object" &&
      dataset !== null &&
      allowedEntrypoints.has(String((dataset as BenchmarkDataset).label)),
  );
}
