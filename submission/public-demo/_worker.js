function byteRange(header, length) {
  const match = /^bytes=(\d*)-(\d*)$/i.exec(header ?? "");
  if (!match || (!match[1] && !match[2])) return null;
  const start = match[1] ? Number(match[1]) : Math.max(0, length - Number(match[2]));
  const end = match[1] && match[2] ? Math.min(length - 1, Number(match[2])) : length - 1;
  return { start, end };
}

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== "/querymune-demo.mp4") {
      return env.ASSETS.fetch(request);
    }
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    }

    const rangeHeader = request.method === "GET" ? request.headers.get("Range") : null;
    const validator = request.headers.get("If-Range");
    const requestHeaders = new Headers(request.headers);
    requestHeaders.delete("Range");
    requestHeaders.delete("If-Range");
    const asset = await env.ASSETS.fetch(new Request(request, { headers: requestHeaders }));
    if (asset.status !== 200) return asset;

    const headers = new Headers(asset.headers);
    headers.set("Accept-Ranges", "bytes");
    if (!rangeHeader || (validator && validator !== headers.get("ETag"))) {
      return new Response(asset.body, { headers });
    }

    const bytes = await asset.arrayBuffer();
    const length = bytes.byteLength;
    const range = byteRange(rangeHeader, length);
    if (!range) return new Response(bytes, { headers });

    const { start, end } = range;
    if (start >= length || start > end) {
      headers.set("Content-Range", `bytes */${length}`);
      headers.set("Content-Length", "0");
      return new Response(null, { status: 416, headers });
    }

    headers.set("Content-Range", `bytes ${start}-${end}/${length}`);
    headers.set("Content-Length", String(end - start + 1));
    return new Response(bytes.slice(start, end + 1), { status: 206, headers });
  },
};
