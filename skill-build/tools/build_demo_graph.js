#!/usr/bin/env node
/* Makes the example graph the viewer page opens with, from a Fallout 2 install, without any game text.
 *   node build-dependency-graph.js <Fallout 2 folder> --include-base --export <graph.json>
 *   node build_demo_graph.js <graph.json> */
"use strict";
const fs = require("fs");
const path = require("path");
const source = path.join(__dirname, "..", "..", ".agents", "skills", "jookoi-fallout2-modder", "assets", "dependency-graph");
const { withoutText } = require(path.join(source, "export.js"));

const graph = withoutText(JSON.parse(fs.readFileSync(process.argv[2], "utf8")));
graph.project = "Fallout 2 example";
/* quest wording is game text: name each quest after the variable that tracks it */
const names = new Map(graph.nodes.map((node) => [node.id, node.label]));
for (const link of graph.edges.filter((edge) => edge.relation === "tracked by")) {
  const quest = graph.nodes.find((node) => node.id === link.from);
  const words = String(names.get(link.to)).replace(/^GVAR_/, "").replace(/_/g, " ").toLowerCase();
  if (quest && quest.kind === "quest") quest.label = words.charAt(0).toUpperCase() + words.slice(1);
}
const out = path.join(__dirname, "..", "..", "docs", "demo-fallout2.json.gz");
fs.writeFileSync(out, require("zlib").gzipSync(JSON.stringify(graph), { level: 9 }));
console.log(out + " " + Math.round(fs.statSync(out).size / 1024) + " KB");
