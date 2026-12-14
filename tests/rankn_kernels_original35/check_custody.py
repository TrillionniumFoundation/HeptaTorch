#!/usr/bin/env python3
"""Read the complete1786-file snapshot and reject eight custody mutations.

Mutation probes change only in-memory manifest bytes. Every physical file is
read by the unchanged original reader and rechecked after all probes. This is
a source-custody check, never a native or numerical qualification.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

READER = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
CONFIGURATION = "b98fd5e9e91b5db8abe6236b51dad65b6628c4216a4d392cbe1acf53914b0549"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def loaded(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("helper", "reader", "custody", "component-config", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-custody-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated -I -S -B")
    reader_path, helper_path, custody_path = (path.resolve(strict=True) for path in
                                           (args.reader, args.helper, args.custody))
    reader_raw = reader_path.read_bytes()
    need(sha(reader_raw) == READER, "unchanged original physical reader")
    original = loaded(reader_path, reader_raw, "custody_controls_original_reader")
    inputs = original.Inputs()
    inputs.bind(reader_path, READER)
    inputs.bind(Path(__file__).resolve())
    helper_raw = inputs.bind(helper_path)
    helper = loaded(helper_path, helper_raw, "custody_controls_current_helper")
    raw = inputs.bind(custody_path, args.expected_custody_sha256)
    value = json.loads(raw)
    admitted = helper.admit(custody_path, args.expected_custody_sha256, inputs.bind)
    need(admitted["proof"]["status"] == "PASS_ALL1786_ORIGINAL_BYTES_AND_MODES"
         and admitted["proof"]["files"] == 1786 and admitted["proof"]["bytes"] == 199321578,
         "baseline requires complete actual source custody")
    first, second = list(value["rows"])[:2]
    probes = []

    def reject(name, mutate):
        changed = copy.deepcopy(value)
        mutate(changed)
        payload = (json.dumps(changed, sort_keys=True, indent=2) + "\n").encode()
        identity = sha(payload)

        def manifest_probe(path, expected=None):
            if Path(path) == custody_path:
                need(expected == identity, "probe's complete manifest identity")
                return payload
            return inputs.bind(path, expected)

        try:
            helper.admit(custody_path, identity, manifest_probe)
        except (ValueError, AssertionError, KeyError) as error:
            probes.append(dict(name=name, status="REJECTED", error=str(error),
                               mutated_manifest_sha256=identity, physical_files_changed=False))
        else:
            raise AssertionError("custody mutation was accepted: " + name)

    reject("missing_original_input", lambda row: row["rows"].pop(first))
    reject("changed_original_expected_digest", lambda row: row["rows"][first].update(sha256="0" * 64))
    reject("changed_original_expected_mode", lambda row: row["rows"][first].update(mode=row["rows"][first]["mode"] ^ 0o100))
    reject("aliased_physical_destination", lambda row: row["rows"][first].update(destination_path=row["rows"][second]["destination_path"]))
    reject("changed_original_physical_receipt", lambda row: row.update(physical_report_sha256="0" * 64))
    reject("transferred_numerical_claim", lambda row: row.update(numerical_qualification_transferred=True))
    reject("nonempty_missing_list", lambda row: row.update(missing=[dict(path=first)]))
    try:
        helper.admit(custody_path, "0" * 64, inputs.bind)
    except (ValueError, AssertionError) as error:
        probes.append(dict(name="wrong_caller_manifest_identity", status="REJECTED", error=str(error), physical_files_changed=False))
    else:
        raise AssertionError("wrong custody manifest identity accepted")
    need(len(probes) == 8, "all eight distinct semantic/identity controls executed")
    config_raw = inputs.bind(args.component_config.resolve(strict=True), CONFIGURATION)
    component_inputs = json.loads(config_raw)["component_admission_inputs"]
    component_rebound, component_proof = helper.rebind_component_inputs(component_inputs, admitted["proof"])
    need(component_proof["complete_key_inverse_exact"] is True
         and component_proof["original_inputs"] == component_proof["derived_inputs"] == len(component_inputs)
         and component_proof["relocated"] > 0, "actual inherited component inventory completely rebound")
    chosen = next(key for key in component_inputs if key in admitted["proof"]["mappings"])
    destination = admitted["proof"]["mappings"][chosen]["destination_path"]
    need(destination not in component_inputs, "distinct original and current physical namespaces")
    changed_digest = dict(component_inputs)
    changed_digest[chosen] = "0" * 64
    merged_destination = dict(component_inputs)
    merged_destination[destination] = component_inputs[chosen]
    component_controls = []
    for name, changed in (("changed_component_digest", changed_digest),
                          ("merged_component_obligation", merged_destination)):
        try:
            helper.rebind_component_inputs(changed, admitted["proof"])
        except (ValueError, AssertionError) as error:
            component_controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise AssertionError("component source obligation mutation accepted: " + name)
    need(len(component_controls) == 2, "both component-key/digest controls executed")
    inputs.recheck()
    report = dict(schema="heptatorch.rankn1466-original35.custody-controls.v1",
        status="PASS_COMPLETE_CUSTODY_AND_COMPONENT_RELOCATION_CONTROLS_ONLY", original_reader_sha256=READER,
        helper_sha256=sha(helper_raw), custody_manifest_sha256=sha(raw), source_files=1786,
        source_bytes=199321578, all_original_bytes_and_modes_read=True, probes=probes,
        component_configuration_sha256=CONFIGURATION, component_inventory=component_proof,
        component_negative_controls=component_controls,
        physical_files_changed=False, all_inputs_unchanged=True, native_executed=False,
        original35_qualified=False, F64_qualified=False, inputs=inputs.records)
    with args.output.open("x") as handle:
        handle.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source_files", "source_bytes", "helper_sha256")}, sort_keys=True))


if __name__ == "__main__":
    main()
