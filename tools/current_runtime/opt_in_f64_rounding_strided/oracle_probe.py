#!/usr/bin/env python3
"""Observe exact F64 trunc bits before choosing whether to execute a fixed gate."""
import hashlib
import json
import os
import sys

PRESERVE = "30546aa96ea51aebe62013e3270bcff18d790ca0747211f94ed49b04dffa28d8"
QUIET = "ae46777ebd4b4a5d4c8db0a2cb08ae2dd67cf234582fe4f75024560f4e4ea7cd"
INPUT = bytes.fromhex(
    "313bbe6b4f309bf30000000000000080010000000000000069dcd0b021ba4e33"
    "000000000000100001000000000000800f69522a4d8e44ee0000000000001080"
    "fffffffffffff77f34e6afd30320e316ffffffffffffffffffffffffffffef3f"
    "a5d49e88c53e468d000000000000f83f00000000000004c0f80f7c0570ce42b1"
    "0000000000003043ffffffffffffef7f9a4054df2a60c80c000000000000f0ff"
    "341200000000f07feeb9bbf27b7ff8c4547600000000f87f547600000000f8ff"
    "5bbeae10da5d13900000000000000080010000000000000038fd051abab38f2b"
)


def main():
    digest = lambda raw: hashlib.sha256(raw).hexdigest()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    assert digest(INPUT) == "f8d9647dd0462ef1e96d1230294b8adb144a54a4ebaffd84be375134567a1a65"
    import torch
    assert torch.__version__ == "2.15.0+cpu"
    assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    x = torch.frombuffer(bytearray(INPUT), dtype=torch.float64).as_strided((2, 3, 4), (1, 2, 6), 0)
    result = torch.trunc(x)
    assert result.shape == x.shape and result.stride() == x.stride()
    logical = bytes(result.contiguous().untyped_storage())
    assert len(logical) == 192
    actual = digest(logical)
    profile = {PRESERVE: "preserve", QUIET: "quiet"}.get(actual, "unrecognized")
    print(json.dumps({"detected": profile, "oracle_mkl_cbwr": os.environ.get("MKL_CBWR"),
                      "torch_version": torch.__version__, "torch_git_version": torch.version.git_version,
                      "cpu_capability": torch.backends.cpu.get_cpu_capability(),
                      "fixture": 4, "operation": "trunc", "logical_sha256": actual,
                      "logical_words_hex": logical.hex(), "qualification_credit": False}, sort_keys=True))


if __name__ == "__main__":
    main()
