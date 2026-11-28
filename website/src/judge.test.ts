import { describe, expect, it, vi } from "vitest";
import { runTestCases } from "./judge";

describe("runTestCases", () => {
  it("returns no results for an empty test suite", async () => {
    const runner = { run: vi.fn() };
    await expect(runTestCases(runner as never, "code", [])).resolves.toEqual(
      [],
    );
    expect(runner.run).not.toHaveBeenCalled();
  });

  it("runs cases in order and marks matching output as passed", async () => {
    const runner = {
      run: vi
        .fn()
        .mockResolvedValueOnce({
          output: { value: "first" },
          stderr: "",
          executionTimeMs: 2,
        })
        .mockResolvedValueOnce({
          output: { value: "wrong" },
          stderr: "",
          executionTimeMs: 3,
        }),
    };
    const cases = [
      { inputs: ["a"], expected: { value: "first" } },
      { inputs: ["b"], expected: { value: "expected" } },
    ];

    await expect(
      runTestCases(runner as never, "code", cases, 50),
    ).resolves.toEqual([
      {
        inputs: ["a"],
        expected: { value: "first" },
        actual: { value: "first" },
        passed: true,
        executionTimeMs: 2,
      },
      {
        inputs: ["b"],
        expected: { value: "expected" },
        actual: { value: "wrong" },
        passed: false,
        executionTimeMs: 3,
      },
    ]);
    expect(runner.run).toHaveBeenNthCalledWith(1, "code", ["a"], 50);
    expect(runner.run).toHaveBeenNthCalledWith(2, "code", ["b"], 50);
  });

  it("returns Python errors and stderr as failed results", async () => {
    const runner = {
      run: vi
        .fn()
        .mockResolvedValueOnce({
          output: undefined,
          stderr: "traceback",
          error: "SyntaxError",
          executionTimeMs: 1,
        })
        .mockResolvedValueOnce({
          output: undefined,
          stderr: "runtime output",
          executionTimeMs: 1,
        }),
    };
    const results = await runTestCases(runner as never, "bad", [
      { inputs: [], expected: "" },
      { inputs: [], expected: "" },
    ]);

    expect(results[0].error).toBe("SyntaxError");
    expect(results[0].passed).toBe(false);
    expect(results[1].error).toBe("runtime output");
  });

  it("checks the outputs of multiple implementations", async () => {
    const runner = {
      run: vi.fn().mockResolvedValue({
        output: { task_fast: 5, task_clear: 5 },
        stderr: "",
        executionTimeMs: 4,
        executionTimes: { task_fast: 1, task_clear: 3 },
      }),
    };
    const cases = [
      {
        inputs: [5],
        expected: { task_fast: 5, task_clear: 5 },
      },
    ];

    await expect(runTestCases(runner as never, "code", cases)).resolves.toEqual(
      [
        {
          ...cases[0],
          actual: { task_fast: 5, task_clear: 5 },
          passed: true,
          executionTimeMs: 4,
        },
      ],
    );
  });

  it("supports nested arrays and objects and reports progress", async () => {
    const runner = {
      run: vi.fn().mockResolvedValue({
        output: { values: [1, { ok: true }] },
        stderr: "",
        executionTimeMs: 1,
      }),
    };
    const progress: Array<[number, number]> = [];
    const cases = [
      {
        inputs: [],
        expected: { values: [1, { ok: true }] },
      },
    ];

    await expect(
      runTestCases(runner as never, "code", cases, 10, (done, total) =>
        progress.push([done, total]),
      ),
    ).resolves.toMatchObject([{ passed: true }]);
    expect(progress).toEqual([[1, 1]]);
  });

  it("rejects different primitive, array, and object shapes", async () => {
    const runner = {
      run: vi
        .fn()
        .mockResolvedValueOnce({ output: [1], stderr: "", executionTimeMs: 1 })
        .mockResolvedValueOnce({
          output: [2],
          stderr: "",
          executionTimeMs: 1,
        })
        .mockResolvedValueOnce({
          output: { a: 1 },
          stderr: "",
          executionTimeMs: 1,
        }),
    };
    const results = await runTestCases(runner as never, "code", [
      { inputs: [], expected: [1, 2] },
      { inputs: [], expected: [1] },
      { inputs: [], expected: { b: 1 } },
    ]);
    expect(results.every((result) => !result.passed)).toBe(true);
  });
});
