#!/usr/bin/env python3
"""Compose native tagged scalar conversion/fill onto scalar1893 or its additive successor."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE_SHA = "46e8c8a0ae3169ee181ce7ee6c26c910e11e1f8f91af94076efa47c80b76c360"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
NAMES = (
    "scalar_float_fill_f64_to_i64", "scalar_float_fill_narrow",
    "scalar_float_fill_convert", "scalar_float_fill_command",
    "scalar_float_fill_emit_response",
)
FALLBACK = "scalar_float_fill_previous_command"
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  selected_opcode:u64 = const() {"value":204}
  selected:bool = compare.eq(opcode,selected_opcode)
  branch selected scalar(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block scalar(sc_r:readbuf,sc_o:mutbuf,sc_s:mutbuf,sc_rec:u64,sc_at:u64,sc_floor:u64)
  result:u64 = call(sc_r,sc_o,sc_s,sc_rec,sc_at,sc_floor) {"function":"scalar_float_fill_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  previous_result:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"scalar_float_fill_previous_command"}
  ret(previous_result)
end
'''


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    if len(result) != len(matches) or len(matches) != len(re.findall(rb"^fn ", raw, re.M)):
        raise ValueError("whole unique function population required")
    return result


def compose(parent, baseline=None):
    raw = Path(parent).read_bytes()
    old = functions(raw)
    if digest(raw) == BASE_SHA:
        base = raw
    else:
        if baseline is None:
            raise ValueError("additive successors require the fixed scalar1893 --baseline")
        base = Path(baseline).read_bytes()
        if digest(base) != BASE_SHA:
            raise ValueError("fixed scalar1893 baseline required")
        base_functions = functions(base)
        if any(old.get(n) != b for n, b in base_functions.items() if n != "command"):
            raise ValueError("all 1892 inherited non-dispatch scalar1893 functions must remain byte-identical")
        original_dispatch = base_functions["command"]
        candidates = [b.replace(("fn " + n + "(").encode(), b"fn command(", 1)
                      for n, b in old.items() if n != "command"]
        if original_dispatch not in candidates:
            raise ValueError("complete original scalar1893 dispatcher fallback is required")
    if len(functions(base)) != 1893 or len(old) < 1893:
        raise ValueError("complete scalar1893 implementation required")
    if set((*NAMES, FALLBACK)).intersection(old):
        raise ValueError("scalar extension already exists")
    module = (HERE / "scalar.hepta").read_bytes()
    added = functions(module)
    if tuple(added) != NAMES:
        raise ValueError("exact scalar function inventory required")
    for name, body in added.items():
        assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        parameters = [part.split(b":", 1)[0] for sig in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
                      for part in sig.split(b",") if part]
        definitions = assignments + parameters
        if len(definitions) != len(set(definitions)):
            raise ValueError("unique SSA definitions required: " + name)
    before = old["command"]
    fallback = before.replace(b"fn command(", ("fn " + FALLBACK + "(").encode(), 1)
    if raw.count(before) != 1:
        raise ValueError("single whole dispatcher required")
    tail = fallback + module
    result = raw.replace(before, DISPATCH, 1) + tail
    current = functions(result)
    if len(current) != len(old) + len(NAMES) + 1:
        raise ValueError("complete successor function inventory")
    if [n for n in old if old[n] != current[n]] != ["command"]:
        raise ValueError("only the entry dispatcher may change")
    if result[:-len(tail)].replace(DISPATCH, before, 1) != raw:
        raise ValueError("complete exact parent inverse")
    return result, {
        "schema": "heptatorch.scalar-float-fill.source.v1",
        "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "parent_source_sha256": digest(raw), "baseline_source_sha256": BASE_SHA,
        "source_sha256": digest(result), "source_bytes": len(result),
        "parent_functions": len(old), "functions": len(current),
        "unchanged_parent_functions": len(old) - 1,
        "added_functions": [FALLBACK, *NAMES], "changed_parent_functions": ["command"],
        "complete_parent_inverse": True, "all_scalar1893_non_dispatch_functions_unchanged": True,
        "opcode": 204, "protocol_version": 1,
        "source_scalar_kinds": {"1": "Bool", "2": "signed int64 bits", "4": "IEEE binary64 bits"},
        "destination_dtypes": [0, 1, 2, 4, 5, 6],
        "singleton_reduced_float_relaxation": True,
        "all_conversion_precedes_fill_mutation": True,
        "new_tensor_allocated_or_retained_by_fill": False,
        "native_executed": False, "full_autograd": False,
        "original_fill_autograd_view_holds": [36, 37, 38, 39],
        "full_pytorch_rewrite_complete": False,
        "inputs": {
            "parent": {"path": str(Path(parent).resolve()), "bytes": len(raw), "sha256": digest(raw)},
            "scalar.hepta": {"bytes": len(module), "sha256": digest(module)},
            "compose.py": {"sha256": digest(Path(__file__).read_bytes())},
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.baseline)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()

