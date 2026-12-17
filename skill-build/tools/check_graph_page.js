#!/usr/bin/env node
/* Browser check for the dependency graph page, in a private headless Chrome, network offline.
 *   node check_graph_page.js <page.html> --shots <dir> [--folder <project>] [--chrome <exe>]
 * --folder uses the page's folder picker, so it also tests scanning inside the browser.
 * Needs Node 22+ (global WebSocket). */
"use strict";
const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawn } = require("child_process");
const { pathToFileURL } = require("url");

const args = process.argv.slice(2);
const option = (name) => { const at = args.indexOf(name); return at < 0 ? undefined : args.splice(at, 2)[1]; };
const shots = option("--shots"), folder = option("--folder");
const chrome = option("--chrome") || process.env.CHROME_PATH || [
  path.join(process.env.ProgramFiles || "", "Google/Chrome/Application/chrome.exe"),
  path.join(process.env["ProgramFiles(x86)"] || "", "Microsoft/Edge/Application/msedge.exe"),
  "/usr/bin/google-chrome",
].find((file) => fs.existsSync(file));
const page = args[0];
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));

async function main() {
  if (!page || !shots || !chrome) throw new Error("usage: check_graph_page.js <page.html> --shots <dir> [--folder <project>] [--chrome <exe>]");
  fs.mkdirSync(shots, { recursive: true });
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "graph-check-"));
  const browser = spawn(chrome, ["--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + profile, "--window-size=1600,900", "--enable-unsafe-swiftshader", "--no-first-run", "about:blank"], { stdio: "ignore" });
  try {
    const portFile = path.join(profile, "DevToolsActivePort");
    for (let waited = 0; !fs.existsSync(portFile); waited += 100) {
      if (waited > 30000 || browser.exitCode !== null) throw new Error("the browser did not start: " + chrome);
      await sleep(100);
    }
    await sleep(300);
    const port = fs.readFileSync(portFile, "utf8").split("\n")[0];
    const target = (await (await fetch("http://127.0.0.1:" + port + "/json")).json()).find((t) => t.type === "page");
    const socket = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((done, fail) => {
      socket.onopen = done;
      setTimeout(() => fail(new Error("no answer from the browser's debug socket")), 30000).unref();
    });
    let id = 0;
    const waiting = new Map(), errors = [], requests = [];
    socket.onmessage = ({ data }) => {
      const message = JSON.parse(data);
      if (message.id) return waiting.get(message.id)(message);
      if (message.method === "Runtime.exceptionThrown") errors.push(message.params.exceptionDetails.exception?.description || message.params.exceptionDetails.text);
      if (message.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(message.params.type)) errors.push(message.params.args.map((a) => a.value || a.description).join(" "));
      if (message.method === "Network.requestWillBeSent" && !/^(file|data|blob):/.test(message.params.request.url)) requests.push(message.params.request.url);
    };
    const send = (method, params = {}) => new Promise((done, fail) => {
      waiting.set(++id, (m) => (m.error ? fail(new Error(method + ": " + m.error.message)) : done(m.result)));
      socket.send(JSON.stringify({ id, method, params }));
    });
    const run = async (expression) => {
      const result = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
      if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text);
      return result.result.value;
    };
    const shot = async (name) => {
      await sleep(900);
      fs.writeFileSync(path.join(shots, name + ".png"), Buffer.from((await send("Page.captureScreenshot")).data, "base64"));
    };
    const mouse = (type, x, y, extra) => send("Input.dispatchMouseEvent", { type, x, y, button: "left", buttons: type === "mouseReleased" ? 0 : 1, clickCount: 1, ...extra });

    for (const domain of ["Runtime", "Page", "Network", "DOM"]) await send(domain + ".enable");
    await send("Network.emulateNetworkConditions", { offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0 });
    const started = Date.now();
    await send("Page.navigate", { url: /^https?:/.test(page) ? page : pathToFileURL(path.resolve(page)).href });
    await sleep(500);
    while ((await run("document.readyState")) !== "complete") await sleep(100);
    if (folder) {
      const { root } = await send("DOM.getDocument");
      const { nodeId } = await send("DOM.querySelector", { nodeId: root.nodeId, selector: "#folder" });
      await send("DOM.setFileInputFiles", { nodeId, files: [path.resolve(folder)] });
    }
    while (!(await run("!!window.f2graph"))) {
      if (Date.now() - started > 120000) throw new Error("graph never loaded: " + (await run("document.getElementById('empty').textContent")) + " " + errors.join("\n"));
      await sleep(200);
    }
    const report = { loadMs: Date.now() - started };
    report.title = await run("document.getElementById('title').textContent");
    await shot("1-overview");
    await run("document.getElementById('empty').hidden = true; document.querySelector('[data-view=all]').click()");

    report.frameMs = await run(`(async () => { const c = f2graph.renderer.getCamera(); const t = performance.now(); let n = 0;
      while (performance.now() - t < 2000) { c.setState({ x: 0.5 + Math.sin(n / 10) / 20 }); await new Promise(requestAnimationFrame); n++; }
      c.setState({ x: 0.5 }); return Math.round((performance.now() - t) / n); })()`);

    /* real mouse drag on the busiest function node */
    const positions = "JSON.stringify(f2graph.graph.mapNodes((n, a) => [a.x, a.y]))";
    const before = await run(positions);
    const spot = await run(`(() => { const g = f2graph.graph; const id = g.nodes().filter(n => n.startsWith('api:')).sort((a, b) => g.degree(b) - g.degree(a))[0];
      const p = f2graph.renderer.graphToViewport(g.getNodeAttributes(id)); const box = document.getElementById('graph').getBoundingClientRect();
      return { id, x: p.x + box.x, y: p.y + box.y, before: [g.getNodeAttribute(id, 'x'), g.getNodeAttribute(id, 'y')] }; })()`);
    await mouse("mouseMoved", spot.x, spot.y, { buttons: 0 });
    await sleep(200);
    await mouse("mousePressed", spot.x, spot.y);
    for (let step = 1; step <= 8; step++) { await mouse("mouseMoved", spot.x + step * 15, spot.y + step * 8); await sleep(30); }
    await mouse("mouseReleased", spot.x + 120, spot.y + 64);
    report.dragged = before !== (await run(positions));

    await run(`(() => { const s = document.getElementById('search'); s.value = 'khansi19'; s.dispatchEvent(new Event('input')); })()`);
    await shot("2-search");
    await run("document.querySelector('#results button')?.click()");
    await shot("3-selected");
    await run("[...document.querySelectorAll('#details .bar button')].find(b => b.textContent === 'Neighbours')?.click()");
    await shot("4-neighbours");
    report.overlapsInNeighbours = await run("(() => { const seen = new Set(); let n = 0; f2graph.graph.forEachNode((id, a) => { if (a.hidden) return; const k = Math.round(a.x) + ',' + Math.round(a.y); if (seen.has(k)) n++; seen.add(k); }); return n; })()");
    /* tick exactly this node kind; "" ticks all */
    const only = (kind) => run("(() => { document.getElementById('leave-focus').click(); f2graph.select(null); const names = () => [...document.querySelectorAll('#kinds label')]; for (let i = 0; i < names().length; i++) { const row = names()[i], box = row.querySelector('input'), want = " + JSON.stringify(kind).replace(/"/g, "'") + " === '' || row.querySelector('.grow').textContent === " + JSON.stringify(kind).replace(/"/g, "'") + "; if (box.checked !== want) box.click(); } })()");
    await only("api");
    let t = Date.now();
    await run("document.querySelector('#kinds label input').click()");
    report.oneFilterClickMs = Date.now() - t;
    await run("document.querySelector('#kinds label input').click()");
    await shot("5-only-functions");
    await only("script");
    await shot("6-only-scripts");
    await only("");
    await run("document.getElementById('problems').click()");
    await shot("7-problems");

    /* story features; skipped when the project has no quests */
    const hasQuests = await run("(document.getElementById('problems').click(), document.querySelector('[data-view=story]').click(), f2graph.data.nodes.some(n => n.kind === 'quest'))");
    await shot("8-story");
    if (hasQuests) {
      report.quest = await run(`(() => { const d = f2graph.data, q = d.nodes.filter(n => n.kind === 'quest' && n.town && n.town.startsWith('Arroyo'))[0] || d.nodes.find(n => n.kind === 'quest');
        const v = d.edges.find(e => e.from === q.id && e.relation === 'tracked by').to;
        f2graph.reveal(q.id);
        return { quest: q.label, town: q.town, variable: d.nodes.find(n => n.id === v).label, sets: d.edges.filter(e => e.to === v && e.relation === 'sets').map(e => e.from.slice(7)).slice(0, 8) }; })()`);
      await shot("9-quest");
      report.connected = await run("(() => { document.getElementById('linked').click(); return document.getElementById('linked-count').textContent; })()");
      await shot("9b-interconnected");
      await run("document.getElementById('linked').click()");
      await run("[...document.querySelectorAll('#details .bar button')].find(b => b.textContent === 'Chain 3').click()");
      await shot("10-chain");
      report.path = await run(`(() => { const d = f2graph.data; document.getElementById('leave-focus').click();
        const q = d.nodes.find(n => n.kind === 'quest' && n.town && n.town.startsWith('Arroyo')) || d.nodes.find(n => n.kind === 'quest');
        const t = d.nodes.filter(n => n.kind === 'town' && n.label !== q.town)[1];
        f2graph.startPath(q.id); f2graph.tracePath(t.id);
        return [q.label, t.label, document.getElementById('trace').textContent, [...document.querySelectorAll('#details .link')].map(b => b.textContent)]; })()`);
      await shot("11-path");
      await run("(() => { document.getElementById('leave-focus').click(); const l = document.getElementById('location'); l.value = [...l.options].find(o => o.textContent === 'Elko')?.value || l.options[1].value; l.dispatchEvent(new Event('change')); })()");
      await shot("12-location");
      await run("(() => { const l = document.getElementById('location'); l.value = ''; l.dispatchEvent(new Event('change')); const s = document.getElementById('search'); s.value = 'vault'; s.dispatchEvent(new Event('input')); })()");
      await shot("13-text-search");
      await run("[...document.querySelectorAll('#results h3 ~ button')][0]?.click()");
      await shot("14-dialog");
    }
    report.exports = await run("(() => { const q = f2graph.data.nodes.find(n => n.kind === 'script'); f2graph.select(q.id); return ['issues.md', 'issues.csv', 'tree.md', 'graph.json'].map(k => k + ' ' + f2graph.exported(k).length); })()");
    const summary = "document.querySelector('#findings p').textContent";
    report.unusedToggle = [await run(summary), await run("(document.getElementById('hide-unused').click(), " + summary + ")")];
    await run("document.getElementById('hide-unused').click()");
    await run("(() => { const n = f2graph.data.nodes.find(n => n.label.toLowerCase() === 'morc26a') || f2graph.data.nodes.find(n => n.kind === 'script' && n.title) || f2graph.data.nodes.find(n => n.kind === 'script'); window.hovered = n.id; f2graph.select(n.id); f2graph.setFocus(n.id, 1); })()");
    await sleep(1500);
    const over = await run("(() => { const p = f2graph.renderer.graphToViewport(f2graph.graph.getNodeAttributes(window.hovered)), box = document.getElementById('graph').getBoundingClientRect(); return { x: p.x + box.x, y: p.y + box.y }; })()");
    await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: over.x, y: over.y });
    await sleep(600);
    report.hoverTip = await run("document.getElementById('tip').hidden ? null : document.getElementById('tip').innerText");
    await shot("16-hover");
    const saved = path.join(shots, "saved.html");
    fs.writeFileSync(saved, await run("f2graph.standalone(true)"));
    report.savedMB = +(fs.statSync(saved).size / 1e6).toFixed(1);
    const wait = async () => { await sleep(500); const t0 = Date.now(); while (!(await run("!!window.f2graph").catch(() => false))) { if (Date.now() - t0 > 60000) return false; await sleep(200); } return true; };
    if (folder) {
      await send("Page.reload");
      report.restoredAfterReload = await wait();
    }
    await send("Page.navigate", { url: pathToFileURL(path.resolve(saved)).href });
    report.savedFileOpens = (await wait()) && (await run("f2graph.data.nodes.length"));
    await shot("15-saved-file");
    report.errors = errors.slice(0, 10);
    report.networkRequests = requests;
    console.log(JSON.stringify(report, null, 1));
    socket.close();
  } finally {
    browser.kill();
    await sleep(500);
    try { fs.rmSync(profile, { recursive: true, force: true }); } catch {}
  }
}

main().catch((error) => { console.error(error.message); process.exit(1); });
