import { PythonRunner } from "./pythonRunner";
import type { PythonExecutionCase } from "./types";

export type TestCase = PythonExecutionCase;
export interface TestResult extends TestCase {
  actual: unknown;
  passed: boolean;
  error?: string;
  executionTimeMs: number;
}

export async function runTestCases(
  runner: PythonRunner,
  code: string,
  cases: TestCase[],
  timeoutMs = 3000,
  onProgress?: (completed: number, total: number) => void,
): Promise<TestResult[]> {
  const results: TestResult[] = [];
  for (const testCase of cases) {
    const result = await runner.run(code, testCase.inputs, timeoutMs);
    const actual = result.output;
    results.push({
      ...testCase,
      actual,
      passed: !result.error && deepEqual(actual, testCase.expected),
      error: result.error ?? (result.stderr || undefined),
      executionTimeMs: result.executionTimeMs,
    });
    onProgress?.(results.length, cases.length);
  }
  return results;
}

function deepEqual(left: unknown, right: unknown): boolean {
  if (Object.is(left, right)) return true;
  if (
    typeof left !== "object" ||
    left === null ||
    typeof right !== "object" ||
    right === null
  )
    return false;
  if (Array.isArray(left) !== Array.isArray(right)) return false;
  if (Array.isArray(left)) {
    return (
      left.length === (right as unknown[]).length &&
      left.every((value, index) =>
        deepEqual(value, (right as unknown[])[index]),
      )
    );
  }
  const leftRecord = left as Record<string, unknown>;
  const rightRecord = right as Record<string, unknown>;
  const leftKeys = Object.keys(leftRecord);
  return (
    leftKeys.length === Object.keys(rightRecord).length &&
    leftKeys.every(
      (key) =>
        key in rightRecord && deepEqual(leftRecord[key], rightRecord[key]),
    )
  );
}
