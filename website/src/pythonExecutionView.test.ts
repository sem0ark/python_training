import { describe, expect, it } from "vitest";
import {
  escapeHtml,
  renderExampleResult,
  renderTestResults,
} from "./pythonExecutionView";

describe("python execution views", () => {
  it("escapes output before inserting it into the page", () => {
    expect(escapeHtml(`<script>alert("x")</script>`)).toBe(
      "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;",
    );
  });

  it("renders passing and failing test results", () => {
    const html = renderTestResults([
      {
        inputs: [[1]],
        passed: true,
        actual: [1],
        expected: [1],
        executionTimeMs: 2,
      },
      {
        inputs: [[2]],
        passed: false,
        actual: [2],
        expected: [1],
        executionTimeMs: 3,
      },
    ]);
    expect(html).toContain("PASS");
    expect(html).toContain("FAIL");
    expect(html).toContain("expected: [1]");
  });

  it("identifies the failing implementation in aggregate output", () => {
    const html = renderTestResults([
      {
        inputs: [[[1]], [[2]]],
        passed: false,
        actual: { task_ok: [1], task_bad: [2] },
        expected: { task_ok: [1], task_bad: [1] },
        executionTimeMs: 3,
      },
    ]);
    expect(html).toContain("task_bad failed");
    expect(html).toContain("output: [2]");
    expect(html).toContain("expected: [1]");
  });

  it("renders example stdout, stderr, and errors", () => {
    const html = renderExampleResult({
      stdout: "hello",
      stderr: "warning",
      error: "failed",
    });
    expect(html).toContain("hello");
    expect(html).toContain("warning");
    expect(html).toContain("failed");
  });
});
