import { codeToHtml } from "shiki";

export interface StoredTestResult {
  inputs: unknown[];
  passed: boolean;
  actual: unknown;
  expected: unknown;
  error?: string;
  executionTimeMs: number;
}

export function escapeHtml(value: string): string {
  return value.replace(
    /[&<>'"]/g,
    (character) =>
      ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        "'": "&#39;",
        '"': "&quot;",
      })[character] ?? character,
  );
}

export function formatValue(value: unknown): string {
  if (Array.isArray(value)) return JSON.stringify(value);
  return typeof value === "object" && value !== null
    ? Object.entries(value as Record<string, unknown>)
        .map(([key, item]) => `${key}: ${JSON.stringify(item)}`)
        .join(", ")
    : JSON.stringify(value);
}

export function renderTestResults(results: StoredTestResult[]): string {
  return results
    .map((test, index) =>
      test.passed
        ? `<p>${escapeHtml(`PASS Case ${index + 1}: output: ${formatValue(test.actual)}`)}<br>${escapeHtml(`${test.executionTimeMs}ms`)}</p>`
        : renderFailure(test, index),
    )
    .join("");
}

function renderFailure(test: StoredTestResult, index: number): string {
  if (
    !test.error &&
    typeof test.actual === "object" &&
    test.actual !== null &&
    typeof test.expected === "object" &&
    test.expected !== null &&
    !Array.isArray(test.actual) &&
    !Array.isArray(test.expected)
  ) {
    const actual = test.actual as Record<string, unknown>;
    const expected = test.expected as Record<string, unknown>;
    const failures = Object.keys(expected)
      .filter(
        (name) =>
          JSON.stringify(actual[name]) !== JSON.stringify(expected[name]),
      )
      .map(
        (name) =>
          `<p>${escapeHtml(`${name} failed, input: ${formatValue(test.inputs)}`)}<br>${escapeHtml(`output: ${formatValue(actual[name])}`)}<br>${escapeHtml(`expected: ${formatValue(expected[name])}`)}</p>`,
      );
    if (failures.length > 0) return failures.join("");
  }
  return `<p>${escapeHtml(`FAIL Case ${index + 1}: input: ${formatValue(test.inputs)}`)}<br>${escapeHtml(`output: ${test.error ?? formatValue(test.actual)}`)}<br>${escapeHtml(`expected: ${formatValue(test.expected)}`)}</p>`;
}

export function renderExampleResult(output: {
  stdout: string;
  stderr: string;
  error?: string;
}): string {
  const stdout = escapeHtml(output.stdout || "(no stdout)");
  const stderr = escapeHtml(output.stderr || "(no stderr)");
  const error = output.error
    ? `<div><p class="font-bold text-red-600">error</p><pre class="mt-1 overflow-auto rounded-xl bg-red-50 px-4 py-3 font-mono text-xs text-red-700">${escapeHtml(output.error)}</pre></div>`
    : "";
  return `<div class="space-y-3"><div><p class="font-bold text-neutral-800">stdout</p><pre class="mt-1 overflow-auto rounded-xl bg-neutral-100 px-4 py-3 font-mono text-xs text-neutral-800">${stdout}</pre></div><div><p class="font-bold text-neutral-800">stderr</p><pre class="mt-1 overflow-auto rounded-xl bg-neutral-100 px-4 py-3 font-mono text-xs text-neutral-800">${stderr}</pre></div>${error}</div>`;
}

export async function updateDisplayedCode(
  container: HTMLElement,
  code: string,
): Promise<void> {
  container.innerHTML = await codeToHtml(code, {
    lang: "python",
    theme: "github-light",
  });
}
