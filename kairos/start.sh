#!/usr/bin/env bash
# Opt-in single-Spark profile. The normal launcher stays available.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
case "${1-}" in
  ""|restart) ;;
  -h|--help) echo "Usage: kairos/start.sh [restart]"; exit 0 ;;
  *) echo "Use start.sh directly for custom server flags." >&2; exit 2 ;;
esac
(( $# <= 1 )) || exit 2
export DERISKED=1
export HOST="${HOST:-127.0.0.1}"
export PARALLEL="${PARALLEL:-4}" CONTEXT="${CONTEXT:-262144}"
export POOL_TOKENS="${POOL_TOKENS:-1048576}" MAX_TOKENS="${MAX_TOKENS:-131072}"
export THINKING=1 REASONING_EFFORT=high VISION=1 VISION_NATIVE=1 VISION_STREAM=1 DRAFTS=1
export VISION_MEMO="${VISION_MEMO:-1}"
export DELIVERY_EXAMPLES="${DELIVERY_EXAMPLES:-1}"
exec bash "$root/start.sh" "$@" --temperature 0.6 --loop-guard
