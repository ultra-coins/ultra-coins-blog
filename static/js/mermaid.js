// Render mermaid diagrams (loaded only by pages that contain one).
//
// mermaid is loaded and run only when a diagram comes near the viewport, so
// that it does not block the page while the reader is still at the top.

const MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

// Draw diagrams at their natural size (scrolled horizontally if wider than the
// column) instead of shrinking them until the text is unreadable on phones.
const DIAGRAM_TYPES = [
  "flowchart", "sequence", "class", "state", "er", "gantt", "journey", "pie", "gitGraph", "mindmap",
  "timeline", "requirement", "c4", "quadrantChart", "xyChart", "sankey", "block", "packet",
  "architecture", "radar", "kanban",
];
const CONFIG = {
  startOnLoad: false,
  theme: "dark",
  ...Object.fromEntries(DIAGRAM_TYPES.map((type) => [type, { useMaxWidth: false }])),
};

let mermaidReady;
function loadMermaid() {
  mermaidReady ??= import(MERMAID_URL).then(({ default: mermaid }) => {
    mermaid.initialize(CONFIG);
    return mermaid;
  });
  return mermaidReady;
}

const observer = new IntersectionObserver(
  (entries) => {
    const nodes = entries.filter((entry) => entry.isIntersecting).map((entry) => entry.target);
    if (nodes.length > 0) {
      nodes.forEach((node) => observer.unobserve(node));
      loadMermaid().then((mermaid) => mermaid.run({ nodes }));
    }
  },
  { rootMargin: "800px 0px" },
);

for (const node of document.querySelectorAll("pre.mermaid")) {
  observer.observe(node);
}
