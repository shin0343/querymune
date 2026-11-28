import type { NextRequest } from "next/server";

type Context = { params: Promise<{ path: string[] }> };

const routes = {
  GET: /^(status|policies|runs\/[a-f0-9]{32}(\/events)?|benchmarks\/(results|raw|phase9-raw))$/,
  POST: /^(query\/plan|runs|runs\/[a-f0-9]{32}\/retry|incidents\/[a-f0-9]{32}\/candidates|policies\/([a-f0-9]{32}\/(validate|approve)|rollback))$/,
};

function error(detail: string, status: number) {
  return Response.json({ detail }, { status });
}

async function proxy(request: NextRequest, context: Context, method: keyof typeof routes) {
  const origin = new URL(process.env.QUERYMUNE_WEB_ORIGIN ?? "http://127.0.0.1:3000");
  const key = process.env.QUERYMUNE_OWNER_KEY;
  if (!key) return error("Set up the local owner configuration before running Studio.", 503);
  if (request.headers.get("host") !== origin.host) {
    return error("Open Studio at its configured loopback address.", 403);
  }
  if (method === "POST" && request.headers.get("origin") !== origin.origin) {
    return error("This action needs to come from the local Studio.", 403);
  }

  const path = (await context.params).path.join("/");
  if (!routes[method].test(path)) return error("Unknown Studio route.", 404);

  try {
    const backend = new URL(process.env.QUERYMUNE_API_ORIGIN ?? "http://127.0.0.1:8000");
    if (backend.protocol !== "http:" || backend.hostname !== "127.0.0.1") {
      return error("Configure a loopback address for the Querymune API.", 503);
    }
    const target = new URL(`/api/v1/${path}`, backend);
    target.search = request.nextUrl.search;
    const input = method === "POST" ? await request.text() : null;
    if (input && (input.length > 4096 || !request.headers.get("content-type")?.includes("application/json"))) {
      return error("Provide a small JSON request.", 400);
    }
    const backendResponse = await fetch(target, {
      method,
      headers: { "content-type": "application/json", "x-querymune-key": key },
      body: input,
      redirect: "error",
      cache: "no-store",
      signal: AbortSignal.timeout(120_000),
    });
    const headers = new Headers({ "cache-control": "no-store" });
    for (const name of ["content-type", "content-disposition"]) {
      const value = backendResponse.headers.get(name);
      if (value) headers.set(name, value);
    }
    return new Response(backendResponse.body, { status: backendResponse.status, headers });
  } catch {
    return error("The local API did not respond. Check the API process and model server.", 503);
  }
}

export function GET(request: NextRequest, context: Context) {
  return proxy(request, context, "GET");
}

export function POST(request: NextRequest, context: Context) {
  return proxy(request, context, "POST");
}
