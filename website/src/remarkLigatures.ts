type Node = { type?: string; value?: string; children?: Node[] };

const replacements = [
  ["<=>", "⇔"],
  ["<->", "↔"],
  ["<<-", "⇐"],
  ["-->", "⟶"],
  ["->>", "↠"],
  ["=>", "⇒"],
  ["->", "→"],
] as const;

function replaceOperators(value: string) {
  return replacements.reduce(
    (text, [operator, symbol]) => text.replaceAll(operator, symbol),
    value,
  );
}

function transform(node: Node) {
  if (node.type === "code" || node.type === "inlineCode") return;
  if ((node.type === "math" || node.type === "inlineMath") && node.value) {
    // Normalize set braces accidentally wrapped around complexity expressions.
    node.value = node.value.replace(
      /\\?\{\s*((?:O|Ω|Θ)\([^{}]*\))\s*\}/g,
      "$1",
    );
    return;
  }
  if (node.type === "text" && node.value)
    node.value = replaceOperators(node.value);
  node.children?.forEach(transform);
}

export function remarkLigatures() {
  return (tree: Node) => transform(tree);
}
