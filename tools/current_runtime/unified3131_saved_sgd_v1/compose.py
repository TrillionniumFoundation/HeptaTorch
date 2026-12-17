#!/usr/bin/env python3
"""Reproduce complete 3124-v2 and 3125 producers and join their disjoint full bodies."""
import argparse
import hashlib
import importlib.util
import json
import re
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
PINS = {
    "parent": {"bytes": 10237090, "sha256": "16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"},
    "chain_parent": {"bytes": 10198862, "sha256": "2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"},
    "base3112": {"bytes": 10173445, "sha256": "2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17"},
    "saved_donor": {"bytes": 10020515, "sha256": "c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393"},
    "seed_parent": {"bytes": 9219023, "sha256": "768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b"},
}
SGD_SOURCE = {"bytes": 10210578, "sha256": "e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b"}
SGD_CHANGED = ("command_argument", "f64ad_step", "sgd")
SAVED_CHANGED = ("f64ad_backward",)
SAVED_ADDED = ("f64savedfix_accumulate", "f64savedfix_accumulate_body",
               "f64savedfix_retained_sum", "f64savedjoin_canonical_backward",
               "f64savedjoin_previous_canonical_backward", "f64savedjoin_seed_layout",
               "f64seedstride_seed")
FORBIDDEN = (b'"function":"putw"', b'"function":"terror"', b'"function":"typed_store"',
             b'"function":"so_put"', b"buffer.store(", b"buffer.store_bytes(",
             b"buffer.try_new(", b"owner.drop(")

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary complete input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, n) == getattr(after, n) for n in fields),
         "stable complete input " + str(path))
    need(expected is None or pin(raw) == expected, "whole fixed input " + str(path))
    return raw

def module(path, name):
    original = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    need(read(path) == original, "whole imported module unchanged")
    return result

def bodies(raw, count):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)) == count,
         "complete unique function census")
    return result

def delta(old, new):
    return {
        "changed": sorted(n for n in old if n in new and old[n] != new[n]),
        "added": sorted(set(new) - set(old)),
        "removed": sorted(set(old) - set(new)),
    }

def install(parent, before, donor, changed, added):
    source = parent
    for name in changed:
        need(source.count(before[name]) == 1, "one complete replaced body " + name)
        source = source.replace(before[name], donor[name], 1)
    suffix = b"".join(donor[name] for name in sorted(added))
    return source + suffix, suffix

def validate(base, chain, saved, sgd, source, sgd_report, saved_report, common, checker, parser, calls):
    original = bodies(base, 3112)
    chain_functions = bodies(chain, 3118)
    saved_functions = bodies(saved, 3125)
    sgd_functions = bodies(sgd, 3124)
    current = bodies(source, 3131)
    sd = delta(chain_functions, saved_functions)
    gd = delta(chain_functions, sgd_functions)
    need(sd == {"changed": list(SAVED_CHANGED), "added": list(SAVED_ADDED), "removed": []},
         "complete exact original Saved delta")
    need(gd["changed"] == list(SGD_CHANGED) and len(gd["added"]) == 6 and not gd["removed"],
         "complete exact original SGD quiet-NaN delta")
    need(not set(sd["changed"]).intersection(gd["changed"]) and
         not set(sd["added"]).intersection(gd["added"]), "disjoint original complete function edits")
    need(all(sgd_functions[n] == b for n, b in chain_functions.items() if n not in gd["changed"]),
         "entire original elementary-chain implementation is identical")
    expected, suffix = install(saved, saved_functions, sgd_functions, SGD_CHANGED, gd["added"])
    need(source == expected, "entire candidate equals only exact original SGD transplant on complete3125")
    need(set(current) == set(saved_functions) | set(gd["added"]), "complete joined3131 population")
    need(all(current[n] == b for n, b in saved_functions.items() if n not in SGD_CHANGED),
         "all3122 other original3125 bodies byte-identical")
    need(all(current[n] == sgd_functions[n] for n in (*SGD_CHANGED, *gd["added"])),
         "all complete original SGD bodies including quiet-NaN retained")
    need(all(current[n] == saved_functions[n] for n in (*SAVED_CHANGED, *SAVED_ADDED)),
         "complete new Saved, singleton seed, and backward original bodies retained")
    need(source.endswith(suffix), "complete exact six-function SGD suffix")
    inverse = source[:-len(suffix)]
    for name in reversed(SGD_CHANGED):
        need(inverse.count(sgd_functions[name]) == 1, "one full inverse SGD entry " + name)
        inverse = inverse.replace(sgd_functions[name], saved_functions[name], 1)
    need(inverse == saved, "every exact original3125 byte recovered")
    saved_tail = b"".join(saved_functions[n] for n in SAVED_ADDED)
    need(inverse.endswith(saved_tail), "whole original seven-function Saved suffix")
    inverse = inverse[:-len(saved_tail)]
    need(inverse.count(saved_functions["f64ad_backward"]) == 1, "one complete backward inverse")
    inverse = inverse.replace(saved_functions["f64ad_backward"], chain_functions["f64ad_backward"], 1)
    need(inverse == chain, "every exact original3118 byte recovered")
    # An explicit original-order reconstruction also recovers all bytes of the
    # other independently regenerated parent. No function is projected or dropped.
    restored_sgd = FUNCTION.sub(
        lambda m: chain_functions["f64ad_backward"] if m[1] == b"f64ad_backward" else current[m[1].decode()],
        sgd)
    need(restored_sgd == sgd, "whole original3124-v2 reconstructed from all candidate bodies in its original order")
    envelopes = [FUNCTION.sub(b"", raw) for raw in (base, chain, saved, sgd, source)]
    need(all(e == envelopes[0] for e in envelopes), "entire unchanged nonfunction production envelope")
    structure = common.structural(saved, source)
    for name, body in current.items():
        checker.check_function(name, body)
    parsed = parser.parse_source(source)
    need(parsed["definitions"] == current and not parsed["imports"] and not parsed["exports"],
         "entire strict production parser")
    external = calls.check_calls({n: b.decode() for n, b in saved_functions.items()},
                                 {n: b.decode() for n, b in current.items()})
    all_roots = sorted(set(SGD_CHANGED) | set(gd["added"]) | set(SAVED_CHANGED) | set(SAVED_ADDED))
    full_closure, full_external = common.closure(current, all_roots, checker.external(original))
    sgd_closure, sgd_external = common.closure(current, [*SGD_CHANGED, *gd["added"]], checker.external(original))
    saved_closure, saved_external = common.closure(current, [*SAVED_CHANGED, *SAVED_ADDED], checker.external(original))
    readonly = {}
    for name, old_closure in sgd_report["readonly_admission_closures"].items():
        reachable, ex = common.closure(current, [name], set())
        need(not ex and reachable == old_closure and
             all(current[n] == sgd_functions[n] and not any(t in current[n] for t in FORBIDDEN)
                 for n in reachable), "complete unchanged original readonly closure " + name)
        readonly[name] = reachable
    need(len(readonly) == 20, "all twenty original readonly roots")
    for name in ("command", "partial_command", "matmul", "f64ad_seed", "f64ad_accumulate",
                 "f64ad_node_valid", "f64ad_chain_check", "typedclone2711_previous_tensor_row_release"):
        need(current[name] == saved_functions[name] == sgd_functions[name],
             "complete shared family and public-seed body unchanged " + name)
    need(sgd_report["complete_parent_inverse"] and sgd_report["complete_predecessor3124_inverse"] and
         saved_report["complete_parent_inverse"] and saved_report["complete_source_proof"]["complete_parent_inverse"],
         "both unchanged complete original producer inverse proofs")
    changed_from_base = delta(original, current)
    need(len(changed_from_base["changed"]) == 7 and len(changed_from_base["added"]) == 19 and
         not changed_from_base["removed"], "complete unified3112 delta")
    return {
        "complete_parent3125_inverse": True,
        "complete_chain3118_inverse": True,
        "complete_original3124_v2_original_order_reconstruction": True,
        "complete_nonfunction_envelope_unchanged": True,
        "unchanged_parent3125_functions": 3122,
        "original_SGD_delta_from3118": gd,
        "original_Saved_delta_from3118": sd,
        "complete_delta_from3112": changed_from_base,
        "all3131_function_SSA_checked": True,
        "complete_internal_call_arity_and_DAG_checked": True,
        "exact_external_calls": external,
        "structure": structure,
        "strict_source_parser": {k: parsed[k] for k in ("functions", "blocks", "instructions")},
        "complete_dependency_closure": full_closure,
        "complete_external_dependency_closure": full_external,
        "complete_SGD_dependency_closure": sgd_closure,
        "complete_SGD_external_dependency_closure": sgd_external,
        "complete_Saved_dependency_closure": saved_closure,
        "complete_Saved_external_dependency_closure": saved_external,
        "readonly_admission_closures": readonly,
        "all_existing_public_routes_retained": True,
        "native_executed": False, "Torch_executed": False,
        "runtime_qualified": False, "numerical_qualification_transferred": False,
    }

def compose(parent_path, chain_parent_path, saved_donor_path, seed_parent_path, base3112_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated complete source producer")
    paths = {"parent": Path(parent_path), "chain_parent": Path(chain_parent_path),
             "saved_donor": Path(saved_donor_path), "seed_parent": Path(seed_parent_path),
             "base3112": Path(base3112_path)}
    raw = {name: read(path, PINS[name]) for name, path in paths.items()}
    lock_path = HERE / "inputs-lock.json"
    lock_raw = read(lock_path)
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.unified3131.saved-sgd.complete-inputs.v1",
         "complete fixed producer lock")
    inputs = {str(lock_path): pin(lock_raw)}
    for rel, expected in lock["files"].items():
        need(not Path(rel).is_absolute() and ".." not in Path(rel).parts, "bounded entire repository input")
        inputs[str(ROOT / rel)] = pin(read(ROOT / rel, expected))
    sg = module(ROOT / "tools/current_runtime/unified3124_v2/compose.py", "joined3131_whole_original3124")
    sgd, sgd_report = sg.compose(paths["base3112"])
    need(pin(sgd) == SGD_SOURCE, "entire original quiet-NaN3124 image regenerated")
    sp = module(ROOT / "tools/current_runtime/current_saved3125_v1/compose.py", "joined3131_whole_original3125")
    saved, saved_report = sp.compose(paths["chain_parent"], paths["saved_donor"],
                                     paths["seed_parent"], paths["base3112"])
    need(saved == raw["parent"], "every byte of complete3125 parent regenerated by original producer")
    source, _ = install(saved, bodies(saved, 3125), bodies(sgd, 3124), SGD_CHANGED,
                        sorted(set(bodies(sgd, 3124)) - set(bodies(raw["chain_parent"], 3118))))
    common = module(ROOT / "tools/current_runtime/common2764_bool_bitwise_v1/compose.py", "joined3131_structure")
    checker = module(ROOT / common.CHECKER, "joined3131_original_SSA")
    parser = module(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py", "joined3131_parser")
    calls = module(ROOT / "tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py", "joined3131_calls")
    args = (raw["base3112"], raw["chain_parent"], saved, sgd)
    tail = (sgd_report, saved_report, common, checker, parser, calls)
    proof = validate(*args, source, *tail)
    functions = bodies(source, 3131)
    prior = bodies(saved, 3125)
    mutations = [
        ("whole-SGD-quiet-NaN-body", source.replace(functions["f64sgd2971_value"],
          functions["f64sgd2971_value"].replace(b'"value":', b'"valuex":', 1), 1)),
        ("whole-Saved-backward", source.replace(functions["f64ad_backward"],
          bodies(raw["chain_parent"], 3118)["f64ad_backward"], 1)),
        ("whole-singleton-helper", source.replace(functions["f64seedstride_seed"], b"", 1)),
        ("whole-public-SGD-route", source.replace(functions["command_argument"], prior["command_argument"], 1)),
        ("whole-original-public-seed", source.replace(functions["f64ad_seed"],
          functions["f64ad_seed"].replace(b'"value":', b'"valuex":', 1), 1)),
    ]
    controls = []
    for name, corrupt in mutations:
        need(corrupt != source, "actual changed-source control")
        try:
            validate(*args, corrupt, *tail)
        except (ValueError, KeyError) as exc:
            controls.append({"name": name, "status": "PASS_EXPECTED_REJECTION", "error": str(exc)})
        else:
            raise ValueError("corrupted complete source accepted: " + name)
    need(read(lock_path) == lock_raw and all(pin(read(p)) == v for p, v in inputs.items()),
         "all complete producer inputs unchanged")
    need(all(read(paths[n], PINS[n]) == b for n, b in raw.items()), "all five complete source inputs unchanged")
    return source, {
        "schema": "heptatorch.unified3131.saved-sgd.complete-source-join.v1",
        "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "source": pin(source), "functions": 3131,
        "parent3125": PINS["parent"], "base3112": PINS["base3112"],
        "complete_original3124_v2": SGD_SOURCE,
        "complete_original_SGD_admission": sgd_report,
        "complete_original_Saved_admission": saved_report,
        "complete_source_proof": proof,
        "corruption_controls": controls, "inputs": inputs,
        "source_inputs": {n: {"path": str(paths[n]), **PINS[n]} for n in paths},
        "all_complete_inputs_unchanged": True,
        "scope": {
            "only_three_original_SGD_public_bodies_and_six_original_SGD_helpers_added_to3125": True,
            "all_original3125_Saved_and_seed_bodies_unchanged": True,
            "SGD_after_new_backward_and_Saved_after_SGD_regressions_pending": True,
            "default_registry_or_profile_changed": False,
            "native_executed": False, "Torch_executed": False,
            "runtime_qualified": False, "numerical_qualification_transferred": False,
            "full_pytorch_rewrite_complete": False,
        },
    }

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("parent", "chain-parent", "saved-donor", "seed-parent", "base3112", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.chain_parent, args.saved_donor, args.seed_parent, args.base3112)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    changed = report["complete_source_proof"]["complete_delta_from3112"]
    f = bodies(source, 3131)
    (args.output / "complete-delta.hepta").write_bytes(b"".join(f[n] for n in changed["changed"] + changed["added"]))
    print(json.dumps({k: report[k] for k in ("status", "source", "functions", "all_complete_inputs_unchanged")}, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
