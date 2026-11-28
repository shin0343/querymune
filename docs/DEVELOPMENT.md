# Development

Use Python 3.12, Node.js 24, npm and uv. The API is installed from `apps/api/uv.lock` and Studio from `apps/web/package-lock.json`. Install first and start each process from a separate terminal.

```sh
uv python install
make install
make api
# In a second terminal
make web
```

The API listens on 127.0.0.1:8000 and Studio on 127.0.0.1:3000. Studio fetches liveness from the server. Copy `.env.example` to `apps/web/.env.local` to override its local API origin. No model credentials are needed. Use `make check` for pytest, Ruff lint/format checks, ESLint, TypeScript and the production Next.js build. Hosted GitHub Actions runs the locked install and the same checks on Linux. Docker packaging begins during release preparation.

[Phase 0 handoff](handoffs/phase-0.md) records the verified environment, command results and deferred wheel/model validation.
