#!/usr/bin/env python3
"""Admit exact low-rank F16/BF16 direct-leaf AD and its complete source inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd"
PARENT_BYTES = 9197173
PREFIX = "halfleafad_"
OWN = ("compose.py", "emit.py", "build.py", "freeze.py", "build-derivation.json",
       "kernels.hepta", "emission.json", "source-lock.json")
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
COMMON_IDENTITY = dict(bytes=17145, sha256="f0f665a343d022cfdd7ce4d5a7ad3f21fea991da62126979fbd0addbb6444194")
STRICT_PARSER = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
STRICT_PARSER_IDENTITY = dict(bytes=18770, sha256="6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}')
UNCHANGED_CORE = ("command", "command_argument", "record", "record_body",
                  "view_previous_record", "mixed_original_record", "history_original_record",
                  "binary_saved_bind", "binary_saved_audit", "f64ad_backward",
                  "f64ad_seed", "f64ad_empty_like", "f64ad_assign",
                  "f64ad_vjp_word", "release_backward_saved", "graph_node_release",
                  "graph_collect_since", "half_mul_tensor", "opt_in_f64_unary",
                  "rankn_inplace_not_command")
READONLY_ROOTS = ("halfleafad_geometry", "halfleafad_leaf_valid",
                  "halfleafad_audit_node")

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "stable entire physical source: " + str(path))
    need(expected is None or identity(raw) == expected, "whole fixed source identity: " + str(path))
    return raw

def module(path, name):
    before = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == before, "entire imported module unchanged")
    return result

def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(result) == len(rows) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique native function census")
    return result

def closure(bodies, roots, allowed_externals):
    pending, result, external = list(roots), {}, set()
    while pending:
        name = pending.pop()
        if name in result:
            continue
        if name not in bodies:
            need(name in allowed_externals, "explicit inherited external native dependency: " + name)
            external.add(name)
            continue
        body = bodies[name]
        result[name] = identity(body)
        pending.extend(m[1].decode() for m in CALL.finditer(body))
    return dict(sorted(result.items())), sorted(external)

def source_paths(repository=None):
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    lock = json.loads(read(HERE / "source-lock.json"))
    return tuple(sorted({HERE / n for n in OWN} | {root / p for p in lock["producer_files"]}))

def inverse(source, lock):
    bodies = functions(source)
    suffix = b"".join(bodies[n] for n in lock["added_functions"])
    need(suffix and source.endswith(suffix), "entire ordered private/retained-alias suffix")
    restored = source[:-len(suffix)]
    for name in reversed(lock["changed_functions"]):
        alias = PREFIX + "previous_" + name
        need(alias in bodies, "complete original fallback alias exists")
        original = bodies[alias].replace(("fn " + alias + "(").encode(),
                                         ("fn " + name + "(").encode(), 1)
        need(identity(original) == lock["original_bodies"][name],
             "entire declaration-only original alias: " + name)
        need(restored.count(bodies[name]) == 1, "unique complete replacement: " + name)
        restored = restored.replace(bodies[name], original, 1)
    need(identity(restored) == dict(bytes=PARENT_BYTES, sha256=PARENT)
         and identity(restored) == lock["parent_source"],
         "entire fixed actual2805 parent including every separator")
    return restored

def audit_error_closure(before, after, allow):
    """Keep the legacy audit's exact error writer separate from strict readers."""
    root = PREFIX + "audit_admit"
    pins, external = closure(after, [root], set())
    need(not external, "every legacy audit dependency is present")
    fixed = {
        "terror": dict(bytes=419, sha256="ca2fb5ca86e859a3557392147009ee27974dbb7232ffa77ab448759f205e8837"),
        "putw": dict(bytes=796, sha256="ad1771458252263f6f203cbf0780f949bba9288de5f367b088b908d6b851ba19"),
    }
    for name, pin in fixed.items():
        need(after[name] == before[name] and identity(after[name]) == pin,
             "entire unchanged original error writer: " + name)
    callers = set()
    for name in pins:
        body = after[name]
        calls = {m[1].decode() for m in CALL.finditer(body)}
        if "putw" in calls:
            callers.add(name)
        if name in before:
            need(body == before[name], "every legacy audit dependency unchanged")
        if name == "putw":
            continue
        typed = {v.decode() for v in re.findall(
            rb"^\s+[A-Za-z_0-9]+:[A-Za-z_0-9]+ = ([A-Za-z_.0-9]+)\(", body, re.M)}
        complete = {v.decode() for v in re.findall(
            rb"^\s+[A-Za-z_0-9]+(?::[A-Za-z_0-9]+)? = ([A-Za-z_.0-9]+)\(", body, re.M)}
        need(complete == typed and complete <= set(allow)
             and not any(word in op for op in complete for word in ("store", "alloc", "fill", "copy")),
             "original read-only opcode rules outside the exact error writer: " + name)
    need(callers == {"terror"}, "only the exact original terror calls putw")
    return dict(root=root, functions=len(pins), complete_dependencies=pins,
                only_store_function="putw", only_direct_store_caller="terror",
                original_error_word_offset=0, exact_unchanged_error_bodies=fixed,
                strict_readonly_claim=False, original_global_readonly_contract_unchanged=True)

def check(parent, source, kernels, lock, root, common):
    before, after, authored = functions(parent), functions(source), functions(kernels)
    read(root / STRICT_PARSER, STRICT_PARSER_IDENTITY)
    portable = module(root / STRICT_PARSER, "half_leaf_ad_original_strict_parser")
    parsed_parent, parsed_source = portable.parse_source(parent), portable.parse_source(source)
    need(parsed_parent["definitions"] == before and parsed_source["definitions"] == after
         and not parsed_parent["imports"] and not parsed_parent["exports"]
         and not parsed_source["imports"] and not parsed_source["exports"],
         "both complete aggregate envelopes strictly consumed with original limits")
    envelope = {label: {k: parsed[k] for k in ("functions", "blocks", "instructions")}
                for label, parsed in (("parent", parsed_parent), ("source", parsed_source))}
    need(identity(parent) == dict(bytes=PARENT_BYTES, sha256=PARENT), "entire actual parent")
    need(len(before) == 2805 and len(after) == lock["functions"], "entire actual function census")
    need(set(after) == set(before) | set(lock["added_functions"]), "all and only declared additions")
    changed = sorted(n for n in before if before[n] != after[n])
    need(changed == sorted(lock["changed_functions"]), "all and only four declared body replacements")
    need(set(authored) == set(lock["changed_functions"]) | set(lock["added_functions"]),
         "complete authored body census")
    need(all(after[n] == body for n, body in authored.items()),
         "every authored replacement/helper/alias is the entire fixed kernel")
    need(inverse(source, lock) == parent, "complete original parent byte inverse")
    need(identity(source) == lock["source"] and identity(kernels) == lock["kernels"],
         "entire source and kernel identities")
    checker = module(root / common.CHECKER, "half_leaf_ad_complete_function_checker")
    allowed = checker.external(before)
    actual, external = closure(after, list(authored), allowed)
    need(actual == lock["actual_dependency_closure"] and external == lock["actual_external_closure"],
         "every actual complete transitive native callee and explicit external")
    old_actual, old_external = closure(before, lock["parent_dependency_roots"], allowed)
    need(old_actual == lock["parent_dependency_closure"]
         and old_external == lock["parent_external_closure"],
         "every complete current-parent implementation dependency")
    # This is the fixed complete original checker, not a predicate projection.
    # It checks every authored SSA/block, call ABI, whole-source call DAG,
    # complete u64 dispatcher/handler identities and original read-only closures.
    structural = common.structural(parent, source)
    commands = {n: identity(b) for n, b in before.items()
                if n == "command" or n.endswith("_command")}
    need(all(after[n] == before[n] for n in commands), "all original complete command bodies unchanged")
    need(all(n in before and after[n] == before[n] for n in UNCHANGED_CORE),
         "all original seed, Saved, graph, arithmetic and inplace cores unchanged")
    readonly = module(root / common.READONLY, "half_leaf_ad_complete_readonly")
    contract = json.loads(read(root / common.CONTRACT))
    allow = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    extra = readonly.readonly_closures(after, {"readonly_closures": {
        n: {"opcodes": allow} for n in READONLY_ROOTS}}, types.SimpleNamespace(need=need))
    legacy_effect = audit_error_closure(before, after, allow)
    return dict(complete_parent_inverse=True, complete_original_fallbacks=True,
                changed_functions=changed, added_functions=lock["added_functions"],
                complete_structural_checker=structural, complete_strict_native_envelope=envelope,
                actual_dependency_closure=actual, actual_external_closure=external,
                parent_dependency_closure=old_actual, parent_external_closure=old_external,
                original_complete_commands=commands,
                unchanged_original_core_bodies={n:identity(after[n]) for n in UNCHANGED_CORE},
                new_complete_readonly_closures=extra,
                complete_legacy_audit_error_effect=legacy_effect,
                no_new_descriptor_fields=True, no_new_public_opcode=True)

def compose_bytes(parent, repository=None):
    need(isinstance(parent, bytes), "complete immutable parent bytes")
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    captured = {}
    def capture(path, expected=None):
        path = Path(path).absolute()
        raw = read(path, expected)
        need(captured.setdefault(str(path), raw) == raw, "one complete physical input identity")
        return raw
    lock = json.loads(capture(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.half-leaf-ad-support.source-lock.v1",
         "fixed complete source-lock schema")
    for name in OWN:
        if name != "source-lock.json":
            capture(HERE / name)
    for relative, pin in lock["producer_files"].items():
        capture(root / relative, pin)
    need(identity(captured[str(HERE / "emit.py")]) == lock["emitter"],
         "complete fixed native emitter")
    need(identity(captured[str(HERE / "build.py")]) == lock["builder"],
         "complete fixed native build entry")
    common_raw = capture(root / COMMON, COMMON_IDENTITY)
    common = module(root / COMMON, "half_leaf_ad_fixed_entire_common_checker")
    emitter = module(HERE / "emit.py", "half_leaf_ad_fixed_native_emitter")
    source, kernels, emission = emitter.generate(parent, root)
    need(kernels == captured[str(HERE / "kernels.hepta")]
         and emission == json.loads(captured[str(HERE / "emission.json")]),
         "all complete native bodies and emitter inverses regenerated")
    need(identity(captured[str(HERE / "emission.json")]) == lock["emission"],
         "whole exact emission proof")
    builder = module(HERE / "build.py", "half_leaf_ad_fixed_native_builder")
    effective, build_proof = builder.derive(root)
    need(build_proof == json.loads(captured[str(HERE / "build-derivation.json")]),
         "complete original build driver inverse regenerated")
    proof = check(parent, source, kernels, lock, root, common)
    bodies = functions(source)
    variants = [
        ("remove-original-backward-fallback", source.replace(bodies[PREFIX + "previous_backward_execute"], b"", 1)),
        ("alter-private-dtype", source.replace(bodies[PREFIX + "geometry"],
            bodies[PREFIX + "geometry"].replace(b'"value":5}', b'"value":4}', 1), 1)),
        ("alter-implicit-one", source.replace(bodies[PREFIX + "gradient_copy"],
            bodies[PREFIX + "gradient_copy"].replace(b'"value":15360}', b'"value":15361}', 1), 1)),
        ("alter-original-record", source.replace(bodies["record"],
            bodies["record"].replace(b'"function":"view_previous_record"', b'"function":"mixed_original_record"', 1), 1)),
        ("alter-original-argument-admission", source.replace(bodies["command_argument"],
            bodies["command_argument"].replace(b'"value":18}', b'"value":19}', 1), 1)),
    ]
    controls = []
    for name, candidate in variants:
        need(candidate != source, "actual source corruption: " + name)
        rebound = dict(lock, source=identity(candidate))
        try:
            check(parent, candidate, kernels, rebound, root, common)
        except (ValueError, KeyError) as exc:
            controls.append(dict(name=name, status="PASS_EXPECTED_REJECTION",
                                 error=str(exc), complete_candidate_identity_rebound=True))
        else:
            raise ValueError("corrupted complete source accepted: " + name)
    for path, raw in captured.items():
        need(read(path) == raw, "all complete physical producer inputs unchanged")
    report = dict(schema="heptatorch.half-leaf-ad-support.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_ONLY", parent_source=identity(parent),
        source_sha256=identity(source)["sha256"], source=identity(source), functions=len(bodies),
        complete_emission=emission, complete_source_proof=proof,
        complete_original_native_driver=build_proof, corruption_controls=controls,
        inputs={p:identity(raw) for p,raw in sorted(captured.items())},
        all_inputs_unchanged=True, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return source, report

def compose(parent_path, expected_parent_sha256=PARENT, repository=None):
    need(expected_parent_sha256 == PARENT, "explicit fixed actual2805 parent")
    path = Path(parent_path).absolute()
    raw = read(path, dict(bytes=PARENT_BYTES, sha256=PARENT))
    source, report = compose_bytes(raw, repository)
    need(read(path) == raw, "entire original parent input unchanged")
    report["inputs"][str(path)] = identity(raw)
    report["inputs"] = dict(sorted(report["inputs"].items()))
    return source, report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256, args.repository)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:report[k] for k in ("status", "source", "functions")}, sort_keys=True))

if __name__ == "__main__":
    main()

