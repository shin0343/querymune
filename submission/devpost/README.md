# SLAY HACKS 2026 submission record

The owner reported that the Devpost submission was complete on November 28, 2026. This folder preserves the prepared copy and media. This archive records the prepared artifacts and the verified replay URL.

| Field | Prepared value |
| --- | --- |
| Project name | Querymune — Evidence-Aware Retrieval for AI Agents |
| Elevator pitch | A procurement AI that blocks drafts backed by the wrong source, tests a safer retrieval rule, and retries with verified evidence after approval. |
| Project story | [English Markdown](project-story.md) |
| Built with | Python, FastAPI, SQLite, FAISS, ONNX Runtime, MiniLM, llama.cpp, Qwen2.5, TypeScript, Next.js, Playwright, Docker |
| Public replay | [Querymune demo](https://querymune.pages.dev/) |
| Gallery | [Submission images](gallery/) in numeric order |
| Demo film | [Final captioned MP4](../phase10/querymune-demo.mp4) and [video copy](video-copy.md) |
| Judge bundle | 15.83 MB with source snapshot, run evidence, video and CI. [Checksum](judge-package.sha256) |

The judged source snapshot was built from `4857a6d2a37504131f2bd268b2f6818a1132b808`. Both hosted jobs completed successfully. [CI record](main-ci.json)

The public replay serves recorded evidence and the film. Its build source and reproduction instructions live in [public-demo](../public-demo/). The checkout still supports the [local inference workflow](../JUDGE_GUIDE.md).
