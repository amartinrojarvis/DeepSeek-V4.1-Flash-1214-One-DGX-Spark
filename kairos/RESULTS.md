# Single GB10 evaluation

These are measurements from synthetic tasks on one 128 GB Spark, using an existing DERISKED EXL3 installation, DSpark and native vision. TensorFold was built from 83b5b7f186570f74066f31454b43f499d54a8628 plus the recipe patches. The tested binaries were mounted separately in the existing recipe image. The earlier comparison through 0107 covered 16 modified Zig files. A separate byte comparison for 0108 covered all 19 changed files in the six branch patches, including the demonstration fixture. The standalone shell launch options were checked by dry run. This was not a second full Docker image build from the published checkout.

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

## Early experiment with tool examples alone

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

There were no matches to the selected fictional markers in visible answers or tool arguments in the twelve demonstration sessions. This version of the experiment is excluded from serving. Its speed result did not preserve all required facts.

## Native delivery examples in 0108

### What triggered the extra work?

An order test replayed complete tool exchanges with a fixed set of earlier examples. Across two clients, three seeds and two orders of the same evidence, the next response requested more tools 12/12 times when all checks were complete. Eleven requests involved Git. With a missing verification step it requested the right check 12/12 times. These isolated decisions only test how the model responds to a specific history.

With a fixed order, removing a sentence mentioning a prior patch changed the frequency of additional Git requests from 5/6 to 0/6. Immediate delivery only went from 1/6 to 3/6. This is evidence that the phrasing of the request encourages a history audit in this fixture. It does not explain every extra action. The encoder keeps the original request, demonstrates both stopping and following up, and adds a criterion for investigating a discrepancy and returning each requested field.

### Full sessions with isolated Hermes and OMP clients

The same short shipping release task, high effort, 0.6 temperature, DSpark, 0.85 backbone top-p and the same underlying weights were used throughout. The three seeds for the first request were 602, 603 and 604 per client. The first two 0107 runs per client are the 0.85 results above. The third pair ran alongside a repair task on each version. The first four sessions per version ran together. The server was restarted between versions. Ordinary client options were the same, with a temporary measurement adapter for both groups. The model was allowed to take more actions and think without a custom budget. The instrumented runs used synthetic repositories in temporary homes.

Success required a passing check on the final files, an independent audit and three exact references. The post-check interval starts at the first main request where all required evidence was available and ends with the final answer. It includes the cost of writing a useful response. A direct delivery has no tool calls after this point. Durations are medians, except for worst case. Counts are sums across runs.

| Client | Through | Complete | Direct | Total s | Post-check s | Worst post-check s | Model turns | Tools | Extra tools | Reasoning tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hermes | 0107 | 3/3 | 0/3 | 155.45 | 118.08 | 170.66 | 28 | 48 | 39 | 4961 |
| Hermes | 0108 | 3/3 | 2/3 | 65.80 | 31.43 | 52.71 | 11 | 16 | 7 | 2131 |
| OMP | 0107 | 3/3 | 0/3 | 162.32 | 147.02 | 200.32 | 25 | 42 | 33 | 7974 |
| OMP | 0108 | 3/3 | 3/3 | 63.09 | 44.19 | 60.21 | 9 | 9 | 0 | 2613 |
| Both | 0107 | 6/6 | 0/6 | 158.89 | 132.55 | 200.32 | 53 | 90 | 72 | 12935 |
| Both | 0108 | 6/6 | 5/6 | 64.44 | 43.85 | 60.21 | 20 | 25 | 7 | 4744 |

Median time after verification fell by 66.9% on this task. Median time between acquiring the evidence and starting the final model request went from 100.66 s to zero. Median wait for visible text **within the final request** increased from 5.67 s to 30.63 s. The reasoning and answer generation in that request still take time. Neither client reactivated the model after a final answer in these runs.

Across main requests, summed prompt plus completion tokens went from 442301 to 128881. This includes cached tokens. An eligible request carries roughly 1000 additional input tokens. On the first seed, the next request reused 5264 tokens after an initial 5271-token prompt in Hermes and 6416 after 6424 in OMP. The cache hit fraction across all turns was lower with the change, partly because there were fewer warm turns. Changing the first turn or the tool schema can invalidate a prefix.

These are repetitions of one development task used to refine the intervention. They are sensitive to tool choices, cache state, request timing and concurrent work. They do not predict a general speedup or a success rate for unattended projects.

### Other tasks and limits

Both clients fixed the catalog compatibility defect and the CSV byte-order-mark defect, including the required regression tests. Each also passed a rounding bug and a multi-file feature task. The audit used separate functional checks. In eight catalog and CSV sessions both tools were requested in the same round. The requested order of execution cannot be established from those rounds.

On a correct catalog release, Hermes still took 7 extra actions and OMP took 9, versus 7 and 3 in their earlier single controls. On a correct CSV release, Hermes took 0 and OMP took 9, versus 7 and 10. These individual outcomes include a regression. The intervention has **not** eliminated repeated checking across tasks.

Eight separate streaming requests passed with distinct reasoning and visible output, four with supported tools and four controls. Five label tests with changed and reordered images passed and repeated inputs showed prefix hits. These are narrow protocol and image tests. No benchmark exhaustively tests client combinations.

In an additional shipping repair, the lab observer rejected a Hermes request after seven successful engine turns. An independent audit passed on the code, but the client was unable to answer. The observer had checked incoming history too broadly. The triggering field was not retained. The interrupted run was kept separate. With a passive observer both clients repaired the defect and answered with zero further actions after final verification. A simultaneous repeat of the already-correct task again yielded seven extra actions in Hermes and zero in OMP. These repeats are outside the six-run table.

The same client executables then ran in temporary homes against the server directly, without the observer, a client extension or extra prompt text. Both exited successfully and passed the independent audit. All three identifiers appeared in console output. This check measured end-to-end behavior, with elapsed times of 26.65 s and 54.81 s in Hermes and OMP. It did not capture a post-check interval or isolate final-answer text from console output.

The separate English decision probe in delivery_probe.py passed for three seeds on this build. With complete evidence it returned all three references without a call in 3/3 replays. With a missing check it requested precisely the outstanding command in 3/3. These are first decisions from a prepared history. They cannot establish completion of a real session.

### Long-history validation of the initial 0108 implementation

The OMP task above was repeated with 32 earlier exchanges, large files and automatic compaction at 200000 tokens. The first run was alone. The following two started together. All three compacted once into two image frames. Every run passed the independent code check. The overall acceptance criterion also required all three values in a JSON file and ten exact references in the final answer.

| Session | Peak input | Changed prefix TTFT | Subsequent KV reuse | Median warm TTFT | Wall time | File values | References | Complete |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Solo | 224045 | 76.33 s | 99.35% | 0.92 s | 297.30 s | 0/3 | 10/10 | No |
| Concurrent A | 224246 | 103.36 s | 98.67% | 1.59 s | 696.88 s | 3/3 | 9/10 | No |
| Concurrent B | 224396 | 140.10 s | 98.95% | 3.29 s | 595.49 s | 3/3 | 10/10 | Yes |

The first run's audit recorded only whether each key had its expected value. It cannot distinguish an absent file from an invalid format or incorrect content. Both concurrent runs had valid JSON and the expected fields. One response omitted the checklist identifier. The first cold request of the slower run spent 116.14 s queued and took 287.22 s to the first token. The results show strong visual cache reuse and a remaining completeness risk. They cannot isolate the cause of the omissions.

An additional lab-only continuity instruction to save and check requested files led to a valid artifact and a successful repair. It still missed the checklist identifier. It was rejected.

A second one-off lab variant suggested targeted reads of large files and a field-by-field response. It passed, but still crossed the compaction threshold at a peak input of 201111 tokens. It needed 26 tool calls and 415.90 s. One turn produced 5313 tokens, including 5125 reasoning tokens before the implementation and file write. Neither extra instruction is in the released patch. The three main long sessions and these exploratory variants should be evaluated separately.

### Capacity check on the 0108 server

Four independent requests were submitted together with 262037, 262038, 262040 and 262037 fresh input tokens. Each had a different random lookup key, temperature zero, thinking disabled and up to 32 output tokens. All four returned exactly their own key. The server reported no preemptions. A subsequent image check passed. The host minimum available memory was 4452 MiB at 250 ms sampling. This includes other host processes.

Completion times were 149.88, 298.77, 447.89 and 596.42 s, with 0.00, 148.94, 297.82 and 446.93 s in the queue. The maximum running count sampled every two seconds was two. Total elapsed time was 596.47 s for 1048152 fresh input tokens, or 1757.3 input tokens/s including the short replies. These measurements establish successful admission and eventual completion. Most of the long prefill work was serialized. They do not demonstrate four parallel decodes or four long multimodal agent sessions.

### Follow-up on 0108 with catalog and CSV checks

The [isolated tasks](experiments/README.md#replaying-the-acceptance-tasks) pair a passing release with a similar request where the initial pass misses a real defect. A separate observer checks literal references, the final repository and the required test run. Hermes and OMP ran in disposable environments with their own tools, high effort, temperature 0.6, the same model and the same three initial seeds per task. Each batch launched two tasks for each client together. The original task trees used a shared test runner. The isolation control below measures how much that matters.

The following table covers full sessions with the two passing tasks. A direct delivery is a correct answer without further tool calls once the passing result and document are both available. Times are medians, except the maximum, and include final writing. Additional calls may include a warranted investigation of incomplete test coverage. The deadline was 420 seconds in the lab only.

| Client | Arm | Complete | Direct | Total s | After evidence s | Worst s | Extra tool calls | Reasoning tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Hermes | 0108 | 6/6 | 3 | 80.01 | 47.28 | 96.94 | 18 | 5362 |
| Hermes | Early reminder prototype | 6/6 | 2 | 77.60 | 45.89 | 64.75 | 25 | 4281 |
| Hermes | Reminder with corrected detection | 5/6 | 4 | 40.98 | 7.66 | 76.26 | 15 | 2373 |
| OMP | 0108 | 6/6 | 2 | 94.56 | 80.99 | 102.97 | 32 | 7140 |
| OMP | Early reminder prototype | 6/6 | 3 | 51.69 | 36.13 | 106.39 | 22 | 3585 |
| OMP | Reminder with corrected detection | 6/6 | 2 | 60.34 | 52.56 | 170.97 | 31 | 10779 |

The observer tested one English reminder at the first qualifying pair of command and document results. It suggested trusting a check within its scope, investigating a discrepancy or a missing requirement, and returning exact references. The early prototype fired in 7/12 sessions. It used the presence of the pair alone in its first batch, then a pass detector in the other two. That detector rejected a successful JSON terminal result with a null error and missed sequential calls. The corrected detector handled both. The prompt used the native latest reminder position inside the assistant thinking turn. No token budget, forced finish or second model was used.

Corrected detection fired in 12/12. Median post-evidence time fell from 60.34 to 19.24 seconds. Hermes missed a required run identifier, and the longest OMP response spent 6617 reasoning tokens in its last turn. The aggregate extra call count only fell from 50 to 46. Exact tool-call repeats rose from zero to five. In eight of twelve sessions the first turn following the reminder used just one reasoning token. A low reasoning count did not guarantee a direct answer. This version was rejected. The prototypes ran as test-only request transformations against 0108.

In four separate repair sessions using the first prototype, both clients found both defects, passed their independent checks and returned the requested values. All four stopped calling tools after the last validation. Those four cases alone would have given a misleadingly favorable assessment. The clients sometimes issued the initial command and document read in a single batch even when the prompt specified an order. The score covers functional completion, without a guarantee of tool ordering.

A paired control compared a shared runner to the four standalone checker sources provided here. For the two already passing tasks, both arrangements passed 8/8, across two clients and two initial seeds. After evidence was available, the shared runner produced 40 additional tool calls and a median of 82.12 seconds, the isolated runner 63 calls and 89.92 seconds. In the slowest isolated session Hermes spent 253.98 seconds after the initial evidence, including one generation with 6451 reasoning tokens. Reading the shared validator can be a distraction. The same symptom occurred in its absence. The source trees of these two arrangements differ by design.

In a separate single-decision control, describing the actual coverage of the passing checks in greater detail yielded 3/4 immediate correct replies compared with 1/4 for a terse summary. The synthetic runner really checked those behaviors. No claim about coverage was added to production tool results. Further instruction placement experiments before and within the assistant thinking turn failed to improve on their matched control. All 96 first-decision probes completed their streams. None of the proposed calls in those probes was executed.

In four further sessions with fresh engine seeds and isolated checks, all four answers had the required references. The last request of each was replayed in memory with two explicit seeds, with and without the previous assistant reasoning fields. The replay preserved visible messages, images, tool calls and results. The new proposals were scored without execution. Keeping and dropping the reasoning each produced 6/8 immediate complete deliveries. Hermes achieved 4/4 for both. In OMP, removing those fields helped one pair and hurt another, leaving 2/4 each. Median reasoning fell from 659.5 to 348.5 tokens, while aggregate prefix reuse fell from 99.94% to 92.94%. Near-identical replays favor warm hits. These replays measure the final decision on previously successful tasks. The server still preserves the previous reasoning in tool sessions.

Across the new passing-task controls without an additional reminder, 28/28 sessions met the functional checks. Only 7/28 returned without further tools once the check and document were available. This descriptive count pools the two runner arrangements, fixed-seed sessions and four fresh-seed controls. It includes the paired runs reported above. No automatic follow-up after visible completion was observed in those controls.

### Isolated long OMP sessions on 0108

The long shipping task now carries its own integration test. The complete benchmark and independent audit are outside the agent workspace. The OMP client ran directly against the same server with a synthetic history, no prompt addition from the test driver and no forced compaction method. The observer checked the order file, the four retrieved references, the three delivery identifiers and the repaired API independently. A passing run requires all ten values in the answer, a valid artifact and a successful final check after the last source change. Durations are in seconds.

| Run | Peak input | Compactions | Model turns | Tool results | File | References | API | Complete | Total | After evidence | Extra calls | Warm reuse |
|---|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|
| 1 | 224328 | 1 | 5 | 18 | 3/3 | 10/10 | Yes | Yes | 265.91 | 17.73 | 0 | 99.28% |
| 2 | 224165 | 1 | 7 | 18 | 0/3 | 10/10 | Yes | No | 255.60 | — | — | 99.52% |
| 3 | 224078 | 1 | 8 | 18 | 3/3 | 9/10 | Yes | No | 359.13 | — | — | 98.96% |

One of the three isolated sessions passed. Post-evidence time includes writing and delivery. Warm reuse is the token-weighted share in the turns after the first changed prefix. The earlier series passed 1/3 and included two concurrent sessions and a different checker. Differences in concurrency and the checker limit comparisons across the two series.

The second run recorded a successful write event. The requested file was absent at the end. Its destination was not recorded. In the third run a temporary presence check confirmed the exact requested path and the file passed the content check. Two more tool calls followed the evidence and the agent omitted the checklist ID from its answer. The 121.70 seconds between the evidence and that incomplete reply are excluded from successful delivery timing.

All fourteen periodic-text warnings in the 417 matched requests came from rejected experimental reminders during single-step probes. None came from the complete agent runs or the terminal replays. In particular, both final responses with over 6400 reasoning tokens ended without a periodic-text warning. A repetition detector alone misses unnecessary work across distinct tools. No additional reminder, reasoning-history filter or forced stop was enabled.
