#!/usr/bin/env python3
"""Add exact FMA/DD donor functions to the source-only unified profile.

The original strict numerical failures remain failures. This source proof does
not transfer any old native or mathematical qualification to the new image.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
BASE_SHA = "865bb675d633de9f0a1ed885777d178ad713f572fb572a61df51685ca7684600"
ORIGINAL2474_SHA = "3435959efc0b3b5392e8c54320e90ad9826bdaec624ac2e5ee0cfa438afb2643"
FMA_SHA = "6a808b80548cac9b6fe25c21934eaf4d1d412bf4d46dc0acc760d6d7e96de61f"
PRECISE_SHA = "1c6a9042984a703e276c8c69fea1d3d09e19ba06c9d568d36507289ca56c0596"
SELECTED = {
    "f64ad_vjp_word": (2053, "d4945f7f5cc512422e33dbf4ff0f4b617ffc7aadfe664b960e0552548f8fbcbc"),
    "f64ad_compute": (3462, "2e894207251efb8242e3da3460e4da6aecaefdb069dfe589d5ce9794ea30dbc6"),
    "f64ad_precise_tanh_word": (24715, "1de52ec18005027a6da71d8363701e983bcbaf5351277a9d3897a36e07d285c2"),
}
OLD_LAYOUT, NEW_LAYOUT = "stridedlayout60017_", "stridedlayout60021_"
OLD_THREE = b'  ac_three:u64 = const() {"value":3}\n'
NEW_SIX = b'  ac_three:u64 = const() {"value":6}\n'


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def stable(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields), "stable complete input: " + str(path))
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def once(raw, old, new, label):
    need(old != new and raw.count(old) == 1 and new not in raw, "exact whole substitution: " + label)
    result = raw.replace(old, new, 1)
    need(result.replace(new, old, 1) == raw, "complete substitution inverse: " + label)
    return result


def rename(body, old, new):
    return body if old == new else once(body, ("fn " + old + "(").encode(), ("fn " + new + "(").encode(), "function header")


def standalone_migration(name, body, reverse=False):
    old, new = (NEW_LAYOUT, OLD_LAYOUT) if reverse else (OLD_LAYOUT, NEW_LAYOUT)
    result = body.replace(old.encode(), new.encode())
    if name in {"command", OLD_LAYOUT + "response"}:
        a, b = (60021, 60017) if reverse else (60017, 60021)
        result = once(result, ('{"value":%d}' % a).encode(), ('{"value":%d}' % b).encode(), "standalone layout protocol projection")
    if not reverse:
        need(standalone_migration(name, result, True) == body, "complete standalone layout migration inverse")
    return result


def project_complete2475(original, candidate, h):
    """Reconstruct every standalone donor function from combined source bytes."""
    bodies = h.functions(candidate)
    index = {}
    for name, body in bodies.items():
        index.setdefault(body[body.index(b"("):], []).append(name)
    output, cursor, records = [], 0, {}
    for match in h.FUNCTION.finditer(original):
        old_name, old_body = match[1].decode(), match[0]
        expected = standalone_migration(old_name, old_body)
        desired = old_name.replace(OLD_LAYOUT, NEW_LAYOUT)
        choices = index.get(expected[expected.index(b"("):], [])
        selected = desired if desired in choices else min(choices) if choices else None
        transformation = "complete_body_with_header_and_explicit_layout_protocol_inverse"
        if selected is not None:
            recovered = rename(bodies[selected], selected, desired)
        elif old_name in {"rankn_f32_unary_command", "rankn_f64_unary_command"}:
            selected = old_name
            recovered = once(bodies[selected], NEW_SIX, OLD_THREE, "complete legacy action-range inverse")
            transformation = "complete_extensions_action_range_inverse_6_to_3"
        else:
            raise ValueError("complete2475 donor function missing from candidate projection: " + old_name)
        need(recovered == expected, "whole candidate-derived donor function: " + old_name)
        recovered = standalone_migration(old_name, recovered, True)
        need(recovered == old_body, "complete original2475 function recovered")
        output.extend((original[cursor:match.start()], recovered))
        cursor = match.end()
        records[old_name] = dict(candidate_function=selected, transformation=transformation,
                                candidate=identity(bodies[selected]), recovered=identity(recovered))
    output.append(original[cursor:])
    recovered = b"".join(output)
    need(recovered == original and len(records) == 2475, "entire exact2475 donor projection")
    return dict(source=identity(recovered), functions=len(records), complete_source_projection=True,
                every_function_recovered_from_candidate_bytes=True,
                only_inter_function_source_bytes_reused=True, whole_functions=records)


def original_compose(package, label, parent):
    """Run the original frozen composer with its own exact emit module."""
    old_path = sys.path[:]
    old_emit = sys.modules.pop("emit", None)
    try:
        original = module(package / "compose.py", "unified_precision_original_" + label)
        need(Path(original.emit.__file__).resolve() == package / "emit.py", "exact selected original emitter module")
        return original.compose(parent)
    finally:
        sys.modules.pop("emit", None)
        if old_emit is not None:
            sys.modules["emit"] = old_emit
        sys.path[:] = old_path


def scalar_closure(bodies, roots, h):
    pending, result = list(roots), {}
    while pending:
        name = pending.pop()
        if name in result:
            continue
        need(name in bodies, "complete native scalar dependency: " + name)
        body = bodies[name]
        calls = sorted({x.decode() for x in h.CALL.findall(body)})
        result[name] = dict(**identity(body), callees=calls)
        pending.extend(calls)
    return result


def compose(base_path, fma_path, precise_path, base_package, fma_package, precise_package,
            extension_parent, original2504, ancestor2414, reconstruction_repository, output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = {}
    report = dict(schema="heptatorch.unified-extensions-autograd-precision.source-admission.v1",
                  status="FAIL_INCOMPLETE_SOURCE_ONLY_COMPOSITION", native_executed=False,
                  Torch_executed=False, source_only=True, runtime_qualified=False,
                  previous_native_qualification_transferred=False, default_runtime_changed=False,
                  full_pytorch_rewrite_complete=False,
                  strict_AD597_qualification="OPEN_ORIGINAL_FAIL_AND_PRECISE_DONOR_DISCREPANCIES",
                  old_strict_numerical_failures_reclassified=False)

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = stable(path)
        observed = identity(raw)
        need(expected is None or observed["sha256"] == expected, "complete exact selected input: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == observed, "one complete stable input identity")
        inputs[str(path)] = observed
        return raw

    try:
        for path in sorted(HERE.iterdir()):
            if path.is_file():
                capture(path)
        lock = json.loads(capture(HERE / "source-lock.json"))
        packages = {"base": Path(base_package).resolve(strict=True), "fma": Path(fma_package).resolve(strict=True),
                    "precise": Path(precise_package).resolve(strict=True)}
        for label, package in packages.items():
            pins = lock["packages"][label]
            actual_names = {p.name for p in package.iterdir() if p.is_file()}
            need(actual_names == set(pins), "complete frozen producer package: " + label)
            for name, pin in pins.items():
                path = package / name
                raw = capture(path, pin["sha256"])
                need(len(raw) == pin["bytes"], "complete producer size: " + str(path))
                if path.suffix == ".py":
                    ast.parse(raw)
                    compile(raw, str(path), "exec")
        base = module(packages["base"] / "compose.py", "unified_precision_exact_base_compositor")
        h = module(packages["base"] / "source-checker.py", "unified_precision_exact_hia_checker")
        base_raw = capture(base_path, BASE_SHA)
        fma_raw = capture(fma_path, FMA_SHA)
        precise_raw = capture(precise_path, PRECISE_SHA)
        need(identity(base_raw) == lock["base_source"] and identity(fma_raw) == lock["fma_source"],
             "entire exact base2610 and FMA2474 sources")
        before, fma_functions, donor = h.functions(base_raw), h.functions(fma_raw), h.functions(precise_raw)
        need((len(before), len(fma_functions), len(donor)) == (2610, 2474, 2475), "all three complete source populations")
        source_again, base_proof = base.compose(extension_parent, original2504, ancestor2414,
                                               reconstruction_repository, output / "base-reconstruction")
        need(source_again == base_raw and base_proof["status"] == "PASS_SOURCE_ONLY_COMPLETE_PARENT_AND_DONOR_INVERSES",
             "entire base source actually regenerated with all original inverse and readonly gates")
        need(base_proof["complete_parent_inverse"] and base_proof["complete_donor_projection_inverse"],
             "both complete base parent/donor inverses")
        for path, pin in base_proof["inputs"].items():
            need(identity(capture(path)) == pin, "whole input of the original base source proof")
        capture(output / "base-reconstruction/source-admission.json")
        report["base_reconstruction"] = base_proof

        # Recover exact failed2474 source from the fixed FMA donor, then run both
        # complete original producers. No compiler or numerical test runs here.
        emitter = module(packages["fma"] / "emit.py", "unified_precision_fixed_fma_emitter")
        corrected_word = fma_functions["f64ad_vjp_word"]
        old_word = once(corrected_word, emitter.AFTER.encode(), emitter.BEFORE.encode(), "whole FMA VJP inverse")
        old2474 = once(fma_raw, corrected_word, old_word, "entire FMA donor inverse")
        need(identity(old2474)["sha256"] == ORIGINAL2474_SHA and len(h.functions(old2474)) == 2474,
             "complete original failed2474 source recovered")
        old_path = output / "reconstructed-original2474.hepta"
        old_path.write_bytes(old2474)
        reproduced_fma, fma_kernels, fma_proof = original_compose(packages["fma"], "fma", old_path)
        need(reproduced_fma == fma_raw and fma_proof["complete_parent_inverse"], "full original FMA producer source and inverse")
        fma_out = output / "reconstructed-fma2474.hepta"
        fma_out.write_bytes(reproduced_fma)
        reproduced_precise, precise_kernels, precise_proof = original_compose(packages["precise"], "precise", fma_out)
        need(reproduced_precise == precise_raw and precise_proof["complete_parent_inverse"], "full original DD producer source and inverse")
        (output / "reconstructed-precise2475.hepta").write_bytes(reproduced_precise)
        (output / "original-fma-source-admission.json").write_bytes(dump(fma_proof))
        (output / "original-precise-source-admission.json").write_bytes(dump(precise_proof))
        for proof in (fma_proof, precise_proof):
            for path, pin in proof["inputs"].items():
                need(identity(capture(path)) == pin, "complete original math producer input")
        report["original_math_producers"] = {"FMA": fma_proof, "precise_tanh": precise_proof}

        for name, (size, sha) in SELECTED.items():
            need(identity(donor[name]) == dict(bytes=size, sha256=sha), "entire exact selected donor function: " + name)
        need(before["f64ad_vjp_word"] == old_word, "unified base contains complete original unfused VJP")
        need(fma_functions["f64ad_vjp_word"] == donor["f64ad_vjp_word"], "DD donor preserves the complete corrected FMA VJP")
        need(before["f64ad_compute"] == fma_functions["f64ad_compute"], "complete original AD compute agrees before DD dispatch")
        need("f64ad_precise_tanh_word" not in before, "one new scalar helper name unassigned")
        source = base_raw
        for name in ("f64ad_vjp_word", "f64ad_compute"):
            source = once(source, before[name], donor[name], "exact mathematical donor function: " + name)
        suffix = b"\n" + donor["f64ad_precise_tanh_word"]
        source += suffix
        after = h.functions(source)
        need(set(after) == set(before) | {"f64ad_precise_tanh_word"}, "one exact added scalar function")
        changed = [name for name in before if before[name] != after[name]]
        need(set(changed) == {"f64ad_vjp_word", "f64ad_compute"}, "exactly two changed mathematical functions")
        inverse = source[:-len(suffix)]
        for name in reversed(("f64ad_vjp_word", "f64ad_compute")):
            inverse = once(inverse, donor[name], before[name], "complete unified base inverse: " + name)
        need(inverse == base_raw, "complete byte inverse to unified2610")
        for name in SELECTED:
            need(after[name] == donor[name], "no selected donor function edited")
            base.check_ssa_and_calls(name, after[name], after, h)
        need(h.external(after) == h.external(before) == h.external(donor), "no new external runtime dependency")
        need(base.router_census(after) == base.router_census(before), "entire explicit protocol router census unchanged")
        wire_names = {n for n, body in donor.items() if b'{"value":60017}' in body}
        need(wire_names == {"command", OLD_LAYOUT + "response"}, "entire standalone donor layout wire census")
        projection = project_complete2475(precise_raw, source, h)
        report["complete_precise2475_projection"] = projection

        # The new arithmetic closure must be the entire donor closure, including
        # software FMA/rounding dependencies. Tensor lifecycle remains the base.
        roots = ("f64ad_vjp_word", "f64ad_precise_tanh_word")
        math_closure = scalar_closure(after, roots, h)
        donor_closure = scalar_closure(donor, roots, h)
        need(math_closure == donor_closure, "entire scalar mathematical dependency closure equals the fixed donor")
        for name in math_closure:
            need(after[name] == donor[name], "complete mathematical dependency bytes: " + name)
        report["scalar_math_dependency_closure"] = math_closure
        preserved = ["tensor_row_release", "gradient_assign", "backward_execute", "strided60015_node_valid",
                     "dtype_original_graph_node_release", "u1542_rankn_adview_or_original_descriptor_valid", "command"]
        for name in preserved:
            need(after[name] == before[name], "entire combined lifecycle/validator/protocol function unchanged: " + name)
        readonly_module = base.module(Path(reconstruction_repository) / "tools/current_runtime/rankn_readonly_validation_v1/compose.py",
                                      "unified_precision_original_readonly_checker")
        contract = json.loads(capture(Path(reconstruction_repository) / "tests/common2019_original35_v1/source-contract.json"))
        original_closures = readonly_module.readonly_closures(after, contract, h)
        extra_roots = ("strided60015_node_valid", *base.READONLY_HELPERS.values())
        allowlist = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
        extra_contract = {"readonly_closures": {n: {"opcodes": allowlist} for n in extra_roots}}
        extra_closures = readonly_module.readonly_closures(after, extra_contract, h)
        need(original_closures == base_proof["readonly_validation"]["original_roots"]
             and extra_closures == base_proof["readonly_validation"]["retained_and_shared_validator_roots"],
             "all complete readonly closures unchanged by mathematical layer")
        report["readonly_closures"] = dict(original=original_closures, additional=extra_closures,
                                           original_allowlists_unchanged=True)
        report.update(status="PASS_SOURCE_ONLY_UNIFIED_FMA_PRECISE_DONOR_INVERSES",
            source=identity(source), source_sha256=identity(source)["sha256"], source_bytes=len(source),
            functions=len(after), base=identity(base_raw), precise_donor=identity(precise_raw),
            complete_base_inverse=True, complete_precise_donor_projection=True,
            original_math_producers_actually_reexecuted=True, source_composition_stages=13,
            changed_functions=changed, added_functions=["f64ad_precise_tanh_word"],
            unchanged_base_functions=len(before) - len(changed),
            all_selected_functions_and_scalar_dependencies_byte_identical=True,
            no_new_externals=True, noAD_forward_kernels_unchanged=True,
            protocol_and_lifecycle_functions_unchanged=preserved,
            includes_software_FMA_VJP_fix=True, includes_AD_only_DD_tanh=True,
            mathematical_accuracy_or_correct_rounding_theorem_claimed=False,
            strict_MKL_parity_claimed=False)
        (output / "aggregate.hepta").write_bytes(source)
        for path, pin in inputs.items():
            need(identity(stable(path)) == pin, "all complete source inputs remain unchanged: " + path)
        report["all_complete_inputs_unchanged"] = True
    except BaseException as error:
        report.update(status="FAIL_SOURCE_ONLY_PRECISION_COMPOSITION", error=dict(type=type(error).__name__,
                     message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        report["inputs"] = inputs
        (output / "source-admission.json").write_bytes(dump(report))
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "fma", "precise", "base-package", "fma-package", "precise-package",
                 "extension-parent", "original2504", "ancestor2414", "reconstruction-repository", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    _, report = compose(args.base, args.fma, args.precise, args.base_package, args.fma_package, args.precise_package,
                        args.extension_parent, args.original2504, args.ancestor2414, args.reconstruction_repository, args.output)
    print(json.dumps({k: report[k] for k in ("status", "source", "functions", "complete_base_inverse",
                     "complete_precise_donor_projection", "native_executed", "strict_MKL_parity_claimed")}, sort_keys=True))


if __name__ == "__main__":
    main()
