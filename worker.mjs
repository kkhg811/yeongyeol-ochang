// Direct requests for the error document must not turn a 404 into a 200.
const errorPaths = new Set(["/404", "/404/", "/404.html", "/404/index", "/404/index.html"]);

export default {
  async fetch(request, env) {
    const { method } = request;
    if ((method !== "GET" && method !== "HEAD") || !errorPaths.has(new URL(request.url).pathname)) {
      return env.ASSETS.fetch(request);
    }

    // Use the asset binding, not a public redirect. A fresh request avoids
    // conditional or range headers turning the error document into a 304/206.
    const asset = await env.ASSETS.fetch(new Request(new URL("/404", request.url), { method }));
    if (asset.status !== 200) return asset;

    const headers = new Headers(asset.headers);
    headers.set("Cache-Control", "no-store");
    if (!headers.has("X-Robots-Tag")) headers.set("X-Robots-Tag", "noindex, follow");
    return new Response(method === "HEAD" ? null : asset.body, {
      status: 404, statusText: "Not Found", headers,
    });
  },
};
