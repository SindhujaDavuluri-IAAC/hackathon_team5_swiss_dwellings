import test from "node:test";
import assert from "node:assert/strict";
import {callModel, onRequestPost} from "../functions/api/predict.js";
import {FEATURES} from "../public/data.js";

const env = {MODEL_URL: "https://model.example", MODEL_API_NAME: "predict"};
const input = {features: Object.fromEntries(FEATURES.map(name => [name, 2])), top_k: 1};
const modelResult = {
  score: 0.1, threshold: 0.2, is_anomaly: false, score_vs_threshold: 0.5,
  model_sha256: "test-model", matching_candidates: 0, twins: [],
  per_feature_squared_error: Object.fromEntries(FEATURES.map(name => [name, 0.1]))
};
const ticket = () => Response.json({event_id: "job-1"});
const completed = () => new Response(`event: complete\ndata: ${JSON.stringify([modelResult])}\n\n`);

test("temporary Render failures are retried until the Gradio result arrives", async t => {
  let posts = 0;
  const delays = [];
  t.mock.method(globalThis, "fetch", async (url, options = {}) => {
    if (options.method === "POST") {
      posts++;
      return posts <= 2 ? new Response("", {status: 503}) : ticket();
    }
    return completed();
  });
  const result = await callModel(env, input, {sleep: async ms => delays.push(ms)});
  assert.equal(result.score, modelResult.score);
  assert.equal(posts, 3);
  assert.deepEqual(delays, [5000, 10000]);
});

test("a network interruption can recover without repeating a database write", async t => {
  let attempts = 0;
  t.mock.method(globalThis, "fetch", async (_url, options = {}) => {
    if (options.method === "POST" && ++attempts === 1) throw new TypeError("network unavailable");
    return options.method === "POST" ? ticket() : completed();
  });
  assert.equal((await callModel(env, input, {sleep: async () => {}})).score, 0.1);
  assert.equal(attempts, 2);
});

test("permanent HTTP errors do not trigger retries", async t => {
  let attempts = 0;
  t.mock.method(globalThis, "fetch", async () => {
    attempts++;
    return new Response("", {status: 400});
  });
  await assert.rejects(callModel(env, input, {sleep: async () => {}}), /HTTP 400/);
  assert.equal(attempts, 1);
});

test("repeated temporary failures stop after the bounded attempts", async t => {
  let attempts = 0;
  t.mock.method(globalThis, "fetch", async () => {
    attempts++;
    return new Response("", {status: 503});
  });
  await assert.rejects(callModel(env, input, {sleep: async () => {}}), /HTTP 503/);
  assert.equal(attempts, 6);
});

test("a retry followed by success produces exactly one database insert", async t => {
  let posts = 0;
  t.mock.method(globalThis, "fetch", async (_url, options = {}) => {
    if (options.method !== "POST") return completed();
    posts++;
    return posts === 1 ? new Response("", {status: 503}) : ticket();
  });
  let inserts = 0;
  const DB = {prepare: () => ({bind: () => ({run: async () => { inserts++; }})})};
  const request = new Request("https://app.example/api/predict", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify(input)
  });
  const response = await onRequestPost({request, env: {...env, DB, EXPECTED_MODEL_SHA256: "test-model"}});
  assert.equal(response.status, 200);
  assert.equal(posts, 2);
  assert.equal(inserts, 1);
});

test("a database error returns 503 without retrying inference", async t => {
  let posts = 0;
  t.mock.method(globalThis, "fetch", async (_url, options = {}) => {
    if (options.method === "POST") { posts++; return ticket(); }
    return completed();
  });
  const DB = {prepare: () => ({bind: () => ({run: async () => { throw new Error("database failed"); }})})};
  const request = new Request("https://app.example/api/predict", {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(input)
  });
  const response = await onRequestPost({request, env: {...env, DB, EXPECTED_MODEL_SHA256: "test-model"}});
  assert.equal(response.status, 503);
  assert.equal(posts, 1);
});
