// The Aiwa gate: a Cloudflare Worker that lets any MCP client from outside (Claude, ChatGPT, Cursor, a script…) reach the MCP server that runs INSIDE her application, which has no address of its own.
// The application calls the gate (it pulls the requests that wait, answers them, pushes the answers back): nothing connects to her phone, no tunnel stays open, and the gate is up when the phone sleeps.
// The gate keeps nothing but the requests and the answers, for a minute, in Cloudflare KV (binding GATE). It executes nothing.
//
// Set up in the Cloudflare dashboard (never in this file, never in a repository):
//   - a KV namespace bound to this Worker under the variable name GATE
//   - a secret GATE_KEYS: a JSON object, one long random key per outside client:  {"claude":"…","chatgpt":"…"}
//   - a secret GATE_HOME: one long random key, the one of her application
//   - optional, a secret GATE_WRITE: a JSON list of the clients that may also change something: ["claude"]. The others only read.
// An outside client uses  https://<worker>.workers.dev/mcp  with  Authorization: Bearer <its key>, or  https://<worker>.workers.dev/<its key>/mcp  when it cannot send a header.
// The application uses  /home/pull  and  /home/push  with  Authorization: Bearer <GATE_HOME>.

const WAIT = 25_000, HOLD = 20_000, STEP = 400, PULL_STEP = 2000, KEEP = 120, SEEN = 180, MAX = 20, BODY = 20_000;
const WRITES = new Set(["connector.bind", "connector.unbind"]);

const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } });
const rpc = (id, result) => json({ jsonrpc: "2.0", id, result });
const fail = (id, code, message) => json({ jsonrpc: "2.0", id, error: { code, message } });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const now = () => Math.floor(Date.now() / 1000);

function sameKey(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}
const parse = (text, fallback) => { try { return JSON.parse(text || ""); } catch { return fallback; } };
function clients(env) {
  const map = parse(env.GATE_KEYS, {});
  return Object.fromEntries(Object.entries(map).filter(([name, key]) => /^[a-z0-9_-]{1,30}$/.test(name) && typeof key === "string" && key.length >= 16));
}
const bearer = (request) => (request.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
function who(request, env, first) {
  const given = bearer(request) || first || "";
  let found = null;
  for (const [name, key] of Object.entries(clients(env))) if (sameKey(given, key)) found = name;
  return found;
}
const isHome = (request, env) => typeof env.GATE_HOME === "string" && env.GATE_HOME.length >= 16 && sameKey(bearer(request), env.GATE_HOME);

async function queue(env) {
  let items = [];
  try { items = (await env.GATE.get("q", "json")) || []; } catch { items = []; }
  const t = now();
  return Array.isArray(items) ? items.filter((m) => m && t - (m.ts || 0) < KEEP) : [];
}

export default {
  async fetch(request, env) {
    const parts = new URL(request.url).pathname.split("/").filter(Boolean);
    if (parts[0] === "home" && parts.length === 2) return home(request, env, parts[1]);
    if (!((parts.length === 1 && parts[0] === "mcp") || (parts.length === 2 && parts[1] === "mcp"))) return new Response("not found", { status: 404 });
    const me = who(request, env, parts.length === 2 ? parts[0] : "");
    if (!me) return new Response("not found", { status: 404 });
    if (request.method !== "POST") return new Response("method not allowed", { status: 405 });
    let text = await request.text();
    if (text.length > BODY) return fail(null, -32600, "request too large");
    let msg;
    try { msg = JSON.parse(text); } catch { return fail(null, -32700, "parse error"); }
    if (Array.isArray(msg)) return fail(null, -32600, "batches are not supported");
    const { id, method, params } = msg || {};
    if (id === undefined) return new Response(null, { status: 202 });
    // these two are answered here, so that a client can be added while the application sleeps
    if (method === "initialize") return rpc(id, { protocolVersion: (params && params.protocolVersion) || "2025-03-26", capabilities: { tools: {}, resources: {} }, serverInfo: { name: "aiwa-gate", version: "1" } });
    if (method === "ping") return rpc(id, {});
    if (!["tools/list", "tools/call", "resources/list", "resources/read"].includes(method)) return fail(id, -32601, "method not found");
    if (method === "tools/call" && WRITES.has(params && params.name) && !parse(env.GATE_WRITE, []).includes(me)) return rpc(id, { isError: true, content: [{ type: "text", text: "This client may only read." }] });
    if (!env.GATE) return fail(id, -32000, "The gate is not set up: no KV binding named GATE.");
    const seen = Number(await env.GATE.get("seen")) || 0;
    if (now() - seen > SEEN) return fail(id, -32001, "Aiwa is not connected: open the application, with the gate switched on.");
    const rid = crypto.randomUUID();
    const items = await queue(env);
    items.push({ id: rid, from: me, body: text, ts: now() });
    await env.GATE.put("q", JSON.stringify(items.slice(-MAX)), { expirationTtl: KEEP });
    const end = Date.now() + WAIT;
    while (Date.now() < end) {
      await sleep(STEP);
      const got = await env.GATE.get("res:" + rid);
      if (got !== null) return new Response(got, { headers: { "content-type": "application/json" } });
    }
    return fail(id, -32001, "Aiwa did not answer in time.");
  },
};

/** The side of the application: it pulls what waits (and holds the line a while if nothing does), and pushes each answer. */
async function home(request, env, what) {
  if (!isHome(request, env)) return new Response("not found", { status: 404 });
  if (request.method !== "POST") return new Response("method not allowed", { status: 405 });
  if (!env.GATE) return json({ error: "no KV binding named GATE" }, 500);
  if (what === "push") {
    let m;
    try { m = await request.json(); } catch { return json({ error: "parse error" }, 400); }
    if (!m || typeof m.id !== "string" || !/^[0-9a-f-]{36}$/.test(m.id) || typeof m.body !== "string" || m.body.length > 200_000) return json({ error: "bad answer" }, 400);
    await env.GATE.put("res:" + m.id, m.body, { expirationTtl: 60 });
    return json({ ok: true });
  }
  if (what !== "pull") return new Response("not found", { status: 404 });
  // one write at most every two minutes to say she is there (the free plan allows 1 000 writes a day)
  const seen = Number((await env.GATE.get("seen")) || 0);
  if (now() - seen > SEEN / 1.5) await env.GATE.put("seen", String(now()), { expirationTtl: SEEN * 2 });
  const end = Date.now() + HOLD;
  for (;;) {
    const items = await queue(env);
    if (items.length) {
      await env.GATE.put("q", "[]", { expirationTtl: KEEP });
      return json({ requests: items.map(({ id, from, body }) => ({ id, from, body })) });
    }
    if (Date.now() + PULL_STEP >= end) return json({ requests: [] });
    await sleep(PULL_STEP);
  }
}
