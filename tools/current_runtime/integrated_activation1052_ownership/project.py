#!/usr/bin/env python3
"""Release the consumed Tanhshrink incoming value before its final edge merge."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
PARENT = "6abb11134d21eb8ebb688c8920d2daeda0df9259678d63b5acb8482e6c8c50bf"
PARENT_PROJECT = "80f16272ee0e102b85104f637447f715e744647fa68dec3930f5785d9ad0c3aa"
PARENT_CONTRACT = "1cabec0300948c3b5cb91b2dd8b9e1349612a7179a8ec8707511e27caa9b23ec"
PARENT_BUILD = "74fbb86002a6bc6bfd1d7182d57b97d305cb193ab374236411fefc217a1d0b7f"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LOCAL = ("project.py", "source_controls.py", "seal.py", "build_pair.py", "build-driver-derivation.json")
CHANGED = {"incoming_merge_edge"}
BEFORE = b"  branch v8 b1(v0) b2(v0,v2,v4,v5)\n"
AFTER = b"""  branch v8 b1(v0) ownership_release(v0,v1,v2,v4,v5)
block ownership_release(ors:mutbuf,orp:u64,ort:u64,orw:u64,ord:u64)
  ownership_released:u64 = call(ors,orp) {"function":"incoming_drop_value"}
  ownership_zero:u64 = const() {"value":0}
  ownership_failed:bool = compare.eq(ownership_released,ownership_zero)
  branch ownership_failed b1(ors) b2(ors,ort,orw,ord)
"""
_MODULE = None


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("integrated ownership source: " + message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "complete canonical single-link input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                            row.st_mtime_ns, row.st_ctime_ns)
    need(identity(before) == identity(after), "stable complete input")
    need(expected is None or sha(raw) == expected, "entire input identity: " + str(path))
    return raw


def parent_module():
    global _MODULE
    path = RUNTIME / "integrated_activation1052/project.py"
    raw = read(path, PARENT_PROJECT)
    read(path.with_name("source-contract.json"), PARENT_CONTRACT)
    if _MODULE is None:
        spec = importlib.util.spec_from_file_location("ownership_fixed1052_parent", path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = value
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
        _MODULE = value
    return _MODULE


def bodies(raw):
    return parent_module().bodies(raw)


def function_count():
    return 1052


def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "one complete declared ownership splice")
    return raw.replace(before, after, 1)


def construct(parent):
    need(sha(parent) == PARENT, "entire frozen combined1052 parent")
    old = bodies(parent)
    rows = dict(old)
    need(len(rows) == function_count() and ENVELOPE + b"".join(rows.values()) == parent,
         "complete parent function census and envelope")
    original = rows["incoming_merge_edge"]
    need(original.startswith(b"fn incoming_merge_edge(")
         and original.count(b"branch selected_secondary b0(") == 1,
         "existing graph73 second-edge gate")
    rows["incoming_merge_edge"] = once(original, BEFORE, AFTER)
    candidate = ENVELOPE + b"".join(rows.values())
    actual = bodies(candidate)
    need(list(actual) == list(old) and len(actual) == function_count()
         and {name for name in actual if actual[name] != old[name]} == CHANGED,
         "one complete function changed; every other parent body and order unchanged")
    need(once(actual["incoming_merge_edge"], AFTER, BEFORE) == original,
         "entire changed function inverse")
    need(parent_module().module("logsigmoid").calls(candidate) - actual.keys()
         == parent_module().module("logsigmoid").calls(parent) - old.keys(),
         "unchanged external call domain")
    return candidate


def recover_parent(candidate):
    rows = bodies(candidate)
    need(len(rows) == function_count() and ENVELOPE + b"".join(rows.values()) == candidate,
         "complete candidate function census and envelope")
    rows["incoming_merge_edge"] = once(rows["incoming_merge_edge"], AFTER, BEFORE)
    parent = ENVELOPE + b"".join(rows.values())
    need(sha(parent) == PARENT and construct(parent) == candidate,
         "entire frozen parent and reconstructed candidate")
    return parent


def contract():
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "fixed unoptimized CPython3.12 source driver")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.integrated-activation1052-ownership.source-contract.v1"
         and value["parent_source_sha256"] == PARENT and value["parent_functions"] == 1052
         and value["functions"] == function_count() and value["changed_functions"] == sorted(CHANGED)
         and value["added_functions"] == [] and set(value["local_inputs"]) == set(LOCAL)
         and value["parent_project_sha256"] == PARENT_PROJECT
         and value["parent_contract_sha256"] == PARENT_CONTRACT,
         "complete fixed ownership contract")
    return value


def verify_build_driver(watched):
    original_path = RUNTIME / "integrated_activation1052/build_pair.py"
    original = read(original_path, PARENT_BUILD)
    watched[original_path] = original
    derived = watched[HERE / "build_pair.py"]
    record = json.loads(watched[HERE / "build-driver-derivation.json"])
    replacements = [
        ("integrated_activation1052_cold_projection", "integrated_ownership1052_cold_projection"),
        ("integrated_activation1052_original_build_admission",
         "integrated_ownership1052_original_build_admission"),
        ("heptatorch.integrated-activation1052.two-cold.v1",
         "heptatorch.integrated-activation1052-ownership.two-cold.v1"),
    ]
    expected = original
    for before, after in replacements:
        expected = once(expected, before.encode(), after.encode())
    need(expected == derived and record["original_sha256"] == sha(original)
         and record["derived_sha256"] == sha(derived)
         and record["replacements"] == [dict(before=x, after=y) for x, y in replacements],
         "complete original two-cold driver preserved except three identity labels")
    for before, after in reversed(replacements):
        derived = once(derived, after.encode(), before.encode())
    need(derived == original, "entire original two-cold driver inverse")


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one actual repository")
    parent = parent_module()
    watched = dict(parent.verify_inputs())
    for name, digest in (("project.py", PARENT_PROJECT), ("source-contract.json", PARENT_CONTRACT)):
        path = RUNTIME / "integrated_activation1052" / name
        watched[path] = read(path, digest)
    for name, digest in contract()["local_inputs"].items():
        path = HERE / name
        watched[path] = read(path, digest)
    watched[HERE / "source-contract.json"] = read(HERE / "source-contract.json")
    verify_build_driver(watched)
    return watched


def apply_extension(parent):
    candidate = construct(parent)
    need(sha(candidate) == contract()["source_sha256"], "entire sealed ownership candidate")
    return candidate


def verify_parent(parent, candidate):
    need(construct(parent) == candidate and recover_parent(candidate) == parent,
         "complete forward construction and inverse")
    need(sha(candidate) == contract()["source_sha256"], "complete sealed candidate identity")
    old, actual = bodies(parent), bodies(candidate)
    return dict(schema="heptatorch.integrated-activation1052-ownership.source-proof.v1",
        status="PASS_SOURCE_ONLY", source_sha256=sha(candidate), functions=len(actual),
        parent_source_sha256=PARENT, parent_functions=len(old), changed_functions=sorted(CHANGED),
        added_functions=[], original_functions_unchanged=len(old)-1,
        changed_parent_function_sha256=sha(old["incoming_merge_edge"]),
        changed_candidate_function_sha256=sha(actual["incoming_merge_edge"]),
        complete_parent_byte_inverse=True, complete_original_function_order_preserved=True,
        lifetime_change="drop consumed incoming value after edge1 describe and before edge1 merge",
        incoming_cache_and_workspaces_preserved=True, numerical_kernel_bodies_unchanged=True,
        version_bump_implementation_unchanged=True, numerical_qualification_transferred=False,
        native_execution_performed=False, full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858) == FIXED858, "complete fixed858")
    return apply_extension(parent_module().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    ancestry = parent_module().verify_complete(fixed858, parent)
    need(ancestry["complete_source_inverse_chain_verified"], "full frozen parent source ancestry")
    result = verify_parent(parent, candidate)
    result.update(parent_source_proof=ancestry, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "complete bound ownership source input")
    parent = recover_parent(candidate)
    original, proof = parent_module().verify_source(parent, bind)
    need(proof["whole_actual_to_original800_source_chain_verified"],
         "entire original800 ancestry")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all source inputs unchanged")
    result = verify_parent(parent, candidate)
    result.update(parent_source_proof=proof, whole_actual_to_original800_source_chain_verified=True,
                  canonical800_source_sha256=sha(original))
    return original, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    watched = verify_inputs()
    parent = read(args.parent_source.resolve(strict=True), PARENT)
    fixed = read(args.fixed858_source.resolve(strict=True), FIXED858)
    candidate = apply_extension(parent)
    proof = verify_complete(fixed, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "integrated-ownership1052",
        "--prefix", "ownership1052", "--output", str(args.output / "source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "all projection inputs unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate),
                          functions=len(bodies(candidate)))), flush=True)


if __name__ == "__main__":
    main()
