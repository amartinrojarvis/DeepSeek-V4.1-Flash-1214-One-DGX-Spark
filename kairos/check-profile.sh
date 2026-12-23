#!/usr/bin/env bash
# No inference, downloads, credentials or profile changes.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -r -- "$work"' EXIT
mkdir -p "$work/recipe/scripts"
cp -r "$root"/{zig,start.sh,kairos} "$work/recipe/"
for file in "$root"/scripts/*; do
    [[ -f "$file" && "${file##*/}" != local.sh ]] || continue
    cp "$file" "$work/recipe/scripts/"
done
run() {
    env -i PATH="$PATH" USER="$(id -un)" HOME="$work" DRY_RUN=1 ATTIC=0 "$@"
}
test_profile() {
    local cmd
    cmd="$(run "$@" "$work/recipe/kairos/start.sh" | tail -1)"
    for option in "--reasoning-effort high" "--temperature 0.6" "--loop-guard" "--host 127.0.0.1" "--context $ctx" "--parallel $slots" "--max-tokens 131072"; do
        [[ " $cmd " == *" $option "* ]] || { echo "Missing $option"; exit 1; }
    done
    [[ "$cmd" != *"--thinking-budget"* && "$cmd" != *"--loop-guard-stop"* && "$cmd" != *"--no-drafts"* && "$cmd" != *"--no-thinking"* ]]
}
slots=4 ctx=262144 test_profile
slots=2 ctx=131072 test_profile PARALLEL=2 CONTEXT=131072
echo "Profile checks passed"
