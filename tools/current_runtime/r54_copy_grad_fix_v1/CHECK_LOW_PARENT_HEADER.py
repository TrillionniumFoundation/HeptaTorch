"""Complete production make/validation on captured roots and strict mutations."""
import hashlib
import json
import re
import resource
import signal
import struct
import time
from pathlib import Path
from SOURCE_VM import VM

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT.parent / "precision-logical-not-v1/inputs/current110/source82/tools/current_runtime/source/runtime.hepta"


def pin(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (55, 55))
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    signal.alarm(60)
    raw = RUNTIME.read_bytes()
    assert pin(raw)["sha256"] == "1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755"
    fs = {m[1].decode(): m[0].decode() for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", raw, re.M | re.S)}
    assert len(fs) == 4470
    source = (ROOT / "low-parent-header-candidate-v1/r45_leaf_view_route.hepta").read_text()
    new = dict(fs, r45_leaf_view_route=source)
    rows = []

    def run(label, state, function, arguments):
        before = bytes(state)
        vm = VM(new)
        started = time.monotonic()
        result = vm.run(function, arguments)
        row = {"label": label, "function": function, "result": result, "steps": vm.steps,
               "elapsed": time.monotonic() - started, "calls": dict(vm.calls),
               "blocks": [[f, b, n] for (f, b), n in vm.blocks.items()],
               "stores": vm.stores, "before": pin(before), "after": pin(state),
               "changed_bytes": [[i, x, y] for i, (x, y) in enumerate(zip(before, state)) if x != y],
               "error_word": struct.unpack_from("<Q", state)[0]}
        rows.append(row)
        print(json.dumps({k: row[k] for k in ("label", "result", "error_word", "steps", "elapsed")}), flush=True)
        return result

    for rank in (5, 64):
        for case, dtype in [("050", 0), ("058", 4)]:
            state = bytearray((ROOT / "actual-snapshots" / case / "owner.raw").read_bytes())
            words = [dtype, rank, 0, 4] + [1] * (rank - 1) + [2] + [4] * (rank - 1) + [2]
            geometry = struct.pack("<" + "Q" * len(words), *words)
            result = run(case + ":make-rank" + str(rank), state, "stridedretain60025_make", [geometry, state, 1, 0, len(geometry)])
            if case == "050":
                assert result == 0 and struct.unpack_from("<Q", state)[0] == 7
            else:
                assert result == 2 and struct.unpack_from("<Q", state)[0] == 0
                complete = bytes(state)
                for name, arguments, expected in [
                    ("r45_ad_leaf_valid", [state, 1], 1),
                    ("r45_physical_root_valid", [state, 1], 1),
                    ("stridedretain60025_view_valid", [state, 2], 1),
                    ("stridedretain60025_readonly_chain_depth", [state, 2], 1),
                ]:
                    assert run(case + ":r" + str(rank) + ":" + name, state, name, arguments) == expected
                    assert bytes(state) == complete
                (ROOT / ("DERIVED_058_AFTER_CANDIDATE_MAKE_R" + str(rank) + ".raw")).write_bytes(state)

    mutations = [(32, 2), (40, 43), (64, 2), (160, 1), (224, 0), (256, 1), (320, 0), (400, 1), (408, 1), (664, 1)]
    for field, value in mutations:
        state = bytearray((ROOT / "actual-snapshots/058/owner.raw").read_bytes())
        vm = VM(fs)
        pointer = vm.run("dptr", [state, 1])
        vm.run("putw", [state, pointer + field, value])
        before = bytes(state)
        result = run("058:malformed-" + str(field), state, "r45_leaf_view_route", [state, 1, 4])
        assert result == 0 and bytes(state) == before
    out = {"schema": "r54.copy112.low-parent-header-complete-source-check.v1", "runtime": pin(raw),
           "candidate": pin(source.encode()), "external_cuts": [], "native_executed": False,
           "full_copy112_executed": False, "f32_legacy_root_still_rejected": True, "rows": rows}
    (ROOT / "LOW_PARENT_HEADER_RESULT.json").write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
