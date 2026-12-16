#!/usr/bin/env node
/* Makes an example graph for the served viewer page, with every line of game text replaced by a copyright mark.
 *   node build-dependency-graph.js <Fallout 2 folder> --include-base --export <graph.json>
 *   node build_demo_graph.js <graph.json> <id> "<title>"
 *   The id and title must also be listed in docs/examples/index.json. */
"use strict";
const fs = require("fs");
const path = require("path");
const source = path.join(__dirname, "..", "..", ".agents", "skills", "jookoi-fallout2-modder", "assets", "dependency-graph");
const { withoutText } = require(path.join(source, "export.js"));

const original = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const graph = withoutText(original);
const [, id, title] = process.argv.slice(2).length === 3 ? [null, ...process.argv.slice(3)] : [];
if (!title) throw new Error("usage: build_demo_graph.js <graph.json> <id> <title>");
graph.project = title;
/* text nodes keep their message ids; every line of game text becomes a copyright mark */
const mark = "© " + title;
original.nodes.forEach((node, i) => { if (node.lines) graph.nodes[i].lines = node.lines.map(([id]) => [id, mark]); });
original.edges.forEach((edge, i) => edge.evidence.forEach((item, j) => { if (item.text !== undefined) graph.edges[i].evidence[j].text = mark; }));
/* quest wording is game text: name each quest after the variable that tracks it */
const names = new Map(graph.nodes.map((node) => [node.id, node.label]));
for (const link of graph.edges.filter((edge) => edge.relation === "tracked by")) {
  const quest = graph.nodes.find((node) => node.id === link.from);
  const words = String(names.get(link.to)).replace(/^GVAR_/, "").replace(/_/g, " ").toLowerCase();
  if (quest && quest.kind === "quest") quest.label = words.charAt(0).toUpperCase() + words.slice(1);
}
const out = path.join(__dirname, "..", "..", "docs", "examples", id + ".json.gz");
fs.writeFileSync(out, require("zlib").gzipSync(JSON.stringify(graph), { level: 9 }));
console.log(out + " " + Math.round(fs.statSync(out).size / 1024) + " KB");
