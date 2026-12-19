"""Run the whole original image16 builder with recorded actual invocation arguments."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "926f7291dc25ab101ccda7003ccfa5ec9effcedcfa3f2e2363da9f1ba3a6a9b8":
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
    args, forwarded = parser.parse_known_args()
    need(len(forwarded) == 10 and forwarded[::2] ==
         ["--manifest", "--source-root", "--compiler", "--linker", "--output"],
         "exact original native-builder argument vector")
    base = args.base.absolute()
    need(base.resolve(strict=True) == base, "canonical fixed native baseline")
    contract = decode(read(HERE / "contract.json")[0])
    inputs = common.bind_inputs(base, contract)
    plan_path = contract["source_plan_path"]
    plan = decode(inputs.read(common.relative(common.ROOT, plan_path), contract["repository_inputs"][plan_path]))
    ledger = decode(inputs.read(HERE / "native-build-edits.json",
                                contract["local_inputs"]["native-build-edits.json"]))
    manifest_path, source_root, compiler, linker, output = [Path(value).absolute() for value in forwarded[1::2]]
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
         and original_module.LINKER == contract["linker"]["sha256"]
         and original_module.LIMITS == contract["limits"],
         "all original tool and source/object/module/input/image/stack budgets")
    recorded = common.apply_edits(derived, ledger)
    proof = dict(schema="heptatorch.public32.actual-native-argument-recording.v1",
                 parent_image16=original_proof, original=identity(derived), current=identity(recorded),
                 complete_original_source_inverse=True, complete_position_inverse=True,
                 actual_argument_variables_are_passed_directly=True,
                 child_environment=dict(PATH=""), child_timeout_seconds=120,
                 all_original_native_acceptance_predicates_preserved=True,
                 candidate_Owner_support_source=contract["Owner_source"],
                 original_Owner_support_source=contract["original_Owner_source"],
                 only_additional_native_source_change_is_Owner_support_pin=False,
                 Owner_support_source_unchanged=True)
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
        _PUBLIC32_DERIVATION=proof)
    exec(compile(recorded, str(Path(__file__).resolve()) + ":whole-original-native-builder",
                 "exec", dont_inherit=True, optimize=0), implementation.__dict__)
    need(implementation.LIMITS == contract["limits"]
         and implementation.COMPILER == contract["compiler"]["sha256"]
         and implementation.LINKER == contract["linker"]["sha256"]
         and implementation.SUPPORT["owners"] == contract["Owner_source"]["sha256"]
         and implementation.SUPPORT["rng03"] == contract["repository_inputs"][contract["rng_path"]]["sha256"],
         "entire actual native implementation retains tools and limits with exact fixed support")
    try:
        result = implementation.main(forwarded)
        inputs.finish()
        return result
    finally:
        if output.is_dir():
            common.write_new(output / "complete-original-image16-builder.py", derived)
            common.write_new(output / "complete-recorded-image16-builder.py", recorded)
            save(output / "complete-native-argument-derivation.json", proof)


if __name__ == "__main__":
    raise SystemExit(main())
