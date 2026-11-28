type Node = {
  type?: string;
  value?: string;
  name?: string;
  attributes?: Node[];
  children?: Node[];
};

const marker =
  /^\[!(info|warning|tip|success|fail|error|note|example|quote)\]([+-])?(?:\s+(.*))?$/i;

function transform(node: Node) {
  if (!node.children) return;
  const children: Node[] = [];
  for (const child of node.children) {
    const firstText = child.children?.[0]?.children?.[0]?.value;
    const match = child.type === "blockquote" && firstText?.match(marker);
    if (match) {
      const title =
        match[3] || match[1].charAt(0).toUpperCase() + match[1].slice(1);
      children.push({
        type: "mdxJsxFlowElement",
        name: "Callout",
        attributes: [
          {
            type: "mdxJsxAttribute",
            name: "type",
            value: match[1].toLowerCase(),
          },
          { type: "mdxJsxAttribute", name: "title", value: title },
        ],
        children: child.children?.slice(1) ?? [],
      });
    } else {
      transform(child);
      children.push(child);
    }
  }
  node.children = children;
}

export function remarkCallouts() {
  return (tree: Node) => transform(tree);
}
