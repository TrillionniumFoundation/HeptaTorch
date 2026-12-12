#!/usr/bin/env python3
"""Compose gather and typed fill with complete byte inverses to both sources."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
GATHER_SOURCE = "26692fff33637c5adaf44337db73203de78fe0287d46ecbfd3bf6e17f919c264"
GATHER_COMPOSER = "b880eed033321b8a39046a163fd58337161427a3e06b67d25d591f4913e8d0cf"
FILL_SOURCE = "a6777a917fc3a59043aa9b2e3e1692c41fb1109a8158fa56b5b129fdc1bb188c"
FILL_COMPOSER = "26d9be02bbbd3ed737d396d67bed9c6a0fe6ac2a096e89ea172e9f91286d5e0f"
COMMON_SOURCE = "7213ed7333b395dbe0eb6ee52214bb535cc5823ae95435423b4d632e27f05699"
ADDED = tuple("rankn_fill_" + name for name in
              ("previous_command", "emit_response", "command", "word_valid", "visit", "tensor"))
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular source " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete source " + str(path))
    need(expected is None or sha(raw) == expected, "pinned source " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode("ascii"): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique HIA functions")
    return result


def load(path, digest, name):
    read(path, digest)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent_path=None, secondary_path=None):
    gather_builder = HERE.parent / "rankn_gather_v1/compose.py"
    fill_builder = HERE.parent / "rankn_fill_v1/compose.py"
    gather_module = load(gather_builder, GATHER_COMPOSER, "indexing_gather_parent1505")
    fill_module = load(fill_builder, FILL_COMPOSER, "indexing_fill_source1504")
    gather, prior = gather_module.compose()
    fill, secondary = fill_module.compose()
    need(sha(gather) == GATHER_SOURCE and prior["functions"] == 1505
         and prior["complete_parent_inverse"] is True, "complete frozen gather1505 source")
    need(sha(fill) == FILL_SOURCE and secondary["functions"] == 1504
         and secondary["complete_parent_inverse"] is True, "complete frozen fill1504 source")
    need(prior["parent_source_sha256"] == secondary["parent_source_sha256"] == COMMON_SOURCE,
         "both components share the exact shape-views1498 source")
    captured = {}

    def capture(path, digest=None):
        raw = read(path, digest)
        captured[path.resolve()] = raw
        return raw

    capture(gather_builder, GATHER_COMPOSER)
    capture(fill_builder, FILL_COMPOSER)
    capture(HERE / "compose.py")
    if parent_path is not None:
        need(capture(parent_path) == gather, "entire supplied gather source")
    if secondary_path is not None:
        need(capture(secondary_path) == fill, "entire supplied fill source")
    original, imported = functions(gather), functions(fill)
    before = capture(HERE / "before/command.hepta")
    original_previous = capture(HERE / "before/rankn_fill_previous_command.hepta")
    after = capture(HERE / "after/command.hepta")
    need({p.name for p in (HERE / "before").iterdir()} == {"command.hepta", "rankn_fill_previous_command.hepta"}
         and {p.name for p in (HERE / "after").iterdir()} == {"command.hepta"}, "exact dispatcher input inventory")
    need(before == original["command"] and after == imported["command"], "complete exact dispatcher sources")
    need(original_previous == imported["rankn_fill_previous_command"], "entire original fill predecessor")
    need(tuple(fill_module.ADDED) == ADDED and not set(ADDED).intersection(original), "six disjoint fill functions")
    need({p.name for p in (HERE / "added").iterdir()} == {name + ".hepta" for name in ADDED},
         "complete added HIA inventory")
    added = {name: capture(HERE / "added" / (name + ".hepta")) for name in ADDED}
    for name, raw in added.items():
        need(list(functions(raw)) == [name], "one complete HIA body " + name)
        values = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        need(len(values) == len(set(values)), "unique SSA definitions " + name)
        if name != "rankn_fill_previous_command":
            need(raw == imported[name], "entire unchanged fill body " + name)
    previous = added["rankn_fill_previous_command"]
    need(previous == before.replace(b"fn command(", b"fn rankn_fill_previous_command(", 1),
         "fill predecessor wraps the entire gather dispatcher")
    gather_tail = b"".join(original[name] for name in gather_module.ADDED)
    original_fill_tail = b"".join(imported[name] for name in ADDED)
    need(gather.endswith(gather_tail) and fill.endswith(original_fill_tail), "complete component append regions")
    tail = b"".join(added[name] for name in ADDED)
    need(gather.count(before) == 1, "unique complete gather dispatcher")
    candidate = gather.replace(before, after, 1) + tail
    current = functions(candidate)
    need(len(current) == 1511 and set(current) == set(original) | set(ADDED), "complete 1511-function population")
    changed_gather = [name for name in original if current[name] != original[name]]
    changed_fill = [name for name in imported if current[name] != imported[name]]
    need(changed_gather == ["command"], "all 1504 other gather parent bodies unchanged")
    need(changed_fill == ["rankn_fill_previous_command"], "all 1503 other fill source bodies unchanged")
    inverse = candidate[:-len(tail)]
    need(inverse.count(after) == 1 and inverse.replace(after, before, 1) == gather,
         "complete byte inverse to all of gather1505")
    need(candidate.count(gather_tail) == candidate.count(previous) == 1, "unique reversible integration regions")
    inverse_fill = candidate.replace(gather_tail, b"", 1).replace(previous, original_previous, 1)
    need(inverse_fill == fill, "complete byte inverse to all of fill1504")
    inherited = {}
    for report in (prior, secondary):
        for group in ("parent_inputs", "inputs"):
            for path, identity in report[group].items():
                need(path not in inherited or inherited[path] == identity, "shared source identity agrees")
                inherited[path] = identity
    for path, raw in captured.items():
        need(read(path, sha(raw)) == raw, "direct source stable after composition")
    for path, identity in inherited.items():
        read(Path(path), identity["sha256"])
    report = dict(schema="heptatorch.rankn-indexing1511.source-admission.v1",
                  status="PASS_TWO_COMPLETE_SOURCE_INVERSES", source_sha256=sha(candidate),
                  source_bytes=len(candidate), functions=len(current), parent_functions=1505,
                  parent_source_sha256=GATHER_SOURCE, parent_composer_sha256=GATHER_COMPOSER,
                  secondary_functions=1504, secondary_source_sha256=FILL_SOURCE,
                  secondary_composer_sha256=FILL_COMPOSER, common_source_sha256=COMMON_SOURCE,
                  complete_parent_inverse=True, complete_secondary_parent_inverse=True,
                  changed_parent_functions=changed_gather, unchanged_parent_functions=1504,
                  changed_secondary_functions=changed_fill, unchanged_secondary_functions=1503,
                  added_functions=list(ADDED), gathered_functions_preserved=list(gather_module.ADDED),
                  unmodified_fill_functions=[name for name in ADDED if name != "rankn_fill_previous_command"],
                  outer_opcode=163, existing_gather_opcode=162, reserved155_unchanged=True,
                  native_executed=False, runtime_qualified=False,
                  parent_runtime_qualification_inherited=False, full_pytorch_rewrite_complete=False,
                  inputs={str(path): dict(bytes=len(raw), sha256=sha(raw)) for path, raw in captured.items()},
                  parent_inputs=inherited)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--secondary", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "composition requires assertions enabled")
    candidate, report = compose(args.parent, args.secondary)
    if args.candidate is not None:
        need(read(args.candidate) == candidate, "complete supplied candidate")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("inputs", "parent_inputs")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
