# UIA provider research review evidence

Packet SHA256: `179CDA9C861A8D9C137BB9214B9EEB09D8C696468497AFBAED764A04B5ED69BE`

Shared queue: `review / obake-no-tamayoke`, run once, completed `2026-12-15T03:37:21+09:00`, exit code 0. Primary log: `E:/projects/small_projects/shared-queue/logs/20261215-032525-review-obake-no-tamayoke.log`.

| Reviewer | Client/model | Time (JST) | Result |
|---|---|---:|---|
| Luna | Codex `gpt-6-luna`, low | 03:34:54 | No response before timeout; no retry. |
| Continue | `poolside/laguna-s-2.1:free` | 03:35:06 | No response within timeout; no retry. |
| Qwen | Native free route unavailable | 03:35:12 | Not sent; configured OpenRouter route disabled and no verified replacement. |
| Antigravity | `gemini-3.8-flash-low` | 03:35:37 | Timed out without response; no retry. |
| Grok | `grok-4.7`, low | 03:35:49 | Run state `failed`; no response. |
| Ori | `nvidia/nemotron-3.5-lightning:free` | 03:36:08 | No response within timeout; no retry. |
| Jules | Free service default; model not confirmed | 03:36:35 | Preflight repo list included `tomiya7688/obake-no-tamayoke`; request then failed with TLS handshake timeout. No review session/body. |

The runner's console output named per-reviewer JSON/log result files, but those files were not present in the packet directory after completion. The queue log above contains the actual status rows and is retained as the primary execution evidence. The one-time Jules preflight output is [2026-12-15-uia-jules-repo-check.txt](2026-12-15-uia-jules-repo-check.txt). No reviewer returned review text; none is represented as completed.
