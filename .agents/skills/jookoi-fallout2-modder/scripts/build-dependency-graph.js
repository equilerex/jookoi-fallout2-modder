#!/usr/bin/env node
/* Builds the self-contained dependency graph page.
 *   node build-dependency-graph.js                      -> assets/dependency-graph-viewer.html (pick a folder in the page)
 *   node build-dependency-graph.js <project> [--out f]  -> snapshot with that project's graph embedded
 *   node build-dependency-graph.js <project> --export issues.md|issues.csv|graph.json
 *   node build-dependency-graph.js <project> --export tree.md --tree <node name> [--depth 3]
 * Issue lists leave out scripts nothing was found to use; --include-unused keeps them.
 * Options: --engine ce|sfall   --include-base
 *   --install-hooks   also add git hooks in <project> (a repository) that rebuild --out after
 *                     commit, merge, checkout and rebase; with --pre-commit, rebuild and stage it
 *                     into each commit instead */
"use strict";
const fs = require("fs");
const path = require("path");
const assets = path.join(__dirname, "..", "assets");
const source = path.join(assets, "dependency-graph");
const read = (...parts) => fs.readFileSync(path.join(...parts), "utf8");
const F2Scan = require(path.join(source, "scanner.js"));

function listFiles(folder, prefix = "", out = []) {
  for (const entry of fs.readdirSync(path.join(folder, prefix), { withFileTypes: true })) {
    const relative = prefix ? prefix + "/" + entry.name : entry.name;
    if (entry.isDirectory()) { if (entry.name !== ".git") listFiles(folder, relative, out); }
    else if (/\.(int|ssl|h|msg|lst|dat|map|gam|pro)$|(mods_order|quests|maps|city|worldmap)\.txt$/i.test(entry.name)) {
      const full = path.join(folder, relative);
      out.push({ path: relative, size: fs.statSync(full).size, read: async (start, end) => {
        const buffer = new Uint8Array(end - start);
        const handle = await fs.promises.open(full, "r");
        try { await handle.read(buffer, 0, buffer.length, start); } finally { await handle.close(); }
        return buffer;
      } });
    }
  }
  return out;
}

/* Rebuild the graph whenever git moves the working copy. Existing hooks are kept. */
function installHooks(project, out, engine, commitIt, includeBase) {
  const run = (...a) => require("child_process").execFileSync("git", ["-C", project, ...a], { encoding: "utf8" }).trim();
  const top = run("rev-parse", "--show-toplevel");
  const hooks = path.resolve(top, run("rev-parse", "--git-path", "hooks"));
  const target = path.resolve(top, out);
  const inside = path.relative(top, target).replace(/\\/g, "/");
  if (commitIt && inside.startsWith("..")) throw new Error("--pre-commit needs --out inside the repository");
  const quote = (value) => "'" + value.replace(/\\/g, "/").replace(/'/g, "'\\''") + "'";
  const marker = "# fallout2-dependency-graph";
  let line = "node " + quote(__filename) + " . --out " + quote(inside.startsWith("..") ? target : inside) + " --engine " + engine + (includeBase ? " --include-base" : "") + " >/dev/null";
  if (commitIt) line += " && git add -- " + quote(inside);
  fs.mkdirSync(hooks, { recursive: true });
  for (const name of commitIt ? ["pre-commit"] : ["post-commit", "post-merge", "post-checkout", "post-rewrite"]) {
    const file = path.join(hooks, name);
    let body = fs.existsSync(file) ? fs.readFileSync(file, "utf8") : "#!/bin/sh\n";
    /* a shell line would break a hook written in another language */
    if (!/^#!.*\b(ba|da|z)?sh\b/.test(body)) {
      console.error("not a shell hook, left unchanged: " + file + "\nrun this from it yourself: " + line);
      continue;
    }
    body = body.split("\n").filter((l) => !l.endsWith(marker)).join("\n").replace(/\n*$/, "\n");
    /* right after the shebang, so an "exit" further down cannot skip it */
    const [first, ...rest] = body.split("\n");
    fs.writeFileSync(file, [first, line + "  " + marker, ...rest].join("\n"), { mode: 0o755 });
    console.log("hook " + file);
  }
}

async function main() {
  const args = process.argv.slice(2);
  const option = (name) => { const at = args.indexOf(name); return at < 0 ? undefined : args.splice(at, 2)[1]; };
  const out = option("--out"), engine = option("--engine") || "ce";
  const all = args.includes("--include-unused") && args.splice(args.indexOf("--include-unused"), 1);
  const exportTo = option("--export"), treeOf = option("--tree"), depth = Number(option("--depth") || 3);
  const includeBase = args.includes("--include-base");
  const project = args.find((arg) => !arg.startsWith("--"));
  if (engine !== "ce" && engine !== "sfall") throw new Error("--engine is ce or sfall, not " + engine);
  if (args.includes("--install-hooks")) {
    if (!project || !out) throw new Error("--install-hooks needs <repository> and --out <file.html>");
    installHooks(project, out, engine, args.includes("--pre-commit"), includeBase);
  }
  const apiTsv = read(assets, "api-index.tsv");

  let snapshot = null;
  if (project) {
    if (!out && !exportTo) throw new Error("give --out <file.html> or --export <file.md|.csv|.json> with a project folder");
    snapshot = await F2Scan.scanProject(listFiles(project), { apiTsv, engine, includeBase, project: path.basename(path.resolve(project)) });
  }
  if (exportTo) {
    const F2Export = require(path.join(source, "export.js"));
    const type = path.extname(exportTo).toLowerCase();
    if (treeOf && type !== ".md") throw new Error("--tree writes Markdown, name the file .md");
    const write = { ".md": () => (treeOf ? F2Export.tree(snapshot, treeOf, depth) : F2Export.issuesMarkdown(snapshot, Boolean(all))), ".csv": () => F2Export.issuesCsv(snapshot, Boolean(all)), ".json": () => JSON.stringify(snapshot) }[type];
    if (!snapshot || !write) throw new Error("--export needs a project folder and a .md, .csv or .json file name");
    fs.writeFileSync(exportTo, write());
    console.log(exportTo);
    if (!out) return;
  }
  const embed = (value) => JSON.stringify(value).replace(/</g, "\\u003c");
  const pack = (value) => (value ? require("zlib").gzipSync(JSON.stringify(value)).toString("base64") : null);
  const script = (body) => "<script>\n" + body.replace(/<\/script/gi, "<\\/script") + "\n</script>";
  const scripts = [
    read(assets, "vendor", "graphology-0.26.0.umd.min.js"),
    read(assets, "vendor", "sigma-4.1.1.min.js"),
    "/* licenses\n" + read(assets, "vendor", "sigma-and-graphology-LICENSES.txt").replace(/\*\//g, "* /") + "*/",
    read(source, "themes.js"),
    read(source, "story.js"),
    read(source, "scanner.js"),
    read(source, "export.js"),
    read(source, "layout.js"),
    "const F2_API_TSV = " + embed(apiTsv) + ";\nconst F2_SNAPSHOT = " + embed(pack(snapshot)) + ";",
    read(source, "app.js"),
  ].map(script).join("\n");

  const target = !out ? path.join(assets, "dependency-graph-viewer.html") : args.includes("--install-hooks") ? path.resolve(project, out) : out;
  fs.writeFileSync(target, read(source, "app.html").replace("<!--SCRIPTS-->", () => scripts));
  console.log(target + " " + (fs.statSync(target).size / 1e6).toFixed(1) + " MB");
  if (snapshot) {
    const tally = (list, key) => list.reduce((m, x) => ((m[x[key]] = (m[x[key]] || 0) + 1), m), {});
    console.log(JSON.stringify({ nodes: tally(snapshot.nodes, "kind"), status: tally(snapshot.nodes, "status"), edges: tally(snapshot.edges, "relation"), coverage: snapshot.coverage }, null, 1));
  }
}

main().catch((error) => { console.error(error.message); process.exit(1); });
