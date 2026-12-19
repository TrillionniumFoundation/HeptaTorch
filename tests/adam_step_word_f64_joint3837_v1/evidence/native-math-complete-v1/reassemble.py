#!/usr/bin/env python3
"""Restore the complete immutable 3837 F64 native report; no native execution."""
import argparse
import base64
import hashlib
import json
import os
import stat
import sys
import zlib
from pathlib import Path

AUDIT = {"process_attempts": 0, "Torch_import_attempts": 0}


def audit(event, args):
    if event.startswith("subprocess") or event in ("os.system", "os.posix_spawn", "os.fork", "os.forkpty"):
        AUDIT["process_attempts"] += 1
        raise RuntimeError("report restoration must not execute a workload")
    if event == "import" and args and (str(args[0]) == "torch" or str(args[0]).startswith("torch.")):
        AUDIT["Torch_import_attempts"] += 1
        raise RuntimeError("report restoration must not collect a reference")


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def regular(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
    return path.read_bytes()


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    sys.addaudithook(audit)
    os.umask(0o022)
    p = argparse.ArgumentParser()
    p.add_argument("--package", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    index = json.loads(regular(a.package / "archive-index.json"))
    assert index["schema"] == "heptatorch.f64-step16.joint3837.native-report-archive.v1"
    packed = bytearray()
    names = set()
    for item in index["parts"]:
        rel = Path(item["path"])
        assert not rel.is_absolute() and ".." not in rel.parts and str(rel) not in names
        names.add(str(rel))
        encoded = regular(a.package / rel)
        assert pin(encoded) == item["encoded"]
        assert encoded.endswith(b"\n") and b"\n" not in encoded[:-1]
        raw = base64.b64decode(encoded[:-1], validate=True)
        assert base64.b64encode(raw) + b"\n" == encoded
        assert item["offset"] == len(packed) and pin(raw) == item["decoded"]
        packed.extend(raw)
    assert len(names) == 7 and pin(packed) == index["compressed"]
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    restored = decoder.decompress(packed) + decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    assert pin(restored) == index["original"] == {
        "bytes": 4584217, "sha256": "806bb2055d5396c6bf89a3eb2c88c1b160c0c8a069655e3f97eaa5059b04d290"}
    value = json.loads(restored)
    assert value["status"] == "PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS"
    assert [value[k] for k in ("cases", "cycles", "snapshots", "frames")] == [16, 128, 3168, 12744]
    assert not value["failed_cases"] and len(value["rows"]) == 16
    assert all(r["status"] == "PASS_PUBLIC_NATIVE_OBSERVATION" for r in value["rows"])
    assert value["source_gate"] == {"bytes": 19680, "sha256": "47041e339a57711c692e94471a097bffd6d20fbe08c7b88402f29afc5afd2752"}
    assert value["source"] == {"bytes": 12572609, "sha256": "e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323"}
    assert value["native"] == {"bytes": 13361152, "sha256": "c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25"}
    assert value["plan"] == {"bytes": 59298, "sha256": "052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e"}
    admission = value["complete_image_admission"]
    assert len(value["inputs"]) == 1834 and len(admission["inputs"]) == 1739
    assert len(admission["original_parent_admission"]["inputs"]) == 654
    assert not value["numeric_reference_comparison"] and not value["Torch_executed"]
    assert not value["original35_qualified"] and not value["original14_qualified"]
    assert not value["full_pytorch_rewrite_complete"]
    a.output.mkdir(parents=True, exist_ok=False)
    for name, data in (("native-report.json", restored), ("native-report.json.gz", bytes(packed))):
        with (a.output / name).open("xb") as stream:
            stream.write(data)
        (a.output / name).chmod(0o644)
        assert regular(a.output / name) == data
    assert AUDIT == {"process_attempts": 0, "Torch_import_attempts": 0}
    report = dict(schema="heptatorch.f64-step16.joint3837.native-report-restoration.v1",
                  status="PASS_COMPLETE_ORIGINAL_NATIVE_REPORT_RESTORATION_ONLY",
                  original=pin(restored), compressed=pin(packed), parts=7,
                  cases=16, cycles=128, snapshots=3168, frames=12744,
                  complete_bound_inputs=1834, current_admission_inputs=1739,
                  original_parent_inputs=654, gzip_crc_eof_verified=True,
                  audit=AUDIT, native_executed=False, Torch_executed=False,
                  numerical_comparison_performed=False)
    text = json.dumps(report, sort_keys=True, indent=2) + "\n"
    (a.output / "restoration-report.json").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
