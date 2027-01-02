import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import worker from "../worker.mjs";

const origin = "https://example.test";
const paths = ["/404", "/404/", "/404.html", "/404/index", "/404/index.html"];

test("only the error document aliases have worker-first routing", () => {
  const config = readFileSync(new URL("../wrangler.jsonc", import.meta.url), "utf8");
  const { assets } = JSON.parse(config.replace(/^\s*\/\/.*$/gm, ""));
  assert.deepEqual(assets.run_worker_first, paths);
  assert.equal(assets.binding, "ASSETS");
  assert.equal(assets.not_found_handling, "404-page");
});

test("direct GET and HEAD return a non-indexable 404 without a redirect", async () => {
  for (const path of paths) {
    for (const method of ["GET", "HEAD"]) {
      const input = new Request(origin + path + "?ref=old", {
        method, headers: { "If-None-Match": '"cached"', Range: "bytes=0-30" },
      });
      const response = await worker.fetch(input, { ASSETS: {
        fetch(req) {
          assert.equal(req.url, origin + "/404");
          assert.equal(req.method, method);
          assert.equal(req.headers.has("Range") || req.headers.has("If-None-Match"), false);
          return new Response(method === "HEAD" ? null : "error page");
        },
      } });
      assert.equal(response.status, 404);
      assert.equal(response.headers.get("Location"), null);
      assert.equal(response.headers.get("X-Robots-Tag"), "noindex, follow");
      assert.equal(await response.text(), method === "HEAD" ? "" : "error page");
    }
  }
});

test("ordinary routes and unsupported methods retain native asset handling", async () => {
  for (const [path, method] of [["/", "GET"], ["/services/accident", "GET"],
                              ["/404-other", "GET"], ["/404", "POST"]]) {
    const input = new Request(origin + path, { method });
    const original = new Response("original");
    const env = { ASSETS: { fetch(req) { assert.equal(req, input); return original; } } };
    assert.equal(await worker.fetch(input, env), original);
  }
});

test("preserve upstream errors and stricter preview restrictions", async () => {
  const request = new Request(origin + "/404");
  const failure = new Response(null, { status: 503 });
  assert.equal(await worker.fetch(request, { ASSETS: { fetch: () => failure } }), failure);
  const policy = "noindex, nofollow, noarchive";
  const preview = new Response("preview", { headers: { "X-Robots-Tag": policy } });
  const result = await worker.fetch(request, { ASSETS: { fetch: () => preview } });
  assert.equal(result.headers.get("X-Robots-Tag"), policy);
});
