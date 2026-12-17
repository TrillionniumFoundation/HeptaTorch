#!/usr/bin/env python3
"""Execute the explicitly derived qualification entry against real cold files."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--prepared", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.version_info[:2] == (3, 12)
    candidate = a.prepared.resolve(strict=True) / "candidate"
    bridge = candidate / "tools/current_runtime/successor_image16_v1"
    profile = load(bridge / "profile.py", (bridge / "profile.py").read_bytes(), "actual_interface_original_image16_profile")
    inputs = profile.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(bridge / "profile.py", "e30207999a915ceec75f6447ccf93ac5af21799fa6f321538d3bd31259b98b02")
    prepared_profile = json.loads(inputs.bind(a.prepared / "profile.json"))
    proof = json.loads(inputs.bind(a.prepared / "preparation.json"))
    assert proof["status"] == "PASS_COMPLETE206_SOURCE_INVERSES_ONLY"
    qualification_path = candidate / "tools/current_runtime/qualification.py"
    qualification_raw = inputs.bind(qualification_path, prepared_profile["derived_qualification_sha256"])
    qualification = load(qualification_path, qualification_raw, "actual_image16_original35_qualification_entry")
    native = Path(prepared_profile["build_directory"])
    built = qualification.admit_build(native, inputs.bind, prepared_profile["build_sha256"])
    assert built == json.loads(inputs.bind(native / "build.json", prepared_profile["build_sha256"]))
    assert (qualification.SOURCE, qualification.IMAGE, qualification.FUNCTIONS, qualification.UNITS) == (
        prepared_profile["source_sha256"], prepared_profile["native_sha256"], 2831, 54)
    assert qualification.LINKER == built["linker_sha256"]
    implementation_path = bridge / "runtime_binding.py"
    implementation = load(implementation_path, inputs.bind(implementation_path), "actual_image16_partition_interface")
    manifest_path = Path(prepared_profile["source_manifest"])
    manifest = json.loads(inputs.bind(manifest_path, prepared_profile["manifest_sha256"]))
    source, units, summary = implementation.check_sources(manifest, manifest_path.parent, inputs.bind)
    assert source == inputs.bind(native / "runtime.hepta", prepared_profile["source_sha256"])
    assert len(units) == 54 and all(built[key] == value for key, value in summary.items())
    inputs.recheck()
    result = dict(schema="heptatorch.successor-image16.original35-actual-interface-readback.v1",
        status="PASS_ACTUAL_IMAGE16_QUALIFICATION_AND_COMPLETE_SOURCE_PARTITION",
        source_sha256=prepared_profile["source_sha256"], native_sha256=prepared_profile["native_sha256"],
        actual_native_receipt_sha256=prepared_profile["build_sha256"],
        source_manifest_sha256=prepared_profile["manifest_sha256"], functions=2831, units=54,
        returned_receipt_equals_original_complete_dictionary=True, original_receipt_modified=False,
        all_source_units_and_dependencies_checked=True, actual_linker_identity_checked=True,
        all_inputs_unchanged=True, inputs=inputs.records,
        native_execution_performed=False, Torch_executed=False, numerical_qualification_transferred=False)
    with a.output.open("xb") as stream:
        stream.write((json.dumps(result, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({key:result[key] for key in ("status", "functions", "units")}))


if __name__ == "__main__":
    main()
