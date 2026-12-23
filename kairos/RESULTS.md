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

## Follow-up with isolated clients

A third OMP session peaked at 223666 input tokens and returned all ten references after repairing the code. Processing the changed prefix took 146.31 s. The next five turns reused 99.61% of input tokens, with a median 2.82 s and a worst 5.37 s to the first token. Total time was 655.59 s. The temporary conditional reminder never fired in this session. That result cannot be credited to a reminder.

The short release task required two commands in parallel, a read of the generated checklist and three exact references. The initial code was correct. Each cell below counts complete deliveries in three independent sessions. These are exploratory tests with variable server load.

| Lab intervention | Hermes | OMP | Reason to reject |
|---|---:|---:|---|
| Conditional reminder after a successful check and a follow-up read | 2/3 | 3/3 | In a separate catalog task OMP supplied the IDs but left an incompatible API unchanged |
| Repeated request for explicit references | 2/3 | 3/3 | One Hermes session was stopped manually after six detections of a loop with period 83 |
| Single reminder retained at the same turn boundary | 3/3 | 2/3 | OMP missed a requested reference. One Hermes run added 18 actions in 230.75 s after verification |

The single-reminder variant abstained when the checklist introduced new commands or files in the incomplete release examples. Both clients then fixed the shipping API and OMP fixed the catalog case. No reminder, policy classifier, filtering of tool calls or edits to client history are installed by this branch.

## Isolating MoE top-p pruning

The second boot omitted TF_DSV41_EXPERT_TOPP. It used the same executable through patch 0107, weights, DSpark settings, high effort, temperature 0.6 and a separate session directory. TF_DSV41_ADAPT_BYPASS was 0 on both boots. No completion cues or thinking budgets were used. The six seeds for each state in the decision probe were 712, 713, 714, 755, 756 and 757. Timing and concurrent load differed between boots.

| Backbone top-p | Correct when already verified | Correct when missing one check |
|---|---:|---:|
| 0.85 | 2/6 | 6/6 |
| Disabled | 1/6 | 6/6 |

Each boot also ran the same short shipping release task with two isolated Hermes sessions and two isolated OMP sessions starting together. The first request seeds were 602 and 603 per client. The interval starts at the first request with a valid test and all three references in context. It includes the cost of writing the response. Additional actions are counted separately.

| Backbone top-p | Client | Complete | Actions after verification per run | Seconds after verification per run |
|---|---|---:|---|---|
| 0.85 | Hermes | 2/2 | 19, 12 | 170.66, 118.08 |
| 0.85 | OMP | 2/2 | 9, 13 | 147.02, 200.32 |
| Disabled | Hermes | 2/2 | 10, 12 | 82.6, 155.59 |
| Disabled | OMP | 2/2 | 10, 14 | 91.24, 277.06 |

All eight short sessions delivered correct results. None delivered at the first opportunity. No client issued another main request after a final stop in this comparison. The four-session median interval went from 158.84 s to 123.42 s, with the worst interval moving from 200.32 s to 277.06 s. These small, variable samples do not demonstrate a reliable improvement. The optional profile retains the original pruning default.

### Where the extra time went

Across the four short sessions per client, the median time from the first complete evidence to the start of the final model request was 122.99 s for Hermes and 112.33 s for OMP. Once that request began, median time to the first visible answer text was 5.75 s for Hermes and 56.05 s for OMP. This includes queueing, prompt processing and thinking. Median time from the first visible text to the end of the stream was 5.53 s and 5.23 s respectively. These are separate medians from mixed configurations. They cannot establish a client defect.

In the 277.06 s OMP example, 199.02 s elapsed across extra turns and 14 actions before the final request. Another 73.98 s elapsed before the first visible text of that request, which reported 3422 reasoning tokens. Streaming the visible answer took 4.06 s. A change that only accelerates streaming would miss most of the delay in this example.

## Final experiment with worked tool examples

A temporary adapter put two synthetic demonstrations before the first user request. One demonstration needs another check. The other answers from the evidence already available. The demonstration uses the client's own declared command and read tools. It has no access to the actual fixture or expected references. The client never executes the example calls. The experiment code is isolated in [experiments](experiments/README.md).

The same version through 0107, DSpark, four simultaneous sessions, starting seeds 602 and 603 per client, pruning 0.85 and the original short release task were used. The experiments ran on separate boots with different warm-up and cache states.

| Intervention | Complete | Median seconds after evidence | Additional tool calls, total | Reasoning tokens, whole sessions |
|---|---:|---:|---:|---:|
| No demonstrations | 4/4 | 158.84 | 53 | 9742 |
| Two worked examples | 3/4 | 46.20 | 31 | 2033 |

Hermes omitted a required reference in one run. The median for just the three successful deliveries with demonstrations was 51.07 s. All four requested additional actions. A comparison engine using the same two clients also went beyond three actions, with 7 and 9 additional actions in one run per client. Extra activity on this task is not unique to DeepSeek.

A separate replay at the first opportunity to answer used two histories from the demonstration runs. In each, two seeds were tested with the example prefix removed, encoded as JSON text, or inserted as separate turns. All 12 responses requested tools. The prefix change alone did not reliably change the next decision.

The original request mentioned a compatibility patch. The original fixture had a single initial commit. Adding a parent commit containing the bug and a real fix on top left the tracked file tree identical. Both agents still requested more tools and Hermes missed the same required reference. Dropping the mention of the patch from the request instead resulted in zero extra actions in OMP and seven in Hermes. These were single sessions per condition and client. They suggest sensitivity to scope, without establishing a unique cause.

Both clients successfully repaired both hidden defects, including a catalog compatibility bug requiring a regression test. In all four repairs a successful terminal check was the last required evidence. The model then answered without any further tools in 4.20 to 9.05 seconds. In the eight already-correct DeepSeek releases with examples, where the last evidence arrived by reading the checklist after a successful test, the next decision was to call more tools in seven cases. This is an association. The tasks also differ in whether the agent changed the code, the verification command and the number of turns.

There were no matches to the selected fictional markers in visible answers or tool arguments in the twelve demonstration sessions. The experiment is deliberately excluded from serving. The speed result did not preserve all required facts, and long-context behavior with demonstrations has not been validated.
