// Drive the Power BI Modeling MCP against the one open Power BI Desktop.
// usage: node scripts/mcp.mjs <tool> '<json request>' [<tool> '<json>' ...]
//        node scripts/mcp.mjs --file req.json      (req.json: [{"tool":..,"request":{..}}])
//        node scripts/mcp.mjs --capture checks.json out.csv   (run each check's "dax", write name,value)
// Exits 1 if no/multiple Desktop instances, on timeout, or on any tool error.
import { spawn } from "node:child_process";
import { readdirSync, existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const TIMEOUT = Number(process.env.MCP_TIMEOUT_MS ?? 600000);
const die = (msg) => { console.error(msg); process.exit(1); };

function findExe() {
  const cache = join(process.env.LOCALAPPDATA, "npm-cache", "_npx");
  const rel = ["node_modules", "@microsoft", "powerbi-modeling-mcp-win32-x64", "dist", "powerbi-modeling-mcp.exe"];
  for (const h of existsSync(cache) ? readdirSync(cache) : []) {
    const p = join(cache, h, ...rel);
    if (existsSync(p)) return p;
  }
  die("MCP exe not found. Run once: npx -y @microsoft/powerbi-modeling-mcp@1.0.1 --help");
}

const capture = process.argv[2] === "--capture" ? { checks: JSON.parse(readFileSync(process.argv[3], "utf8")), out: process.argv[4] } : null;

function parseCalls(argv) {
  if (capture) return capture.checks.map((c) => ({ tool: "dax_query_operations", request: { operation: "Execute", query: c.dax }, name: c.name }));
  if (argv[0] === "--file") return JSON.parse(readFileSync(argv[1], "utf8"));
  if (argv.length === 0 || argv.length % 2) die("usage: mcp.mjs <tool> '<json>' [...] | --file req.json");
  const calls = [];
  for (let i = 0; i < argv.length; i += 2) calls.push({ tool: argv[i], request: JSON.parse(argv[i + 1]) });
  return calls;
}

const calls = parseCalls(process.argv.slice(2));
const proc = spawn(findExe(), ["--start"], { env: { ...process.env, PBI_MODELING_MCP_ACCEPT_EULA: "true" } });
proc.stderr.resume();
proc.on("exit", (c) => die(`MCP server exited (${c})`));

let buf = "", nextId = 0;
const pending = new Map();
proc.stdout.on("data", (d) => {
  buf += d;
  const lines = buf.split("\n");
  buf = lines.pop();
  for (const l of lines) {
    let m; try { m = JSON.parse(l); } catch { continue; }
    pending.get(m.id)?.(m); pending.delete(m.id);
  }
});
const rpc = (method, params) => new Promise((res, rej) => {
  const id = ++nextId;
  const t = setTimeout(() => rej(new Error(`timeout after ${TIMEOUT} ms: ${method} ${params?.name ?? ""}`)), TIMEOUT);
  pending.set(id, (m) => { clearTimeout(t); res(m); });
  proc.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
});
const text = (r) => (r.result?.content ?? []).map((c) => c.text ?? c.resource?.text ?? "").join("\n");
const tool = async (name, request) => {
  const r = await rpc("tools/call", { name, arguments: { request } });
  const out = r.error ? JSON.stringify(r.error) : text(r);
  return { out, failed: Boolean(r.error || r.result?.isError || /"successCount":0|"failureCount":[1-9]/.test(out)) };
};

try {
  await rpc("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "pbi-pangan", version: "1" } });
  proc.stdin.write(JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) + "\n");

  const list = JSON.parse((await tool("connection_operations", { operation: "ListLocalInstances" })).out);
  const desk = (list.data ?? []).filter((i) => i.parentProcessName === "PBIDesktop");
  if (desk.length !== 1) die(`expected 1 Power BI Desktop instance, found ${desk.length}: no Power BI Desktop instance to use`);
  const conn = await tool("connection_operations", { operation: "Connect", connectionString: `data source=localhost:${desk[0].port}` });
  if (conn.failed) die(`connect failed: ${conn.out}`);
  console.error(`connected: ${desk[0].parentWindowTitle} (port ${desk[0].port})`);

  let bad = 0;
  const rows = ["name,value"];
  for (const c of calls) {
    const t0 = Date.now();
    const r = await tool(c.tool, c.request);
    console.log(`--- ${c.tool} ${c.request.operation ?? ""} (${Date.now() - t0} ms)${r.failed ? " FAILED" : ""}`);
    console.log(r.out);
    bad += r.failed;
    // DAX results are CSV: header line, then one value (single-cell ROW() query).
    if (capture) rows.push(`${c.name},${r.failed ? "ERROR" : (r.out.split("\n")[1] ?? "").trim().replace(/"/g, "")}`);
  }
  if (capture) writeFileSync(capture.out, rows.join("\n") + "\n");
  proc.removeAllListeners("exit"); proc.kill();
  process.exit(bad ? 1 : 0);
} catch (e) { proc.removeAllListeners("exit"); proc.kill(); die(e.message); }
