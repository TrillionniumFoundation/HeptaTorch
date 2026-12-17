"""Freeze one complete, physically available reference execution; never recapture Torch."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_reference_lock_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def freeze(args):
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,
           "isolated lock creation with all original assertions")
    reference, control, installation = (Path(path).absolute() for path in
        (args.reference, args.reference_control, args.installation_proof))
    output, proof_path = Path(args.output).absolute(), Path(args.proof).absolute()
    c.need(not output.exists() and not proof_path.exists() and output != proof_path,
           "fresh complete execution lock and independent readback")
    for path in (output, proof_path):
        c.need(path.parent.is_dir() and not path.is_relative_to(reference)
               and not path.is_relative_to(control), "lock/proof outside the immutable original raw trees")
    reader = c.load(HERE / "reference.py", "inplace_lock_original_complete_reader")
    before = dict(reference=c.inventory(reference), control=c.inventory(control))
    c.need(before["reference"] and before["control"], "both complete recorded execution roots exist")
    source = {str(path): c.identity(path) for path in
        (Path(__file__), HERE / "reference.py", HERE / "common.py",
         HERE / "discover_reference.py", HERE / "discovery_resource.py")}
    lock = dict(schema="heptatorch.inplace-not.fixed-actual-reference.v1",
        producer_sha256=reader.PRODUCER, recorded_reference_root=str(reference),
        recorded_control_root=str(control),
        reference={name: {key: pin[key] for key in ("bytes", "sha256")}
                   for name, pin in before["reference"].items()},
        control={name: {key: pin[key] for key in ("bytes", "sha256")}
                 for name, pin in before["control"].items()},
        complete_original_modes={group: {name: pin["mode"] for name, pin in files.items()}
                                 for group, files in before.items()},
        installation_proof=dict(path=str(installation), **c.identity(installation)),
        current_lock_producers=source, original_execution_preserved=True,
        actual_Torch_executed_by_lock_freezer=False, native_executed_by_lock_freezer=False)
    c.save(output, lock)
    try:
        _, proof = reader.read(reference, control, output)
        c.need(dict(reference=c.inventory(reference), control=c.inventory(control)) == before,
               "every original byte and mode survives the complete reader unchanged")
        c.need({path: c.identity(path) for path in source} == source,
               "all actual freezer and reader sources unchanged")
        c.save(proof_path, proof)
        return dict(status="PASS_FROZEN_COMPLETE_PHYSICAL_REFERENCE_AND_FULL_READER",
                    reference_lock=dict(path=str(output), **c.identity(output)),
                    complete_reader=dict(path=str(proof_path), **c.identity(proof_path)),
                    cases=proof["cases"], records=proof["records"], actual_calls=proof["actual_calls"],
                    native_executed=False, actual_Torch_executed=False)
    except BaseException:
        failure = output.with_name(output.name + ".failure.json")
        c.save(failure, dict(status="FAIL_REFERENCE_LOCK_ADMISSION_RETAINED",
            provisional_lock=dict(path=str(output), **c.identity(output)),
            traceback=traceback.format_exc(), no_original_reference_overwritten=True))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("reference", "reference-control", "installation-proof", "output", "proof"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(freeze(args), sort_keys=True))


if __name__ == "__main__":
    main()
