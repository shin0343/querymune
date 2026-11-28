export const dynamic = "force-dynamic";

async function isApiLive() {
  const origin = process.env.QUERYMUNE_API_ORIGIN ?? "http://127.0.0.1:8000";

  try {
    const response = await fetch(new URL("/api/v1/health", origin), {
      cache: "no-store",
      signal: AbortSignal.timeout(1500),
    });
    return response.ok && (await response.json())?.status === "ok";
  } catch {
    return false;
  }
}

export default async function Home() {
  const apiLive = await isApiLive();

  return (
    <main>
      <h1>Querymune</h1>
      <p className="tagline">Adaptive Retrieval. Verified Defense.</p>
      <dl>
        <dt>API liveness</dt>
        <dd className={apiLive ? "live" : "unavailable"}>
          {apiLive ? "Online" : "Unavailable"}
        </dd>
      </dl>
    </main>
  );
}
