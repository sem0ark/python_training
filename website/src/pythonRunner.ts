import type { RunRequest, RunResponse } from "./types";

export type WorkerFactory = () => Worker;

export class PythonRunner {
  private worker: Worker;
  private readonly createWorker: WorkerFactory;

  constructor(
    createWorker: WorkerFactory = () =>
      new Worker(new URL("./pyodide.worker.ts", import.meta.url), {
        type: "module",
      }),
  ) {
    this.createWorker = createWorker;
    this.worker = createWorker();
  }

  run(
    code: string,
    input: string | unknown[] = "",
    timeoutMs = 3000,
    entrypoint?: string,
    measureMemory = false,
  ): Promise<RunResponse> {
    return new Promise<RunResponse>((resolve) => {
      const id = crypto.randomUUID();
      const start = performance.now();
      const worker = this.worker;
      const timer = setTimeout(() => {
        worker.terminate();
        this.worker = this.createWorker();
        resolve({
          id,
          stdout: "",
          stderr: "",
          error: `Time Limit Exceeded (${timeoutMs}ms)`,
          executionTimeMs: Math.round(performance.now() - start),
        });
      }, timeoutMs);
      const handleMessage = (event: MessageEvent<RunResponse>) => {
        if (event.data.id !== id) return;
        clearTimeout(timer);
        worker.removeEventListener("message", handleMessage);
        resolve(event.data);
      };
      worker.addEventListener("message", handleMessage);
      const payload: RunRequest = Array.isArray(input)
        ? {
            id,
            code,
            inputs: input,
            entrypoint,
            ...(measureMemory ? { measureMemory } : {}),
          }
        : { id, code, stdin: input };
      worker.postMessage(payload);
    });
  }
}
