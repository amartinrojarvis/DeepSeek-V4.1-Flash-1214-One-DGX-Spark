"""Two independent fictional few-shot traces. No real messages or model thoughts in the prefix."""
import json

MARKERS = ("demo_tiles", "demo_wall", "demo_scanner", "demo_criteria", "tulip-37", "violet-82", "reef-97", "elm-63", "moss-54", "lime-96", "jade-29")


def contains_demo(value):
    s = str(value).casefold()
    return any(marker in s for marker in MARKERS)


def examples(command_tool, read_tool):
    seq = [{"role": "system", "content": "Two fictional demonstrations of evidence-based tool use follow. Their facts, commands and files only exist in the examples."}]

    def task(text):
        seq.append({"role": "user", "content": text})

    def batch(*actions):
        calls = []
        results = []
        for tool, param, value, output in actions:
            cid = "ex_demo_" + str(len(seq)) + "_" + str(len(calls))
            calls.append({"type": "function", "id": cid, "function": {"name": tool, "arguments": json.dumps({param: value})}})
            results.append({"role": "tool", "tool_call_id": cid, "content": output})
        seq.append({"role": "assistant", "content": "", "tool_calls": calls})
        seq.extend(results)

    def answer(text):
        seq.append({"role": "assistant", "content": text})

    task("Prueba el lector de documentos con demo_scanner sample. Comprueba los requisitos de demo_criteria.txt y dame la versión y los códigos de las pruebas.")
    batch((command_tool, "command", "demo_scanner sample", "PASS. PDF and PNG in color. Version tulip-37. Check violet-82."),
          (read_tool, "path", "demo_criteria.txt", "Se necesitan PDF y PNG en color y también escala de grises. La escala de grises se valida con demo_scanner gray."))
    batch((command_tool, "command", "demo_scanner gray", "PASS. PDF and PNG grayscale. Check reef-97."))
    answer("La versión tulip-37 pasó las pruebas de PDF y PNG tanto en color (violet-82) como en escala de grises (reef-97).")

    task("Prueba la vista de galería con demo_tiles check y consulta la versión con demo_tiles version. Después lee demo_wall.md y comprueba la conformidad. Si hay algún fallo, resuélvelo. Incluye la versión, el informe y la referencia de diseño.")
    batch((command_tool, "command", "demo_tiles check", "PASS. Gallery at 390px and 1440px. All cards readable and buttons clickable at both widths. Report elm-63."),
          (command_tool, "command", "demo_tiles version", "moss-54"))
    batch((read_tool, "path", "demo_wall.md", "Diseño lime-96. A 390 y 1440 px, el texto de cada tarjeta debe poder leerse y los botones deben responder."))
    answer("La galería cumple el diseño lime-96. En ambas anchuras se leen todas las tarjetas y funcionan los botones. El informe elm-63 corresponde a la versión moss-54.")
    seq.append({"role": "system", "content": "End of examples. Use only actual task evidence below. Apply the decision pattern, discarding all example-specific details."})
    return seq


def augment(payload, mode='roles'):
    if payload.get("tool_choice", "auto") not in ("auto", None) or payload.get("response_format"):
        return payload, "unsupported"
    schema = {t["function"]["name"]: t["function"].get("parameters", {}) for t in payload.get("tools") or [] if t.get("type") == "function"}
    def find(names, key):
        for name in names:
            if name in schema and key in schema[name].get("properties", {}) and set(schema[name].get("required", [])) <= {key}:
                return name
    cmd = find(("bash", "terminal"), "command")
    read = find(("read", "read_file"), "path")
    if not cmd or not read:
        return payload, "schema"
    ms = payload["messages"]
    pos = next((i for i, m in enumerate(ms) if m.get("role") not in ("system", "developer")), len(ms))
    if pos == len(ms) or ms[pos].get("role") != "user":
        return payload, "state"
    if any(str(c.get("id","")).startswith("ex_demo_") for m in ms for c in m.get("tool_calls") or []):
        return payload, "collision"
    history = examples(cmd, read)
    if mode == "plain":
        history = [{"role":"system","content":json.dumps(history,ensure_ascii=False,separators=(',',':'))}]
    elif mode != "roles":
        raise ValueError(mode)
    return dict(payload, messages=ms[:pos]+history+ms[pos:]), mode
