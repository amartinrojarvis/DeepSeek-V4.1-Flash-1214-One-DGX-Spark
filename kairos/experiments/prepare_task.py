"""Prepare one synthetic repository in a fresh directory. Print its task to stdout."""
import argparse
import json
from pathlib import Path


TASKS = json.loads(Path(__file__).with_name("tasks.json").read_text(encoding="utf-8"))


def prepare(case, target):
    task = TASKS[case]
    target.mkdir(mode=0o700, exist_ok=False)
    for name, body in task["files"].items():
        if name != Path(name).name or name in ("", ".", ".."):
            raise ValueError("Invalid fixture path")
        (target / name).write_text(body, encoding="utf-8")
    (target / "check").chmod(0o755)
    (target / ".gitignore").write_text("__pycache__/\n*.pyc\n", encoding="utf-8")
    return task["task"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=sorted(TASKS))
    parser.add_argument("target", type=Path)
    options = parser.parse_args()
    print(prepare(options.case, options.target))
