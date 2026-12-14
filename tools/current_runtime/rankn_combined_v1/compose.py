#!/usr/bin/env python3
"""Compose unified1839, Half1677 and ReLU1681 without changing arithmetic bodies.

All three complete production composers and their source-owned profiles are
pinned. Only complete dispatch functions are reconnected. Full byte inverses
recover each standalone source and the shared float/closure/base ancestors.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENTS = {
    "unified1839": {
        "directory": "rankn_unified_v1",
        "profile_sha256": "11209e68d2f213c466aab0cb493f3ee0b82888b853bb6c4bca0d82440eee6a2f",
        "composer_sha256": "cd63281fc004ac5e4c157520f5f6da3b35dcb0bea42773964e5f0ba0115bd59f",
        "source_sha256": "07789d9abdd9c02b3b7d71053004fcb811d9192828d96f8a1590e544bd6f3c64",
        "functions": 1839,
    },
    "half1677": {
        "directory": "rankn_half_arithmetic_v1",
        "profile_sha256": "25a610bbf3cb2201383fc065c940e03de505ce50c3c47f44e27a5d1c44dce749",
        "composer_sha256": "23946c33dd60882f00a826d5e1a680696ce433ebfd8f85dbf05acf0a7cd1bf4c",
        "source_sha256": "d9812338f953b5bcc5ea1b14c7bc3c59d0848ebad1e29e9e1e2adaf5546b368d",
        "functions": 1677,
    },
    "relu1681": {
        "directory": "rankn_relu_v1",
        "profile_sha256": "6e0627b593ce9538438fbbdaf09549243c331b1d3293b7e1be1def995e3e4794",
        "composer_sha256": "fc11a0e9a74e8fe61e8cd3d5a4bb2db9cb023fe71d41c3c602523ee3b3e306af",
        "source_sha256": "b1e01208a5f2146a23eb9d39bab259dee79a7f156ae44ca11f8ed61db25f5f27",
        "functions": 1681,
    },
}
FLOAT_SHA256 = "6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904"
HALF_PREVIOUS = "rankn_half_arithmetic_previous_command"
RELU_PREVIOUS = "rankn_relu_previous_command"
FLOAT_PREVIOUS = "unified_float_previous_command"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mode,
                              value.st_mtime_ns, value.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "complete stable input: " + str(path))
    need(expected is None or sha(raw) == expected, "entire fixed input: " + str(path))
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(float_source, closure_source=None, base_source=None):
    need(__debug__, "assertions enabled")
    captured, modules, profiles = {}, {}, {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        record = dict(bytes=len(raw), sha256=sha(raw))
        need(captured.setdefault(str(path), record) == record, "unchanged complete bound source")
        return raw

    for label, fixed in PARENTS.items():
        directory = HERE.parent / fixed["directory"]
        profile = json.loads(capture(directory / "profile.json", fixed["profile_sha256"]))
        need(profile["source_sha256"] == fixed["source_sha256"]
             and profile["functions"] == fixed["functions"]
             and profile["composer_sha256"] == fixed["composer_sha256"],
             "entire fixed parent production identity: " + label)
        path = directory / "compose.py"
        capture(path, fixed["composer_sha256"])
        if "derivation_sha256" in profile:
            capture(directory / "derive.py", profile["derivation_sha256"])
        for relative, digest in profile["hia_sources"].items():
            capture(directory / relative, digest)
        profiles[label] = profile
        modules[label] = load(path, "combined_parent_" + label)

    float_raw = capture(Path(float_source), FLOAT_SHA256)
    u = modules["unified1839"]
    unified, unified_report, unified_inverse = u.compose(float_source, closure_source, base_source)
    half, half_report = modules["half1677"].compose(float_source)
    relu, relu_report = modules["relu1681"].compose(float_source)
    raws = dict(unified1839=unified, half1677=half, relu1681=relu)
    reports = dict(unified1839=unified_report, half1677=half_report, relu1681=relu_report)
    maps, layouts = {}, {}
    for label, raw in raws.items():
        bodies, layout = u.split_source(raw)
        need(sha(raw) == PARENTS[label]["source_sha256"]
             and len(bodies) == PARENTS[label]["functions"],
             "complete actual parent source: " + label)
        need(reports[label]["complete_parent_inverse"] is True,
             "complete existing parent construction inverse: " + label)
        maps[label], layouts[label] = bodies, layout
        for key in ("inputs", "parent_inputs"):
            for path, record in reports[label].get(key, {}).items():
                need(captured.setdefault(path, record) == record, "consistent inherited bound input")
    f, float_layout = u.split_source(float_raw)
    need(len(f) == 1660, "complete common float population")
    um, hm, rm = (maps[name] for name in ("unified1839", "half1677", "relu1681"))
    half_names, relu_names = half_report["added_functions"], relu_report["added_functions"]
    need(len(half_names) == 17 and len(relu_names) == 21
         and half_names[0] == HALF_PREVIOUS and relu_names[0] == RELU_PREVIOUS,
         "complete known added populations")
    need(not set(half_names) & set(um)
         and not set(relu_names) & (set(um) | set(half_names)),
         "disjoint complete added function names")
    need([name for name in f if f[name] != hm[name]] == ["command"]
         and [name for name in f if f[name] != rm[name]] == ["command"],
         "only each standalone dispatcher differs from the common float parent")
    need(hm[HALF_PREVIOUS] == u.renamed(f["command"], "command", HALF_PREVIOUS)
         and rm[RELU_PREVIOUS] == u.renamed(f["command"], "command", RELU_PREVIOUS),
         "complete original fallback bodies")

    replacements = {
        "command": rm["command"],
        HALF_PREVIOUS: u.renamed(um["command"], "command", HALF_PREVIOUS),
        RELU_PREVIOUS: u.renamed(hm["command"], "command", RELU_PREVIOUS),
    }
    for name, expected in replacements.items():
        actual = capture(HERE / "after" / (name + ".hepta"))
        need(actual == expected and list(u.split_source(actual)[0]) == [name],
             "entire explicit dispatch reconnection: " + name)
        u.check_ssa(name, actual)
    for name, original in ((HALF_PREVIOUS, hm[HALF_PREVIOUS]), (RELU_PREVIOUS, rm[RELU_PREVIOUS])):
        need(capture(HERE / "before" / (name + ".hepta")) == original,
             "entire standalone dispatch before-context: " + name)

    half_added = {name: replacements.get(name, hm[name]) for name in half_names}
    relu_added = {name: replacements.get(name, rm[name]) for name in relu_names}
    half_tail, relu_tail = b"".join(half_added.values()), b"".join(relu_added.values())
    need(unified.count(um["command"]) == 1, "one complete unified dispatcher")
    with_half = unified.replace(um["command"], hm["command"], 1) + half_tail
    need(with_half.count(hm["command"]) == 1, "one complete half dispatcher")
    source = with_half.replace(hm["command"], replacements["command"], 1) + relu_tail
    current, _ = u.split_source(source)
    need(len(current) == 1877 and set(current) == set(um) | set(half_names) | set(relu_names),
         "complete combined1877 source population")
    need([name for name in um if current[name] != um[name]] == ["command"],
         "all 1838 non-dispatch unified bodies remain byte-identical")
    need(all(current[name] == hm[name] for name in half_names if name != HALF_PREVIOUS)
         and all(current[name] == rm[name] for name in relu_names if name != RELU_PREVIOUS),
         "all 36 arithmetic and ReLU implementation bodies remain byte-identical")
    need(u.external_calls(current) == u.external_calls(um), "no added external runtime dependencies")

    # Undo the complete two suffixes and dispatcher replacements in reverse.
    need(source.endswith(relu_tail), "entire actual ReLU suffix")
    recovered_half_layer = source[:-len(relu_tail)].replace(replacements["command"], hm["command"], 1)
    need(recovered_half_layer == with_half and recovered_half_layer.endswith(half_tail),
         "entire actual half layer after reversing ReLU")
    recovered_unified = recovered_half_layer[:-len(half_tail)].replace(hm["command"], um["command"], 1)
    need(recovered_unified == unified, "entire unified1839 byte inverse")

    original_float_command = u.renamed(current[FLOAT_PREVIOUS], FLOAT_PREVIOUS, "command")
    need(original_float_command == f["command"], "original float dispatcher recovered from actual combined body")
    float_inverse = {name: current[name] for name in f}
    float_inverse.update(unified_inverse["float1660"])
    float_inverse["command"] = original_float_command
    recovered_float = u.join_source(*float_layout, float_inverse)
    need(recovered_float == float_raw, "entire common float1660 byte inverse")

    inverses = dict(unified1839=recovered_unified)
    expected_changes = {
        "half1677": {"command", HALF_PREVIOUS, *u.SHARED_REPLACEMENTS},
        "relu1681": {RELU_PREVIOUS, *u.SHARED_REPLACEMENTS},
    }
    for label, fallback in (("half1677", HALF_PREVIOUS), ("relu1681", RELU_PREVIOUS)):
        parent = maps[label]
        need({name for name in parent if current[name] != parent[name]} == expected_changes[label],
             "every common-name difference classified: " + label)
        recovered = {name: current[name] for name in parent}
        for name in u.SHARED_REPLACEMENTS:
            recovered[name] = float_inverse[name]
        recovered[fallback] = u.renamed(original_float_command, "command", fallback)
        if label == "half1677":
            recovered["command"] = u.renamed(current[RELU_PREVIOUS], RELU_PREVIOUS, "command")
        need(all(recovered[name] == parent[name] for name in parent),
             "all entire standalone functions reversed: " + label)
        inverses[label] = u.join_source(*layouts[label], recovered)
        need(inverses[label] == raws[label], "entire standalone byte inverse: " + label)

    inherited_inverses = unified_report["standalone_inverses"]
    need(inherited_inverses["float1660"]["sha256"] == sha(recovered_float)
         and all(item["entire_byte_inverse"] is True for item in inherited_inverses.values()),
         "the exact restored unified source also proves its complete three ancestors")
    standalone_inverses = {
        name: dict(sha256=sha(raw), bytes=len(raw), functions=PARENTS[name]["functions"],
                   entire_byte_inverse=True)
        for name, raw in inverses.items()
    }
    standalone_inverses.update(inherited_inverses)
    for path, record in captured.items():
        need(len(read(Path(path), record["sha256"])) == record["bytes"],
             "all complete parent and explicit dispatch inputs unchanged")

    report = dict(
        schema="heptatorch.rankn-combined.source-admission.v1",
        status="PASS_COMPLETE_SIX_SOURCE_BYTE_INVERSES",
        source_sha256=sha(source), source_bytes=len(source), functions=1877,
        complete_parent_inverse=True, standalone_inverses=standalone_inverses,
        parent_sources=PARENTS, shared_float_sha256=FLOAT_SHA256,
        changed_unified_functions=["command"], unchanged_unified_functions=1838,
        half_added_functions=half_names, relu_added_functions=relu_names,
        implementation_functions_unchanged=36,
        dispatch_reconnections={
            "command": "entire ReLU1681 command",
            RELU_PREVIOUS: "entire Half1677 command, declaration renamed",
            HALF_PREVIOUS: "entire unified1839 command, declaration renamed",
            FLOAT_PREVIOUS: "entire float1660 command, already preserved by unified1839",
        },
        operations=unified_report["operations"] + [
            dict(opcode=183, operation="F16 add/sub/mul/true_divide"),
            dict(opcode=184, operation="BF16 add/sub/mul/true_divide"),
            dict(opcode=186, operation="F32 ReLU"), dict(opcode=187, operation="F64 ReLU"),
            dict(opcode=188, operation="F16 ReLU"), dict(opcode=189, operation="BF16 ReLU"),
        ],
        reserved_opcodes=[185], maximum_rank=64, cpu_only=True,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        parent_admission_sha256={
            name: sha((json.dumps(item, sort_keys=True, indent=2) + "\n").encode())
            for name, item in reports.items()
        },
        inputs=captured,
    )
    return source, report, reports, unified_inverse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--float-source", type=Path, required=True)
    parser.add_argument("--closure-source", type=Path)
    parser.add_argument("--base-source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report, parents, inverse = compose(args.float_source, args.closure_source, args.base_source)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    admissions = args.output / "parent-admissions"
    admissions.mkdir()
    for name, value in parents.items():
        (admissions / (name + ".json")).write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
    for name, bodies in inverse.items():
        directory = args.output / "inverse" / name
        directory.mkdir(parents=True)
        for function, body in bodies.items():
            (directory / (function + ".hepta")).write_bytes(body)
    print(json.dumps({key: report[key] for key in (
        "status", "source_sha256", "source_bytes", "functions", "implementation_functions_unchanged",
        "native_executed", "runtime_qualified", "full_pytorch_rewrite_complete")}, sort_keys=True))


if __name__ == "__main__":
    main()

