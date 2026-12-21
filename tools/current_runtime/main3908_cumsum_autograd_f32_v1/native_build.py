"""Build the separate F32 cumsum AD candidate with the unchanged qualified recorded native builder."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "54f3849ccdd8899cc50a1c168f9e6a45c3819dfa94d135cf751e3ab075022445":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse


def main():
    common.environment()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--upstream", type=Path, required=True)
    args, forwarded = parser.parse_known_args()
    need(len(forwarded) == 10 and forwarded[::2] ==
         ["--manifest", "--source-root", "--compiler", "--linker", "--output"],
         "exact original native-builder argument vector")
    base = args.base.absolute()
    need(base.resolve(strict=True) == base, "canonical fixed native baseline")
    contract = decode(read(HERE / "contract.json")[0])
    inputs = common.bind_inputs(base, contract)
    upstream = args.upstream.absolute()
    need(upstream.resolve(strict=True) == upstream, "canonical complete fixed upstream checkout")
    parent = common.relative(common.ROOT, contract["parent_native_namespace"])
    parent_contract_path = parent / "contract.json"
    parent_contract = decode(inputs.read(parent_contract_path, contract["parent_native_contract"]))
    binding = inputs.module(parent / "linker.py", "cumsum_ad_unchanged_actual_linker_binding",
                            parent_contract["local_inputs"]["linker.py"])
    tool_inputs = binding.common.bind_inputs(base, parent_contract)
    gate_module, gate_contract = binding.gate(tool_inputs, base, upstream, parent_contract)
    qualification = binding.historical(tool_inputs, parent_contract, gate_module, gate_contract)
    qualified_path = parent / "qualified-linker.json"
    qualified_raw = tool_inputs.read(qualified_path, parent_contract["local_inputs"]["qualified-linker.json"])
    need(decode(qualified_raw) == parent_contract["qualified_streamed_linker"]
         and parent_contract["compiler"] == contract["compiler"]
         and parent_contract["linker"] == contract["linker"]
         and parent_contract["limits"] == contract["limits"],
         "complete actual historical tool qualification and unchanged candidate tool/resource boundary")
    plan = decode(inputs.read(HERE / "model.json", contract["local_inputs"]["model.json"]))
    ledger = decode(inputs.read(HERE / "native-build-edits.json",
                                contract["local_inputs"]["native-build-edits.json"]))
    manifest_path, source_root, compiler, linker, output = [Path(value).absolute() for value in forwarded[1::2]]
    source_check = inputs.module(HERE / "source.py", "cumsum_ad_complete_original_source_check",
                                  contract["local_inputs"]["source.py"])
    fresh_source = source_check.readback(base, source_root, contract)
    need(fresh_source["complete_result"]["CPython_source_executed"] is True,
         "complete same-workspace candidate source receipt before first compiler child")
    manifest_raw = inputs.read(manifest_path, plan["manifest_identity"])
    need(decode(manifest_raw) == plan["manifest"], "entire exact current source manifest")
    inputs.read(source_root / "runtime.hepta", common.SOURCE)
    for row in plan["unit_roster"]:
        inputs.read(common.relative(source_root, row["path"]), row["source"])
    for path, expected in ((compiler, contract["compiler"]), (linker, contract["linker"])):
        inputs.read(path, expected)
    wrapper = "tools/current_runtime/linker_image16_v1/portable.py"
    original = inputs.module(base / wrapper, "public32_original_image16_wrapper",
                             contract["base_inputs"][wrapper])
    original_module, derived, original_proof = original.module()
    need(original_module.COMPILER == contract["compiler"]["sha256"]
         and original_module.LINKER == gate_contract["old_linker"]["sha256"]
         and original_module.LIMITS == contract["limits"]
         and original_module.SUPPORT["owners"] == contract["original_Owner_source"]["sha256"],
         "unchanged original image16 parent, compiler, Owner and all source/object/input/image/stack budgets")
    recorded = common.apply_edits(derived, ledger)
    proof = dict(schema="heptatorch.public32.actual-native-argument-recording.v1",
                 parent_image16=original_proof, original=identity(derived), current=identity(recorded),
                 complete_original_source_inverse=True, complete_position_inverse=True,
                 actual_argument_variables_are_passed_directly=True,
                 child_environment=dict(PATH=""), child_timeout_seconds=120,
                 all_original_native_acceptance_predicates_preserved=True,
                 candidate_Owner_support_source=contract["Owner_source"],
                 original_Owner_support_source=contract["original_Owner_source"],
                 Owner_support_source_unchanged=False,
                 exact_Owner_support_identity_rebound=True,
                 only_selected_native_tool_change_is_qualified_streamed_linker=True,
                 old_global_linker_profile_preserved_as_complete_parent=True,
                 complete_historical_streamed_linker_qualification=qualification,
                 explicit_candidate_source=common.SOURCE,
                 complete_fresh_candidate_source_readback=fresh_source,
                 original3908_numeric_qualification_transferred=False)
    need(identity(recorded) == contract["recorded_builder"],
         "whole activated native builder identity fixed only after actual linker qualification")
    implementation = types.ModuleType("public32_recorded_whole_original_image16_builder")
    implementation.__file__ = original_module.__file__
    implementation.__dict__.update({key: value for key, value in original_module.__dict__.items()
                                    if key.startswith("_IMAGE16_")})
    implementation.__dict__.update(
        _PUBLIC32_WRAPPER=Path(__file__).resolve(),
        _PUBLIC32_WRAPPER_SHA=identity(inputs.read(Path(__file__).resolve()))["sha256"],
        _PUBLIC32_CONTRACT=HERE / "contract.json",
        _PUBLIC32_CONTRACT_SHA=identity(inputs.read(HERE / "contract.json"))["sha256"],
        _PUBLIC32_LEDGER=HERE / "native-build-edits.json",
        _PUBLIC32_LEDGER_SHA=identity(inputs.read(HERE / "native-build-edits.json"))["sha256"],
        _PUBLIC32_DERIVATION=proof,
        _STREAMED_QUALIFICATION_PATH=qualified_path,
        _STREAMED_QUALIFICATION_SHA=identity(qualified_raw)["sha256"],
        _STREAMED_QUALIFICATION_PROOF=qualification)
    exec(compile(recorded, str(Path(__file__).resolve()) + ":whole-original-native-builder",
                 "exec", dont_inherit=True, optimize=0), implementation.__dict__)
    need(implementation.LIMITS == contract["limits"]
         and implementation.COMPILER == contract["compiler"]["sha256"]
         and implementation.LINKER == contract["linker"]["sha256"]
         and implementation.SUPPORT["owners"] == contract["Owner_source"]["sha256"]
         and implementation.SUPPORT["rng03"] == contract["repository_inputs"][contract["rng_path"]]["sha256"]
         and qualification["native"] == contract["linker"],
         "entire actual native implementation retains tools and limits with exact fixed support")
    try:
        result = implementation.main(forwarded)
        inputs.finish()
        tool_inputs.finish()
        return result
    finally:
        if output.is_dir():
            common.write_new(output / "complete-original-image16-builder.py", derived)
            common.write_new(output / "complete-recorded-image16-builder.py", recorded)
            save(output / "complete-native-argument-derivation.json", proof)


if __name__ == "__main__":
    raise SystemExit(main())
