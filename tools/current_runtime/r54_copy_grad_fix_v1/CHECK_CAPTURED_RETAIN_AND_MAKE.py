"""Execute complete HIA bodies against three immutable native captures.

The two geometry inputs are derived from the original recorded case definition;
they are not presented as captured wire bytes. All production callees execute.
"""
import hashlib
import json
import re
import resource
import signal
import struct
import time
from pathlib import Path
from SOURCE_VM import VM, SourceTrap

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT.parent / "precision-logical-not-v1/inputs/current110/source82/tools/current_runtime/source/runtime.hepta"


def pin(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (55, 55))
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    signal.alarm(60)
    raw = RUNTIME.read_bytes()
    assert pin(raw) == {"bytes": 15711275, "sha256": "1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755"}
    fs = {m[1].decode(): m[0].decode() for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", raw, re.M | re.S)}
    assert len(fs) == 4470
    candidate = (ROOT / "retain-candidate-v1/retained_enable.hepta").read_text()
    new = dict(fs, retained_enable=candidate)
    results = []

    def run(label, functions, state, function, arguments):
        before = bytes(state)
        vm = VM(functions)
        started = time.monotonic()
        try:
            value = vm.run(function, arguments)
            error = None
        except Exception as e:
            value = None
            error = {"type": type(e).__name__, "message": str(e), "stack": getattr(e, "hia_stack", [])}
        row = {"label": label, "function": function, "result": value, "error": error,
               "elapsed": time.monotonic() - started, "steps": vm.steps,
               "calls": dict(vm.calls), "blocks": [[f, b, n] for (f, b), n in vm.blocks.items()],
               "returns": vm.returns, "stores": vm.stores,
               "before": pin(before), "after": pin(state),
               "changed_bytes": [[i, x, y] for i, (x, y) in enumerate(zip(before, state)) if x != y],
               "error_word": struct.unpack_from("<Q", state)[0]}
        results.append(row)
        print(json.dumps({k: row[k] for k in ("label", "result", "error", "error_word", "steps", "elapsed")}), flush=True)
        return row

    for case, dtype in [("050", 0), ("058", 4)]:
        state = bytearray((ROOT / "actual-snapshots" / case / "owner.raw").read_bytes())
        geometry = struct.pack("<14Q", dtype, 5, 0, 4, 1, 1, 1, 1, 2, 4, 4, 4, 4, 2)
        row = run(case + ":original-make", fs, state, "stridedretain60025_make", [geometry, state, 1, 0, len(geometry)])
        row["geometry"] = {**pin(geometry), "hex": geometry.hex(), "provenance": "derived original case geometry; not captured wire"}
        (ROOT / ("DERIVED_" + case + "_AFTER_ORIGINAL_MAKE.raw")).write_bytes(state)

    original = (ROOT / "actual-snapshots/018/owner.raw").read_bytes()
    state = bytearray(original)
    old = run("018:original-retain", fs, state, "retained_enable", [state, 4311744514])
    assert old["result"] == 0 and old["error_word"] == 7 and old["changed_bytes"] == [[0, 0, 7]]
    state = bytearray(original)
    first = run("018:candidate-retain", new, state, "retained_enable", [state, 4311744514])
    assert first["result"] == 1 and first["error_word"] == 0 and first["error"] is None
    retained_state = bytes(state)
    second = run("018:candidate-repeat", new, state, "retained_enable", [state, 4311744514])
    assert second["result"] == 1 and second["error_word"] == 0 and bytes(state) == retained_state
    for function, expected in [("rankn_cast_ad_header_r46_v1", 1), ("normalization_cast_graph_r46_v1", 2), ("rankn_descriptor_valid", 1)]:
        row = run("018:after-retain:" + function, new, state, function, [state, 2])
        assert row["result"] == expected and row["error"] is None and bytes(state) == retained_state
    (ROOT / "DERIVED_018_AFTER_CANDIDATE_RETAIN.raw").write_bytes(state)
    result = {"schema": "r54.copy112.captured-retain-make-full-source.v1", "runtime": pin(raw),
              "candidate": pin(candidate.encode()), "external_cuts": [], "native_executed": False,
              "full_copy112_executed": False, "rows": results}
    (ROOT / "CAPTURED_RETAIN_AND_MAKE_RESULT.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
