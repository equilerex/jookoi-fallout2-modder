#!/usr/bin/env node
/* Rescans every example's game or mod folder and rewrites docs/examples/<id>.json.gz.
 *   node rebuild_demo_graphs.js [id ...]
 * Folders on this machine are read from demo_graphs.local.json next to this file (not in git),
 * see demo_graphs.local.example.json. Titles come from docs/examples/index.json.
 * The restoration example also needs Python and the compiler, to build its sources. */
"use strict";
const fs = require("fs");
const os = require("os");
const path = require("path");
const zlib = require("zlib");
const { spawnSync } = require("child_process");

const repo = path.join(__dirname, "..", "..");
const scripts = path.join(repo, ".agents", "skills", "jookoi-fallout2-modder", "scripts");
const examples = path.join(repo, "docs", "examples");
const local = path.join(__dirname, "demo_graphs.local.json");
if (!fs.existsSync(local)) throw new Error("copy demo_graphs.local.example.json to " + local + " and set the folders");
const folders = JSON.parse(fs.readFileSync(local, "utf8"));
const work = fs.mkdtempSync(path.join(os.tmpdir(), "f2-demo-"));

function run(command, args, allowed = [0]) {
  const result = spawnSync(command, args, { stdio: ["ignore", "pipe", "inherit"], encoding: "utf8", maxBuffer: 1 << 26 });
  if (result.error || !allowed.includes(result.status)) throw new Error(command + " " + args[0] + " failed: " + (result.error ? result.error.message : "exit " + result.status));
}

/* how each example is scanned: project folder first, then its options */
const recipes = {
  fallout2: () => [folders.fallout2, "--engine", "ce", "--include-base"],
  olympus: () => [folders.olympus, "--engine", "sfall", "--include-base"],
  restoration: () => {
    const built = path.join(work, "restoration-build");
    /* exit 1: some sources did not compile, the rest is usable */
    run("python", [path.join(scripts, "build_sources.py"), folders.restoration, "--output", built], [0, 1]);
    return [path.join(folders.restoration, "data"), "--add", path.join(folders.restoration, "scripts_src"), "--compiled", built,
      "--game-dir", folders.fallout2, "--engine", "sfall", "--include-base"];
  },
  sonora: () => [folders.sonora, "--exclude", "BIS_mapper", "--engine", "sfall"],
};

const count = (file) => {
  if (!fs.existsSync(file)) return "new";
  const graph = JSON.parse(zlib.gunzipSync(fs.readFileSync(file)));
  return graph.nodes.length + " nodes, " + graph.edges.length + " edges";
};

const listed = JSON.parse(fs.readFileSync(path.join(examples, "index.json"), "utf8"));
const wanted = process.argv.slice(2);
const unknown = wanted.filter((id) => !listed.some((example) => example.id === id));
if (unknown.length) throw new Error("not in index.json: " + unknown.join(", "));
const failed = [];
for (const { id, title } of listed.filter((example) => !wanted.length || wanted.includes(example.id))) {
  try {
    if (!recipes[id]) throw new Error("no recipe in rebuild_demo_graphs.js");
    const missing = [id, ...(id === "restoration" ? ["fallout2"] : [])].filter((key) => !folders[key] || !fs.existsSync(folders[key]));
    if (missing.length) throw new Error("folder not set or not there: " + missing.join(", "));
    const out = path.join(examples, id + ".json.gz"), before = count(out), exported = path.join(work, id + ".json");
    run(process.execPath, [path.join(scripts, "build-dependency-graph.js"), ...recipes[id](), "--export", exported]);
    run(process.execPath, [path.join(__dirname, "build_demo_graph.js"), exported, id, title]);
    console.log(id + ": " + before + " -> " + count(out));
  } catch (error) {
    failed.push(id);
    console.error(id + ": " + error.message);
  }
}
fs.rmSync(work, { recursive: true, force: true });
if (failed.length) process.exit(1);
