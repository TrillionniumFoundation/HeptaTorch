#!/usr/bin/env python3
"""Bind exact combined builds, unchanged component observers and a real refusal probe."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"


def load(path, name, expected=None):
    import hashlib
    raw = path.read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("complete qualification input identity")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build-pair", "negative-fixture-report", "negative-fixture-readback"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("expected-negative-fixture-sha256", "expected-negative-readback-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    p = load(HERE / "project.py", "combined_qualification_source")
    p.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize and sys.version_info[:2] == (3, 12), "isolated CPython3.12 qualification freeze")
    watched = p.verify_inputs()

    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = p.read(path, expected)
        p.need(path not in watched or watched[path] == raw, "one complete qualification input identity")
        watched[path] = raw
        return raw

    pair = args.build_pair.resolve(strict=True)
    report = json.loads(bind(pair / "report.json"))
    p.need(report["status"] == "PASS_TWO_COLD_BUILDS_ONLY" and report["functions"] == p.function_count()
           and report["source_sha256"] == p.contract()["source_sha256"]
           and report["objects_reused"] is False and report["native_runtime_executed"] is False,
           "complete actual two-cold combined build report")
    builds = [pair / ("native-" + str(number)) for number in (1, 2)]
    hashes = [p.sha(bind(path / "build.json")) for path in builds]
    p.need(hashes == report["build_sha256"], "both entire original cold receipts agree with the pair")
    profile_module = load(HERE.parent / "successor_admission/profile.py", "combined_frozen_qualification_pair", PROFILE)
    profile, physical = profile_module.admit_pair(*builds, p.verify_source, expected_build_sha256=tuple(hashes), bind=bind)
    p.need(all(profile[key] == report[key] for key in ("source_sha256", "native_sha256", "functions"))
           and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"],
           "complete actual combined pair and original800 source ancestry")
    native_path = args.negative_fixture_report.resolve(strict=True)
    reader_path = args.negative_fixture_readback.resolve(strict=True)
    native = json.loads(bind(native_path, args.expected_negative_fixture_sha256))
    reader = json.loads(bind(reader_path, args.expected_negative_readback_sha256))
    p.need(native["status"] == "PASS_ACTUAL_UNKNOWN_SELECTOR_AND_ATOMIC_ROLLBACK_ONLY"
           and reader["status"] == "PASS_NEGATIVE_FIXTURE_AND_ATOMIC_ROLLBACK_READBACK"
           and reader["producer_report_sha256"] == args.expected_negative_fixture_sha256
           and reader["all_frames_and_owners_consumed"] is True
           and reader["complete_original_predicates_replayed"] is True
           and native["all_inputs_unchanged"] is reader["all_inputs_unchanged"] is True
           and reader["cases"] == reader["refusal_frames"] == 2,
           "actual unsupported-selector refusal plus complete independent rollback replay")
    for result in (native, reader):
        p.need(all(result[key] == profile[key] for key in ("source_sha256", "native_sha256", "functions"))
               and result["selector"] == (1 << 64) - 1 and result["expected_status"] == 4,
               "the same actual combined image proves both exact unknown-op fixtures")
    pins_raw = bind(HERE / "component-observers.json", p.contract()["local_inputs"]["component-observers.json"])
    pins = json.loads(pins_raw)
    p.need(pins["schema"] == "heptatorch.integrated-activation1052.component-observers.v1"
           and set(pins["components"]) == set(p.OPERATIONS), "all complete original component observer families")
    for key, row in pins["components"].items():
        binding = p.BINDINGS[key]
        p.need((row["folder"], row["functions"], row["project_sha256"]) ==
               (binding["folder"], binding["functions"], binding["project"]), "exact original component projector")
        folder = HERE.parent / row["folder"]
        for name, digest in row["data_inputs"].items():
            bind(folder / name, digest)
        for role in row["roles"].values():
            bind(folder / role["file"], role["sha256"])
        if key == "logsigmoid":
            raw = bind(folder / row["roles"]["lifecycle"]["file"], row["roles"]["lifecycle"]["sha256"])
            p.need(raw.count(b'native.error([(3,LOGSIGMOID,view),(3,18446744073709551615,view)],4)') == 1,
                   "complete original corrected unknown-op lifecycle fixture")
    for name, digest in pins["shared_execution"].items():
        bind(HERE.parent / "activation_matrix_execution" / name, digest)
    actual = {key: profile[key] for key in ("source_sha256", "native_sha256", "functions")}
    actual["project_sha256"] = p.sha(bind(HERE / "project.py"))
    actual["admission_sha256"] = p.sha(bind(HERE / "admission.py"))
    record = dict(schema="heptatorch.integrated-activation1052.qualification-contract.v1",
        actual=actual, source_contract_sha256=p.sha(bind(HERE / "source-contract.json")),
        observer_pins_sha256=p.sha(pins_raw), derivation_sha256=p.sha(bind(HERE / "derive_components.py")),
        builds=[dict(directory=str(path), sha256=digest) for path, digest in zip(builds, hashes)],
        negative_fixture=dict(producer=dict(path=str(native_path), sha256=args.expected_negative_fixture_sha256),
                              reader=dict(path=str(reader_path), sha256=args.expected_negative_readback_sha256)),
        component_observer_bytes_frozen_before_matrix_execution=True,
        full_three_component_matrices_required=True, native_matrix_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "all complete premeasurement inputs unchanged")
    with (HERE / "qualification-contract.json").open("x") as stream:
        json.dump(record, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(dict(status="FROZEN_ACTUAL_COMBINED_QUALIFICATION_INPUTS_ONLY",
        qualification_contract_sha256=p.sha(p.read(HERE / "qualification-contract.json")),
        **actual, native_matrix_executed=False)), flush=True)


if __name__ == "__main__":
    main()
