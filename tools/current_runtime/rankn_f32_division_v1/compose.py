#!/usr/bin/env python3
"""Compose native rank-N F32 true-division on the entire frozen binary1525 image."""
import argparse
import hashlib
import types
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593"
PARENT_COMPOSER = "92133ad7dabf1ad360ceac7443ef904c009f6f7c70519fa6adb8fef007958e38"
DERIVATION = "2d928d9e30cd2beedbff4e71e88c039882ebce74f0815cc31f247a9b6ea1cee0"
VALUE_SHA = "09c257b72352aac5d23f25ab1528b551fcd981a43322c2333387f405239daf8a"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable source: " + str(path))
    need(expected is None or sha(raw) == expected, "pinned source: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode("ascii"): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique HIA functions")
    return result


def load(path, digest, name):
    raw = read(path, digest)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def compose(parent_path=None):
    parent_builder = HERE.parent / "rankn_f32_binary_v1/compose.py"
    read(parent_builder, PARENT_COMPOSER)
    derivation = load(HERE / "derive.py", DERIVATION, "division_exact_hia_derivation")
    if parent_path is None:
        parent_module = load(parent_builder, PARENT_COMPOSER, "division_complete_parent1525")
        parent, prior = parent_module.compose()
        need(prior["functions"] == 1525 and prior["complete_parent_inverse"] is True,
             "complete parent composition")
        parent_mode = "recomposed_fixed_parent"
    else:
        parent = read(parent_path, PARENT_SOURCE)
        prior = {"parent_inputs": {}, "inputs": {}}
        parent_mode = "entire_sha256_pinned_parent_input"
    need(sha(parent) == PARENT_SOURCE and len(functions(parent)) == 1525,
         "complete fixed binary1525 parent")
    captured = {}

    def capture(path, digest=None):
        raw = read(path, digest)
        captured[path.resolve()] = raw
        return raw

    capture(parent_builder, PARENT_COMPOSER)
    capture(HERE / "derive.py", DERIVATION)
    if parent_path is not None:
        need(capture(parent_path) == parent, "entire supplied parent source")
    original = functions(parent)
    need(not any(b'{"value":167}' in body for name, body in original.items() if "command" in name),
         "opcode167 unassigned in all complete parent command functions")
    for directory in ("before", "after"):
        need({p.name for p in (HERE / directory).iterdir()} == {"command.hepta"}, "one complete dispatcher")
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    need(before == original["command"] and parent.count(before) == 1, "exact sole original dispatcher")
    need(after == derivation.dispatch(original), "only outer opcode and two dispatch targets changed")
    expected = derivation.derive(original)
    expected[derivation.VALUE_NAME] = capture(HERE / "added" / (derivation.VALUE_NAME + ".hepta"), VALUE_SHA)
    added_names = tuple(derivation.ADDED)
    need(tuple(expected) == added_names and len(added_names) == 6, "complete ordered specialization population")
    need(not set(expected).intersection(original), "all six HIA names are new")
    need({p.name for p in (HERE / "added").iterdir()} == {name + ".hepta" for name in added_names},
         "complete explicit HIA file inventory")
    added = {}
    for name in added_names:
        raw = capture(HERE / "added" / (name + ".hepta"))
        need(raw == expected[name] and list(functions(raw)) == [name], "entire exact specialized body " + name)
        values = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        need(len(values) == len(set(values)), "unique SSA results in " + name)
        added[name] = raw
    tail = b"".join(added[name] for name in added_names)
    candidate = parent.replace(before, after, 1) + tail
    current = functions(candidate)
    need(len(current) == 1531 and set(current) == set(original) | set(added_names), "entire 1531-function population")
    changed = [name for name in original if original[name] != current[name]]
    need(changed == ["command"], "all 1524 other original HIA functions remain byte-identical")
    inverse = candidate[:-len(tail)]
    need(inverse.count(after) == 1 and inverse.replace(after, before, 1) == parent,
         "complete byte inverse to the entire binary1525 source")
    inherited = dict(prior["parent_inputs"])
    inherited.update(prior["inputs"])
    for path, raw in captured.items():
        need(read(path, sha(raw)) == raw, "unchanged source after composition")
    for path, identity in inherited.items():
        read(Path(path), identity["sha256"])
    report = dict(schema="heptatorch.rankn-f32-division.source-admission.v1",
                  status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(candidate),
                  source_bytes=len(candidate), functions=len(current), parent_functions=1525,
                  parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
                  parent_source_mode=parent_mode,
                  derivation_sha256=DERIVATION, scalar_value_sha256=VALUE_SHA, complete_parent_inverse=True,
                  changed_parent_functions=changed, unchanged_parent_functions=1524,
                  added_functions=list(added_names), opcode=167, protocol_version=1,
                  actions={"1": "div"}, input_dtypes=[0], maximum_rank=64,
                  cpu_only=True, mixed_dtype_promotion=False, gradients_supported=False,
                  python_scalar_conversion_supported=False,
                  nonfinite_bits="x86 float32 divide: left-priority quiet payload, negative indefinite",
                  output_layout="existing default dense/channels-last/broadcast order specialized to four-byte elements",
                  geometry_word_bytes=8, element_bytes=4, fresh_output_storage_and_version=True,
                  native_executed=False, runtime_qualified=False,
                  parent_runtime_qualification_inherited=False, default_runtime_changed=False,
                  full_pytorch_rewrite_complete=False,
                  inputs={str(path): dict(bytes=len(raw), sha256=sha(raw)) for path, raw in captured.items()},
                  parent_inputs=inherited)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "source admission requires assertions enabled")
    candidate, report = compose(args.parent)
    if args.candidate is not None:
        need(read(args.candidate) == candidate, "entire supplied candidate source")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
