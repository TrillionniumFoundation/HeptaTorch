#!/usr/bin/env python3
"""Compose an explicit materialized rank-N as_strided VJP with bounded overlapping input geometry onto frozen1923."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE_SHA = "3a508ab004dce02a864f64d5ec6c07dcd215d7a9c9a3c013310de8065bf998b4"
BASE_COUNT = 1923
MODULES = ('admit.hepta', 'kernel.hepta', 'arithmetic.hepta', 'fill.hepta', 'tensor.hepta', 'command.hepta', 'emit.hepta')
NAMES = ('rankn_as_strided_vjp_base_admit', 'rankn_as_strided_vjp_base_count', 'rankn_as_strided_vjp_base_find', 'rankn_as_strided_vjp_base_nan', 'rankn_as_strided_vjp_base_divide', 'rankn_as_strided_vjp_base_value', 'rankn_as_strided_vjp_base_fill', 'rankn_as_strided_vjp_base_tensor', 'rankn_as_strided_vjp_base_command', 'rankn_as_strided_vjp_base_emit_response')
FALLBACK = "rankn_as_strided_vjp_base_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  selected_opcode:u64 = const() {"value":210}
  selected:bool = compare.eq(opcode,selected_opcode)
  branch selected vjp(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block vjp(vj_r:readbuf,vj_o:mutbuf,vj_s:mutbuf,vj_rec:u64,vj_at:u64,vj_floor:u64)
  result:u64 = call(vj_r,vj_o,vj_s,vj_rec,vj_at,vj_floor) {"function":"rankn_as_strided_vjp_base_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  previous_result:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"rankn_as_strided_vjp_base_previous_command"}
  ret(previous_result)
end
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    if len(result) != len(matches) or len(matches) != len(re.findall(rb"^fn ", raw, re.M)):
        raise ValueError("whole unique function inventory required")
    return result


def compose(parent, baseline=None):
    raw = Path(parent).read_bytes()
    old = functions(raw)
    if sha(raw) == BASE_SHA:
        base = raw
    else:
        if baseline is None:
            raise ValueError("additive successors require the fixed1923 --baseline")
        base = Path(baseline).read_bytes()
        if sha(base) != BASE_SHA:
            raise ValueError("complete fixed1923 baseline required")
        original = functions(base)
        if any(old.get(name) != body for name, body in original.items() if name != "command"):
            raise ValueError("all1922 inherited non-dispatch functions must remain byte-identical")
        fallback_bodies = [body.replace(("fn " + name + "(").encode(), b"fn command(", 1)
                           for name, body in old.items() if name != "command"]
        if original["command"] not in fallback_bodies:
            raise ValueError("the complete original1923 dispatcher must remain as a fallback")
    if len(functions(base)) != BASE_COUNT or len(old) < BASE_COUNT:
        raise ValueError("complete fixed1923 implementation required")
    if set((*NAMES, FALLBACK)).intersection(old):
        raise ValueError("VJP extension already present")
    if any(re.search(rb'\{"value"\s*:\s*210\}', body)
           for name, body in old.items() if "command" in name):
        raise ValueError("opcode210 already occurs in an inherited dispatcher")
    modules = {name: (HERE / name).read_bytes() for name in MODULES}
    module = b"".join(modules.values())
    added = functions(module)
    if tuple(added) != NAMES:
        raise ValueError("exact VJP function inventory required")
    for name, body in added.items():
        assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        parameters = [part.split(b":", 1)[0]
                      for signature in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
                      for part in signature.split(b",") if part]
        definitions = assignments + parameters
        if len(definitions) != len(set(definitions)):
            raise ValueError("unique SSA definitions required: " + name)
    before = old["command"]
    fallback = before.replace(b"fn command(", ("fn " + FALLBACK + "(").encode(), 1)
    if raw.count(before) != 1:
        raise ValueError("single whole parent dispatcher required")
    tail = fallback + module
    result = raw.replace(before, DISPATCH, 1) + tail
    current = functions(result)
    if len(current) != len(old) + len(NAMES) + 1:
        raise ValueError("complete successor function inventory")
    if [name for name in old if old[name] != current[name]] != ["command"]:
        raise ValueError("only the public entry dispatcher may change")
    if result[:-len(tail)].replace(DISPATCH, before, 1) != raw:
        raise ValueError("complete exact parent inverse required")
    report = {
        "schema": "heptatorch.rankn-as-strided-vjp-base-overlap.source.v1",
        "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "baseline_source_sha256": BASE_SHA, "parent_source_sha256": sha(raw),
        "source_sha256": sha(result), "source_bytes": len(result),
        "parent_functions": len(old), "functions": len(current),
        "unchanged_parent_functions": len(old) - 1,
        "changed_parent_functions": ["command"], "added_functions": [FALLBACK, *NAMES],
        "complete_parent_inverse": True, "all_frozen1923_non_dispatch_functions_unchanged": True,
        "opcode": 210, "protocol_version": 1, "destination_dtypes": [0, 4, 5, 6],
        "materialized_numerical_vjp_only": True, "base_layout": "arbitrary valid strides, at most 256 logical elements",
        "output_view_layout": "conservative non-overlap, at most 4096 logical elements",
        "all_admission_precedes_output_allocation": True,
        "input_tensors_mutated": False, "input_multiplicity_division_implemented": True, "output_overlap_or_expansion_reductions_implemented": False,
        "automatic_graph_or_history_integration": False,
        "original_fill_autograd_view_holds": [36, 37, 38, 39],
        "native_executed": False, "full_pytorch_rewrite_complete": False,
        "inputs": {
            "parent": {"path": str(Path(parent).resolve()), "bytes": len(raw), "sha256": sha(raw)},
            **{name: {"bytes": len(body), "sha256": sha(body)} for name, body in modules.items()},
            "compose.py": {"sha256": sha(Path(__file__).read_bytes())},
        },
    }
    return result, report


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
    print(json.dumps({key: value for key, value in report.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
