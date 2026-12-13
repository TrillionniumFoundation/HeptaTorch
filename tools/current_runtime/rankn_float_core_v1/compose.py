#!/usr/bin/env python3
"""Join complete arithmetic1551 and unary1557 HIA sources without changing kernels."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
PARENTS = {
    "arithmetic": ("rankn_float_arithmetic_v1", 1551),
    "unary": ("rankn_float_unary_v1", 1557),
}
SUFFIXES = ("previous_command", "emit_response", "command", "tensor", "fill", "value")
ADDED = tuple("rankn_" + dtype + "_unary_" + suffix
              for dtype in ("f32", "f64") for suffix in SUFFIXES)
FALLBACK = "rankn_f32_unary_previous_command"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, digest=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                              value.st_mtime_ns, value.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "source changed while reading: " + str(path))
    need(digest is None or sha(raw) == digest, "fixed complete source: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {row[1].decode("ascii"): row[0] for row in matches}
    need(len(matches) == len(bodies) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA function population")
    return bodies


def compose(parent_paths=None):
    contracts_raw = read(HERE / "parents.json")
    contracts = json.loads(contracts_raw)
    need(set(contracts) == set(PARENTS), "both complete fixed source parents")
    paths = parent_paths or {}
    need(set(paths) <= set(PARENTS), "only arithmetic and unary parent inputs")
    parents, inventory, modes = {}, {}, {}

    def capture(path, digest=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, digest)
        record = {"sha256": sha(raw), "bytes": len(raw)}
        need(path.as_posix() not in inventory or inventory[path.as_posix()] == record,
             "consistent shared source: " + str(path))
        inventory[path.as_posix()] = record
        return raw

    capture(HERE / "parents.json", sha(contracts_raw))
    for label, (directory, count) in PARENTS.items():
        contract = contracts[label]
        path = HERE.parent / directory / "compose.py"
        raw = capture(path, contract["composer_sha256"])
        if paths.get(label) is not None:
            parent = capture(paths[label], contract["source_sha256"])
            modes[label] = "entire_sha256_pinned_parent_input"
        else:
            module = types.ModuleType("float_core_complete_parent_" + label)
            module.__file__ = str(path)
            exec(compile(raw, str(path), "exec"), module.__dict__)
            parent, report = module.compose()
            need(report["complete_parent_inverse"] is True and report["functions"] == count
                 and report["source_sha256"] == contract["source_sha256"],
                 "original complete parent admission: " + label)
            for group in (report["parent_inputs"], report["inputs"]):
                for filename, meta in group.items():
                    capture(Path(filename), meta["sha256"])
            modes[label] = "recomposed_fixed_parent"
        need(sha(parent) == contract["source_sha256"] and len(functions(parent)) == count,
             "entire fixed source parent: " + label)
        parents[label] = parent

    primary, secondary = functions(parents["arithmetic"]), functions(parents["unary"])
    common = set(primary) & set(secondary)
    need(len(common) == 1545 and all(primary[name] == secondary[name]
         for name in common if name != "command"), "1544 shared non-dispatch bodies unchanged")
    need(set(secondary) - set(primary) == set(ADDED), "exact twelve unary additions")
    need(not any(('{"value":' + str(opcode) + '}').encode() in body
         for opcode in (169, 170) for name, body in primary.items() if "command" in name),
         "unary opcodes unassigned in complete arithmetic source")
    for directory, expected in (("before", {"command.hepta"}),
                                ("after", {"command.hepta"}),
                                ("added", {FALLBACK + ".hepta"})):
        need({p.name for p in (HERE / directory).iterdir()} == expected,
             "complete integration source inventory: " + directory)
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    fallback = capture(HERE / "added" / (FALLBACK + ".hepta"))
    need(before == primary["command"] and after == secondary["command"],
         "whole original arithmetic and unary dispatchers")
    need(fallback == before.replace(b"fn command(", ("fn " + FALLBACK + "(").encode(), 1),
         "unary fallback preserves complete arithmetic dispatcher")
    additions = {name: fallback if name == FALLBACK else secondary[name] for name in ADDED}
    tail = b"".join(additions[name] for name in ADDED)
    need(parents["arithmetic"].count(before) == 1, "one replaced complete dispatcher")
    candidate = parents["arithmetic"].replace(before, after, 1) + tail
    current = functions(candidate)
    need(len(current) == 1563 and set(current) == set(primary) | set(secondary),
         "complete 1563-function union")
    need([name for name in primary if primary[name] != current[name]] == ["command"],
         "all 1550 original arithmetic non-dispatch bodies unchanged")
    need(candidate[:-len(tail)].replace(after, before, 1) == parents["arithmetic"],
         "complete byte inverse to arithmetic1551")
    secondary_changes = [name for name in secondary if secondary[name] != current[name]]
    need(secondary_changes == [FALLBACK], "only complete unary fallback changes")
    inverse = candidate
    extra = [name for name in primary if name not in secondary]
    need(len(extra) == 6, "six complete arithmetic-only functions")
    for name in extra:
        need(inverse.count(current[name]) == 1, "one removable complete function: " + name)
        inverse = inverse.replace(current[name], b"", 1)
    need(inverse.count(fallback) == 1, "one changed unary fallback")
    need(inverse.replace(fallback, secondary[FALLBACK], 1) == parents["unary"],
         "complete byte inverse to unary1557")
    for filename, metadata in inventory.items():
        need(len(read(Path(filename), metadata["sha256"])) == metadata["bytes"],
             "all complete source inputs unchanged")
    return candidate, dict(
        schema="heptatorch.rankn-float-core.source-admission.v1",
        status="PASS_COMPLETE_TWO_PARENT_INVERSES", source_sha256=sha(candidate),
        source_bytes=len(candidate), functions=1563, parent_functions=1551,
        complete_parent_inverse=True, complete_secondary_parent_inverse=True,
        parent_source_sha256=sha(parents["arithmetic"]), secondary_source_sha256=sha(parents["unary"]),
        parent_source_modes=modes, changed_parent_functions=["command"], unchanged_parent_functions=1550,
        changed_secondary_functions=secondary_changes, added_functions=list(ADDED),
        numerical_bodies_byte_identical=True, opcodes=[164, 165, 166, 167, 169, 170],
        cpu_only=True, maximum_rank=64, gradients_supported=False, mixed_dtype_promotion=False,
        fresh_output_storage_and_version=True, native_executed=False, runtime_qualified=False,
        parent_runtime_qualification_inherited=False, default_runtime_changed=False,
        full_pytorch_rewrite_complete=False, inputs=inventory, parent_inputs={})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    for label in PARENTS:
        parser.add_argument("--" + label + "-parent", type=Path)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose({label: getattr(args, label + "_parent") for label in PARENTS})
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
