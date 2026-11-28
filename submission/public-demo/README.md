# Querymune public judge demo

The [public demo](https://querymune.pages.dev/) is a recorded replay with a film, an inspectable policy change and a frozen evaluation summary. The Pages deployment has no inference or draft-writing API. Its one Worker route serves MP4 byte ranges to browsers.

Build a new asset directory from the repository root with Python 3 and FFmpeg:

```sh
python3 submission/public-demo/build.py .local/querymune-pages-next
wrangler pages deploy .local/querymune-pages-next --project-name querymune --branch main
```

Authenticate Wrangler to the account that owns the existing Cloudflare Pages project. The build checks the film, cover and run record against the release manifest. Upload only the generated directory. It contains the submission film, page assets and an allowlisted subset of the recorded run and benchmark summary.
