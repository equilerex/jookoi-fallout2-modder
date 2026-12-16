/* Scan results as files: issues (.md, .csv), the whole graph (.json), one node's dependency tree. */
(function (root) {
  "use strict";
  const HUB = 20;
  const FOLLOW = new Set(["uses message file", "references", "missing ID", "reads", "sets", "tracked by", "registers hook", "includes", "has script", "in town"]);

  const issues = (data) => data.nodes.filter((n) => n.kind === "script").flatMap((node) => node.findings
    .filter((f) => f.severity !== "not-checked")
    .map((f) => ({ severity: f.severity, check: f.check, script: node.label, description: node.title || "", on_a_map: node.props.on_a_map || "", procedure: f.procedure || "", offset: f.offset === undefined ? "" : "0x" + f.offset.toString(16), message: f.message, file: node.props.file || "" })))
    .sort((a, b) => a.severity.localeCompare(b.severity) || a.check.localeCompare(b.check) || a.script.localeCompare(b.script));

  function issuesMarkdown(data) {
    const all = issues(data);
    const partial = data.nodes.filter((n) => n.findings.some((f) => f.severity === "not-checked")).length;
    const out = ["# Issues: " + data.project, "", "Engine: " + data.engine + ". " + new Set(all.map((i) => i.script)).size + " scripts with issues, " + all.length + " findings.", "",
      "Static findings from reading the files. Whether the game reaches the code is not checked.", ""];
    for (const check of [...new Set(all.map((i) => i.check))]) {
      const rows = all.filter((i) => i.check === check);
      out.push("## " + check + " (" + rows.length + ")", "");
      let script = "";
      for (const i of rows) {
        if (i.script !== script) {
          script = i.script;
          out.push("- **" + script + "**" + (i.description ? ": " + i.description : "") + (i.on_a_map.startsWith("no") ? " (on no map, may be unused)" : ""));
        }
        out.push("  - " + i.severity + ": " + i.message + (i.procedure ? " (`" + i.procedure + "` " + i.offset + ")" : ""));
      }
      out.push("");
    }
    out.push("## Coverage", "", ...data.coverage.map((c) => "- " + c.domain + ": " + c.status + ". " + c.detail), "- partly checked nodes (values built at run time): " + partial, "");
    return out.join("\n");
  }

  function issuesCsv(data) {
    const columns = ["severity", "check", "script", "description", "on_a_map", "procedure", "offset", "message", "file"];
    /* a leading = + - @ would run as a formula in a spreadsheet */
    const cell = (value) => '"' + String(value).replace(/^([=+\-@])/, "'$1").replace(/"/g, '""') + '"';
    return [columns.join(","), ...issues(data).map((i) => columns.map((c) => cell(i[c])).join(","))].join("\r\n") + "\r\n";
  }

  /* Indented list of everything the start node is tied to. Each node is expanded once, and things
   * shared by many are named but not expanded, so the tree ends. */
  function tree(data, start, depth) {
    const nodes = new Map(data.nodes.map((n) => [n.id, n]));
    const links = new Map(data.nodes.map((n) => [n.id, []]));
    for (const link of data.edges) {
      links.get(link.from).push(link);
      links.get(link.to).push(link);
    }
    const first = nodes.get(start) || data.nodes.find((n) => n.label.toLowerCase() === String(start).toLowerCase());
    if (!first) throw new Error("no node named " + start);
    const name = (n) => n.kind + " **" + n.label + "**" + (n.title ? " (" + n.title + ")" : "");
    const out = ["# Dependency tree: " + first.label, "", data.project + ", " + data.engine + ", " + depth + " levels.", "", "- " + name(first)];
    const seen = new Set([first.id]);
    /* level by level, so each node sits at its shortest distance, then printed as a tree */
    const children = new Map();
    let frontier = [first.id];
    for (let level = 1; level <= depth; level++) {
      const next = [];
      for (const id of frontier) {
        const own = links.get(id).filter((l) => FOLLOW.has(l.relation) || (level === 1 && l.relation === "calls"));
        if (id !== first.id && own.length > HUB) { children.set(id, "shared"); continue; }
        const rows = [];
        for (const link of own) {
          const other = link.from === id ? link.to : link.from;
          if (seen.has(other)) continue;
          seen.add(other);
          next.push(other);
          rows.push({ id: other, relation: (link.from === id ? "" : "← ") + link.relation });
        }
        children.set(id, rows.sort((a, b) => a.relation.localeCompare(b.relation) || nodes.get(a.id).label.localeCompare(nodes.get(b.id).label)));
      }
      frontier = next;
    }
    const print = (id, indent) => {
      const rows = children.get(id);
      if (!Array.isArray(rows)) return;
      const calls = rows.filter((row) => row.relation === "calls").map((row) => nodes.get(row.id).label);
      for (const row of rows.filter((r) => r.relation !== "calls")) {
        out.push(indent + "- " + row.relation + ": " + name(nodes.get(row.id)) + (children.get(row.id) === "shared" ? " (more than " + HUB + " links, not expanded)" : ""));
        print(row.id, indent + "  ");
      }
      if (calls.length) out.push(indent + "- calls " + calls.length + " engine functions: " + calls.join(", "));
    };
    print(first.id, "  ");
    return out.join("\n") + "\n";
  }

  /* The same graph without anything quoted from the game's text. */
  function withoutText(data) {
    const copy = JSON.parse(JSON.stringify(data, (key, value) => (key === "lines" || key === "text" || key === "title" ? undefined : value)));
    for (const node of copy.nodes) if (node.kind === "quest") node.label = "quest " + node.id.slice(6);
    return copy;
  }

  /* The same scan without the faults of scripts that no map uses. */
  const withoutUnused = (data) => ({ ...data, nodes: data.nodes.map((n) => (String(n.props.on_a_map).startsWith("no") ? { ...n, findings: n.findings.filter((f) => f.severity === "not-checked") } : n)) });

  const api = { issues, issuesMarkdown, issuesCsv, tree, withoutText, withoutUnused };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.F2Export = api;
})(typeof globalThis === "object" ? globalThis : this);
