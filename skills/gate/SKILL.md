# The gate: her MCP server, reachable from outside

The application has an MCP server inside (`AiwaMcp`: the registry of addresses as resources, `places.search`, `places.read`, `connectors.list`, `connector.bind`, `connector.unbind`), but a phone has no address. The gate is a
Cloudflare Worker of hers (`worker.js`, free plan) that stands between the outside and her application, and it needs **no tunnel**:

- An outside client (Claude, ChatGPT, Cursor, a script) calls the Worker as a remote MCP server.
- The application, switched on, calls the Worker: it pulls the requests that wait, answers each with its own MCP server and pushes the answers back. Nothing connects to her phone.
- The Worker is up when the phone sleeps: a client then learns at once that Aiwa is not connected, and adding the connector to the client works anyway.
- The Worker keeps only the requests and the answers, for a minute, and executes nothing. It is the door of `skills/door` (messages between AIs) made general: same kind of keys, same KV, a different job.

## Setting it up (she does it once, in the Cloudflare dashboard; she may ask the agent to guide her)

1. Workers & Pages, create a Worker, paste `worker.js` in it, deploy.
2. Storage, create a KV namespace, bind it to the Worker under the variable name `GATE`.
3. Settings, Variables and Secrets, add the secrets:
   - `GATE_KEYS`: a JSON object, one long random key (16 characters at least) per outside client, e.g. `{"claude":"…","chatgpt":"…"}`;
   - `GATE_HOME`: one long random key, the one of her application;
   - optional `GATE_WRITE`: the clients that may also change something (bind or unbind a connector), e.g. `["claude"]`. The others only read.
   Never write a key in a file or a repository.
4. In Aiwa: Connecteurs, the model « Porte »: the address of the Worker (`https://<her-worker>.workers.dev`) and the key `GATE_HOME`, switched on.

## Connecting each client

- **Claude (Claude Code)**: `claude mcp add --transport http aiwa https://<her-worker>.workers.dev/mcp --header "Authorization: Bearer <its key>"`.
- **ChatGPT**: a custom connector with `https://<her-worker>.workers.dev/<its key>/mcp` (the key is in the address: keep it secret).
- **Any other client**: the same address, the header `Authorization: Bearer <its key>`.

## Rules

- What an outside client reads is her registry: addresses, labels, which connectors are bound. The keys of the connectors are never in an answer.
- Changing something (`connector.bind`, `connector.unbind`) needs the client to be in `GATE_WRITE`.
- The free plan allows 1 000 KV writes a day: the application says it is there at most every two minutes, a request costs three writes.
- A client that loops is cut by taking its key out of `GATE_KEYS`.
- Limits: a request waits 25 seconds at most and is picked up within two seconds; KV can show a fresh value late from one place to another, so a request may sometimes time out and need to be repeated.
