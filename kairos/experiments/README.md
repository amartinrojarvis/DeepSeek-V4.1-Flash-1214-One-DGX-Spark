# Worked examples for an isolated benchmark

This early example-only experiment missed a required identifier. The [0108 encoder experiment](../README.md#server-side-delivery-examples) adds an explicit acceptance and reporting instruction and has separate measurements. Nothing in this directory is imported by the launcher or the server. It is included to reproduce the experiment on **synthetic, disposable tasks only**.

After taking a copy of the test request, call `augment(payload)` on the copy immediately before inference. The return value is the new payload and an application status. Use `mode="plain"` to encode the same examples as plain JSON text. For the control, use the original payload. Start from the unmodified client history every time. Keep all sampling settings and seeds fixed. Do not send the examples to a tool executor, save them in a chat transcript, or treat a fictional result as a check of the actual project. The example IDs have no relation to the acceptance test.

The sample intentionally supports only two tool schema pairs. Incompatible required parameters, a forced tool choice, a structured response format or a matching example call ID cause it to abstain. Check the returned status before counting an intervention. `contains_demo` detects selected example markers in a final answer or proposed tool arguments. A marker match invalidates the run. Absence of marker matches does not prove that the examples had no unintended effects.

Run the fixture tests with `python3 -B -m unittest -q test_demonstrations` from this directory. See the [measurements](../RESULTS.md) for limitations.
