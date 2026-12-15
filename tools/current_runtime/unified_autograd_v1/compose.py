#!/usr/bin/env python3
"""Compose fixed2071 and fixed2077 into an isolated-family native HIA source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
PINS = {
    2019: "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
    2071: "0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f",
    2077: "faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8",
}
SUPPORT = {
    "integrated_is_set_to1317_v1/owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def identity(data):
    return {"bytes": len(data), "sha256": sha(data)}


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary whole source: " + str(path))
    data = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and len(data) == before.st_size, "stable source")
    need(expected is None or sha(data) == expected, "fixed source identity: " + str(path))
    return data


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "unique whole function population")
    at = len(HEADER) if raw.startswith(HEADER) else 0
    for m in matches:
        need(m.start() == at, "no unparsed top-level HIA bytes")
        at = m.end()
    need(at == len(raw), "complete HIA extent")
    return result


def rename(body, old, new):
    prefix = ("fn " + old + "(").encode()
    need(body.startswith(prefix) and body.count(prefix) == 1, "one complete function declaration")
    return ("fn " + new + "(").encode() + body[len(prefix):]


def signature(body):
    m = re.match(rb"fn \w+\(([^)\n]*)\) -> \(([^)\n]*)\) effects\(([^)\n]*)\)", body)
    need(m is not None, "native function signature")
    return tuple(p.split(b":")[1].decode() for p in m[1].split(b",") if p), m[2], m[3]


def external(fs):
    return sorted({m[1].decode() for body in fs.values() for m in CALL.finditer(body)} - set(fs))


def check_ssa(name, raw):
    assigned = re.findall(rb"^  (\w+):\w+ =", raw, re.M)
    params = [p.split(b":", 1)[0] for line in re.findall(rb"^block \w+\(([^\n]*)\)$", raw, re.M)
              for p in line.split(b",") if p]
    need(len(assigned + params) == len(set(assigned + params)), "unique SSA: " + name)
    matches = list(re.finditer(rb"^block (\w+)\(([^\n]*)\)$", raw, re.M))
    blocks = {m[1]: len(m[2].split(b",")) if m[2] else 0 for m in matches}
    need(len(blocks) == len(matches) and all(n <= 16 for n in blocks.values()), "native block limits")
    for line in raw.splitlines():
        if line.startswith((b"  branch ", b"  jump ")):
            for m in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                count = len(m[2].split(b",")) if m[2] else 0
                need(m[1] in blocks and blocks[m[1]] == count, "exact branch arity: " + name)


def compose(source2019, source2071, source2077):
    raw = {n: read(p, PINS[n]) for n, p in ((2019, source2019), (2071, source2071), (2077, source2077))}
    parents = {n: functions(data) for n, data in raw.items()}
    for n, fs in parents.items():
        need(len(fs) == n, "complete fixed parent population")
        need(not any(k.startswith(("ua2019_", "ua2071_", "ua2077_", "ua_")) for k in fs), "no gateway collisions")
    spec = importlib.util.spec_from_file_location("unified_autograd_emit", HERE / "emit.py")
    emitter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(emitter)
    base = parents[2019]
    changed = {n: {k for k in base if parents[n][k] != base[k]} for n in (2071, 2077)}
    need(changed[2071] == set(emitter.CHANGED2071), "exact nine2071 modifications")
    need(changed[2077] == set(emitter.CHANGED2077), "exact nine2077 modifications")
    affected = set(emitter.SIGNATURES)
    need(affected == changed[2071] | changed[2077], "all fifteen shared gateways")
    new = {n: {k: v for k, v in parents[n].items() if k not in base} for n in (2071, 2077)}
    need(len(new[2071]) == 52 and len(new[2077]) == 58 and not (new[2071].keys() & new[2077].keys()),
         "disjoint complete52+58 extension functions")
    for name, types in emitter.SIGNATURES.items():
        need(signature(base[name]) == (types, b"u64", b"read,write,trap"), "complete gateway signature")

    support = {name: read(HERE.parent / name, pin) for name, pin in SUPPORT.items()}
    # The fixed control header ends its last gradient field at4008; descriptor
    # page tables begin at4096. No parent or external owner/rng function names
    # the newly assigned4088 slot. Full parent pins prevent silent reuse later.
    for data in list(raw.values()) + list(support.values()):
        need(re.search(rb'const\(\) \{"value":4088\}', data) is None, "new control word is absent from every pinned input")
    owners = support["integrated_is_set_to1317_v1/owners.hepta"]
    for witness in (b'm8:mutbuf = borrow.mut(trial8)', b'"function":"entry"',
                    b'branch ok commit(old,next,n,rw_ordinary) refusal(',
                    b'branch semantic_clean semantic_commit(', b'_ = owner.drop(trialf)',
                    b'ret(originalf,resultf)'):
        need(witness in owners, "fixed trial/commit/refusal owner path")

    generated = emitter.build()
    authored = read(HERE / "gateways.hepta")
    need(authored == b"".join(generated.values()), "complete authored gateways match deterministic emitter")
    need(functions(authored) == generated, "entire authored function population")
    replaced = affected | {"entry", "state_header"}
    need(set(generated) == replaced | {"ua_family", "ua_frame_family"}, "exact gateway scope")
    aliases = {}
    for name in base:
        if name in replaced:
            alias = "ua2019_" + name
            aliases[alias] = rename(base[name], name, alias)
        for n in (2071, 2077):
            if name in changed[n]:
                alias = "ua" + str(n) + "_" + name
                aliases[alias] = rename(parents[n][name], name, alias)
    candidate_fs = {name: generated.get(name, body) for name, body in base.items()}
    candidate_fs.update(new[2071])
    candidate_fs.update(new[2077])
    candidate_fs.update(aliases)
    candidate_fs.update({k: v for k, v in generated.items() if k not in replaced})
    candidate = HEADER + b"".join(candidate_fs.values())
    after = functions(candidate)
    need(after == candidate_fs and len(after) == 2166, "complete2166 source population")
    need(external(after) == external(base), "no new external dependencies")
    for name, body in generated.items():
        check_ssa(name, body)
    inverse = {}
    for n, fs in parents.items():
        restored = []
        for name, body in fs.items():
            if name in changed.get(n, set()):
                alias = "ua" + str(n) + "_" + name
            elif name in replaced:
                alias = "ua2019_" + name
            else:
                restored.append(after[name])
                continue
            restored.append(rename(after[alias], alias, name))
        inverse[n] = HEADER + b"".join(restored)
        need(inverse[n] == raw[n], "whole parent recovered byte-for-byte: " + str(n))
    report = {
        "schema": "heptatorch.unified-autograd.source.v1", "status": "PASS_SOURCE_COMPOSITION_ONLY",
        "source": identity(candidate), "functions": len(after),
        "parents": {str(n): identity(data) for n, data in raw.items()},
        "whole_parent_inverses": {str(n): identity(data) for n, data in inverse.items()},
        "all_three_complete_parent_inverses": True,
        "changed_parent_functions": {str(n): sorted(v) for n, v in changed.items()},
        "shared_function_gateways": sorted(replaced), "preserved_complete_aliases": sorted(aliases),
        "new_parent_functions": {str(n): sorted(v) for n, v in new.items()},
        "authored_gateways": identity(authored),
        "external_support": {name: identity(data) for name, data in support.items()},
        "new_external_dependencies": [],
        "scope": {
            "session_families": {"2077": [168, 217, 218], "2071_ieee": [220, 221]},
            "cross_family_session": "refused with status7 before any frame command",
            "family_control_word": emitter.FAMILY_OFFSET,
            "family_selection": "trial-only dispatch; persistence requires a successful state-introducing/release command and successful full frame",
            "empty_gradient_get_and_unselected_clear": "preserve the previous committed family; clear creates no family-specific state",
            "metadata_value_reads": "preserve the previous committed family",
            "mixed_family_frame": "refused before any frame command",
            "failed_family_frame": "trial discarded, including older semantic-error commit attempts",
            "neutral_frame": "existing family remains; original error-commit contract retained",
            "validator_union": False, "gradient_interoperability": False,
        },
        "native_executed": False, "numerical_qualified": False,
        "historical_ancestor_qualification_transferred": False, "full_pytorch_rewrite_complete": False,
    }
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source2019", type=Path, required=True)
    parser.add_argument("--source2071", type=Path, required=True)
    parser.add_argument("--source2077", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.source2019, args.source2071, args.source2077)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "aggregate.hepta").write_bytes(source)
    (output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need(read(output / "aggregate.hepta") == source, "complete output readback")
    print(json.dumps({k: report[k] for k in ("status", "source", "functions", "all_three_complete_parent_inverses")}, sort_keys=True))


if __name__ == "__main__":
    main()
