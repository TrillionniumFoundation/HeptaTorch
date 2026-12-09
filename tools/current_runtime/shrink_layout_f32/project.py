#!/usr/bin/env python3
"""Give F32 Shrink outputs PyTorch's canonical unary-result strides.

The original 978-function Shrink candidate and its evidence remain immutable.
Only its output-layout call changes; a private copy of the independently
validated Hard activation layout function is appended. Numerical and backward
word functions, dispatch selectors and graph operations are unchanged.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
PARENT = "3eaee2fc7653afa2b36b67a8cfd90c1b98d1324074dbadd8b05fc9966f9a4d54"
BASE972 = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
FUNCTIONS = 979
CHANGED = "native_f32_shrink"
ADDED = "native_shrink_output_layout"
OLD_CALL = b'  ready:u64 = call(sl,yl,xl) {"function":"native_clamp_empty_layout"}\n'
NEW_CALL = b'  ready:u64 = call(sl,yl,xl) {"function":"native_shrink_output_layout"}\n'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_file() and not path.is_symlink() and before.st_nlink == 1,
         "ordinary single-link source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after), "source changed while reading")
    need(expected is None or sha(raw) == expected, "source digest: " + str(path))
    return raw


def bodies(raw):
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    need(matches and raw[:matches[0].start()] == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n",
         "complete runtime envelope")
    result = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
        name = match[1].decode()
        need(name not in result and raw.find(b"\nend\n", match.start()) + 5 == end,
             "complete unique function: " + name)
        result[name] = raw[match.start():end]
    return result


def load_parent():
    path = RUNTIME / "shrink_activations_f32/project.py"
    spec = importlib.util.spec_from_file_location("shrink_layout_original", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(read(path), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def construct(parent):
    need(sha(parent) == PARENT and len(bodies(parent)) == 978, "complete original Shrink978 source")
    helper = read(HERE / "layout.hepta")
    original = read(RUNTIME / "hard_sigmoid_swish_layout_f32/layout.hepta")
    need(original.count(b"native_hard_activation_output_layout") == 1
         and helper == original.replace(b"native_hard_activation_output_layout", ADDED.encode(), 1),
         "layout helper differs only in its private function name")
    old = bodies(parent)
    need(old[CHANGED].count(OLD_CALL) == 1 and parent.count(old[CHANGED]) == 1,
         "one original Shrink output-layout site")
    replacement = old[CHANGED].replace(OLD_CALL, NEW_CALL, 1)
    candidate = parent.replace(old[CHANGED], replacement, 1) + helper
    new = bodies(candidate)
    need(len(new) == FUNCTIONS and set(new) - set(old) == {ADDED}
         and {name for name in old if old[name] != new[name]} == {CHANGED},
         "exactly one changed and one added function")
    inverse = candidate[:-len(helper)].replace(replacement, old[CHANGED], 1)
    need(inverse == parent, "complete byte-for-byte inverse to Shrink978")
    calls = {m[1].decode() for m in re.finditer(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}', helper)}
    need(calls <= set(new), "all private layout calls resolve in the complete image")
    proof = dict(schema="heptatorch.shrink-layout.source.v1", status="SOURCE_CHECKED_NATIVE_NOT_RUN",
        source_sha256=sha(candidate), predecessor_sha256=sha(parent), functions=FUNCTIONS,
        unchanged_predecessor_functions=977, changed_functions=[CHANGED], added_functions=[ADDED],
        whole_source_inverse_verified=True, numerical_word_functions_unchanged=True,
        backward_functions_unchanged=True, native_execution_performed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False,
        changed_body_sha256=sha(new[CHANGED]), added_body_sha256=sha(new[ADDED]),
        original_layout_sha256=sha(original), private_layout_sha256=sha(helper))
    return candidate, proof


def verify_inputs():
    need(__debug__ and not sys.flags.optimize, "enabled source assertions")
    contract = json.loads(read(HERE / "source-contract.json"))
    need(contract["predecessor_sha256"] == PARENT and contract["functions"] == FUNCTIONS,
         "fixed Shrink layout contract")
    result = {HERE / "source-contract.json": read(HERE / "source-contract.json")}
    for relative, digest in contract["inputs"].items():
        path = ROOT / relative
        need(path.resolve().is_relative_to(ROOT), "repository source input")
        result[path] = read(path, digest)
    for path, digest in load_parent().input_inventory().items():
        result[Path(path)] = read(path, digest)
    return result


def apply_extension(parent):
    before = verify_inputs()
    candidate, proof = construct(parent)
    contract = json.loads(before[HERE / "source-contract.json"])
    need(proof["source_sha256"] == contract["source_sha256"], "sealed complete successor source")
    need(all(read(path) == raw for path, raw in before.items()), "source inputs unchanged")
    return candidate


def project(parent972):
    need(sha(parent972) == BASE972, "fixed canonical972 source")
    return apply_extension(load_parent().apply_extension(parent972))


def verify(parent972, candidate):
    parent = load_parent().apply_extension(parent972)
    need(candidate == apply_extension(parent), "exact successor image source")
    _, proof = construct(parent)
    proof["original_shrink_source_proof"] = load_parent().verify(parent972, parent)
    proof["source_inputs"] = {str(p): sha(raw) for p, raw in verify_inputs().items()}
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    parent = read(args.parent_source, BASE972)
    candidate = project(parent)
    proof = verify(parent, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "native-f32-shrink-layout",
        "--prefix", "shrinklayout979", "--output", str(args.output / "source")], check=True)
    print(json.dumps({k: proof[k] for k in ("status", "source_sha256", "functions")}), flush=True)


if __name__ == "__main__":
    main()
