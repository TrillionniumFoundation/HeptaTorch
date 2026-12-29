"""Reject two deliberate machine-metadata corruptions with the fixed inspector."""
import hashlib
import json
from pathlib import Path
import resource
import signal
import struct
import sys
import time
import types

resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
signal.alarm(60)
started = time.monotonic()
base = Path(sys.argv[1])
request = json.loads((base / "REQUEST.json").read_bytes())
output = base / "mutation-controls-v1"
output.mkdir(exist_ok=False)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(row):
    path = Path(row["path"])
    assert not any(p.is_symlink() for p in (path, *path.parents))
    raw = path.read_bytes()
    assert pin(raw) == {key: row[key] for key in ("bytes", "sha256")}
    return raw


index = json.loads(read(request["corrected_source_index"]))
build = json.loads(read(request["build"]))
row = build["units"][0]
assert row["name"] == "rng03"
source_row = index["source82"]["tools/current_runtime/source/units/rng03.hepta"]
source = read(source_row)
object_row = {"path": str(Path(request["build"]["path"]).parent / "rng03.o"),
              "bytes": row["object_bytes"], "sha256": row["object_sha256"]}
obj = read(object_row)
inspector_row = index["source82"]["tools/stack_budget/inspect_stack.py"]
inspector_raw = read(inspector_row)
assert pin(inspector_raw) == {"bytes": 4962, "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}
inspector = types.ModuleType("original_machine_inspector")
exec(compile(inspector_raw, inspector_row["path"], "exec"), inspector.__dict__)
baseline = inspector.inspect(source, obj)
record = next(r for r in baseline["records"] if not r["imported"])
frame = bytearray(obj)
offset = record["stack_record_offset"] + 24
struct.pack_into("<Q", frame, offset, record["decoded_frame"] + 16)
matrix = bytearray(obj)
matrix_start = baseline["stack_at"] + 64 + baseline["function_count"] * 64
bit_offset = matrix_start + record["ordinal"] * baseline["row_bytes"] + record["ordinal"] // 8
matrix[bit_offset] ^= 1 << (record["ordinal"] % 8)
records = []
for name, changed, offset in (("declared_frame_plus16", bytes(frame), offset),
                              ("toggle_self_call_bit", bytes(matrix), bit_offset)):
    assert changed != obj
    try:
        inspector.inspect(source, changed)
    except AssertionError as error:
        records.append({"name": name, "rejected": True, "exception": type(error).__name__,
                        "mutated_object": pin(changed), "changed_byte_offset": offset})
    else:
        raise AssertionError("machine corruption accepted: " + name)
assert read(source_row) == source and read(object_row) == obj
report = {"schema": "r47.channels-layout.original-inspector-mutation-controls.v1",
          "status": "PASS_ORIGINAL_INSPECTOR_TWO_MUTATIONS_REJECTED",
          "source": source_row, "object": object_row, "original_inspector": inspector_row,
          "positive_original_decoded": True, "controls": records,
          "original_files_unchanged": True, "scope": "rng03 machine metadata only",
          "native_executed": False, "compiler_executed": False,
          "elapsed_seconds": time.monotonic() - started,
          "limits": {"timeout_seconds": 60, "address_space_bytes": 2147483648}}
raw = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
(output / "REPORT.json").write_bytes(raw)
print(json.dumps({"status": report["status"], "report": {"path": str(output / "REPORT.json"), **pin(raw)}}))
