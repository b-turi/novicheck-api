#!/usr/bin/env node
// NoviCheck MCP server over stdio, for MCP clients that start a local command. Each JSON-RPC message from stdin goes
// to the remote NoviCheck MCP server (https://novicheck.com/mcp, Streamable HTTP) and its answer comes back on stdout.
// NOVICHECK_KEY: your API key. A free one takes 10 seconds: /freekey to @novicheckRadarBot on Telegram. Paid: novicheck.com/api.
import { createInterface } from "node:readline";

const URL_ = process.env.NOVICHECK_MCP_URL || "https://novicheck.com/mcp";
const KEY = process.env.NOVICHECK_KEY || "";
const VERSION = "1.0.2";
let protocol = null;

const write = (obj) => process.stdout.write(JSON.stringify(obj) + "\n");

function fromStream(text) {
  // a text/event-stream answer: the JSON in its data: lines
  const data = text.split("\n").filter((l) => l.startsWith("data:")).map((l) => l.slice(5).trim()).join("");
  return JSON.parse(data);
}

async function forward(msg) {
  const headers = { "content-type": "application/json", accept: "application/json, text/event-stream", "user-agent": `novicheck-mcp/${VERSION}` };
  if (KEY) headers["x-api-key"] = KEY;
  if (protocol) headers["mcp-protocol-version"] = protocol;
  try {
    const r = await fetch(URL_, { method: "POST", headers, body: JSON.stringify(msg) });
    if (r.status === 202) return; // notifications get no answer
    const text = await r.text();
    const answer = (r.headers.get("content-type") || "").includes("text/event-stream") ? fromStream(text) : JSON.parse(text);
    if (!Array.isArray(msg) && msg.method === "initialize" && answer?.result?.protocolVersion) protocol = answer.result.protocolVersion;
    write(answer);
  } catch (err) {
    const ids = (Array.isArray(msg) ? msg : [msg]).filter((m) => m && m.id !== undefined).map((m) => m.id);
    for (const id of ids) write({ jsonrpc: "2.0", id, error: { code: -32603, message: `NoviCheck did not answer: ${err.message}` } });
  }
}

const rl = createInterface({ input: process.stdin });
rl.on("line", (line) => {
  if (!line.trim()) return;
  let msg;
  try {
    msg = JSON.parse(line);
  } catch {
    return write({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } });
  }
  forward(msg);
});
