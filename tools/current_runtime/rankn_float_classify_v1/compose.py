#!/usr/bin/env python3
"""Add native rank-N F32/F64 classifications to the complete comparison image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "2dc59bf1f27539ee41df5dad7ac11f75fa9989a31fc12859d52249ec5e0de2ff"
PARENT_FUNCTIONS = 1577
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, digest=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete source")
    need(digest is None or sha(raw) == digest, "fixed complete source: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "unique complete HIA functions")
    return result


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def compose(parent_path=None):
    captured, inherited = {}, {}

    def capture(path, digest=None):
        raw = read(path, digest)
        captured[str(path.resolve())] = dict(sha256=sha(raw), bytes=len(raw))
        return raw

    if parent_path is not None:
        parent = capture(Path(parent_path), PARENT_SOURCE)
        parent_mode = "complete pinned aggregate"
    else:
        path = HERE.parent / "rankn_float_compare_v1/compose.py"
        capture(path, "dc0e46cc458bbbd967524695b26a5a5b43898d91fa05362f753a1079a77971be")
        parent, prior = load(path, "classify_complete_comparison").compose()
        need(prior["complete_parent_inverse"],
             "complete comparison parent inverse")
        inherited.update(prior["inputs"])
        inherited.update(prior["parent_inputs"])
        parent_mode = "reconstructed entire source ancestry"
    need(sha(parent) == PARENT_SOURCE, "entire frozen comparison parent")
    original = functions(parent)
    need(len(original) == PARENT_FUNCTIONS, "complete1577 parent function population")
    for opcode in (173, 174):
        needle = ('{"value":' + str(opcode) + '}').encode()
        need(not any(needle in body for name, body in original.items() if "command" in name),
             "unassigned classification opcode " + str(opcode))
    derivation_path = HERE / "derive.py"
    capture(derivation_path)
    derivation = load(derivation_path, "typed_classification_plumbing")
    expected = derivation.specialize(original)
    names = tuple(derivation.ADDED)
    need(len(names) == 16 and not set(names).intersection(original), "sixteen distinct added HIA functions")
    need({p.name for p in (HERE / "added").iterdir()} == {name + ".hepta" for name in names},
         "complete explicit added file inventory")
    before, after = capture(HERE / "before/command.hepta"), capture(HERE / "after/command.hepta")
    need(before == original["command"] and parent.count(before) == 1, "one exact replaced dispatcher")
    need(list(functions(after)) == ["command"] and after == derivation.dispatch(original), "exact complete replacement dispatcher")
    for name in ("rankn_f32_classify_command", "rankn_f64_classify_command", "rankn_float_classify_previous_command"):
        need(after.count(('"function":"' + name + '"').encode()) == 1, "one explicit route to " + name)
    added = {}
    for name in names:
        raw = capture(HERE / "added" / (name + ".hepta"))
        need(list(functions(raw)) == [name], "complete named function " + name)
        assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        need(len(assignments) == len(set(assignments)), "unique instruction results " + name)
        block_parameters = [parameter.split(b":", 1)[0]
            for signature in re.findall(rb"^block [A-Za-z_][A-Za-z0-9_]*\(([^\n]*)\)$", raw, re.M)
            for parameter in signature.split(b",") if parameter]
        definitions = assignments + block_parameters
        need(len(definitions) == len(set(definitions)), "unique complete SSA definitions " + name)
        if name in expected:
            need(raw == expected[name], "whole inherited typed plumbing transformation " + name)
        added[name] = raw
    need(added[names[0]] == before.replace(b"fn command(", b"fn rankn_float_classify_previous_command(", 1),
         "entire old command retained as fallback")
    tail = b"".join(added[name] for name in names)
    source = parent.replace(before, after, 1) + tail
    current = functions(source)
    need(len(current) == 1593 and set(current) == set(original) | set(names), "complete1593 population")
    need([name for name in original if original[name] != current[name]] == ["command"],
         "all1576 other entire parent bodies byte-identical")
    need(source[:-len(tail)].replace(after, before, 1) == parent, "whole source byte inverse to comparison parent")
    for path, identity in {**inherited, **captured}.items():
        need(len(read(Path(path), identity["sha256"])) == identity["bytes"], "source stable after construction")
    return source, dict(schema="heptatorch.rankn-float-classify.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(source), source_bytes=len(source),
        functions=1593, parent_functions=PARENT_FUNCTIONS, parent_source_sha256=PARENT_SOURCE,
        complete_parent_inverse=True, changed_parent_functions=["command"], unchanged_parent_functions=1576,
        added_functions=list(names), opcodes={"173": "f32 classification", "174": "f64 classification"},
        actions={"1": "isnan", "2": "isinf", "3": "isfinite", "4": "signbit", "5": "isposinf", "6": "isneginf"},
        scalar_semantics="IEEE raw exponent, magnitude and sign tests; includes signed NaNs and signed zeros",
        input_dtypes=[0, 4], output_dtype=1, cpu_only=True, maximum_rank=64,
        gradients_supported=False, mixed_dtype_promotion=False, fresh_output_storage_and_version=True,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        parent_mode=parent_mode, inputs=captured, parent_inputs=inherited)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, help="Entire fixed comparison1577 source aggregate.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
