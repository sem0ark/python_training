export interface RunRequest {
  id: string;
  code: string;
  stdin?: string;
  inputs?: unknown[];
  entrypoint?: string;
  measureMemory?: boolean;
}

export interface RunResponse {
  id: string;
  stdout: string;
  stderr: string;
  output?: unknown;
  error?: string;
  executionTimeMs: number;
  executionTimes?: Record<string, number>;
  memoryBytes?: Record<string, number>;
}

export type PythonExecutionMode = "TASK" | "EXAMPLE";

export interface PythonBenchmarkConfig {
  generator: string;
  startN?: number;
  step?: number;
  maxN: number;
}

export type BenchmarkView = "time" | "memory";

export interface PythonExecutionCase {
  inputs: unknown[];
  expected: unknown;
}

export interface PythonExecutionConfig {
  code: string;
  storageKey?: string;
  mode: PythonExecutionMode;
  cases: PythonExecutionCase[];
  benchmark?: PythonBenchmarkConfig;
  defaultView?: BenchmarkView;
}
