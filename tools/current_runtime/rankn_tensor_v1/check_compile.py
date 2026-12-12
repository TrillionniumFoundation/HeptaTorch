#!/usr/bin/env python3
"""Reproduce the original compiler refusal and compile the corrected HIA copy."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time


HERE = Path(__file__).resolve().parent
COMPILER_SHA256 = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
ORIGINAL_SHA256 = "aa9119ffe66ca712908e1abcf8def523aeb0a9eb650a6f9ecb08d8db7ebb1854"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    if sha(compiler.read_bytes()) != COMPILER_SHA256:
        raise ValueError("fixed native compiler identity")
    original = (HERE / "evidence/original-copy-isolation.hepta").read_bytes()
    if sha(original) != ORIGINAL_SHA256:
        raise ValueError("complete original failure source identity")
    helper = (HERE / "added/rankn_copy_same_buffer_bytes.hepta").read_bytes()
    corrected = (HERE / "after/rankn_copy_contiguous.hepta").read_bytes()
    prefix = original[:original.index(b"fn rankn_copy_contiguous(")]
    prefix = re.sub(rb"^fn rankn_copy_buffer_bytes\([^\n]+\n", b"", prefix, flags=re.M)
    prefix = prefix.replace(b"exports(rankn_copy_contiguous)",
                            b"exports(rankn_copy_contiguous,rankn_copy_same_buffer_bytes)")
    declaration = b"fn object_address(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()\n"
    combined = prefix + declaration + helper + corrected
    standalone = (b"hia-asm.v1 hepta.hia.program.v8 rankn_same_buffer\n"
                  b"exports(rankn_copy_same_buffer_bytes)\n" + declaration + helper)
    args.output.mkdir(parents=True, exist_ok=False)
    records = []
    for name, raw, expected_exit in (("original-copy", original, 2),
                                    ("single-owner-helper", standalone, 0),
                                    ("corrected-copy-with-helper", combined, 0)):
        (args.output / (name + ".hepta")).write_bytes(raw)
        started = time.monotonic()
        result = subprocess.run([str(compiler)], input=raw, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=120)
        (args.output / (name + ".stdout")).write_bytes(result.stdout)
        (args.output / (name + ".stderr")).write_bytes(result.stderr)
        record = {"name": name, "source_bytes": len(raw), "source_sha256": sha(raw),
                  "exit_code": result.returncode, "stdout_bytes": len(result.stdout),
                  "stdout_sha256": sha(result.stdout), "stderr_bytes": len(result.stderr),
                  "stderr_sha256": sha(result.stderr), "seconds": time.monotonic() - started}
        records.append(record)
        print(json.dumps(record, sort_keys=True), flush=True)
        if result.returncode != expected_exit or (expected_exit == 0 and not result.stdout):
            raise RuntimeError("unexpected native compiler result: " + name)
    if sha(compiler.read_bytes()) != COMPILER_SHA256:
        raise RuntimeError("native compiler changed during execution")
    report = {"status": "PASS_ORIGINAL_REPRODUCED_AND_TWO_CORRECTED_UNITS_COMPILED",
              "compiler_sha256": COMPILER_SHA256, "native_executed": False, "records": records}
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
