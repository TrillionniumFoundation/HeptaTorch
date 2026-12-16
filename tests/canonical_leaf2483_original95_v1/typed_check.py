#!/usr/bin/env python3
"""Exercise complete typed-detach source inverses and unchanged reference refusal predicates."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[2]


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B")
    need(not args.output.exists(), "fresh source-only controls output")
    admission = module(ROOT / "tests/canonical_leaf2483_original95_v1/typed_admission.py",
                       "checked_current_typed_detach_admission")
    bootstrap = types.SimpleNamespace(bind=lambda path, expected=None: Path(path).read_bytes())
    build = admission.load(bootstrap, ROOT / admission.BUILD_READER, "checked_options_input_reader",
                           admission.BUILD_READER_SHA)
    inputs = build.Inputs()
    inputs.bind(Path(__file__).resolve())
    legacy, derivation, terminal, alias, delta = admission.source_admission(ROOT, inputs)
    reference_root = ROOT / admission.REFERENCE
    reference = admission.reference_admission(ROOT, reference_root, inputs, legacy)
    helper = admission.load(inputs, admission.HERE / "typed_successors.py", "checked_unchanged_detach_predicates",
                            admission.DERIVED_SHA)
    reader = admission.load(inputs, ROOT / "tests/rankn_kernels_original35/typed_detach_readback.py",
                            "checked_unchanged_detach_reference", helper.REFERENCE_READER_SHA)
    rows, audit = reader.load_reference(reference_root / "reference", ROOT / "tests")
    need(set(rows) == set(helper.LABELS) and len(rows) == 3, "all three original actual-reference rows")
    controls = [
        dict(name="whole_helper_inverse", passed=derivation["complete_original_inverse"]),
        dict(name="all13_original_predicate_bodies", passed=derivation["original_predicate_bodies_unchanged"] == 13),
        dict(name="whole_data_alias_native_inverse", passed=delta["complete_body_inverse"]),
        dict(name="original_half_terminal_inverse", passed=terminal["complete_function_inverse_exact"]),
        dict(name="complete19_original_reference_files", passed=len(reference) == 19),
        dict(name="complete_actual_reference3", passed=audit["status"] == "PASS_TYPED_DETACH_FROZEN_REFERENCE_AUDIT"),
    ]

    def refused(name, action):
        error = None
        try:
            action()
        except (AssertionError, ValueError) as caught:
            error = dict(type=type(caught).__name__, message=str(caught))
        need(error is not None, "original predicate must reject copied control: " + name)
        controls.append(dict(name=name, passed=True, negative=True, refusal=error))

    for group in ("f64", "half"):
        path = ROOT / "tools/current_runtime/rankn_original35_common_v1/original" / (group + "_controls.py")
        raw = inputs.bind(path, helper.CONTROLS[group])
        root_code = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        code, = [value for value in root_code.co_consts
                 if isinstance(value, types.CodeType) and value.co_name == "entry_controls"]
        original_entry = types.FunctionType(code, {"__builtins__": __builtins__}, "entry_controls")
        binding = admission.original_entry_code(inputs, original_entry, helper)
        controls.append(dict(name="whole_actual_original_entry/" + group,
                             passed=binding["group"] == group and binding["entire_actual_code_object_matches"]))
        forged_module = compile("def entry_controls(driver):\n    return None\n", str(path), "exec",
                                dont_inherit=True, optimize=0)
        forged_code, = [value for value in forged_module.co_consts if isinstance(value, types.CodeType)]
        forged = types.FunctionType(forged_code, {"__builtins__": __builtins__}, "entry_controls")
        refused("forged_original_entry_code/" + group,
                lambda forged=forged: admission.original_entry_code(inputs, forged, helper))

    parent = (ROOT / admission.PARENT).read_bytes()
    for name, body in admission.predicates(parent).items():
        need(parent.count(body) == 1, "one complete original predicate for copied source control")
        # The whole-file identity must reject even a non-semantic extra byte.
        changed = parent.replace(body, body + b"\n", 1)
        refused("changed_original_body/" + name, lambda changed=changed: admission.derive(changed))
    for name, before, after in (
        ("wrong_data_alias_selector", b"branch v22", b"branch v21"),
        ("old_data_alias_selector", b"branch v22", b"branch v28"),
        ("wrong_data_alias_refusal_dtype", b'{"value":3}', b'{"value":4}'),
        ("wrong_data_alias_error", b'{"value":7}', b'{"value":1}'),
        ("wrong_data_alias_callee", b"scalar_previous_data_alias", b"scalar_previous_detach"),
    ):
        need(alias.count(before) == 1, "unique copied HIA mutation site")
        changed = alias.replace(before, after, 1)
        refused(name, lambda changed=changed: admission.data_alias_delta(changed))
    refused("partial_native_source_is_not_complete2483", lambda: admission.source_scope(alias, alias))

    original = rows["unsupported-half5-detach"]
    mutations = (
        ("initial_alias_must_share_version", lambda row: row["stages"][1]["tensors"]["alias"].__setitem__("version", 1)),
        ("first_fill_advances_shared_root", lambda row: row["stages"][2]["tensors"]["root"].__setitem__("version", 0)),
        ("second_fill_advances_shared_alias", lambda row: row["stages"][3]["tensors"]["alias"].__setitem__("version", 1)),
        ("detach_shares_storage", lambda row: row["stages"][1]["tensors"]["alias"].__setitem__("storage_impl", 0)),
        ("detach_has_fresh_tensor", lambda row: row["stages"][1]["tensors"]["alias"].__setitem__(
            "tensor_impl", row["stages"][0]["tensors"]["root"]["tensor_impl"])),
        ("root_dies_before_alias", lambda row: row["stages"][4]["weak_alive"].__setitem__("root", True)),
        ("complete_final_weak_lifetime", lambda row: row["stages"][5]["weak_alive"].__setitem__("backing", True)),
        ("complete_final_callback_census", lambda row: row["stages"][5]["collected_callbacks"].pop()),
        ("source_original_bits", lambda row: row["stages"][0]["tensors"]["root"].__setitem__("physical_hex", "00000000")),
    )
    for name, mutate in mutations:
        changed = copy.deepcopy(original)
        mutate(changed)
        refused(name, lambda changed=changed: reader.validate_row(original["case"], changed))
    private = args.output.absolute().parent / "canonical2483-legacy-input-controls"
    private.mkdir(parents=True, exist_ok=False)
    legacy_interfaces = {}
    for group, relative, expected in (
        ("f64", "tests/current_runtime_f64_readback.py", "09473544f15e48e93c9dfcce5af0fb1edc3280dc868ad826b3c4a295ab5533e5"),
        ("half", "tests/current_runtime_half_readback.py", "c5ce33f1f5a6a4673cf82db86579ec067224631917db3bc63b83fe39c889c80b"),
    ):
        actual_reader = admission.load(inputs, ROOT / relative, "actual_" + group + "_standalone_inputs", expected)
        actual_inputs = actual_reader.Inputs()
        need(not hasattr(actual_inputs, "recheck"), "exercise the real original no-recheck interface")
        actual_inputs.bind(ROOT / admission.PARENT)
        actual_inputs.bind(ROOT / admission.CURRENT_DATA_ALIAS)
        before = copy.deepcopy(actual_inputs.rows)
        checked = admission.custody_recheck(actual_inputs)
        need(actual_inputs.rows == before and checked["unique_inputs"] == checked["exact_original_modes"] == 2
             and not checked["original_recheck_called"], "complete real original input identity and mode readback")
        legacy_interfaces[group] = dict(producer=relative, source_sha256=expected,
                                        original_rows=before, recheck=checked)
        controls.append(dict(name="actual_legacy_no_recheck_Inputs/" + group, passed=True))
        for kind in ("content", "mode"):
            target = private / (group + "-" + kind + ".txt")
            target.write_bytes(b"independent original input copy\n")
            target.chmod(0o600)
            negative_inputs = actual_reader.Inputs()
            negative_inputs.bind(target)
            original_pin = copy.deepcopy(negative_inputs.rows[str(target)])
            if kind == "content":
                target.write_bytes(b"changed independent input copy\n")
            else:
                target.chmod(0o640)
            refused("actual_legacy_input_" + kind + "_mutation/" + group,
                    lambda subject=negative_inputs: admission.custody_recheck(subject))
            controls[-1].update(private_copy=str(target), original_input=original_pin,
                                original_repository_files_modified=False)

    need(len(controls) == 44 and sum(row.get("negative", False) for row in controls) == 34
         and all(row["passed"] for row in controls), "all fixed source/reference controls executed")
    current_custody = admission.custody_recheck(inputs)
    need("torch" not in sys.modules, "source/refusal controls never import Torch")
    result = dict(schema="heptatorch.canonical2483.typed-detach-source-controls.v1",
                  status="PASS_CANONICAL2483_TYPED_DETACH_SOURCE_AND_REFERENCE_CONTROLS_ONLY",
                  controls=controls, controls_executed=44, negative_controls=34,
                  helper_derivation=derivation, native_data_alias_delta=delta,
                  half_terminal_inverse=terminal, retained_actual_reference=audit,
                  original_reference_files=reference, inputs=inputs.records, all_inputs_unchanged=True,
                  actual_legacy_input_interfaces=legacy_interfaces, current_input_custody=current_custody,
                  current_native_image_admitted=False, native_executed=False, torch_executed=False,
                  original47_48_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "controls_executed", "negative_controls")}, sort_keys=True))


if __name__ == "__main__":
    main()
