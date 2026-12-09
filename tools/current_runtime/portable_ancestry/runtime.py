#!/usr/bin/env python3
"""Recover canonical800 from the exact972 source without historical build paths.

Only immutable repository source is read. Six literal reverse transformations
recover the complete933 aggregate; the original972 projector verifies that
aggregate and its entire393-file closure. The frozen original source-transition
reader then checks every933/800 function, order, delta and whole-file inverse.
No native build profile is invented, copied or admitted by this source proof.
"""
import argparse
import ast
from contextlib import contextmanager
import hashlib
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import stat
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNTIME = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
SOURCE = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
REPAIRED933 = "54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
PINS = {
    "tools/current_runtime/canonical972_integration/project.py":
        "b036dbdc143d4cbd0fed69f48a0564dbf0d5e0618fae19acd74166ec9b2e25d6",
    "tools/current_runtime/canonical972_integration/source-contract.json":
        "c14c3877d2418a1baccd4cb5101ad7253cc419c6fc0caa317777088beebc403f",
    "tools/current_runtime/canonical933_admission/transition.py":
        "db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391",
    "tools/current_runtime/source/runtime.hepta": CANONICAL,
    "tools/current_runtime/f64_sqrt/cases.py":
        "b462a958d71dd039ff30a9b5365c85a88238c1c6b2662524000c97cc9bca6c56",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("portable source ancestry: " + message)


def identity(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns)


class Inputs:
    def __init__(self, bind):
        self.bind = bind
        self.values = {}
        self.records = {}

    def read(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.is_relative_to(ROOT)
             and path.resolve(strict=True) == path, "physical in-repository source required")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "ordinary source input required")
        physical = path.read_bytes()
        raw = self.bind(path, expected)
        after = path.lstat()
        need(raw == physical and identity(before) == identity(after), "complete stable physical source bytes")
        need(expected is None or sha(raw) == expected, "input SHA256 changed: " + str(path))
        if path in self.values:
            need(raw == self.values[path], "source changed since its original read")
        self.values[path] = raw
        self.records[path.relative_to(ROOT).as_posix()] = dict(
            sha256=sha(raw), bytes=len(raw), mode=stat.S_IMODE(after.st_mode))
        return raw

    def recheck(self):
        for path, raw in list(self.values.items()):
            need(self.read(path, sha(raw)) == raw, "all source inputs must remain unchanged")


def module(path, digest, inputs, role):
    raw = inputs.read(path, digest)
    spec = importlib.util.spec_from_file_location("portable_ancestry_" + role, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


@contextmanager
def source_imports(inputs):
    """Load original repository modules from pinned source, never cached code.

Some frozen projectors use exec_module internally. A normal SourceFileLoader
may read bytecode that is not part of the source inventory, even with -B. This
scoped loader compiles the exact bound source instead, leaving the original
projector bytes and all their verification predicates unchanged.
"""
    original = importlib.util.spec_from_file_location

    class BoundSourceLoader(importlib.machinery.SourceFileLoader):
        def get_code(self, fullname):
            path = Path(self.path)
            need(path in inputs.values, "imported module must belong to the fixed source inventory")
            raw = inputs.read(path, sha(inputs.values[path]))
            return compile(raw, str(path), "exec", dont_inherit=True, optimize=0)

    def source_spec(name, location=None, *args, **kwargs):
        need(location is not None and "loader" not in kwargs,
             "original file import with an explicit repository source path")
        path = Path(location)
        need(path in inputs.values, "no imported module outside the fixed repository source inventory")
        kwargs["loader"] = BoundSourceLoader(name, str(path))
        return original(name, location, *args, **kwargs)

    importlib.util.spec_from_file_location = source_spec
    try:
        yield
    finally:
        importlib.util.spec_from_file_location = original


def once(raw, before, after, label):
    need(before and raw.count(before) == 1, "one complete inverse anchor: " + label)
    return raw.replace(before, after, 1)


def strip(raw, suffix, label):
    need(suffix and raw.endswith(suffix), "complete extension suffix: " + label)
    return raw[:-len(suffix)]


def reverse972(actual, integration, contract, inputs):
    """Reverse the actual supplied bytes; each intermediate has a frozen SHA."""
    rows = []
    current = actual
    stages = contract["stages"]

    def stage(name, transformed):
        nonlocal current
        expected = stages[name]
        need(sha(transformed) == expected["sha256"] and len(transformed) == expected["bytes"]
             and len(integration.bodies(transformed)) == expected["functions"],
             "complete exact reverse stage: " + name)
        rows.append(dict(stage=name, before_sha256=sha(current), restored_sha256=sha(transformed),
                         functions=expected["functions"], bytes=len(transformed)))
        current = transformed

    def original(key):
        path = RUNTIME / integration.PROJECTORS[key] / "project.py"
        return module(path, integration.PROJECT_SHA[key], inputs, key)

    exha = original("exha")
    suffix = b"".join(inputs.read(exha.HERE / name) for name in sorted(exha.KERNEL_FILES))
    rne_tensor = inputs.read(RUNTIME / "f64_sqrt/sqrt_tensor.hepta")
    actual_tensor = integration.bodies(current)["native_f64_sqrt"]
    need(actual_tensor == once(rne_tensor, b'{"function":"native_f64_sqrt_word"}',
                              b'{"function":"exha_amd_f64_sqrt_word"}', "EXHA call"),
         "the entire original RNE tensor body has exactly the reviewed EXHA call")
    stage("sqrt_rne941", once(strip(current, suffix, "EXHA31"),
                             actual_tensor, rne_tensor, "RNE tensor restoration"))

    suffix = b"".join(inputs.read(RUNTIME / "f64_sqrt" / name)
                      for name in ("unary.hepta", "sqrt_tensor.hepta", "sqrt_word.hepta"))
    wrapped = integration.bodies(current)["f64_sqrt_previous_unary"]
    prior_unary = once(wrapped, b"fn f64_sqrt_previous_unary(", b"fn unary(", "RNE unary alias")
    stage("pool938", once(strip(current, suffix, "RNE3"), wrapped, prior_unary, "original unary"))

    pool = original("pool")
    body = integration.bodies(current)["pool2d"]
    restored = once(body, pool.NEW_ROUTE, pool.OLD_ROUTE, "no-grad pool route")
    need(sha(restored) == pool.POOL_BODY, "complete original pooling body")
    stage("saved938", once(current, body, restored, "pool2d body"))

    for key, name in (("empty_saved", "empty_f32_938"), ("empty_f32", "threshold938")):
        implementation = original(key)
        body = integration.bodies(current)[implementation.TARGET]
        restored = body
        for before, after in reversed(implementation.REPLACEMENTS):
            restored = once(restored, after, before, key + " predicate")
        stage(name, once(current, body, restored, key + " whole body"))

    threshold = original("threshold")
    suffix = b"".join(inputs.read(threshold.HERE / name) for name in threshold.KERNELS)
    restored = strip(current, suffix, "Threshold5")
    command_before = b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_leaky_unary"}\n'
    command_after = b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_threshold_unary"}\n'
    restored = once(restored, command_after, command_before, "Threshold command selector")
    restored = once(restored, b"fn parameterized_threshold_previous_apply_node(",
                    b"fn partial_apply_node(", "Threshold partial-apply alias")
    # The hooks are obtained from the exact frozen producer's literal data.
    # Its complete construct() implementation is exercised again below by the
    # original integration verifier, which must reconstruct every actual byte.
    tree = ast.parse(inputs.read(threshold.HERE / "project.py"))
    construct = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "construct"]
    need(len(construct) == 1, "one frozen Threshold construct function")
    hooks = [node.value for node in construct[0].body if isinstance(node, ast.Assign)
             and any(isinstance(target, ast.Name) and target.id == "hooks" for target in node.targets)]
    need(len(hooks) == 1, "one original literal Threshold hook inventory")
    hooks = ast.literal_eval(hooks[0])
    need([row[0] for row in hooks] == ["record_body", "gradient_direct", "to_original_incoming_describe"],
         "every original Threshold graph hook")
    for name, anchor, operation, ending in hooks:
        addition = (
            '  threshold_graph:u64 = const() {"value":63}\n'
            f'  threshold_selected:bool = compare.eq({operation},threshold_graph)\n'
            '  threshold_or_previous:bool = bool.or(binary64_leaky_or_previous,threshold_selected)\n'
        ).encode() + ending
        body = integration.bodies(restored)[name]
        restored = once(restored, body, once(body, addition, anchor, name + " hook"), name + " whole body")
    stage("repaired933", restored)
    need(sha(current) == REPAIRED933 and len(rows) == 6, "complete exact972-to933 inverse")
    return current, rows


def source_contract933(canonical, repaired, transition):
    """Describe source bytes only; no historical native profile is synthesized."""
    old, new = transition.bodies(canonical, 800), transition.bodies(repaired, 933)
    need(set(old) <= set(new) and sha(canonical) == CANONICAL and sha(repaired) == REPAIRED933,
         "both complete immutable source endpoints")
    changed = {name for name in old if old[name] != new[name]}
    added = set(new) - set(old)
    shared = set(old) - changed
    need(len(added) == 133, "all133 source additions above canonical800")
    delta = HEADER + b"".join(new[name] for name in new if name in changed | added)
    contract = dict(schema="heptatorch.canonical-current-complete-source-transition.v1",
        canonical_source_sha256=CANONICAL, source_sha256=REPAIRED933,
        canonical_functions=800, functions=933, canonical_bytes=len(canonical), source_bytes=len(repaired),
        canonical_order=list(old), candidate_order=list(new), unchanged_functions=len(shared),
        shared_body_sha256={name: sha(old[name]) for name in sorted(shared)},
        changed={name: dict(before_sha256=sha(old[name]), before_bytes=len(old[name]),
                           after_sha256=sha(new[name]), after_bytes=len(new[name])) for name in sorted(changed)},
        added={name: dict(sha256=sha(new[name]), bytes=len(new[name])) for name in sorted(added)},
        delta_sha256=sha(delta), delta_functions=len(changed | added),
        source_lineage_only=True, numerical_qualification_transferred=False,
        native_execution_performed=False, full_pytorch_rewrite_complete=False,
        source_contract_origin="reconstructed from the two independently fixed complete source byte strings",
        historical_build_profile_supplied=False)
    return contract, delta


def verify(actual972, bind):
    """Return (canonical800 bytes, source-only proof) through a physical binder."""
    need(not sys.flags.optimize and __debug__, "source assertions must remain enabled")
    need(isinstance(actual972, bytes) and sha(actual972) == SOURCE, "exact complete972 source required")
    inputs = Inputs(bind)
    inputs.read(Path(__file__).resolve())
    for relative, digest in PINS.items():
        inputs.read(ROOT / relative, digest)
    contract = json.loads(inputs.read(RUNTIME / "canonical972_integration/source-contract.json"))
    need(contract["source_sha256"] == SOURCE and contract["candidate_functions"] == 972
         and contract["ancestor933_sha256"] == REPAIRED933 and len(contract["source_inputs"]) == 393,
         "the original complete972 source contract")
    for relative, digest in contract["source_inputs"].items():
        path = Path(relative)
        need(not path.is_absolute() and str(path) == relative and ".." not in path.parts,
             "repository-relative frozen source inventory")
        inputs.read(ROOT / path, digest)
    with source_imports(inputs):
        integration = module(RUNTIME / "canonical972_integration/project.py",
                             PINS["tools/current_runtime/canonical972_integration/project.py"], inputs, "original972")
        repaired, reverse = reverse972(actual972, integration, contract, inputs)
        original_proof = integration.verify_from933(repaired, actual972)
        need(original_proof["complete_source_inverse_chain_verified"]
             and original_proof["source_sha256"] == SOURCE and original_proof["functions"] == 972
             and original_proof["ancestor933_sha256"] == REPAIRED933,
             "unchanged original972 producer independently verifies every reverse stage")
        transition = module(RUNTIME / "canonical933_admission/transition.py",
                            PINS["tools/current_runtime/canonical933_admission/transition.py"], inputs, "original800inverse")
        canonical = inputs.read(RUNTIME / "source/runtime.hepta", CANONICAL)
        source_contract, delta = source_contract933(canonical, repaired, transition)
        recovered, old_proof = transition.restore(repaired, canonical, delta, source_contract)
        need(recovered == canonical and old_proof["whole_source_inverse_exact"]
             and old_proof["whole_round_trip_exact"] and old_proof["all_definitions_and_order_accounted_for"],
             "every933/800 source byte, function, classification and order verified by the unchanged original reader")
    inputs.recheck()
    proof = dict(schema="heptatorch.portable972-source-ancestry.v1", status="PASS_SOURCE_ANCESTRY_ONLY",
        actual_source_sha256=SOURCE, actual_functions=972, ancestor933_source_sha256=REPAIRED933,
        canonical800_source_sha256=CANONICAL, canonical_functions=800,
        actual972_reverse_chain=reverse, actual972_component_inverse=original_proof,
        recovered933_to800_inverse=old_proof,
        source_contract_933_to800=source_contract,
        source_contract_reconstructed_from_fixed_source_only=True,
        historical_source_proof_subject="recovered exact933 source and repository canonical800 source bytes only",
        whole_actual972_to_original800_source_chain_verified=True,
        historical_build_profile_read=False, historical_native_result_read=False,
        imported_repository_modules_compiled_from_bound_source=True, repository_bytecode_cache_read=False,
        external_paths_read=False, all_inputs_unchanged=True, source_inputs=inputs.records,
        historical_native_PASS_transferred=False, numerical_qualification_transferred=False,
        native_execution_performed=False, compiler_executed=False, Torch_executed=False,
        original_all35_numerically_qualified=False, full_pytorch_rewrite_complete=False)
    return recovered, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source972", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.source972.read_bytes()
    canonical, proof = verify(raw, lambda path, expected=None: path.read_bytes())
    need(args.source972.read_bytes() == raw, "supplied source changed during verification")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=proof["status"], actual_source_sha256=SOURCE,
        canonical800_source_sha256=sha(canonical), repository_source_inputs=len(proof["source_inputs"]),
        external_paths_read=False, numerical_qualification_transferred=False), sort_keys=True))


if __name__ == "__main__":
    main()
