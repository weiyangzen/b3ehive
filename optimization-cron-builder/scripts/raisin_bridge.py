#!/usr/bin/env python3
"""Switchable Ring-0 RaisinLang <-> Python stdlib bridge for b3ehive v3.5.0.

Provides bit-equivalent Macro-NGP (6:3:1) + PERFITRSI v0.13.0 statistical gate,
alpha-spending, exact Clopper-Pearson paired intervals, Hoeffding bounds,
exact zero-loss early stopping, and MAD-guarded Huberized robust advantage.

Engine switch (`B3_RAISIN_ENGINE` or `--engine`):
  - auto   (default): use compiled native Raisin shared library when available,
                      else fall back seamlessly to pure Python stdlib mirror.
  - raisin          : require native Raisin kernel (fail closed if unavailable).
  - python | off    : run pure Python stdlib mirror.
"""

from __future__ import annotations

import ctypes
import hashlib
import math
import os
import pathlib
import platform
import shutil
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Sequence, Tuple


HERE = pathlib.Path(__file__).resolve().parent


def _find_kernel_source() -> Optional[pathlib.Path]:
    candidates = [
        HERE / "raisin_ngp_rsi" / "ngp_rsi_kernel.rsn",
        HERE.parents[1] / "formal" / "raisin_ngp_rsi" / "ngp_rsi_kernel.rsn",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def _find_raisin_compilers() -> Dict[str, Optional[str]]:
    repo_root = HERE.parents[1]
    sibling_raisin = repo_root.parent / "raisin"
    x86_candidates = [
        os.environ.get("B3_RAISIN_BIN", ""),
        shutil.which("raisin") or "",
        str(sibling_raisin / "targets" / "x86_backend" / "raisin_x86" / "target" / "release" / "raisin"),
    ]
    arm64_candidates = [
        os.environ.get("B3_RAISIN_ARM64_BIN", ""),
        shutil.which("raisin-arm64") or "",
        str(sibling_raisin / "targets" / "arm64_backend" / "raisin_arm64" / "target" / "release" / "raisin-arm64"),
    ]
    x86_bin = next((c for c in x86_candidates if c and pathlib.Path(c).is_file() and os.access(c, os.X_OK)), None)
    arm64_bin = next((c for c in arm64_candidates if c and pathlib.Path(c).is_file() and os.access(c, os.X_OK)), None)
    return {"raisin": x86_bin, "raisin_arm64": arm64_bin}


# =============================================================================
# Pure Python stdlib mirror (bit-equivalent to ngp_rsi_kernel.rsn)
# =============================================================================

def _round_half_even_ratio(num: int, den: int) -> int:
    if den <= 0:
        return 0
    q, r = divmod(num, den)
    twice_r = r * 2
    if twice_r > den:
        return q + 1
    if twice_r == den and (q & 1) == 1:
        return q + 1
    return q


def py_allocate_slots(budget: int, macro_mode: bool = True) -> Tuple[int, int, int]:
    if budget <= 0:
        return (0, 0, 0)
    if budget == 1:
        return (1, 0, 0)
    if budget == 2:
        return (1, 0, 1)
    if macro_mode:
        if budget == 10:
            return (6, 3, 1)
        weird = max(1, _round_half_even_ratio(budget, 10))
        bad = max(1, _round_half_even_ratio(budget * 3, 10))
        while bad + weird >= budget:
            if bad > 1:
                bad -= 1
            elif weird > 1:
                weird -= 1
            else:
                break
        good = budget - bad - weird
        return (good, bad, weird)
    if budget == 5:
        return (3, 1, 1)
    bad = max(1, _round_half_even_ratio(budget * 2, 10))
    weird = max(1, _round_half_even_ratio(budget * 2, 10))
    while bad + weird >= budget:
        if bad > 1:
            bad -= 1
        elif weird > 1:
            weird -= 1
        else:
            break
    good = budget - bad - weird
    return (good, bad, weird)


def py_alpha_spend(alpha_bps: int, attempt: int) -> float:
    base = float(alpha_bps) / 10000.0
    if attempt <= 0:
        return base
    return base / (float(attempt) * float(attempt + 1))


def py_binomial_upper_tail(k: int, n: int, p: float) -> float:
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    mode = min(int(math.floor((n + 1) * p)), n)
    total = 1.0
    tail = 1.0 if mode >= k else 0.0
    odds = p / (1.0 - p)

    mass = 1.0
    for i in range(mode, 0, -1):
        mass *= float(i) / (float(n - i + 1) * odds)
        total += mass
        if i > k:
            tail += mass
        if mass < 1e-24:
            break

    mass = 1.0
    for j in range(mode, n):
        mass *= float(n - j) / float(j + 1) * odds
        total += mass
        if j + 1 >= k:
            tail += mass
        if mass < 1e-24:
            break
    return tail / total


def py_cp_lower(k: int, n: int, alpha: float) -> float:
    tail = alpha * (1.0 - 1e-12)
    if k <= 0 or n <= 0:
        return 0.0
    if k == n:
        return math.exp(math.log(tail) / float(n))
    lo = 0.0
    hi = float(k) / float(n)
    for _ in range(64):
        mid = (lo + hi) * 0.5
        if mid == lo or mid == hi:
            break
        if py_binomial_upper_tail(k, n, mid) < tail:
            lo = mid
        else:
            hi = mid
    return lo


def py_paired_cp_interval(improved: int, regressed: int, n: int) -> Tuple[float, float]:
    if n <= 0 or improved < 0 or regressed < 0 or improved > n or regressed > n - improved:
        return (-1.0, 1.0)
    if n > 1_000_000:
        eff = float(improved - regressed) / float(n)
        rad = math.sqrt(2.0 * math.log(40.0) / float(n))
        return (max(-1.0, eff - rad), min(1.0, eff + rad))
    disagreements = improved + regressed
    p_lo = py_cp_lower(disagreements, n, 0.0125)
    p_hi = 1.0 - py_cp_lower(n - disagreements, n, 0.0125)
    q_lo = py_cp_lower(improved, disagreements, 0.0125)
    q_hi = 1.0 - py_cp_lower(disagreements - improved, disagreements, 0.0125)
    low_sign = 2.0 * q_lo - 1.0
    high_sign = 2.0 * q_hi - 1.0
    return (min(p_lo * low_sign, p_hi * low_sign), max(p_lo * high_sign, p_hi * high_sign))


def py_hoeffding_upper(mean_gain: float, n: int) -> float:
    if mean_gain <= 0.0 or n <= 0:
        return 1.0
    return math.exp(-0.5 * float(n) * mean_gain * mean_gain)


def py_perfit_review_gate(
    wins: int,
    losses: int,
    comparable_pairs: int,
    min_pairs: int,
    gain_bps: int,
    alpha_bps: int,
    attempt: int,
    graded: bool,
    graded_mean_gain: float,
    guards_ok: bool,
) -> Tuple[int, Dict[str, float]]:
    alpha = py_alpha_spend(alpha_bps, attempt)
    if graded:
        abs_gain = float(graded_mean_gain)
        p_val = py_hoeffding_upper(abs_gain, comparable_pairs)
        if comparable_pairs > 0:
            rad = math.sqrt(2.0 * math.log(40.0) / float(comparable_pairs))
            ci_lo = max(-1.0, abs_gain - rad)
            ci_hi = min(1.0, abs_gain + rad)
        else:
            ci_lo, ci_hi = -1.0, 1.0
    else:
        abs_gain = float(wins - losses) / float(comparable_pairs) if comparable_pairs > 0 else 0.0
        p_val = py_binomial_upper_tail(wins, wins + losses, 0.5)
        ci_lo, ci_hi = py_paired_cp_interval(wins, losses, comparable_pairs)

    flags = 0
    if comparable_pairs < min_pairs or comparable_pairs == 0:
        flags |= 1
    if graded:
        if abs_gain + 1e-15 < float(gain_bps) / 10000.0:
            flags |= 2
    else:
        if wins < losses or (wins - losses) * 10000 < gain_bps * comparable_pairs:
            flags |= 2
    if p_val + 1e-18 > alpha:
        flags |= 4
    if not guards_ok:
        flags |= 8

    return flags, {
        "alpha": alpha,
        "p_value": p_val,
        "ci_low": ci_lo,
        "ci_high": ci_hi,
        "absolute_gain": abs_gain,
    }


def py_exact_early_stop(successes: int, remaining: int, target: int, width: int) -> Tuple[int, int]:
    if successes >= target:
        return (1, 0)
    if successes + remaining < target:
        return (-1, 0)
    until_pass = target - successes
    until_fail = successes + remaining - target + 1
    batch = min(until_pass, until_fail)
    if width > 0:
        batch = min(batch, width)
    batch = max(1, batch)
    return (0, batch)


def py_robust_ngp_advantage(
    scores: Sequence[float],
    valid_mask: Sequence[bool],
    macro_robust: bool = True,
) -> List[float]:
    n = len(scores)
    out = [0.0] * n
    valid_vals = [float(scores[i]) for i in range(n) if valid_mask[i]]
    count = len(valid_vals)
    if count <= 1:
        return out
    if not macro_robust:
        scale = max(1.0, max(abs(x) for x in valid_vals))
        mu = math.fsum(x / scale for x in valid_vals) / count
        sigma = math.sqrt(math.fsum((x / scale - mu) ** 2 for x in valid_vals) / count)
        if sigma > 1e-12 / scale:
            eps = 1e-9 / scale
            for i in range(n):
                if valid_mask[i]:
                    out[i] = (float(scores[i]) / scale - mu) / (sigma + eps)
        return out

    svals = sorted(valid_vals)
    mid = count // 2
    med = svals[mid] if (count & 1) else 0.5 * (svals[mid - 1] + svals[mid])
    devs = sorted(abs(x - med) for x in svals)
    mad = devs[mid] if (count & 1) else 0.5 * (devs[mid - 1] + devs[mid])
    spread = 1.4826 * mad
    if spread <= 1e-12:
        spread = (math.fsum(devs) / count) * 1.253314
    if spread > 1e-12:
        for i in range(n):
            if valid_mask[i]:
                z = (float(scores[i]) - med) / (spread + 1e-9)
                out[i] = max(-3.5, min(3.5, z))
    return out


# =============================================================================
# Native Raisin Shared-Library Loader (macOS Apple Silicon Mach-O & Linux x86-64)
# =============================================================================

class NativeRaisinKernel:
    """Loaded native C-ABI handle for `ngp_rsi_kernel.rsn`."""

    def __init__(self, lib_path: pathlib.Path, source_sha256: str, compiler: str):
        self.lib_path = lib_path
        self.source_sha256 = source_sha256
        self.compiler = compiler
        lib = ctypes.CDLL(str(lib_path))
        self._lib = lib

        lib.b3e_rsn_macro_ngp_allocate.argtypes = [
            ctypes.c_uint64, ctypes.c_uint64,
            ctypes.POINTER(ctypes.c_uint64), ctypes.c_uint64,
        ]
        lib.b3e_rsn_macro_ngp_allocate.restype = ctypes.c_uint64

        lib.b3e_rsn_alpha_spend.argtypes = [ctypes.c_uint64, ctypes.c_uint64]
        lib.b3e_rsn_alpha_spend.restype = ctypes.c_double

        lib.b3e_rsn_binomial_upper_tail.argtypes = [ctypes.c_uint64, ctypes.c_uint64, ctypes.c_double]
        lib.b3e_rsn_binomial_upper_tail.restype = ctypes.c_double

        lib.b3e_rsn_paired_cp_interval.argtypes = [
            ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64,
            ctypes.POINTER(ctypes.c_double), ctypes.c_uint64,
        ]
        lib.b3e_rsn_paired_cp_interval.restype = ctypes.c_uint64

        lib.b3e_rsn_hoeffding_upper.argtypes = [ctypes.c_double, ctypes.c_uint64]
        lib.b3e_rsn_hoeffding_upper.restype = ctypes.c_double

        lib.b3e_rsn_perfit_review_gate.argtypes = [
            ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64,
            ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64,
            ctypes.c_double, ctypes.c_uint64,
            ctypes.POINTER(ctypes.c_double), ctypes.c_uint64,
        ]
        lib.b3e_rsn_perfit_review_gate.restype = ctypes.c_uint64

        lib.b3e_rsn_exact_early_stop.argtypes = [
            ctypes.c_int64, ctypes.c_int64, ctypes.c_int64, ctypes.c_int64,
            ctypes.POINTER(ctypes.c_int64), ctypes.c_uint64,
        ]
        lib.b3e_rsn_exact_early_stop.restype = ctypes.c_int64

        lib.b3e_rsn_robust_ngp_advantage.argtypes = [
            ctypes.POINTER(ctypes.c_double), ctypes.c_uint64,
            ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint64,
            ctypes.c_uint64,
            ctypes.POINTER(ctypes.c_double), ctypes.c_uint64,
            ctypes.POINTER(ctypes.c_double), ctypes.c_uint64,
        ]
        lib.b3e_rsn_robust_ngp_advantage.restype = ctypes.c_uint64

    def allocate_slots(self, budget: int, macro_mode: bool = True) -> Tuple[int, int, int]:
        if budget <= 0:
            return (0, 0, 0)
        out = (ctypes.c_uint64 * 3)()
        rc = self._lib.b3e_rsn_macro_ngp_allocate(int(budget), 1 if macro_mode else 0, out, 3)
        if rc != 0:
            raise RuntimeError(f"b3e_rsn_macro_ngp_allocate failed with rc={rc}")
        return (int(out[0]), int(out[1]), int(out[2]))

    def alpha_spend(self, alpha_bps: int, attempt: int) -> float:
        return float(self._lib.b3e_rsn_alpha_spend(max(0, int(alpha_bps)), max(0, int(attempt))))

    def binomial_upper_tail(self, k: int, n: int, p: float) -> float:
        return float(self._lib.b3e_rsn_binomial_upper_tail(max(0, int(k)), max(0, int(n)), float(p)))

    def paired_cp_interval(self, improved: int, regressed: int, n: int) -> Tuple[float, float]:
        if n <= 0 or improved < 0 or regressed < 0 or improved > n or regressed > n - improved:
            return (-1.0, 1.0)
        ci = (ctypes.c_double * 2)()
        rc = self._lib.b3e_rsn_paired_cp_interval(int(improved), int(regressed), int(n), ci, 2)
        if rc != 0:
            raise RuntimeError(f"b3e_rsn_paired_cp_interval failed with rc={rc}")
        return (float(ci[0]), float(ci[1]))

    def hoeffding_upper(self, mean_gain: float, n: int) -> float:
        return float(self._lib.b3e_rsn_hoeffding_upper(float(mean_gain), max(0, int(n))))

    def perfit_review_gate(
        self,
        wins: int,
        losses: int,
        comparable_pairs: int,
        min_pairs: int,
        gain_bps: int,
        alpha_bps: int,
        attempt: int,
        graded: bool,
        graded_mean_gain: float,
        guards_ok: bool,
    ) -> Tuple[int, Dict[str, float]]:
        metrics = (ctypes.c_double * 5)()
        flags = int(
            self._lib.b3e_rsn_perfit_review_gate(
                max(0, int(wins)),
                max(0, int(losses)),
                max(0, int(comparable_pairs)),
                max(0, int(min_pairs)),
                max(0, int(gain_bps)),
                max(0, int(alpha_bps)),
                max(0, int(attempt)),
                1 if graded else 0,
                float(graded_mean_gain),
                1 if guards_ok else 0,
                metrics,
                5,
            )
        )
        return flags, {
            "alpha": float(metrics[0]),
            "p_value": float(metrics[1]),
            "ci_low": float(metrics[2]),
            "ci_high": float(metrics[3]),
            "absolute_gain": float(metrics[4]),
        }

    def exact_early_stop(self, successes: int, remaining: int, target: int, width: int) -> Tuple[int, int]:
        batch = (ctypes.c_int64 * 1)()
        status = int(self._lib.b3e_rsn_exact_early_stop(int(successes), int(remaining), int(target), int(width), batch, 1))
        return (status, int(batch[0]))

    def robust_ngp_advantage(
        self,
        scores: Sequence[float],
        valid_mask: Sequence[bool],
        macro_robust: bool = True,
    ) -> List[float]:
        n = len(scores)
        if n == 0:
            return []
        s_arr = (ctypes.c_double * n)(*[float(x) for x in scores])
        m_arr = (ctypes.c_uint8 * n)(*[1 if v else 0 for v in valid_mask])
        scratch_len = max(2, 2 * n)
        scratch = (ctypes.c_double * scratch_len)()
        out = (ctypes.c_double * n)()
        rc = self._lib.b3e_rsn_robust_ngp_advantage(
            s_arr, n, m_arr, n, 1 if macro_robust else 0, scratch, scratch_len, out, n
        )
        if rc != 0:
            raise RuntimeError(f"b3e_rsn_robust_ngp_advantage failed with rc={rc}")
        return [float(out[i]) for i in range(n)]


_NATIVE_CACHE: Dict[str, Optional[NativeRaisinKernel]] = {}


def _compile_or_load_native() -> Optional[NativeRaisinKernel]:
    if "kernel" in _NATIVE_CACHE:
        return _NATIVE_CACHE["kernel"]

    src = _find_kernel_source()
    if src is None:
        _NATIVE_CACHE["kernel"] = None
        return None

    source_sha = hashlib.sha256(src.read_bytes()).hexdigest()[:16]
    sys_name = platform.system().lower()
    machine = platform.machine().lower()
    compilers = _find_raisin_compilers()
    cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    if not cc:
        _NATIVE_CACHE["kernel"] = None
        return None

    cache_dir = pathlib.Path(os.environ.get("B3_RAISIN_CACHE_DIR") or (pathlib.Path(tempfile.gettempdir()) / "b3ehive-raisin-cache"))
    cache_dir.mkdir(parents=True, exist_ok=True)

    lib_path: Optional[pathlib.Path] = None
    compiler_used = ""

    if sys_name == "darwin" and machine in ("arm64", "aarch64") and compilers["raisin_arm64"]:
        compiler_used = compilers["raisin_arm64"]
        lib_path = cache_dir / f"libb3e_ngp_rsi_{source_sha}_arm64.dylib"
        if not lib_path.is_file():
            obj_path = cache_dir / f"ngp_rsi_{source_sha}_arm64.o"
            r1 = subprocess.run(
                [compiler_used, "build", str(src), "--cpu", "apple-silicon", "--emit", "macho-obj", "-o", str(obj_path)],
                capture_output=True, text=True,
            )
            if r1.returncode != 0 or not obj_path.is_file():
                _NATIVE_CACHE["kernel"] = None
                return None
            tmp_lib = cache_dir / f".tmp_{os.getpid()}_{lib_path.name}"
            r2 = subprocess.run([cc, "-dynamiclib", str(obj_path), "-o", str(tmp_lib)], capture_output=True, text=True)
            if r2.returncode != 0 or not tmp_lib.is_file():
                _NATIVE_CACHE["kernel"] = None
                return None
            tmp_lib.replace(lib_path)
    elif sys_name == "linux" and machine in ("x86_64", "amd64") and compilers["raisin"]:
        compiler_used = compilers["raisin"]
        lib_path = cache_dir / f"libb3e_ngp_rsi_{source_sha}_x86_64.so"
        if not lib_path.is_file():
            obj_path = cache_dir / f"ngp_rsi_{source_sha}_x86_64.o"
            r1 = subprocess.run(
                [compiler_used, "build", str(src), "--emit", "obj", "-o", str(obj_path)],
                capture_output=True, text=True,
            )
            if r1.returncode != 0 or not obj_path.is_file():
                _NATIVE_CACHE["kernel"] = None
                return None
            tmp_lib = cache_dir / f".tmp_{os.getpid()}_{lib_path.name}"
            r2 = subprocess.run([cc, "-shared", str(obj_path), "-o", str(tmp_lib)], capture_output=True, text=True)
            if r2.returncode != 0 or not tmp_lib.is_file():
                _NATIVE_CACHE["kernel"] = None
                return None
            tmp_lib.replace(lib_path)

    if lib_path and lib_path.is_file():
        try:
            kernel = NativeRaisinKernel(lib_path, source_sha, compiler_used)
            _NATIVE_CACHE["kernel"] = kernel
            return kernel
        except OSError:
            pass

    _NATIVE_CACHE["kernel"] = None
    return None


class NgpRsiEngine:
    """Unified switchable compute backend (`auto` | `raisin` | `python` | `off`)."""

    def __init__(self, mode: Optional[str] = None):
        raw_mode = (mode or os.environ.get("B3_RAISIN_ENGINE", "auto")).strip().lower()
        if raw_mode not in ("auto", "raisin", "python", "off"):
            raise ValueError(f"Invalid B3_RAISIN_ENGINE '{raw_mode}'; use auto|raisin|python|off")
        self.requested_mode = raw_mode
        self._native: Optional[NativeRaisinKernel] = None
        if raw_mode in ("auto", "raisin"):
            self._native = _compile_or_load_native()
            if raw_mode == "raisin" and self._native is None:
                raise RuntimeError(
                    "B3_RAISIN_ENGINE=raisin requested, but native Raisin compiler/library is unavailable"
                )
        self.active_backend = "raisin-native" if self._native is not None else "python-stdlib"

    def info(self) -> Dict[str, Any]:
        return {
            "requested_mode": self.requested_mode,
            "active_backend": self.active_backend,
            "native_available": self._native is not None,
            "native_lib": str(self._native.lib_path) if self._native else "",
            "source_sha256": self._native.source_sha256 if self._native else "",
        }

    def allocate_slots(self, budget: int, macro_mode: bool = True) -> Tuple[int, int, int]:
        if self._native is not None:
            return self._native.allocate_slots(budget, macro_mode)
        return py_allocate_slots(budget, macro_mode)

    def alpha_spend(self, alpha_bps: int, attempt: int) -> float:
        if self._native is not None:
            return self._native.alpha_spend(alpha_bps, attempt)
        return py_alpha_spend(alpha_bps, attempt)

    def binomial_upper_tail(self, k: int, n: int, p: float) -> float:
        if self._native is not None:
            return self._native.binomial_upper_tail(k, n, p)
        return py_binomial_upper_tail(k, n, p)

    def paired_cp_interval(self, improved: int, regressed: int, n: int) -> Tuple[float, float]:
        if self._native is not None:
            return self._native.paired_cp_interval(improved, regressed, n)
        return py_paired_cp_interval(improved, regressed, n)

    def hoeffding_upper(self, mean_gain: float, n: int) -> float:
        if self._native is not None:
            return self._native.hoeffding_upper(mean_gain, n)
        return py_hoeffding_upper(mean_gain, n)

    def perfit_review_gate(
        self,
        wins: int,
        losses: int,
        comparable_pairs: int,
        min_pairs: int,
        gain_bps: int,
        alpha_bps: int,
        attempt: int,
        graded: bool,
        graded_mean_gain: float,
        guards_ok: bool,
    ) -> Tuple[int, Dict[str, float]]:
        if self._native is not None:
            return self._native.perfit_review_gate(
                wins, losses, comparable_pairs, min_pairs, gain_bps,
                alpha_bps, attempt, graded, graded_mean_gain, guards_ok,
            )
        return py_perfit_review_gate(
            wins, losses, comparable_pairs, min_pairs, gain_bps,
            alpha_bps, attempt, graded, graded_mean_gain, guards_ok,
        )

    def exact_early_stop(self, successes: int, remaining: int, target: int, width: int) -> Tuple[int, int]:
        if self._native is not None:
            return self._native.exact_early_stop(successes, remaining, target, width)
        return py_exact_early_stop(successes, remaining, target, width)

    def robust_ngp_advantage(
        self,
        scores: Sequence[float],
        valid_mask: Sequence[bool],
        macro_robust: bool = True,
    ) -> List[float]:
        if self._native is not None:
            return self._native.robust_ngp_advantage(scores, valid_mask, macro_robust)
        return py_robust_ngp_advantage(scores, valid_mask, macro_robust)


def verify_differential_parity() -> Dict[str, Any]:
    """Compare native Raisin kernel against pure Python stdlib mirror across all functions."""
    nat = _compile_or_load_native()
    if nat is None:
        return {"native_available": False, "parity_checked": False, "max_abs_diff": 0.0}

    max_diff = 0.0
    for b in range(0, 26):
        for macro in (True, False):
            assert nat.allocate_slots(b, macro) == py_allocate_slots(b, macro), f"alloc mismatch at {b}, {macro}"

    for w, l, n in [(44, 16, 500), (78, 9, 500), (2, 1, 11), (0, 0, 500), (30, 0, 30), (500_000, 500_000, 1_000_001)]:
        n_ci = nat.paired_cp_interval(w, l, n)
        p_ci = py_paired_cp_interval(w, l, n)
        for a, b_val in zip(n_ci, p_ci):
            max_diff = max(max_diff, abs(a - b_val))
            assert abs(a - b_val) < 1e-11, f"CP CI mismatch ({w},{l},{n}): {n_ci} vs {p_ci}"

    for attempt in (0, 1, 2, 5, 10):
        nf, nm = nat.perfit_review_gate(20, 5, 30, 30, 500, 500, attempt, False, 0.0, True)
        pf, pm = py_perfit_review_gate(20, 5, 30, 30, 500, 500, attempt, False, 0.0, True)
        assert nf == pf, f"gate flags mismatch attempt={attempt}: {nf} vs {pf}"
        for k in nm:
            max_diff = max(max_diff, abs(nm[k] - pm[k]))
            assert abs(nm[k] - pm[k]) < 1e-11, f"gate metric {k} mismatch"

    for succ, rem, tgt, wid in [(8, 4, 10, 16), (10, 2, 10, 16), (7, 2, 10, 16), (0, 100, 50, 8)]:
        assert nat.exact_early_stop(succ, rem, tgt, wid) == py_exact_early_stop(succ, rem, tgt, wid)

    scores = [80.0, 82.0, 84.0, 86.0, 1_000_000.0, 79.0]
    mask = [True, True, True, True, True, False]
    for macro_r in (True, False):
        na = nat.robust_ngp_advantage(scores, mask, macro_r)
        pa = py_robust_ngp_advantage(scores, mask, macro_r)
        for a, b_val in zip(na, pa):
            max_diff = max(max_diff, abs(a - b_val))
            assert abs(a - b_val) < 1e-11, f"adv mismatch macro={macro_r}: {na} vs {pa}"

    return {
        "native_available": True,
        "parity_checked": True,
        "max_abs_diff": max_diff,
        "native_lib": str(nat.lib_path),
        "source_sha256": nat.source_sha256,
    }


if __name__ == "__main__":
    import json
    eng = NgpRsiEngine()
    res = {"engine": eng.info(), "parity": verify_differential_parity()}
    print(json.dumps(res, indent=2))
