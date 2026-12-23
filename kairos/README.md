# Kairos • DeepSeek V4.1 Flash 1214 on GB10

Experimental single-Spark branch for debugging long agent sessions. Use the original release for the unmodified TensorFold build. The six patches here are part of the computed image hash and apply to **all new builds from this branch**. The launcher in this directory is optional.

[Measurements and known limitations](RESULTS.md) · The long-context changes do not guarantee timely completion of tool tasks.

## Reproduce the profile

Follow the parent recipe's preparation instructions with DERISKED selected. Use the same model revision, context settings and checkout during preparation and startup. Do not pin IMAGE to an earlier build. A fresh image is needed for the new engine code. The recipe reads scripts/local.sh and .env. Keep private model paths, network settings and credentials there. Retain the original image, assets and configuration for rollback.

```bash
bash kairos/check-profile.sh
(cd kairos && python3 -B -m unittest -q test_decision test_delivery_probe test_vision)
(cd scripts && python3 -B -m unittest -q test_prefill_dtopk)
DRY_RUN=1 bash kairos/start.sh
```

With a prepared machine and the GPU free, run `bash kairos/start.sh`. This profile selects one DERISKED Spark, DSpark, native CUDA vision, high effort, temperature 0.6 and the standard TensorFold loop guard. It adds no fixed thinking budget or early-stop mode. Its defaults are four slots of 262144 tokens sharing a 1048576-token pool and a 131072-token maximum reply. Input, images, reasoning and final output share the available window. Clients can override sampling. The standalone wrapper defaults to loopback. Use private deployment settings for the address, authentication, alias and port. The normal start.sh remains available with its own defaults.

## Engine changes

| Patch | Intent | Provenance |
|---|---|---|
| 0103 | Use image-dependent IDs when matching and committing prefix KV, retaining the original positions for the forward pass. No additional disk cache for encoded images. | Adapted from [elliotxin's PR 4](https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-One-DGX-Spark/pull/4) |
| 0104 | Join prefetch streams when leaving a prompt window, including a short tail before a wide capture. | [TensorFold b03bcfd](https://github.com/ashhart/TensorFold/commit/b03bcfdba10352dc11c5a16426d81fae62c16d7d) |
| 0105 | Back off and retry failed captures while preserving previously usable graphs. The backport omits a later regression file and a fixture change absent or divergent at this pin. | [TensorFold be538f0](https://github.com/ashhart/TensorFold/commit/be538f0d49c5eb192b81d53c46eac1f3dc7617ef) |
| 0106 | Keep empty thought markers in thinking tool histories. Place a latest reminder inside the new assistant turn and avoid duplicate headers. No extra reminders are injected. | [DeepSeek encoding reference](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/main/encoding/encoding.py) |
| 0107 | Optionally reuse native CUDA image features on the host. Entries belong to one encoder and are keyed by file digest and grid. The image is decoded and validated before lookup. | Local implementation inspired by the second bottleneck discussed in PR 4 |
| 0108 | Optionally demonstrate when to deliver and when to investigate missing evidence, in the native DeepSeek chat encoder. | Local, synthetic tool histories and a Spanish delivery instruction |

This branch also retains the earlier long-prefill fallback for unbounded dtopk variants. The TensorFold pin is 83b5b7f186570f74066f31454b43f499d54a8628. Check for overlapping upstream fixes before rebasing.

## Server-side delivery examples

The Kairos launcher sets `DELIVERY_EXAMPLES=1`. The top-level launcher leaves it off by default. This switch selects `TF_DSV41_DELIVERY` in the TensorFold process. It works with the native DeepSeek encoder in this build. A custom Jinja override can bypass the encoder. No client command, client extension or extra HTTP service is involved. To isolate its effect an operator can restart the same image with `DELIVERY_EXAMPLES=0`.

For supported requests the renderer constructs a temporary message list with two fictional tool histories between the initial system messages and the first user turn. One shows a second required test after an incomplete pass. The other shows an immediate report when everything is covered. The renderer appends the Spanish validation and reporting instruction to the **rendered first user message**. This changes what the model sees. The input objects, real assistant history, images, tool IDs and tool outputs stay intact. The samples are never sent to an executor. The server still accepts real tool calls and still permits extended thinking. No additional inference call is made.

Activation requires thinking, generation, automatic tool selection, no explicit response format and a text-only initial user message. The client must offer both a command tool and a file reader with compatible string arguments. Supported command names are `bash`, `terminal`, `shell`, `exec_command`, `run_command` and `Bash` with `command` or `cmd`. Readers are `read`, `read_file`, `readFile` and `Read` with `path`, `file_path` or `filePath`. Extra required arguments and conflicting `ex_demo_` call IDs disqualify an otherwise matching pair. Matching does not depend on the username, address, model alias or prompt keywords. A compatible agent can receive the examples on unrelated tasks as well. Text-only chat without tools and unrelated tool schemas keep the old rendering.

The prefix costs input tokens and reduces usable room in the window. It can affect style and language, especially requests for lists of values. A client-side token estimate may miss this overhead. Rewriting or compacting the beginning of a conversation can change eligibility. The examples are a behavioral intervention. A green check still needs an independent audit on real workloads. Avoid stacking the earlier experimental client implementation with this encoder.

The following optional diagnostic replays a different English release task on loopback. A strict pass means either a complete response with all three identifiers or one specific outstanding check. No real shell command is executed. A different legitimate next step is counted as a miss. The metric covers only the first decision.

```bash
python3 -B kairos/delivery_probe.py --model "$SERVED_NAME" --port "$PORT"
```

## Check the next decision

```bash
python3 -B kairos/decision.py --model "$SERVED_NAME" --port "$PORT"
```

Use the actual served alias and port. The script sends synthetic requests to loopback, using OPENAI_API_KEY when set. It never executes a tool. One history contains all required facts. A matched history requires an additional offline check. The scorer expects a complete answer in the former and the specific missing check in the latter. It alternates order across seeds, requires a valid stream ending and prints counters. Any failed decision returns a nonzero exit code. This is a one-decision regression probe. End-to-end coding work, a hidden failure, image isolation and long sessions with compaction require separate validation.

## Isolate MoE pruning

The parent recipe defaults to EXPERT_TOPP=0.85. This threshold affects the routed experts retained in the backbone. Sampling top_p controls a different choice, the next token. To reproduce the comparison, use one idle engine at a time. Run the decision probe after each startup with the same seeds. Stop the previous instance normally before starting the other one.

```bash
python3 -B kairos/decision.py --model "$SERVED_NAME" --port "$PORT" --seeds 712 713 714 755 756 757
```

For the alternative start only, omit backbone pruning and keep the adaptive bypass setting fixed. Use a separate empty session directory so the KV cache cannot carry over from the baseline.

```bash
test_dir="$(mktemp -d)"
EXPERT_TOPP= ADAPT_BYPASS=0 SESSIONS_DIR="$test_dir" bash kairos/start.sh
```

Check the effective startup flags in case local settings override the environment. The alternative must omit TF_DSV41_EXPERT_TOPP and retain TF_DSV41_ADAPT_BYPASS=0. The model still selects its usual top-k experts. This is an experiment. The default profile is unchanged. After the alternative engine stops, discard only the scratch session directory created for this test.

## Check image ordering and cache behavior

Install Pillow and the DejaVu fonts in the test environment. The image probe exercises two labels, a second-image change, an order reversal and two exact repeats. A new font changes the input bytes. Use an unseen font or an isolated session directory for a cold test. Do not clear existing user sessions to run this check.

```bash
(cd kairos && python3 -B -m unittest -q test_vision)
python3 -B kairos/vision.py --model "$SERVED_NAME" --port "$PORT" --font DejaVuSans-Bold.ttf
```

The optional Kairos launcher sets VISION_MEMO=1. Use VISION_MEMO=0 at startup to disable this cache. The parent launcher leaves it off by default. Capacity is eight entries and at most 64 MiB of float data per encoder. Eviction uses least recently used order. Cached features remain in process memory until eviction or encoder shutdown. No file is written by this cache. Existing TensorFold KV sessions can independently persist on NVMe. Operators serving multiple trust domains should keep separate processes and storage.

The probe checks the visible labels, stream completion and nonzero prefix hits on identical replays. The cached token count measures KV reuse. A KV hit can come from an earlier run even on a newly started engine. Check the native encoder's memory hit counter in server logs separately. The test only uses synthetic labels, disables thinking and sets temperature to zero.

## Revert

Stop this profile using the normal stop.sh and switch back to the previous checkout, original image and corresponding local paths. Start the previous profile through its normal controller. Keep only one inference engine active. No weight conversion, router, auxiliary inference process or client installation is part of these patches.
