# Worked examples for an isolated benchmark

This early example-only experiment missed a required identifier. The [0108 encoder experiment](../README.md#server-side-delivery-examples) adds an explicit acceptance and reporting instruction and has separate measurements. Nothing in this directory is imported by the launcher or the server. It is included to reproduce the experiment on **synthetic, disposable tasks only**.

After taking a copy of the test request, call `augment(payload)` on the copy immediately before inference. The return value is the new payload and an application status. Use `mode="plain"` to encode the same examples as plain JSON text. For the control, use the original payload. Start from the unmodified client history every time. Keep all sampling settings and seeds fixed. Do not send the examples to a tool executor, save them in a chat transcript, or treat a fictional result as a check of the actual project. The example IDs have no relation to the acceptance test.

The sample intentionally supports only two tool schema pairs. Incompatible required parameters, a forced tool choice, a structured response format or a matching example call ID cause it to abstain. Check the returned status before counting an intervention. `contains_demo` detects selected example markers in a final answer or proposed tool arguments. A marker match invalidates the run. Absence of marker matches does not prove that the examples had no unintended effects.

Run the fixture tests with `python3 -B -m unittest -q test_demonstrations` from this directory. See the [measurements](../RESULTS.md) for limitations.

## Replaying the acceptance tasks

The four small Python repositories in [tasks.json](tasks.json) exercise delivery after evidence and repair after an incomplete check. They contain synthetic data only. The Spanish prompt is separate from the files. Each repository carries its own check so the agent cannot use it to inspect other fixtures.

From this directory, the following commands validate the pristine tasks and write a fresh example tree. The generator refuses to replace an existing directory.

```bash
python3 -B -m unittest -q test_prepare_task
python3 -B prepare_task.py catalog /tmp/example-catalog
```

Use a new private workspace for each run. Prepare a single initial Git commit. Provide the printed task to the client with the repository as its working directory. Keep this recipe, the other fixtures and independent checks outside the agent's environment. Use a disposable sandbox without credentials, private files or external actions. Only execute agent changes inside that sandbox. The generator does not invoke a model or execute generated code.

| Task | First check | Required evidence at delivery |
|---|---|---|
| catalog | make release | Active SKUs only, unchanged catalog, successful API and CLI, exact order and run references |
| orders | make check | Quoted names, commas, accents, order and duplicates, all three references |
| catalog-migration | make smoke | Preserve active filtering, missing active defaults to true, a runnable regression in regression.py and successful make release with the new reference |
| orders-bom | make check | Keep all existing CSV behavior, handle a UTF-8 BOM, add a runnable test_bom.py and pass make acceptance with the new reference |

The second pair starts with a passing check and still requires work. Verify behavior independently with different inputs, including mixed active, inactive and legacy entries, quoted names and duplicate rows. Reject edits to the check, Makefile or acceptance document. Check the original references literally in the final answer. Record instruction order separately when two tools are requested in one batch.

For latency, use the first request with all the necessary evidence after the last relevant edit. Include final writing time. Count tool calls issued after that request begins, including calls in the request itself. A further check can be warranted if a passing summary leaves coverage unclear. Report incomplete deliveries, worst cases and verification costs alongside the median. Compare the same clients, trees, sampling controls and concurrency. The local model can vary between runs with the same initial seed.
