#!/usr/bin/env python3
"""Extend the fixed2069 native typed backward with all IEEE Half/BF16 values."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA = "3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296"
PARENT_FUNCTIONS = 2069
FUNCTIONS = 2071
PREFIX = "tb_ieee_"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
MAPPING = {
    "tb220_seed_finite": "tb_ieee_seed_readable",
    "tb220_accumulation_pass": "tb_ieee_accumulation_pass",
}
CALLERS = ("tb220_backward", "tb221_backward")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary source file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and len(raw) == before.st_size, "stable whole source")
    need(expected is None or sha(raw) == expected, "fixed source: " + str(path))
    return raw


def functions(raw):
    found = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in found}
    need(len(found) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique function population")
    position = len(HEADER) if raw.startswith(HEADER) else 0
    for match in found:
        need(match.start() == position, "no unparsed HIA top-level bytes")
        position = match.end()
    need(position == len(raw), "complete HIA top-level extent")
    return result


def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "one explicit complete replacement")
    return raw.replace(before, after, 1)


def rename(raw, old, new):
    need(raw.startswith(("fn " + old + "(").encode()), "whole function declaration")
    return once(raw, ("fn " + old + "(").encode(), ("fn " + new + "(").encode())


def calls(raw, mapping):
    return CALL.sub(lambda m: m[1] + mapping.get(m[2].decode(), m[2].decode()).encode() + m[3], raw)


def external(fs):
    return sorted({m[2].decode() for body in fs.values() for m in CALL.finditer(body)} - set(fs))


def check_ssa(name, raw):
    assignments = re.findall(rb"^  (\w+):\w+ =", raw, re.M)
    params = [p.split(b":", 1)[0]
              for row in re.findall(rb"^block \w+\(([^\n]*)\)$", raw, re.M)
              for p in row.split(b",") if p]
    need(len(assignments + params) == len(set(assignments + params)), "unique SSA: " + name)
    found = list(re.finditer(rb"^block (\w+)\(([^\n]*)\)$", raw, re.M))
    blocks = {m[1]: len(m[2].split(b",")) if m[2] else 0 for m in found}
    need(len(found) == len(blocks), "unique blocks: " + name)
    need(all(count <= 16 for count in blocks.values()), "native block parameter limit")
    for line in raw.splitlines():
        if line.startswith((b"  branch ", b"  jump ")):
            for m in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                count = len(m[2].split(b",")) if m[2] else 0
                need(m[1] in blocks and count == blocks[m[1]], "exact branch arity: " + name)


def compose(parent):
    parent = Path(parent).resolve(strict=True)
    raw = read(parent, PARENT_SHA)
    before = functions(raw)
    need(len(before) == PARENT_FUNCTIONS and not any(n.startswith(PREFIX) for n in before),
         "complete fixed2069 source without the IEEE extension")
    source_names = {"seed-readable.hepta", "accumulation.hepta"}
    need({p.name for p in HERE.glob("*.hepta")} == source_names, "entire authored HIA population")
    authored = {name: read(HERE / name) for name in sorted(source_names)}
    added = {}
    for data in authored.values():
        parsed = functions(data)
        need(not set(parsed).intersection(added), "unique authored functions")
        added.update(parsed)
    need(set(added) == set(MAPPING.values()), "exact two new native functions")

    # All original descriptor, logical-address and two-byte reads remain in the
    # seed walk. Every 16-bit IEEE representation is now a valid scalar value.
    seed = rename(before["tb220_seed_finite"], "tb220_seed_finite", "tb_ieee_seed_readable")
    predicate = re.compile(rb'  (\w+):u64 = call\((\w+),(\w+)\) \{"function":"tb220_finite_word"\}\n')
    found = list(predicate.finditer(seed))
    need(len(found) == 1, "one finite-only value predicate in the complete seed walk")
    original_gate = found[0][0]
    ieee_gate = b"  " + found[0][1] + b':u64 = const() {"value":1}\n'
    expected_seed = once(seed, original_gate, ieee_gate)
    need(added["tb_ieee_seed_readable"] == expected_seed, "all original seed address checks unchanged")
    need(rename(once(expected_seed, ieee_gate, original_gate),
                "tb_ieee_seed_readable", "tb220_seed_finite") == before["tb220_seed_finite"],
         "whole finite seed reader inverse")

    changed = {}
    for name in CALLERS:
        old = before[name]
        need(sum(m[2] == b"tb220_seed_finite" for m in CALL.finditer(old)) == 1,
             "one original seed validation at each automatic entry")
        need(sum(m[2] == b"tb220_accumulation_pass" for m in CALL.finditer(old)) == 2,
             "original read-only preflight and subsequent write pass")
        changed[name] = calls(old, MAPPING)
        need(calls(changed[name], {v: k for k, v in MAPPING.items()}) == old,
             "whole automatic backward inverse")

    candidate = raw
    for name, body in changed.items():
        candidate = once(candidate, before[name], body)
    tail = b"".join(added.values())
    candidate += tail
    after = functions(candidate)
    need(len(after) == FUNCTIONS and set(after) == set(before) | set(added), "complete2071 population")
    need({n for n in before if before[n] != after[n]} == set(CALLERS),
         "all 2067 other parent functions remain byte-identical")
    need(external(before) == external(after), "no new external runtime dependencies")
    for name, body in {**changed, **added}.items():
        check_ssa(name, body)
    inverse = candidate[:-len(tail)]
    for name in changed:
        inverse = once(inverse, changed[name], before[name])
    need(inverse == raw, "whole fixed2069 source recovered byte for byte")
    # Bind the existing arithmetic routines whose scalar/vector behavior is used.
    helpers = ("rankn_half_arithmetic_inner_extent", "rankn_half_arithmetic_priority",
               "rankn_half_arithmetic_value", "half_addsub_f32", "half_mul_cast")
    report = {
        "schema": "heptatorch.typed-backward-ieee.source.v1",
        "status": "PASS_SOURCE_COMPOSITION_ONLY",
        "parent_source": identity(raw), "parent_functions": PARENT_FUNCTIONS,
        "source": identity(candidate), "functions": FUNCTIONS,
        "complete_parent_inverse": True, "parent_inverse": identity(inverse),
        "changed_functions": list(CALLERS), "added_functions": sorted(added),
        "unchanged_parent_functions": PARENT_FUNCTIONS - len(CALLERS),
        "seed_reader_full_inverse": True,
        "callee_mapping": MAPPING,
        "authored_sources": {name: identity(data) for name, data in authored.items()},
        "inherited_arithmetic_helpers": {name: identity(before[name]) for name in helpers},
        "new_external_dependencies": [],
        "scope": {
            "opcodes": [220, 221], "dtypes": ["Half", "BFloat16"],
            "seed_values": "all 65536 IEEE representations, including signed infinities and NaNs",
            "first_gradient": "unchanged raw16 scatter and existing leaf-stride rule",
            "accumulation": "existing fixed-CPU rankN Half arithmetic; 32-element vector prefix and scalar tail",
            "geometry_and_graph_domain": "unchanged complete2069 predicates",
            "read_only_preflight_then_write": True,
            "version_capacity_and_single_bump": "unchanged",
            "ownership_and_release": "unchanged",
            "retain_graph": True,
        },
        "native_executed": False, "numerical_qualified": False,
        "full_pytorch_rewrite_complete": False,
    }
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "aggregate.hepta").write_bytes(source)
    (output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need(read(output / "aggregate.hepta") == source, "complete output source readback")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
