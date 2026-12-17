#!/usr/bin/env python3
"""Extend an exact HIA runtime with native mixed-dtype rank-N cat and stack."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
COMMON2019 = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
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
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete input")
    need(digest is None or sha(raw) == digest, "fixed input identity: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA function population")
    return result


def compose(parent_path, expected_parent_sha256=COMMON2019):
    captured = {}

    def capture(path, digest=None):
        path = Path(path).resolve()
        raw = read(path, digest)
        captured[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw

    need(re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256), "explicit complete parent identity")
    parent = capture(parent_path, expected_parent_sha256)
    old = functions(parent)
    need(len(old) >= 2019, "complete common2019 or explicit cumulative successor")
    capture(HERE / "derive.py")
    capture(Path(__file__))
    spec = importlib.util.spec_from_file_location("rankn_join_promotion_derivation", HERE / "derive.py")
    derive = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(derive)
    for name in ("tensor", *derive.DERIVED):
        original = capture(HERE.parent / "rankn_join_v1/added" / ("rankn_join_" + name + ".hepta"))
        need(old["rankn_join_" + name] == original, "complete inherited join body: " + name)
    expected = derive.specialize(old)
    added = tuple(derive.ADDED)
    need(set(expected) == set(added) and not set(added).intersection(old),
         "complete distinct extension population")
    kernels = b"".join(expected[name] for name in added)
    need(capture(HERE / "kernels.hepta") == kernels, "literal HIA matches declared specialization")
    after = derive.replacement(old)
    need(capture(HERE / "rankn_join_tensor.hepta") == after, "literal public join wrapper")
    before = old["rankn_join_tensor"]
    need(parent.count(before) == 1 and list(functions(after)) == ["rankn_join_tensor"],
         "one exact public native entry replacement")
    source = parent.replace(before, after, 1) + kernels
    current = functions(source)
    need(set(current) == set(old) | set(added), "complete extended runtime")
    need([name for name in old if old[name] != current[name]] == ["rankn_join_tensor"],
         "every other complete parent function remains unchanged")
    need(source[:-len(kernels)].replace(after, before, 1) == parent, "complete parent byte inverse")
    need(expected[added[0]] == before.replace(b"fn rankn_join_tensor(",
         b"fn rankn_join_promoted_original_tensor(", 1), "entire same-dtype implementation preserved")
    for name, raw in {"rankn_join_tensor": after, **expected}.items():
        need(list(functions(raw)) == [name], "one complete emitted function: " + name)
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
        parameters = [p.split(b":", 1)[0] for sig in re.findall(
            rb"^block [A-Za-z_][A-Za-z0-9_]*\(([^\n]*)\)$", raw, re.M) for p in sig.split(b",") if p]
        need(len(assigned + parameters) == len(set(assigned + parameters)), "unique complete SSA: " + name)
        for call in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}', raw):
            need(call.decode() in current, "native callee exists: " + call.decode())
    for path, entry in captured.items():
        need(len(read(path, entry["sha256"])) == entry["bytes"], "all complete inputs unchanged")
    report = dict(schema="heptatorch.rankn-join-promotion.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(source), source_bytes=len(source),
        functions=len(current), parent_functions=len(old), parent_source_sha256=expected_parent_sha256,
        complete_parent_inverse=True, changed_parent_functions=["rankn_join_tensor"],
        unchanged_parent_functions=len(old) - 1, added_functions=list(added),
        same_dtype_original_body_retained=True, opcode=156, protocol_version=1,
        actions={"1": "cat", "2": "stack"}, input_dtypes=[0, 1, 2, 4, 5, 6],
        maximum_rank=64, maximum_inputs=65536, cpu_only=True, gradients_supported=False,
        mixed_dtype_promotion=True, intermediate_conversion_tensors=False,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        inputs=captured, parent_inputs={})
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=COMMON2019)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
