import type { PythonExecutionConfig } from "./types";

export interface ExecutionElements {
  status: HTMLElement | null;
  results: HTMLElement | null;
  clearData: HTMLButtonElement | null;
  restoreOriginal: HTMLButtonElement | null;
  chartContainer: HTMLElement | null;
  canvas: HTMLCanvasElement | null;
  legend: HTMLElement | null;
  minInput: HTMLInputElement | null;
  maxInput: HTMLInputElement | null;
  stepInput: HTMLInputElement | null;
  codeContainer: HTMLElement | null;
  copyOriginal: HTMLButtonElement | null;
  copyCode: HTMLButtonElement | null;
  pasteCode: HTMLButtonElement | null;
  viewButtons: NodeListOf<HTMLButtonElement>;
  runButtons: NodeListOf<HTMLButtonElement>;
}

export interface ExecutionState {
  currentCode: string;
  benchmarkRunning: boolean;
  stopBenchmark: boolean;
}

export function getExecutionPanels(): NodeListOf<HTMLElement> {
  return document.querySelectorAll<HTMLElement>("[data-python-execution]");
}

export function getExecutionElements(panel: HTMLElement): ExecutionElements {
  const chartContainer = panel.querySelector<HTMLElement>(
    "[data-benchmark-chart]",
  );
  return {
    status: panel.querySelector("[data-status]"),
    results: panel.querySelector("[data-results]"),
    clearData: panel.querySelector("[data-clear-data]"),
    restoreOriginal: panel.querySelector("[data-restore-original]"),
    chartContainer,
    canvas: chartContainer?.querySelector("canvas") ?? null,
    legend: panel.querySelector("[data-benchmark-legend]"),
    minInput: panel.querySelector("[data-benchmark-min]"),
    maxInput: panel.querySelector("[data-benchmark-max]"),
    stepInput: panel.querySelector("[data-benchmark-step]"),
    codeContainer: panel.querySelector("[data-code]"),
    copyOriginal: panel.querySelector("[data-copy-original]"),
    copyCode: panel.querySelector("[data-copy-code]"),
    pasteCode: panel.querySelector("[data-paste-code]"),
    viewButtons: panel.querySelectorAll<HTMLButtonElement>(
      "[data-benchmark-view]",
    ),
    runButtons: panel.querySelectorAll<HTMLButtonElement>(
      "[data-run-tests], [data-run-benchmark]",
    ),
  };
}

export class PythonExecutionController {
  readonly elements: ExecutionElements;
  readonly state: ExecutionState;

  constructor(
    readonly panel: HTMLElement,
    readonly config: PythonExecutionConfig,
  ) {
    this.elements = getExecutionElements(panel);
    this.state = {
      currentCode: config.code,
      benchmarkRunning: false,
      stopBenchmark: false,
    };
    this.syncRestoreButton();
  }

  get code(): string {
    return this.state.currentCode;
  }

  set code(value: string) {
    this.state.currentCode = value;
    this.syncRestoreButton();
  }

  syncRestoreButton(): void {
    this.elements.restoreOriginal?.classList.toggle(
      "hidden",
      this.code === this.config.code,
    );
  }
}
