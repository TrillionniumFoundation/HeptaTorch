#!/usr/bin/env python3
"""Append six-dtype rank-N preserve-format clone to the complete common1877 HIA."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "ef404b2fec21c5651c2dbdd9becf13a12781752759503385811e7c8912efb38b"
PARENT_FUNCTIONS = 1877
FUNCTIONS = 1888
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, digest=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable input bytes")
    need(digest is None or sha(raw) == digest, "fixed complete input: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "unique complete HIA function population")
    return result


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def compose(parent_path):
    captured = {}
    def capture(path, digest=None):
        raw = read(path, digest)
        captured[str(Path(path).resolve())] = dict(sha256=sha(raw), bytes=len(raw))
        return raw
    parent = capture(Path(parent_path), PARENT_SOURCE)
    original = functions(parent)
    need(len(original) == PARENT_FUNCTIONS, "complete frozen common1877 source")
    need(not any(b'{"value":185}' in body for name, body in original.items() if "command" in name),
         "opcode185 remains unassigned in every parent command")
    upstream = json.loads(capture(HERE / "upstream/source-inventory.json"))
    need(upstream["commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "fixed Torch source commit")
    for name, entry in upstream["files"].items():
        raw = capture(HERE / "upstream" / name, entry["sha256"])
        need(len(raw) == entry["bytes"], "whole fixed upstream file")
    capture(HERE / "derive.py")
    derivation = load(HERE / "derive.py", "clone_common_exact_authoring")
    expected = derivation.specialize(original)
    names = tuple(derivation.ADDED)
    need(len(names) == 11 and not set(names).intersection(original), "eleven distinct new functions")
    need({p.name for p in (HERE / "added").iterdir()} == {name + ".hepta" for name in names},
         "exact explicit added-source inventory")
    before = capture(HERE / "before/command.hepta")
    after = capture(HERE / "after/command.hepta")
    need(before == original["command"] and parent.count(before) == 1, "one exact dispatcher replacement")
    need(after == derivation.dispatch(original) and list(functions(after)) == ["command"],
         "only opcode185 is intercepted by the new dispatcher")
    added = {}
    for name in names:
        raw = capture(HERE / "added" / (name + ".hepta"))
        need(raw == expected[name] and list(functions(raw)) == [name], "whole explicit clone function " + name)
        assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        parameters = [p.split(b":", 1)[0] for sig in re.findall(
            rb"^block [A-Za-z_][A-Za-z0-9_]*\(([^\n]*)\)$", raw, re.M) for p in sig.split(b",") if p]
        need(len(assignments + parameters) == len(set(assignments + parameters)),
             "globally unique complete SSA definitions " + name)
        added[name] = raw
    need(added[names[0]] == before.replace(b"fn command(", b"fn rankn_clone_common_previous_command(", 1),
         "entire common1877 dispatcher retained as fallback")
    tail = b"".join(added[name] for name in names)
    source = parent.replace(before, after, 1) + tail
    current = functions(source)
    need(len(current) == FUNCTIONS and set(current) == set(original) | set(names), "complete1888 population")
    need([n for n in original if original[n] != current[n]] == ["command"],
         "all1876 other complete parent functions byte-identical")
    need(source[:-len(tail)].replace(after, before, 1) == parent,
         "complete byte inverse to common1877")
    for path, entry in captured.items():
        need(len(read(path, entry["sha256"])) == entry["bytes"], "all inputs stable after composition")
    return source, dict(schema="heptatorch.rankn-clone-common.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(source), source_bytes=len(source),
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS, parent_source_sha256=PARENT_SOURCE,
        complete_parent_inverse=True, changed_parent_functions=["command"], unchanged_parent_functions=1876,
        added_functions=list(names), opcode=185, protocol_version=1, actions={"1":"clone(preserve_format)"},
        input_dtypes=[0,1,2,4,5,6], output_dtypes=[0,1,2,4,5,6], maximum_rank=64, cpu_only=True,
        gradients_supported=False, mixed_dtype_promotion=False, fresh_output_storage_and_version=True,
        preserve_dense_strides_including_empty_and_singleton=True,
        nondense_layout="fixed Torch infer_dense_strides stable raw-stride permutation",
        implementation_revision=2, bool_storage_normalization="nonzero byte to 1; zero to 0",
        non_bool_storage_bits_preserved=True,
        unpublished_1667_candidate_recovered=False, parent_native_acceptance_inherited=False,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        parent_mode="complete pinned common1877 aggregate", inputs=captured, parent_inputs={})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("inputs","parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
