"""Admit all3908 complete forwarding bodies and unchanged supports before native compilation."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3884_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse

def compose(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    path = contract["source_preparer_path"]
    preparer = inputs.module(common.relative(common.ROOT, path),
                             "stepword3884_complete_source_preparer",
                             contract["repository_inputs"][path])
    verifier = inputs.module(HERE / "source_preflight.py",
                             "stepword3884_original_source_preflight_verifier",
                             contract["local_inputs"]["source_preflight.py"])
    original_verifier = inputs.read(common.relative(common.ROOT, contract["source_preflight_original_verifier_path"]),
                                    contract["repository_inputs"][contract["source_preflight_original_verifier_path"]])
    context_ledger = decode(inputs.read(HERE / "source-preflight-context-edits.json",
                                       contract["local_inputs"]["source-preflight-context-edits.json"]))
    need(common.apply_edits(original_verifier, context_ledger) ==
         inputs.read(HERE / "source_preflight.py", contract["local_inputs"]["source_preflight.py"]),
         "two exact context-only edits preserve every original source-verifier predicate")
    manifest_path = contract["source_preflight_manifest_path"]
    manifest = decode(inputs.read(common.relative(common.ROOT, manifest_path),
                                  contract["repository_inputs"][manifest_path]))
    need(preparer.HERE == common.relative(common.ROOT, contract["source_namespace"])
         and preparer.COMPOSER == contract["repository_inputs"][contract["source_composer_path"]]
         and verifier.MANIFEST_PIN == contract["repository_inputs"][manifest_path]
         and verifier.SOURCE_NS == contract["source_namespace"]
         and manifest["source"] == common.SOURCE
         and manifest["Owner_source"] == contract["Owner_source"]
         and manifest["RNG_source"] == contract["RNG_source"],
         "complete original stepword3884 prepare and actual preflight source interfaces")
    need(all(contract["repository_inputs"].get(name) == pin
             for name, pin in manifest["inputs"].items()),
         "all294 original and candidate source-preflight inputs preserved")
    receipt_reader = inputs.module(HERE / "source_receipt.py", "main3884_complete_actual_source_receipt",
                                   contract["local_inputs"]["source_receipt.py"])
    original_receipt = receipt_reader.verify(inputs, contract)
    verifier.before(common.ROOT, output, manifest)
    save(output / "historical-source-qualification.json", original_receipt)
    argv = [str(common.relative(common.ROOT, path)), "--producer-root", str(common.ROOT),
            "--output", str(output / "prepared")]
    original_argv = sys.argv
    try:
        sys.argv = argv
        status = preparer.main()
    finally:
        sys.argv = original_argv
    need(status == 0 and sys.argv is original_argv,
         "original source preparation CLI completed with argv restored")
    verifier.after(common.ROOT, output, manifest)
    report = decode(inputs.read(output / "result.json"))
    need(report["status"] == "PASS_COMPLETE_MAIN3908_DPTR_INLINE_PYTHON_SOURCE_PREFLIGHT_ONLY"
         and report["source"] == common.SOURCE and report["functions"] == 3908
         and report["Owner_source"] == contract["Owner_source"]
         and report["complete_fixed_inputs"] == 294 and len(report["units"]) == 64
         and report["all_inputs_unchanged"] is True
         and report["actual_dptr_inline_composition_executed"] is True
         and report["original_parent_prepare_executed"] is True
         and report["original_check_only_builder_executed"] is True
         and report["native_executed"] is False and report["qualification"] == "HOLD",
         "entire original actual source-only preflight completed before native")
    inputs.finish()
    return report


def main():
    common.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    contract = decode(read(HERE / "contract.json")[0])
    result = compose(args.output.absolute(), args.base.absolute(), contract)
    print(common.canonical({key: result[key] for key in
                           ("status", "source", "functions", "Owner_source", "native_executed")}), flush=True)


if __name__ == "__main__":
    main()
