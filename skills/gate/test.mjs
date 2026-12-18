// node --test skills/gate/test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import gate from "./worker.js";

const KEYS = { claude: "claude-key-0123456789", chatgpt: "chatgpt-key-0123456789" };
const HOME = "home-key-0123456789abcdef";
function kv() { const map = new Map(); return { map, async get(k, type) { const v = map.get(k); if (v === undefined) return null; return type === "json" ? JSON.parse(v) : v; }, async put(k, v) { map.set(k, v); } }; }
const env = (extra = {}) => ({ GATE: kv(), GATE_KEYS: JSON.stringify(KEYS), GATE_HOME: HOME, ...extra });
const present = (e) => e.GATE.put("seen", String(Math.floor(Date.now() / 1000)));
const ask = (e, key, method, params, path = "/mcp") => gate.fetch(new Request("https://gate.test" + path, { method: "POST", headers: { authorization: "Bearer " + key }, body: JSON.stringify({ jsonrpc: "2.0", id: 7, method, params }) }), e);
const home = (e, what, body) => gate.fetch(new Request("https://gate.test/home/" + what, { method: "POST", headers: { authorization: "Bearer " + HOME }, body: JSON.stringify(body || {}) }), e);

test("a wrong key, no key or a wrong path is not found", async () => {
  const e = env();
  assert.equal((await ask(e, "nope-nope-nope-nope", "ping")).status, 404);
  assert.equal((await ask(e, KEYS.claude, "ping", {}, "/other")).status, 404);
  assert.equal((await gate.fetch(new Request("https://gate.test/home/pull", { method: "POST", headers: { authorization: "Bearer " + KEYS.claude } }), e)).status, 404);
});

test("initialize and ping are answered without the application", async () => {
  const e = env();
  assert.equal((await (await ask(e, KEYS.claude, "initialize", {})).json()).result.serverInfo.name, "aiwa-gate");
  assert.deepEqual((await (await ask(e, KEYS.claude, "ping")).json()).result, {});
});

test("when the application is not there, the client is told at once", async () => {
  const e = env();
  const r = await (await ask(e, KEYS.claude, "tools/list")).json();
  assert.match(r.error.message, /not connected/);
});

test("a request waits, the application pulls it, answers, and the client gets the answer", async () => {
  const e = env(); await present(e);
  const pending = ask(e, KEYS.chatgpt, "tools/list", {}, "/" + KEYS.chatgpt + "/mcp");
  await new Promise((r) => setTimeout(r, 100));
  const pulled = await (await home(e, "pull")).json();
  assert.equal(pulled.requests.length, 1);
  assert.equal(pulled.requests[0].from, "chatgpt");
  assert.equal(JSON.parse(pulled.requests[0].body).method, "tools/list");
  await home(e, "push", { id: pulled.requests[0].id, body: JSON.stringify({ jsonrpc: "2.0", id: 7, result: { tools: [] } }) });
  assert.deepEqual((await (await pending).json()).result, { tools: [] });
  assert.equal((await (await home(e, "pull")).json()).requests.length, 0);
});

test("a client that may not write is refused before anything is relayed", async () => {
  const e = env({ GATE_WRITE: JSON.stringify(["claude"]) }); await present(e);
  const r = await (await ask(e, KEYS.chatgpt, "tools/call", { name: "connector.bind", arguments: {} })).json();
  assert.match(r.result.content[0].text, /only read/);
  assert.equal((await e.GATE.get("q", "json")), null);
});

test("a bad answer is refused", async () => {
  const e = env();
  assert.equal((await home(e, "push", { id: "../x", body: "{}" })).status, 400);
});
