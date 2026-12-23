#!/usr/bin/env python3
"""Run exact common Owner-successor source admission before any compiler or native process."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

FIXED = json.loads("{\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/fixture-input.json\",\"blob_sha\":\"3acfe5f004f2d4892a2b99f61b906941a63a6d90\",\"bytes\":145292,\"sha256\":\"ca9ceac827aa95138d33cc772bad6e7e91d3aba4192ce3384798dca13ac83f36\"},\"prepare_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/prepare-derivation.json\",\"blob_sha\":\"1f31c9c5e2543e95d6c9dd92c772cc8afd0a5a1c\",\"bytes\":11572,\"sha256\":\"8098d9d3908a7b53dde312cac5c85a3db35653d2b067571da4f2444dc61f4c77\"},\"build_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/build-derivation.json\",\"blob_sha\":\"aca1112783e7a51742f31c64f8f10bffdbe8bea4\",\"bytes\":7054,\"sha256\":\"722063ac2b0502cc7d0450d31d7dfa7c6439ca931b9de886def6e871fa6456f6\"},\"gate_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/gate-derivation.json\",\"blob_sha\":\"134f4523a3a2e60857e3e3e664eca7a92b6ca1a4\",\"bytes\":4452,\"sha256\":\"547453c41d010f02ffba9c07766afd42f122ab2aec2c25c9a040cdbed3650039\"},\"fixture_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/fixture-derivation.json\",\"blob_sha\":\"33e1b5aa10082c1b0479f88dc84f24574e19bef8\",\"bytes\":282641,\"sha256\":\"0dd19c32e4dfaa063d1d33dbbf008f99138f08829b295b326b67d2330dacf95d\"},\"portable_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/portable-identity-derivation.json\",\"blob_sha\":\"024a7a649dc73cfec74eaeb3dbaa3bd7642d71c3\",\"bytes\":4441,\"sha256\":\"dd3a27aaafc8b28a9d3a3be7370428f5b28df417ec79782f82970413eb01c065\"},\"probe_composer_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/probe-composer-derivation.json\",\"blob_sha\":\"7f9464659e1e8d7bda2acf2991952666aaa056ef\",\"bytes\":3081,\"sha256\":\"a3f34151383d85a77e38ca2038c846a38f2319ceaff84ca1a15cf59d23350fd8\"}}")
PREFIX = "continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/"
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")


def need(ok, label):
    if not ok:
        raise ValueError(label)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique complete JSON field")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def physical(path, maximum):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete regular source file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and 0 <= before.st_size <= maximum,
             "bounded whole physical source file")
        raw = stream.read(maximum + 1)
        need(stream.read(1) == b"" and len(raw) == before.st_size, "complete source file EOF")
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields),
         "physical source file unchanged during whole read")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key: getattr(after, key) for key in fields})


def replay(before, after, edits):
    raw = before
    for edit in edits:
        left, right = edit["before"].encode(), edit["after"].encode()
        at = edit["offset_in_current_before_bytes"]
        need(type(at) is int and at >= 0 and raw[at:at + len(left)] == left
             and raw.count(left) == 1, "complete unique forward literal")
        raw = raw[:at] + right + raw[at + len(left):]
    need(raw == after, "entire forward program endpoint")
    for edit in reversed(edits):
        left, right = edit["before"].encode(), edit["after"].encode()
        at = edit["offset_in_current_after_bytes"]
        need(type(at) is int and at >= 0 and raw[at:at + len(right)] == right,
             "complete inverse literal")
        raw = raw[:at] + left + raw[at + len(right):]
    need(raw == before, "entire inverse original endpoint")


def run(root, input_pin, owner_report_path, output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "actual isolated CPython3.12 execution")
    root = Path(root).resolve(strict=True)
    raw, unused = physical(root / input_pin["path"], 1 << 20)
    need(identity(raw) == wanted(input_pin), "whole pipeline-input identity")
    I = decode(raw)
    need(I["schema"] == "heptatorch.scalar-index-owner-repair.pipeline-source-input.v1"
         and I["fixed"] == FIXED, "exact current Owner pipeline source declaration")
    registry, facts, raws = {}, {}, {}
    for pin in I["files"]:
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS), "exact physical registry pin")
        need(pin["path"] not in registry, "one source registry row per path")
        registry[pin["path"]] = pin
    def read(pin):
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS)
             and registry.get(pin["path"]) == pin, "exact bound source input")
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and all(part not in (".", "..", "") for part in rel.parts), "normalized source path")
        raw, fact = physical(root / rel, 3 << 20)
        need(identity(raw) == wanted(pin), "all three complete fixed source identities")
        need(pin["path"] not in facts or facts[pin["path"]] == fact,
             "every repeated source read is physically unchanged")
        facts[pin["path"]], raws[pin["path"]] = fact, raw
        return raw
    compiled = []
    for pin in I["files"]:
        raw = read(pin)
        if pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(I["program"] in I["files"] and root / I["program"]["path"] == Path(__file__).resolve(strict=True),
         "entire actual executing pipeline coordinator is declared")
    fixture_raw = read(FIXED["fixture"])
    fixture = decode(fixture_raw)
    need(fixture["schema"] == "heptatorch.scalar-index-owner-repair.native-fixture-input.v1"
         and fixture["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE",
         "new explicit native fixture remains unqualified")
    need(all(registry.get(pin["path"]) == pin for pin in fixture["files"]),
         "all complete native fixture inputs are in the actual SOURCE checkout")
    routes = []
    for role in ("prepare_proof", "build_proof", "gate_proof", "fixture_proof",
                 "portable_proof", "probe_composer_proof"):
        proof = decode(read(FIXED[role]))
        before, after = read(proof["before"]), read(proof["after"])
        replay(before, after, proof["ordered_literal_edits"])
        routes.append(dict(role=role, before=proof["before"], after=proof["after"],
                           complete_literal_edits=len(proof["ordered_literal_edits"]),
                           whole_forward=identity(after), whole_inverse=identity(before)))
    need([row["complete_literal_edits"] for row in routes] == [16, 15, 9, 11, 1, 1],
         "all53 complete original code/fixture literal routes")
    loaded = []
    def module(pin, label):
        raw = read(pin)
        value = types.ModuleType(label)
        value.__file__ = str(root / pin["path"])
        exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
        loaded.append(pin)
        return value
    prepare = module(fixture["programs"]["prepare"], "owner_pipeline_actual_prepare")
    build = module(fixture["programs"]["build"], "owner_pipeline_actual_build")
    gate = module(fixture["programs"]["gate"], "owner_pipeline_actual_outer_gate")
    admission = module(fixture["dependencies"]["union_source_admission"], "owner_pipeline_actual_source_admission")
    portable = module(fixture["dependencies"]["portable"], "owner_pipeline_actual_portable")
    composer = module(fixture["dependencies"]["candidate_probe_composer"], "owner_pipeline_actual_probe_composer")
    owner_program = module(fixture["dependencies"]["owner_source_controls"], "owner_pipeline_actual_source_controls")
    need(len(loaded) == 7 and all(value.ROOT == root for value in (prepare, build)),
         "all seven complete helper imports and their actual repository roots")
    need(gate.PREFIX == PREFIX and PREFIX + "fixture-input.json" == FIXED["fixture"]["path"],
         "actual gate file-open prefix points at this exact successor fixture")
    gate_raw, gate_fact = gate.fixed(root, FIXED["fixture"])
    need(gate_raw == fixture_raw and gate.decode(gate_raw) == fixture,
         "original gate fixed/decode functions really read the new complete fixture")
    controls = []
    wrong = dict(FIXED["fixture"], sha256="0" * 64)
    try:
        gate.fixed(root, wrong)
    except AssertionError as error:
        need("whole source three identities" in str(error), "exact original wrong-hash gate rejection")
        controls.append(dict(name="actual-gate-fixed-rejects-wrong-complete-fixture-SHA",
                             status="REJECTED", exception_type=type(error).__name__, complete_error=str(error)))
    else:
        raise ValueError("actual gate accepted a wrong fixture SHA")
    owner_report_path = Path(owner_report_path).absolute()
    need(owner_report_path.parent == output.parent / "owner-controls"
         and owner_report_path.name == "source-report.json", "same-job fresh owner SOURCE output path")
    owner_raw, owner_fact = physical(owner_report_path, 1 << 24)
    owner = decode(owner_raw)
    need(owner["schema"] == "heptatorch.scalar-index-owner-repair.actual-source-admission.v1"
         and owner["status"] == "PASS_ACTUAL_SCALAR_INDEX_OWNER_CPYTHON_SOURCE_ONLY"
         and owner["source_input"] == fixture["owner_source_input"]
         and owner["component"] == fixture["owner_component"]
         and owner["actual_CPython"] is True and owner["actual_HIA_compiler"] is False
         and owner["actual_native"] is False and owner["actual_Torch"] is False
         and owner["primary_present"] is False and owner["complete_retention_errors"] == []
         and owner["portable_rejection_control_count"] == 9
         and owner["source_classifier_control_count"] == 76
         and owner["source_classifier_positive_count"] == 7
         and owner["source_classifier_fallback_count"] == 69
         and owner["original_plan_pin_boundary_control_count"] == 10
         and owner["complete_source_input_count"] == 99,
         "whole fresh actual standalone Owner SOURCE including all95 controls")
    for row in owner["complete_source_inputs"]:
        pin = row["pin"]
        read(pin)
        need(facts[pin["path"]]["physical"] == row["physical"],
             "actual prior Owner SOURCE ran against these exact same physical checkout files")
    route_report = admission.verify_union(root, fixture["union_source_inputs"])
    need(route_report["schema"] == "heptatorch.scalar-index-owner-repair.actual-parent-source-admission.v1"
         and route_report["status"] == "PASS_ACTUAL_CPYTHON_SOURCE_ONLY"
         and route_report["candidate_owner_component"] == fixture["owner_component"]
         and route_report["source_construction"] == fixture["source_construction"]
         and route_report["exact_owner_successor_verified"] is True
         and route_report["original_Owner_unchanged"] is False
         and route_report["all63_non_owner_units_unchanged"] is True
         and route_report["whole_four_parent_inverses_and_owner_inverse_verified"] is True
         and len(route_report["whole_parent_routes"]) == 256
         and len(route_report["complete_current_owner_routes"]) == 64
         and route_report["main"]["all_calls"] == 45477
         and route_report["main"]["external_calls"] == 31888,
         "actual independent complete original four-parent plus exact Owner admission")
    for declared in route_report["complete_input_pins"]:
        need(declared["path"] in registry
             and all(registry[declared["path"]][key] == declared[key] for key in PIN_FIELDS),
             "every unchanged parent-reader input is in the complete physical registry")
    for row in route_report["complete_owner_source_admission"]["complete_source_inputs"]:
        need(facts[row["pin"]["path"]]["physical"] == row["physical"],
             "independent full Owner admission used the same complete original files")
    wrong = dict(fixture["union_source_inputs"], sha256="0" * 64)
    try:
        admission.verify_union(root, wrong)
    except ValueError as error:
        need(str(error) == "all three whole successor input identities",
             "exact source-admission input SHA rejection")
        controls.append(dict(name="actual-source-admission-rejects-wrong-input-SHA",
                             status="REJECTED", exception_type=type(error).__name__, complete_error=str(error)))
    else:
        raise ValueError("successor admission accepted a wrong source-input SHA")
    need(len(controls) == 2, "both real unchanged-boundary input rejections")
    saved = {}
    for name, value in (("complete-source-readmission.json", route_report),
                        ("complete-code-fixture-routes.json", routes)):
        raw = encode(value)
        need(len(raw) <= 1 << 26, "whole bounded supplemental source report")
        path = output / name
        with path.open("xb") as stream:
            need(stream.write(raw) == len(raw), "complete source supplemental write")
            stream.flush()
            os.fsync(stream.fileno())
        reread, fact = physical(path, 1 << 26)
        need(reread == raw, "whole original supplemental readback")
        saved[name] = fact
    before_facts = copy.deepcopy(facts)
    for pin in I["files"]:
        read(pin)
    need(facts == before_facts and len(facts) == len(registry),
         "all complete inputs unchanged after actual source execution")
    need(physical(owner_report_path, 1 << 24) == (owner_raw, owner_fact),
         "whole prior fresh Owner SOURCE report remains unchanged")
    return dict(schema="heptatorch.scalar-index-owner-repair.actual-pipeline-source.v1",
        status="PASS_ACTUAL_OWNER_SUCCESSOR_PIPELINE_SOURCE_ONLY",
        pipeline_input=input_pin, fixture=FIXED["fixture"], complete_inputs=I["files"],
        complete_physical_readbacks=[facts[path] for path in sorted(facts)],
        complete_input_count=len(facts), complete_compiled_python=compiled,
        compiled_python_count=len(compiled), complete_imported_helpers=loaded,
        actual_imported_helper_count=len(loaded), complete_literal_routes=routes,
        complete_gate_fixed_fixture=gate_fact, actual_gate_prefix=gate.PREFIX,
        complete_input_rejection_controls=controls, input_rejection_control_count=len(controls),
        complete_fresh_owner_source_report=owner_fact,
        complete_source_readmission_outputs=saved,
        complete_parent_routes=256, changed_owner_parent_routes=4,
        complete_current_owner_routes=64, unchanged_units=63,
        main=dict(all_calls=45477,external_calls=31888,definitions=4047,exports=4030),
        probe=dict(all_calls=45485,external_calls=31895,definitions=4048),
        same_job_original_owner_source_controls=95,
        complete_baseline_SOURCE_admission_code_preserved=True,
        exact_versioned_Owner_and_probe_support_guards=True,
        original_compiler_linker_ELF_stack_limits_preserved=True,
        source_method_replies_are_explicit_fixtures=True,
        actual_CPython=True,actual_HIA_compiler=False,actual_native=False,actual_Torch=False,
        numerical_qualification_transferred=False,full_PyTorch_qualification=False,
        primary_present=False,complete_retention_errors=[])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--owner-source-report", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repository).resolve(strict=True)
    out = Path(args.output).absolute()
    need(out == out.resolve() and not out.exists(), "fresh pipeline SOURCE output directory")
    out.mkdir(parents=True)
    report = dict(schema="heptatorch.scalar-index-owner-repair.actual-pipeline-source.v1",
        status="FAIL", actual_CPython=True,actual_HIA_compiler=False,actual_native=False,actual_Torch=False,
        primary_present=False,complete_retention_errors=[])
    primary = None
    try:
        raw, unused = physical(root / args.input, 1 << 20)
        need(identity(raw)["sha256"] == args.input_sha256, "whole caller pipeline-input SHA")
        pin = dict(path=args.input, **identity(raw))
        report = run(root, pin, args.owner_source_report, out)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        try:
            raw = encode(report)
            path = out / "source-report.json"
            with path.open("xb") as stream:
                need(stream.write(raw) == len(raw), "complete pipeline SOURCE terminal write")
                stream.flush()
                os.fsync(stream.fileno())
            need(physical(path, 1 << 26)[0] == raw, "whole pipeline SOURCE terminal readback")
            print(json.dumps(dict(status=report["status"], complete_report=identity(raw),
                                  actual_CPython=True,actual_HIA_compiler=False,
                                  actual_native=False,actual_Torch=False),sort_keys=True))
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete pipeline SOURCE retention also failed: " + repr(error))
            else:
                raise


if __name__ == "__main__":
    main()
