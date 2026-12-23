# Single GB10 evaluation

These are measurements from synthetic tasks on one 128 GB Spark, using an existing DERISKED EXL3 installation, DSpark and native vision. TensorFold was built from 83b5b7f186570f74066f31454b43f499d54a8628 plus the recipe patches. The tested binaries were mounted separately in the existing recipe image. A byte comparison found the same 16 modified Zig files after applying the five branch patches. The standalone shell launch options were checked by dry run. This was not a second full Docker image build from the published checkout.

## Long sessions

An isolated OMP session had three values spread across a synthetic history, four file references and a shipping API with a hidden failure. The task required a file write, a code repair, successful integration checks and ten references in the final answer. SnapCompact replaced part of the history with two images. The first request using a changed prefix is measured separately. TTFT is engine time to the first token, including thinking. Reuse is total cached input divided by total input across six subsequent requests.

| Run | Peak input | First changed prefix | First TTFT | Reuse | Median TTFT | Worst TTFT | Valid delivery |
|---|---:|---:|---:|---:|---:|---:|---|
| Earlier run without visual prefix matching | 223286 | 114493 | 75.99 s | 0% | 113.21 s | 124.81 s | No |
| Through 0106, no encoder memo | 223633 | 114210 | 121.01 s | 98.74% | 16.86 s | 20.75 s | Yes |
| Through 0107, memory memo enabled | 201408 | 133530 | 86.56 s | 96.97% | 0.87 s | 18.24 s | Yes |

The last session was extended to trigger compaction. In a separate run the agent used selective reads, reached 196867 tokens, avoided compaction and passed in 219.0 s. The two successful compacted runs took 904.0 s and 273.6 s. They differed in concurrent load, prompt lengths, tools, generated content and compaction point. Do not interpret these wall times as a controlled speedup. The last run had 26.1 s and one action after a successful check of the final code, including final generation. In its slowest warm request 28622 tokens were new.

The clearest encoder measurement comes from a single session. A 994-row visual input took 9146 ms to encode once. The same image returned from the memory memo six times in 33–34 ms per hit. Before the memo, an earlier long run encoded a 994-row input seven times with a median of 9449 ms. These are native vision timings, separate from the model's total TTFT. Cold text and changed image prefixes still have to be processed.

## Isolation and correctness

All 15 visual responses using three fonts had the requested two labels in order and a complete stream. Two fonts had prior sessions on NVMe. For the new font, cached tokens for the five successive calls were 0, 4624, 0, 0 and 4624 out of 4637. The six immediate identical replays across all fonts had a median 0.357 s to first visible text. This is a label test, with no claims about arbitrary screenshots.

The tool template matched the [reference implementation](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/main/encoding/encoding.py) on 12 synthetic renderings, including empty reasoning histories and latest reminders. Two independent unit tests covered memo ownership, grid changes, eviction, allocation failure and cleanup.

## Agent behavior remains variable

A matched two-state probe in decision.py tested an already verified release and a version with an additional missing check. With seeds 712–714 the model returned all requested facts immediately in 1/3 already verified states. It asked for the necessary check in 3/3 incomplete states. These are individual decisions. The engine's native loop guard detected a repeated 31-token sequence in a separate replay, and the next output still asked for tools.

In a temporary harness adapter a reminder after every tool result reduced post-verification time on one paired example per client. OMP went from 125.14 s to 40.74 s and Hermes from 26.53 s to 6.24 s. In a long OMP run with this reminder the agent returned early after 238.34 s, omitted a required check and left the bug in place. A second wording missed required output in a short Hermes test. Neither reminder is installed in the recipe. No arbitrary reasoning limit or forced final answer has been added.

The model and quantization were fixed. These measurements do not separate the effects of the weights from other possible causes of extra work. No four-session near-capacity stress qualification was performed on the new binary.
