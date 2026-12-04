#!/usr/bin/env python3
"""Prove exact current800/fixed858 source succession without executing native code."""
import argparse
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parents[1]
CONTRACT_SHA256 = "abf0ca8d41238b610ef37c083a01d15810e8828f40c1f909d658f7a276144338"
PARENT_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
SOURCE = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n.*?^end\n", re.M | re.S)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON field: " + key)
        result[key] = value
    return result


def parse(raw):
    need(isinstance(raw, bytes), "source must be original bytes")
    spans = list(FUNCTION.finditer(raw))
    need(bool(spans), "source has no complete HIA functions")
    header = raw[:spans[0].start()]
    bodies = {match[1].decode("ascii"): match[0] for match in spans}
    need(len(bodies) == len(spans), "duplicate HIA function")
    need(header + b"".join(bodies.values()) == raw, "unparsed or trailing HIA source bytes")
    return header, bodies


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary file required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda item: (item.st_dev, item.st_ino, item.st_mode, item.st_size,
                           item.st_mtime_ns, item.st_ctime_ns)
    need(fields(before) == fields(after) and len(raw) == after.st_size,
         "file changed while reading: " + str(path))
    need(expected is None or sha(raw) == expected, "source identity changed: " + str(path))
    return raw


def pin(bind, path, expected):
    raw = bind(path, expected)
    need(isinstance(raw, bytes) and sha(raw) == expected, "bound bytes differ: " + str(path))
    return raw


def contract(bind=read):
    raw = pin(bind, HERE / "contract.json", CONTRACT_SHA256)
    value = json.loads(raw, object_pairs_hook=unique)
    need(value["schema"] == "heptatorch.current800-fixed858-source-succession.v1",
         "wrong succession contract")
    need(value["parent"]["source_sha256"] == PARENT_SOURCE and
         value["candidate"]["source_sha256"] == SOURCE, "whole-source endpoints changed")
    need(len(value["parent_function_order"]) == 800 and
         len(value["candidate_function_order"]) == 858, "function-order counts changed")
    need(len(set(value["parent_function_order"])) == 800 and
         len(set(value["candidate_function_order"])) == 858, "duplicate function order")
    need(len(value["changed_functions"]) == 14 and len(value["added_functions"]) == 58
         and value["unchanged_parent_functions"] == 786 and value["removed_functions"] == [],
         "complete changed/added/unchanged inventory changed")
    return value


def order_delta(parent, candidate):
    retained = [name for name in candidate if name in set(parent)]
    result = []
    for tag, i, j, k, end in difflib.SequenceMatcher(None, parent, retained, autojunk=False).get_opcodes():
        if tag != "equal":
            result.append({"change": tag, "parent_range": [i, j], "candidate_retained_range": [k, end],
                           "parent_names": parent[i:j], "candidate_names": retained[k:end]})
    return result


def restore_source(candidate, bind=read):
    """Reconstruct all800 parent bodies using786 candidate bodies and14 frozen fragments."""
    fixed = contract(bind)
    need(sha(candidate) == SOURCE and len(candidate) == fixed["candidate"]["source_bytes"],
         "exact complete fixed858 source is required")
    header, actual = parse(candidate)
    need(header == fixed["header"].encode() and list(actual) == fixed["candidate_function_order"],
         "candidate program header or complete function order changed")
    witness = fixed["parent_fragment_witness"]
    fragments = pin(bind, HERE / witness["path"], witness["sha256"])
    need(len(fragments) == witness["bytes"], "fragment extent changed")
    fragment_header, previous = parse(fragments)
    need(fragment_header == b"" and list(previous) == witness["functions"] and
         set(previous) == set(fixed["changed_functions"]), "exact14 parent fragments required")
    for name, info in fixed["changed_functions"].items():
        need(len(previous[name]) == info["parent_bytes"] and sha(previous[name]) == info["parent_sha256"],
             "parent fragment changed: " + name)
        need(len(actual[name]) == info["candidate_bytes"] and sha(actual[name]) == info["candidate_sha256"],
             "declared changed candidate body differs: " + name)
    for name, info in fixed["added_functions"].items():
        need(len(actual[name]) == info["bytes"] and sha(actual[name]) == info["sha256"],
             "declared added candidate body differs: " + name)
    parent_names = fixed["parent_function_order"]
    need(set(actual) == set(parent_names) | set(fixed["added_functions"]) and
         not set(parent_names) & set(fixed["added_functions"]), "undeclared added/deleted function")
    # Only the14 declared old bodies come from the fragment witness. Every
    # other parent byte is reconstructed from the actual candidate input.
    parent = header + b"".join(previous[name] if name in previous else actual[name]
                               for name in parent_names)
    need(len(parent) == fixed["parent"]["source_bytes"] and sha(parent) == PARENT_SOURCE,
         "complete current800 inverse differs")
    _, restored = parse(parent)
    changed = {name for name in restored if restored[name] != actual[name]}
    need(changed == set(fixed["changed_functions"]), "changed body set differs")
    need(sum(restored[name] == actual[name] for name in restored) == 786,
         "all786 retained old bodies must be byte-identical")
    delta = order_delta(parent_names, list(actual))
    need(delta == fixed["retained_order_delta"], "retained function ordering differs")
    round_trip_bodies = dict(restored)
    round_trip_bodies.update({name: actual[name] for name in fixed["changed_functions"]})
    round_trip_bodies.update({name: actual[name] for name in fixed["added_functions"]})
    round_trip = header + b"".join(round_trip_bodies[name] for name in fixed["candidate_function_order"])
    need(round_trip == candidate, "complete candidate forward round trip differs")
    return parent, {"schema": "heptatorch.current800-fixed858-complete-source-inverse.v1",
                    "status": "PASS_SOURCE_SUCCESSION_ONLY", "source_sha256": SOURCE,
                    "parent_source_sha256": PARENT_SOURCE, "functions": 858, "parent_functions": 800,
                    "changed_functions": list(fixed["changed_functions"]),
                    "added_functions": list(fixed["added_functions"]), "removed_functions": [],
                    "unchanged_parent_functions": 786, "retained_function_order_delta": delta,
                    "parent_fragment_witness_sha256": witness["sha256"],
                    "contract_sha256": CONTRACT_SHA256, "whole_source_inverse_exact": True,
                    "whole_round_trip_exact": True, "canonical_runtime_changed": False,
                    "compiler_executed": False, "native_executed": False, "Torch_executed": False,
                    "runtime_qualification_transferred": False, "full_pytorch_rewrite_complete": False}


def source_report(parent, candidate, bind=read):
    need(sha(parent) == PARENT_SOURCE, "exact complete current800 parent is required")
    restored, report = restore_source(candidate, bind)
    need(restored == parent, "inverse must reproduce the supplied parent byte for byte")
    return report


def module(path, expected, bind):
    raw = pin(bind, path, expected)
    result = types.ModuleType("fixed858_succession_" + Path(path).stem)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def profile_report(parent_root, candidate_root, bind=read):
    """Bind both complete source manifests and regenerate all ordered unit source bytes."""
    fixed = contract(bind)
    builder = module(RUNTIME / "build.py", fixed["dependencies"]["build.py"], bind)
    partition = module(RUNTIME / "partition.py", fixed["dependencies"]["partition.py"], bind)
    profiles, units = {}, {}
    for role, root in (("parent", Path(parent_root)), ("candidate", Path(candidate_root))):
        expected = fixed[role]
        manifest_bytes = pin(bind, root / "manifest.json", expected["manifest_sha256"])
        manifest = json.loads(manifest_bytes, object_pairs_hook=unique)
        need(manifest == expected["manifest"], "declared full " + role + " manifest differs")
        runtime, unit_sources, summary = builder.check_sources(manifest, root, bind)
        need(sha(runtime) == expected["source_sha256"] and len(runtime) == expected["source_bytes"],
             "complete profile source differs: " + role)
        units[role] = {entry["name"]: raw for entry, raw, _ in unit_sources}
        generated = partition.partition(runtime, units[role]["rng03"], units[role]["owners"], expected["prefix"])
        need(generated == [(entry["name"], raw) for entry, raw, _ in unit_sources],
             "complete ordered partition does not reproduce: " + role)
        profiles[role] = {"manifest_sha256": sha(manifest_bytes), "manifest": manifest,
                          "source_summary": summary, "complete_partition_reproduced": True}
    source_report(pin(bind, Path(parent_root) / "runtime.hepta", PARENT_SOURCE),
                  pin(bind, Path(candidate_root) / "runtime.hepta", SOURCE), bind)
    p, c = fixed["parent"]["manifest"], fixed["candidate"]["manifest"]
    for name in ("rng03", "owners"):
        need(units["parent"][name] == units["candidate"][name], "support source changed: " + name)
        pu = next(item for item in p["units"] if item["name"] == name)
        cu = next(item for item in c["units"] if item["name"] == name)
        need(pu == cu, "support source/object manifest identity changed: " + name)
    return {"schema": "heptatorch.current800-fixed858-source-profiles.v1",
            "status": "PASS_SOURCE_PROFILES_ONLY", "profiles": profiles,
            "changed_top_level_manifest_fields": [key for key in p if p[key] != c[key]],
            "unchanged_top_level_manifest_fields": [key for key in p if p[key] == c[key]],
            "changed_runtime_manifest_fields": [key for key in p["runtime"] if p["runtime"][key] != c["runtime"][key]],
            "unchanged_runtime_manifest_fields": [key for key in p["runtime"] if p["runtime"][key] == c["runtime"][key]],
            "parent_units": len(p["units"]), "candidate_units": len(c["units"]),
            "parent_core_units": 13, "candidate_core_units": 14,
            "unchanged_support_units": ["rng03", "owners"],
            "unit_names_sources_and_expected_object_pins_explicit": True,
            "expected_object_and_ELF_pins_are_metadata_only_here": True,
            "native_objects_or_ELF_executed_here": False, "canonical_runtime_changed": False,
            "runtime_qualification_transferred": False, "full_pytorch_rewrite_complete": False}


class Inputs:
    def __init__(self):
        self.raw = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        raw = read(path, expected)
        need(path not in self.raw or self.raw[path] == raw, "bound input changed: " + str(path))
        self.raw[path] = raw
        return raw

    def finish(self):
        need(all(read(path) == raw for path, raw in self.raw.items()), "source input changed after verification")
        return {str(path): {"bytes": len(raw), "sha256": sha(raw)} for path, raw in self.raw.items()}


def prohibit_execution(event, arguments):
    if event.startswith(("subprocess.", "os.exec", "os.spawn")) or event in (
            "os.system", "os.fork", "os.posix_spawn"):
        raise RuntimeError("source-only succession verification cannot execute a child process")
    if event == "import" and str(arguments[0]).split(".")[0] == "torch":
        raise RuntimeError("source-only succession verification cannot import Torch")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "candidate-source", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    p.add_argument("--parent-profile-root", type=lambda value: Path(value).absolute())
    p.add_argument("--candidate-profile-root", type=lambda value: Path(value).absolute())
    p.add_argument("--restored-source", type=lambda value: Path(value).absolute())
    a = p.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    need(bool(a.parent_profile_root) == bool(a.candidate_profile_root), "both source profile roots are required")
    sys.addaudithook(prohibit_execution)
    inputs = Inputs()
    inputs.bind(Path(__file__))
    parent = inputs.bind(a.parent_source, PARENT_SOURCE)
    candidate = inputs.bind(a.candidate_source, SOURCE)
    report = source_report(parent, candidate, inputs.bind)
    if a.parent_profile_root:
        report["source_profiles"] = profile_report(a.parent_profile_root, a.candidate_profile_root, inputs.bind)
    report["input_pins"] = inputs.finish()
    if a.restored_source:
        restored, _ = restore_source(candidate, inputs.bind)
        with a.restored_source.open("xb") as stream:
            stream.write(restored)
        need(read(a.restored_source, PARENT_SOURCE) == parent, "restored source readback differs")
        report["restored_source"] = str(a.restored_source)
    report["input_pins"] = inputs.finish()
    with a.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "parent_source_sha256",
                     "functions", "parent_functions", "unchanged_parent_functions",
                     "whole_source_inverse_exact", "whole_round_trip_exact")}, sort_keys=True))


if __name__ == "__main__":
    main()
