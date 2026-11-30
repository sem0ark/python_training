/// <reference lib="webworker" />
import { loadPyodide, type PyodideInterface } from "pyodide";
import type { RunRequest, RunResponse } from "./types";

let pyodideInstance: PyodideInterface | null = null;

async function getPyodide() {
  const baseUrl = import.meta.env.BASE_URL.endsWith("/")
    ? import.meta.env.BASE_URL
    : `${import.meta.env.BASE_URL}/`;
  pyodideInstance ??= await loadPyodide({
    indexURL: new URL(`${baseUrl}assets/`, self.location.origin).href,
  });
  return pyodideInstance;
}

self.onmessage = async ({ data }: MessageEvent<RunRequest>) => {
  const start = performance.now();
  try {
    const pyodide = await getPyodide();
    pyodide.globals.set("__user_code__", data.code);
    pyodide.globals.set("__user_stdin__", data.stdin ?? "");
    const taskInputs = pyodide.toPy(data.inputs ?? [], { depth: -1 });
    pyodide.globals.set("__task_inputs__", taskInputs);
    pyodide.globals.set("__run_task__", data.inputs !== undefined);
    pyodide.globals.set("__entrypoint__", data.entrypoint ?? "");
    pyodide.globals.set("__measure_memory__", data.measureMemory === true);
    await pyodide.runPythonAsync(`
import io, sys, time, types, tracemalloc
_stdout = io.StringIO()
_stderr = io.StringIO()
sys.stdin = io.StringIO(__user_stdin__)
sys.stdout = _stdout
sys.stderr = _stderr
try:
    __task_namespace__ = {"__name__": "__main__"}
    exec(__user_code__, __task_namespace__)
    if __run_task__:
        # Convert the JavaScript input proxy to a native Python list before
        # passing it to user code (which may rely on list methods).
        __task_inputs__ = list(__task_inputs__)
        if __entrypoint__:
            __task_functions__ = [(__entrypoint__, __task_namespace__[__entrypoint__])]
        else:
            __task_functions__ = [
                (name, value) for name, value in __task_namespace__.items()
                if isinstance(value, types.FunctionType)
                and value.__module__ == "__main__"
                and name.startswith("task_")
            ]
        if not __task_functions__:
            raise ValueError("No top-level functions were defined")
        __task_outputs__ = {}
        __task_timings__ = {}
        __task_memory__ = {}
        for __task_name__, __task_function__ in __task_functions__:
            if __measure_memory__:
                tracemalloc.start()
                __memory_base__ = tracemalloc.get_traced_memory()[0]
                tracemalloc.reset_peak()
            __task_start__ = time.perf_counter()
            __task_outputs__[__task_name__] = __task_function__(*__task_inputs__)
            __task_timings__[__task_name__] = (time.perf_counter() - __task_start__) * 1000
            if __measure_memory__:
                __task_memory__[__task_name__] = max(0, tracemalloc.get_traced_memory()[1] - __memory_base__)
                tracemalloc.stop()
finally:
    sys.stdout = sys.__stdout__
    sys.stderr = sys.__stderr__
`);
    let output: unknown;
    let executionTimes: Record<string, number> | undefined;
    let memoryBytes: Record<string, number> | undefined;
    if (data.inputs !== undefined) {
      const result = pyodide.runPython("__task_outputs__") as {
        toJs?: (options: {
          dict_converter: typeof Object.fromEntries;
        }) => unknown;
        destroy?: () => void;
      };
      const outputs =
        typeof result.toJs === "function"
          ? result.toJs({ dict_converter: Object.fromEntries })
          : result;
      result.destroy?.();
      const timings = pyodide.runPython("__task_timings__") as {
        toJs?: (options: {
          dict_converter: typeof Object.fromEntries;
        }) => unknown;
        destroy?: () => void;
      };
      executionTimes = (
        typeof timings.toJs === "function"
          ? timings.toJs({ dict_converter: Object.fromEntries })
          : timings
      ) as Record<string, number>;
      timings.destroy?.();
      if (data.measureMemory) {
        const memory = pyodide.runPython("__task_memory__") as {
          toJs?: (options: {
            dict_converter: typeof Object.fromEntries;
          }) => unknown;
          destroy?: () => void;
        };
        memoryBytes = (
          typeof memory.toJs === "function"
            ? memory.toJs({ dict_converter: Object.fromEntries })
            : memory
        ) as Record<string, number>;
        memory.destroy?.();
      }
      const names = Object.keys(executionTimes);
      output =
        names.length === 1
          ? (outputs as Record<string, unknown>)[names[0]]
          : outputs;
    }
    self.postMessage({
      id: data.id,
      stdout: pyodide.runPython("_stdout.getvalue()"),
      stderr: pyodide.runPython("_stderr.getvalue()"),
      ...(data.inputs !== undefined
        ? { output, executionTimes, memoryBytes }
        : {}),
      executionTimeMs: Math.round(performance.now() - start),
    } satisfies RunResponse);
    taskInputs.destroy?.();
  } catch (error) {
    self.postMessage({
      id: data.id,
      stdout: "",
      stderr: "",
      error: error instanceof Error ? error.message : String(error),
      executionTimeMs: Math.round(performance.now() - start),
    } satisfies RunResponse);
  }
};
