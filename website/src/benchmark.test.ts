import { describe, expect, it } from "vitest";
import { filterBenchmarkDatasets, getBenchmarkEntrypoints } from "./benchmark";

describe("benchmark helpers", () => {
  it("extracts task entrypoints from Python code", () => {
    expect(
      getBenchmarkEntrypoints(
        "def task_one(value):\n    return value\n\ndef helper():\n    pass\n\ndef task_two(value):\n    return value\n",
      ),
    ).toEqual(["task_one", "task_two"]);
  });

  it("removes datasets for entrypoints no longer in the code", () => {
    expect(
      filterBenchmarkDatasets(
        [
          { label: "task_square_root", data: [1, 2] },
          { label: "task_trial_division", data: [3, 4] },
          { label: "old_task", data: [5, 6] },
        ],
        ["task_square_root"],
      ),
    ).toEqual([{ label: "task_square_root", data: [1, 2] }]);
  });

  it("returns no datasets when the current code has no entrypoints", () => {
    expect(filterBenchmarkDatasets([{ label: "task_old" }], [])).toEqual([]);
  });
});
