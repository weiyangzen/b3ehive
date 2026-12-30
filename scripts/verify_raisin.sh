#!/bin/bash
# Verify the Ring-0 RaisinLang NGP+PERFITRSI kernel (`formal/raisin_ngp_rsi/`):
# runs `raisin check`, `raisin prove`, `raisin test`, and native FFI <-> Python
# differential parity (< 1e-11) when Raisin compilers are available.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KERNEL_DIR="${ROOT_DIR}/formal/raisin_ngp_rsi"
KERNEL_SRC="${KERNEL_DIR}/ngp_rsi_kernel.rsn"
TEST_SRC="${KERNEL_DIR}/ngp_rsi_kernel_test.rsn"
MODE="${B3_RAISIN_ENGINE:-auto}"

if [[ "$MODE" == "off" ]]; then
  echo "RaisinLang verification skipped (B3_RAISIN_ENGINE=off)."
  exit 0
fi

RAISIN_BIN="${B3_RAISIN_BIN:-$(command -v raisin 2>/dev/null || true)}"
if [[ -z "$RAISIN_BIN" && -x "${ROOT_DIR}/../raisin/targets/x86_backend/raisin_x86/target/release/raisin" ]]; then
  RAISIN_BIN="${ROOT_DIR}/../raisin/targets/x86_backend/raisin_x86/target/release/raisin"
fi

if [[ -n "$RAISIN_BIN" ]]; then
  "$RAISIN_BIN" check "$KERNEL_SRC"
  "$RAISIN_BIN" check "$TEST_SRC"
  "$RAISIN_BIN" prove "$KERNEL_SRC"
  "$RAISIN_BIN" test "$TEST_SRC"
elif [[ "$MODE" == "raisin" ]]; then
  echo "ERROR: B3_RAISIN_ENGINE=raisin but no raisin binary found." >&2
  exit 1
else
  echo "INFO: raisin CLI not found; verifying Python stdlib mirror and bridge availability."
fi

python3 - "${ROOT_DIR}" "$MODE" <<'PY'
import importlib.util, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
mode = sys.argv[2]
spec = importlib.util.spec_from_file_location(
    "raisin_bridge", root / "optimization-cron-builder" / "scripts" / "raisin_bridge.py"
)
rb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rb)
eng = rb.NgpRsiEngine(mode)
parity = rb.verify_differential_parity()
if mode == "raisin" and not parity["parity_checked"]:
    raise SystemExit("ERROR: native Raisin FFI parity check did not run under B3_RAISIN_ENGINE=raisin")
print("b3ehive RaisinLang kernel verified:", json.dumps({"engine": eng.info()["active_backend"], "parity": parity}))
PY
