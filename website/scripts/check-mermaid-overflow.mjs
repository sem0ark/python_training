#!/usr/bin/env node

import { execFile } from "node:child_process";
import { mkdtemp, readdir, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { dirname, relative, resolve } from "node:path";
import { promisify } from "node:util";
import { createRequire } from "node:module";

const execFileAsync = promisify(execFile);
const root = resolve(dirname(new URL(import.meta.url).pathname), "..");
const diagramsDir = resolve(root, "diagrams");
const mmdc = resolve(root, "node_modules/.bin/mmdc");
const tolerance = 0.5;
const messageWidthLimit = 360;

// Mermaid CLI already brings Puppeteer, so inspect the rendered SVG without a new dependency.
const require = createRequire(import.meta.url);
const cliEntry = require.resolve("@mermaid-js/mermaid-cli");
const puppeteer = (
  await import(require.resolve("puppeteer", { paths: [cliEntry] }))
).default;
const requested = process.argv
  .slice(2)
  .map((file) => resolve(process.cwd(), file));
const sources = requested.length
  ? requested
  : (await readdir(diagramsDir))
      .filter((file) => file.endsWith(".mmd"))
      .sort()
      .map((file) => resolve(diagramsDir, file));

const browser = await puppeteer.launch({
  headless: true,
  args: ["--no-sandbox"],
});
const failures = [];

try {
  for (const source of sources) {
    const work = await mkdtemp(resolve(tmpdir(), "mermaid-overflow-"));
    const output = resolve(work, "diagram.svg");
    try {
      await execFileAsync(mmdc, ["-i", source, "-o", output], { cwd: root });
      const svg = await readFile(output, "utf8");
      const page = await browser.newPage();
      await page.setContent(`<body>${svg}</body>`);
      const issues = await page.evaluate((options) => {
        const { tolerance: limit, messageWidthLimit } = options;
        const svgElement = document.querySelector("svg");
        const toBounds = (element) => {
          const box = element.getBBox();
          const matrix = element.getCTM();
          const points = [
            new DOMPoint(box.x, box.y),
            new DOMPoint(box.x + box.width, box.y),
            new DOMPoint(box.x, box.y + box.height),
            new DOMPoint(box.x + box.width, box.y + box.height),
          ].map((point) => point.matrixTransform(matrix));
          return {
            left: Math.min(...points.map((point) => point.x)),
            top: Math.min(...points.map((point) => point.y)),
            right: Math.max(...points.map((point) => point.x)),
            bottom: Math.max(...points.map((point) => point.y)),
          };
        };
        const viewBox = svgElement.viewBox.baseVal;
        const rootBounds = {
          left: viewBox.x,
          top: viewBox.y,
          right: viewBox.x + viewBox.width,
          bottom: viewBox.y + viewBox.height,
        };
        const directions = (bounds, container) =>
          [
            ["left", container.left - bounds.left],
            ["right", bounds.right - container.right],
            ["top", container.top - bounds.top],
            ["bottom", bounds.bottom - container.bottom],
          ]
            .filter(([, amount]) => amount > limit)
            .map(
              ([direction, amount]) => `${direction} (${amount.toFixed(1)}px)`,
            );

        return [...svgElement.querySelectorAll("text")].flatMap((text) => {
          const bounds = toBounds(text);
          let container = rootBounds;
          const textClass = text.getAttribute("class") || "";
          const canHaveContainer =
            /actor-box|noteText|nodeLabel/.test(textClass);
          if (canHaveContainer) {
            for (
              let parent = text.parentElement;
              parent;
              parent = parent.parentElement
            ) {
              for (const shape of parent.children) {
                if (shape.tagName !== "rect") continue;
                container = toBounds(shape);
                break;
              }
              if (container !== rootBounds) break;
            }
          }

          const overflow = directions(bounds, container);
          const viewportOverflow = directions(bounds, rootBounds);
          const label = text.textContent.trim().replace(/\s+/g, " ");
          const issues = [];
          if (overflow.length) {
            issues.push({
              label,
              element: text.getAttribute("class") || text.id || "text",
              directions: overflow,
              viewportDirections: viewportOverflow,
            });
          }
          if (textClass.includes("messageText")) {
            const width = bounds.right - bounds.left;
            if (width > messageWidthLimit + limit) {
              issues.push({
                label,
                element: "message-width",
                directions: [`width (${width.toFixed(1)}px)`],
                viewportDirections: [],
              });
            }
          }
          return issues;
        });
      }, { tolerance, messageWidthLimit });
      await page.close();

      if (issues.length) {
        for (const issue of issues) {
          failures.push(issue);
          console.log(
             `${relative(process.cwd(), source)}: ${issue.element} ${JSON.stringify(issue.label)} -> ${issue.directions.join(", ")}${issue.viewportDirections.length ? `; viewport: ${issue.viewportDirections.join(", ")}` : ""}`,
          );
        }
      } else {
        console.log(`${relative(process.cwd(), source)}: OK`);
      }
    } finally {
      await rm(work, { recursive: true, force: true });
    }
  }
} finally {
  await browser.close();
}

if (failures.length) {
  console.error(`\n${failures.length} confirmed Mermaid SVG overflow(s).`);
  process.exitCode = 1;
}
