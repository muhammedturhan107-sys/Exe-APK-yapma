const express = require("express");
const path = require("path");

const app = express();
const PORT = process.env.PORT || 10000;
const API_BASE = "https://api.tiktokoyun.com/api";
const WEB_ROOT = path.join(__dirname, "web-payload");

// Keep request bodies intact so JSON and other API payloads pass through unchanged.
app.use("/api", express.raw({ type: "*/*", limit: "10mb" }));

app.use("/api", async (req, res) => {
  try {
    const upstreamUrl = API_BASE + req.originalUrl.slice(4);
    const headers = {};
    for (const name of ["accept", "content-type", "authorization"]) {
      if (req.headers[name]) headers[name] = req.headers[name];
    }

    const options = { method: req.method, headers, redirect: "follow" };
    if (!["GET", "HEAD"].includes(req.method) && req.body?.length) {
      options.body = req.body;
    }

    const upstream = await fetch(upstreamUrl, options);
    res.status(upstream.status);
    const contentType = upstream.headers.get("content-type");
    if (contentType) res.set("content-type", contentType);
    const cacheControl = upstream.headers.get("cache-control");
    if (cacheControl) res.set("cache-control", cacheControl);
    const data = Buffer.from(await upstream.arrayBuffer());
    res.send(data);
  } catch (error) {
    console.error("TikTokOyun API proxy error:", error);
    res.status(502).json({
      error: "TikTokOyun sunucusuna ulaşılamıyor. Biraz sonra tekrar deneyin."
    });
  }
});

app.use(express.static(WEB_ROOT));
app.get(/.*/, (_req, res) => res.sendFile(path.join(WEB_ROOT, "index.html")));

app.listen(PORT, "0.0.0.0", () => {
  console.log("TikTokOyun web launcher listening on port " + PORT);
});
