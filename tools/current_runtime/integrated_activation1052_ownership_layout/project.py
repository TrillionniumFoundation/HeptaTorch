#!/usr/bin/env python3
"""Preserve F32 Mul and fresh gradient-sum layouts with preflight storage."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
PARENT_DIRECTORY = "integrated_activation1052_ownership"
PARENT = "4e90277f79d542603318eaf54e72b8604b60ff724763d9c5388b4d268657ac8b"
PARENT_PROJECT = "b32b87fa9744cf40947a01eff93c3167dd14ce126a9b2dbc80ad838012722f38"
PARENT_CONTRACT = "49ecccdf5d32fbc974a5d5a98ca5b4e505e6a567d0297f80de4e3f5a0f6a8c98"
PARENT_BUILD = "5d27e4112216e8d4aa92f4223c058a08d23566208550da2899b8b162cc87b47c"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LOCAL = ("project.py", "source_controls.py", "seal.py", "build_pair.py",
         "build-driver-derivation.json", "changes.json", "mul.hepta", "reserve.hepta")
CHANGED = {"to_original_incoming_describe", "tanhshrink_previous_incoming_merge_edge",
           "incoming_mark_preserve_targets", "incoming_can_accumulate"}
ALIAS = "layout_previous_incoming_mark_preserve_targets"
ADDED = (ALIAS, "native_incoming_mark_merge_preserve_targets",
         "native_f32_mul_same_shape_operand", "native_f32_mul_same_shape_layout")
BUILD_REPLACEMENTS = (
    ("integrated_ownership1052_cold_projection", "integrated_ownership_layout1056_cold_projection"),
    ("integrated_ownership1052_original_build_admission", "integrated_ownership_layout1056_original_build_admission"),
    ("heptatorch.integrated-activation1052-ownership.two-cold.v1",
     "heptatorch.integrated-activation1052-ownership-layout.two-cold.v1"),
    ("\"--output\",args.output/\"source-controls.json\"],1800)",
     "\"--output\",args.output/\"source-controls.json\"],7200)"),
)
_MODULE = None


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("integrated ownership layout source: " + message)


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
    path = RUNTIME / PARENT_DIRECTORY / "project.py"
    raw = read(path, PARENT_PROJECT)
    read(path.with_name("source-contract.json"), PARENT_CONTRACT)
    if _MODULE is None:
        spec = importlib.util.spec_from_file_location("layout_fixed_ownership1052_parent", path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = value
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
        _MODULE = value
    return _MODULE


def bodies(raw):
    return parent_module().bodies(raw)


def functions(raw):
    return bodies(raw)


def function_count():
    return 1056


def once(raw, before, after):
    need(before and before != after and raw.count(before) == 1, "one complete declared layout splice")
    return raw.replace(before, after, 1)


def rename(raw, old, new):
    before = ("fn " + old + "(").encode()
    need(raw.startswith(before), "complete declared function for renaming")
    return once(raw, before, ("fn " + new + "(").encode())


def splices():
    record = json.loads(read(HERE / "changes.json"))
    need(record["schema"] == "heptatorch.ownership-layout.complete-splices.v1"
         and [row["function"] for row in record["splices"]] ==
         ["to_original_incoming_describe", "tanhshrink_previous_incoming_merge_edge",
          "incoming_can_accumulate"],
         "exact three native routes")
    return [(row["function"], row["before"].encode(), row["after"].encode())
            for row in record["splices"]]


def helpers():
    result = {}
    for filename, names in (
        ("mul.hepta", {"native_f32_mul_same_shape_operand", "native_f32_mul_same_shape_layout"}),
        ("reserve.hepta", {"incoming_mark_preserve_targets", "native_incoming_mark_merge_preserve_targets"}),
    ):
        raw = read(HERE / filename)
        normalized = raw.replace(b"\n\nfn ", b"\nfn ")
        parsed = bodies(ENVELOPE + normalized)
        need(set(parsed) == names and not result.keys() & parsed.keys()
             and b"".join(parsed.values()) == normalized,
             "complete helper functions and no extra payload: " + filename)
        result.update(parsed)
    return result


def validate_layout_derivation(parent, helper):
    original = parent["native_parameterized_elu_incoming_layout"]
    need(sha(original) == "e8c4a0cf223b2d99165a5e734bc9a47fc96ff1f1746a154358e10ded4bc7c88e",
         "complete original two-operand layout body")
    derived = rename(original, "native_parameterized_elu_incoming_layout",
                     "native_f32_mul_same_shape_layout")
    signature = b"(s:mutbuf,parent:u64,destination:u64)"
    replacement = b"(s:mutbuf,parent:u64,destination:u64,saved:u64)"
    need(derived.count(signature) == 2, "function and entry arguments")
    derived = derived.replace(signature, replacement)
    saved = (b'  saved_offset:u64 = const() {"value":48}\n'
             b'  saved_at:u64 = int.add.wrap(p,saved_offset)\n'
             b'  saved:u64 = call(s,saved_at) {"function":"getw"}\n')
    need(derived.count(saved) == 1, "one explicit old saved-operand load")
    derived = derived.replace(saved, b"", 1)
    need(derived == helper["native_f32_mul_same_shape_layout"],
         "entire original grad-first layout body retained with explicit opposite operand")


def calls(raw):
    return set(value.decode() for value in re.findall(rb'"function"\s*:\s*"([^"]+)"', raw))


def construct(parent):
    need(sha(parent) == PARENT, "entire frozen ownership1052 parent")
    old = bodies(parent)
    need(len(old) == 1052 and ENVELOPE + b"".join(old.values()) == parent,
         "complete ordered parent census and envelope")
    additions = helpers()
    validate_layout_derivation(old, additions)
    rows = dict(old)
    for name, before, after in splices():
        rows[name] = once(rows[name], before, after)
        need(once(rows[name], after, before) == old[name], "complete changed-body byte inverse")
    rows["incoming_mark_preserve_targets"] = additions["incoming_mark_preserve_targets"]
    rows[ALIAS] = rename(old["incoming_mark_preserve_targets"], "incoming_mark_preserve_targets", ALIAS)
    for name in ADDED[1:]:
        need(name not in old, "new helper does not replace a parent body")
        rows[name] = additions[name]
    candidate = ENVELOPE + b"".join(rows.values())
    actual = bodies(candidate)
    need(list(actual) == list(old) + list(ADDED) and len(actual) == function_count()
         and {name for name in old if actual[name] != old[name]} == CHANGED,
         "exact four changed bodies and four additions; all other parent bodies unchanged")
    need(calls(candidate) - actual.keys() == calls(parent) - old.keys(),
         "unchanged external call domain")
    return candidate


def recover_parent(candidate):
    rows = bodies(candidate)
    need(len(rows) == function_count() and ENVELOPE + b"".join(rows.values()) == candidate,
         "complete candidate census and envelope")
    additions = helpers()
    need(rows["incoming_mark_preserve_targets"] == additions["incoming_mark_preserve_targets"],
         "entire preflight wrapper")
    original_marker = rename(rows.pop(ALIAS), ALIAS, "incoming_mark_preserve_targets")
    for name in ADDED[1:]:
        need(rows.pop(name) == additions[name], "complete declared helper: " + name)
    rows["incoming_mark_preserve_targets"] = original_marker
    for name, before, after in reversed(splices()):
        rows[name] = once(rows[name], after, before)
    parent = ENVELOPE + b"".join(rows.values())
    need(sha(parent) == PARENT and construct(parent) == candidate,
         "entire frozen parent and reconstructed candidate")
    return parent


def contract():
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "fixed unoptimized CPython3.12 source driver")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.integrated-activation1052-ownership-layout.source-contract.v1"
         and value["parent_source_sha256"] == PARENT and value["parent_functions"] == 1052
         and value["functions"] == function_count() and value["changed_functions"] == sorted(CHANGED)
         and value["added_functions"] == list(ADDED) and set(value["local_inputs"]) == set(LOCAL)
         and value["parent_project_sha256"] == PARENT_PROJECT
         and value["parent_contract_sha256"] == PARENT_CONTRACT,
         "complete fixed layout contract")
    return value


def source_sha256():
    return contract()["source_sha256"]


def verify_build_driver(watched):
    path = RUNTIME / PARENT_DIRECTORY / "build_pair.py"
    original = read(path, PARENT_BUILD)
    watched[path] = original
    derived = watched[HERE / "build_pair.py"]
    record = json.loads(watched[HERE / "build-driver-derivation.json"])
    expected = original
    for before, after in BUILD_REPLACEMENTS:
        expected = once(expected, before.encode(), after.encode())
    need(expected == derived and record["original_sha256"] == sha(original)
         and record["derived_sha256"] == sha(derived)
         and record["replacements"] == [dict(before=x, after=y) for x, y in BUILD_REPLACEMENTS],
         "entire original two-cold driver preserved except three identity labels and the source-control time budget")
    for before, after in reversed(BUILD_REPLACEMENTS):
        derived = once(derived, after.encode(), before.encode())
    need(derived == original, "entire original two-cold driver inverse")


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one actual repository")
    watched = dict(parent_module().verify_inputs())
    for name, digest in (("project.py", PARENT_PROJECT), ("source-contract.json", PARENT_CONTRACT)):
        path = RUNTIME / PARENT_DIRECTORY / name
        watched[path] = read(path, digest)
    for name, digest in contract()["local_inputs"].items():
        path = HERE / name
        watched[path] = read(path, digest)
    watched[HERE / "source-contract.json"] = read(HERE / "source-contract.json")
    verify_build_driver(watched)
    return watched


def apply_extension(parent):
    candidate = construct(parent)
    need(sha(candidate) == source_sha256(), "entire sealed layout candidate")
    return candidate


def verify_parent(parent, candidate):
    need(construct(parent) == candidate and recover_parent(candidate) == parent,
         "complete forward construction and inverse")
    need(sha(candidate) == source_sha256(), "complete sealed candidate identity")
    old, actual = bodies(parent), bodies(candidate)
    return dict(schema="heptatorch.integrated-activation1052-ownership-layout.source-proof.v1",
        status="PASS_SOURCE_ONLY", source_sha256=sha(candidate), functions=len(actual),
        parent_source_sha256=PARENT, parent_functions=len(old), changed_functions=sorted(CHANGED),
        added_functions=list(ADDED), original_functions_unchanged=len(old)-len(CHANGED),
        changed_body_sha256={name:dict(parent=sha(old[name]),candidate=sha(actual[name]))
                             for name in sorted(CHANGED)},
        complete_parent_byte_inverse=True, complete_original_function_order_preserved=True,
        marker_parent_body_preserved=True, logical_gradient_workspace_remains_contiguous=True,
        native_preflight_reserves_existing_preserve_buffers=True,
        consumed_source_cache_holds_counted_without_ignoring_external_refs=True,
        numerical_kernel_bodies_unchanged=True, version_bump_implementation_unchanged=True,
        numerical_qualification_transferred=False, native_execution_performed=False,
        full_pytorch_rewrite_complete=False)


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
        need(bind(path, sha(raw)) == raw, "complete bound layout source input")
    parent = recover_parent(candidate)
    original, proof = parent_module().verify_source(parent, bind)
    need(proof["whole_actual_to_original800_source_chain_verified"], "entire original800 ancestry")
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
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "integrated-ownership-layout1056",
        "--prefix", "ownership_layout1056", "--output", str(args.output / "source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "all projection inputs unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate),
                          functions=len(bodies(candidate)))), flush=True)


if __name__ == "__main__":
    main()

