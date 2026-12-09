#!/usr/bin/env python3
"""Run the complete frozen Hard1044 physical reader on the actual1009 successor.

Only five metadata sites change: the gate's source/image constants and the
reader's qualifier identity plus qualifier/supervisor paths. Every other
original physical predicate is retained. The live qualifier has a separate
complete three-site inverse and all67 original assertion ASTs.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tools/current_runtime/hard_sigmoid_swish_layout_f32"
CURRENT = ROOT / "tools/current_runtime/canonical1009_activations"
SOURCE = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
IMAGE = "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"
PARENT_SOURCE = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
PARENT_IMAGE = "ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
PINS = {
    "read_record.py": "72f11d706446246819cfce011a0615862c3e033e2d2149da6c2bd11c1d94b9e9",
    "gate.py": "0c9971ed92527f6a6d2637313833911a1f694e1bda045f93b36b9e4260529ec3",
    "qualify.py": "11e51f75b546b6c9a39090fe7eb260f360db8ab869bdd01012caacea959bc007",
    "ci.py": "9eeff6f548164df7604a8e9e9420a12e75ff8d0ad6064217f8bd6bd916e700a4",
    "capture.py": "2fc8a0a832a04aa44f39f9cc980eb691eb3db715fd713b38bca43f3c588a59df",
    "capture_common.py": "05c1fe6b1dfe7ca3f6b201c93fcd1411c1ec958805a640906f4c3ec4e0b41477",
}
QUALIFIER = "b655c9ab22e4a8828b2248346bd4fe08256ba1cf98fd027f78649ab65291e48d"
SUPERVISOR = "7656dc6797c75b68a5df7294edeb6f4168e1fe6aa913cdb14fed734d0e1e02bd"
PROJECT = "ae047a3ad9414f49aa48db937dfcbe70f03a5f9de5fa054e0bd0f7c57501a419"
CONTRACT = "a93348e2254e511154cb3a4e15908878ad21a5874aa6d0b2fa59b84cbfb4b8b6"
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
PROFILE_INPUTS = "352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd"
GATE_EDITS = [
    ("SOURCE='96df054b083da006fee88bf0a81d9d5f02c2171b8583c12a788ec489826453d8'\n",
     "SOURCE='" + SOURCE + "'\n"),
    ("IMAGE='2ddf095f67e6b4986d8a4cb4d97d93f26658dcb5ad13917345fac142b5258103'\n",
     "IMAGE='" + IMAGE + "'\n"),
]
READER_EDITS = [
    ("QUALIFIER='" + PINS["qualify.py"] + "'\n", "QUALIFIER='" + QUALIFIER + "'\n"),
    ("str(HERE/'qualify.py')", "str(ROOT/'tools/current_runtime/canonical1009_activations/qualify_hard1044.py')"),
    ("str(HERE/'ci.py')", "str(ROOT/'tools/current_runtime/canonical1009_activations/run_hard1044_v2.py')"),
]
QUALIFIER_EDITS = [
    ('        raise ValueError("qualification requires assertions")\n',
     '        raise ValueError("qualification requires assertions")\n'
     '    if not getattr(args, "second_build", None) or not getattr(args, "predecessor_build", None):\n'
     '        raise ValueError("both independent1009 builds and actual972 predecessor are required")\n'),
    ("    admission = (source_admission or project.verify)(args.parent_source.read_bytes(), source)\n",
     "    admission = (source_admission or project.verify_hard_gate)(args.parent_source.read_bytes(), source)\n"),
    ('    capture_module = load(HERE / "capture.py", "hard_activation_actual_capture")\n',
     '    capture_module = load(runtime / "hard_sigmoid_swish_layout_f32/capture.py", "hard_activation_actual_capture")\n'),
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def raw_source(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path
         and path.is_file() and path.stat().st_nlink == 1, "canonical single-link source input")
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
         "whole source read remains physically stable")
    need(expected is None or sha(raw) == expected, "entire fixed source SHA256: " + str(path))
    return raw


def module(raw, path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def definitions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node).encode()
            for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def assertions(raw):
    return [ast.dump(node, include_attributes=False) for node in ast.walk(ast.parse(raw))
            if isinstance(node, ast.Assert)]


def inverse(actual, edits):
    value = actual
    for before, after in reversed(edits):
        before, after = before.encode(), after.encode()
        need(value.count(after) == 1, "one complete inverse metadata site")
        value = value.replace(after, before, 1)
    return value


def derive(original, edits, allowed_changed):
    value = original
    for before, after in edits:
        before, after = before.encode(), after.encode()
        need(before != after and value.count(before) == 1 and after not in value,
             "one exact forward metadata site")
        value = value.replace(before, after, 1)
    need(inverse(value, edits) == original, "complete original file recovered byte-exact")
    old, new = definitions(original), definitions(value)
    need(old.keys() == new.keys(), "every complete original definition remains")
    changed = sorted(name for name in old if old[name] != new[name])
    need(changed == sorted(allowed_changed), "only explicitly declared definitions may change")
    need(assertions(value) == assertions(original), "all original explicit assertion ASTs unchanged")
    compile(value, "<explicit-hard-successor-reader>", "exec", dont_inherit=True, optimize=0)
    proof = dict(original_sha256=sha(original), derived_sha256=sha(value),
        edits=[dict(before=before, after=after, count=1) for before, after in edits],
        whole_file_inverse_exact=True, changed_definitions=changed,
        unchanged_definition_sha256={name:sha(body) for name, body in old.items() if new[name] == body},
        original_assertion_ASTs_preserved=len(assertions(original)))
    return value, proof


def source_controls():
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,
         "isolated unoptimized stdlib-only source controls")
    original = {name:raw_source(ORIGINAL / name, digest) for name, digest in PINS.items()}
    gate, gate_proof = derive(original["gate.py"], GATE_EDITS, [])
    reader, reader_proof = derive(original["read_record.py"], READER_EDITS, ["process_admission"])
    qualifier, qualifier_proof = derive(original["qualify.py"], QUALIFIER_EDITS, ["qualify"])
    need(qualifier == raw_source(CURRENT / "qualify_hard1044.py", QUALIFIER)
         and len(assertions(qualifier)) == 67, "entire actual live qualifier and all67 original assertions")
    supervisor = raw_source(CURRENT / "run_hard1044_v2.py", SUPERVISOR)
    old_defs, current_defs = definitions(original["ci.py"]), definitions(supervisor)
    supervisor_proof = {}
    for name in ("identity", "process", "recheck"):
        need(old_defs[name] == current_defs[name], "entire frozen supervisor definition retained: " + name)
        supervisor_proof[name] = sha(old_defs[name])
    rejections = []
    for label, raw, edits in (("gate", gate, GATE_EDITS), ("reader", reader, READER_EDITS),
                              ("qualifier", qualifier, QUALIFIER_EDITS)):
        for index, (_, after) in enumerate(edits):
            damaged = raw.replace(after.encode(), b"", 1)
            try:
                inverse(damaged, edits)
            except (ValueError, AssertionError):
                rejections.append(dict(file=label, removed_site=index))
            else:
                raise AssertionError("removed complete metadata/source site accepted")
    need(len(rejections) == 8, "all five reader/gate metadata and three qualifier sites reject removal")
    watched = {str(ORIGINAL / name):digest for name, digest in PINS.items()}
    watched.update({str(CURRENT / "qualify_hard1044.py"):QUALIFIER,
                    str(CURRENT / "run_hard1044_v2.py"):SUPERVISOR,
                    str(Path(__file__).resolve()):sha(raw_source(Path(__file__).resolve()))})
    for path, digest in watched.items():
        raw_source(Path(path), digest)
    proof = dict(schema="heptatorch.successor-hard1044.source-derivations.v1",
        status="PASS_SOURCE_METADATA_CONTROLS_ONLY", gate=gate_proof, reader=reader_proof,
        qualifier=qualifier_proof, original_supervisor_definition_sha256=supervisor_proof,
        fixed_source_inputs=watched, metadata_sites=5, qualifier_sites=3,
        removed_sites_rejected=rejections, original67_live_assertions_preserved=True,
        original_physical_predicates_removed=False, original_matrix_cases=1044,
        original_total_backwards=814, original_view_backwards=282, original_elements=18184,
        original_expected_entities=2935, native_execution_performed=False, Torch_executed=False,
        qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return gate, reader, proof


def outer_admission(args, inputs):
    terminal_raw = inputs.bind(args.outer_terminal_status, args.expected_outer_terminal_sha256)
    terminal = json.loads(terminal_raw)
    need(terminal["job_id"] == args.expected_outer_job_id
         and terminal["state"] == "succeeded" and type(terminal["exit_code"]) is int
         and terminal["exit_code"] == 0 and terminal["cancelled"] is False and terminal["timed_out"] is False
         and terminal["output_complete"] is True and terminal["output_durable"] is True
         and terminal["terminal_publication_confirmed"] is True,
         "actual successful outer supervisor terminal; failed earlier runs remain failed")
    streams = {}
    for name, path in (("stdout", args.outer_stdout), ("stderr", args.outer_stderr)):
        raw = inputs.bind(path)
        need(terminal["log_synced"][name] is True and terminal["log_truncated"][name] is False
             and terminal["log_errors"][name] is None
             and terminal["log_bytes"][name]["seen"] == terminal["log_bytes"][name]["stored"] == len(raw),
             "both actual complete durable outer streams")
        streams[name] = dict(path=str(path), bytes=len(raw), sha256=sha(raw))
        if name == "stdout":
            lines = raw.decode().splitlines()
            need(lines and json.loads(lines[-1]) == dict(status="PASS_ACTUAL_HARD1044_LIVE_ONLY",
                 cases=1044, backward_cases=814, native_sha256=IMAGE),
                 "outer supervisor itself reached the exact actual1044-scope live terminal")
        else:
            need(raw == b"", "actual successful supervisor stderr is empty")
    return dict(job_id=terminal["job_id"], terminal_sha256=sha(terminal_raw), streams=streams,
                actual_outer_exit_code=0, earlier_failed_outer_status_reclassified=False)


def read(args):
    gate_raw, reader_raw, derivation = source_controls()
    need(not args.output.exists(), "new complete readback output required")
    admission_dir = args.output.with_name(args.output.name + "-admission")
    need(not admission_dir.exists() and not admission_dir.is_relative_to(args.recorded_output),
         "new reader-admission artifacts outside original captured records")
    admission_dir.mkdir(parents=True, exist_ok=False)
    artifacts = {"derived-gate.py":gate_raw, "derived-read-record.py":reader_raw,
                 "source-derivations.json":encoded(derivation)}
    for name, raw in artifacts.items():
        with (admission_dir / name).open("xb") as stream:
            stream.write(raw)
    support = module(raw_source(ORIGINAL / "capture_common.py", PINS["capture_common.py"]),
                     ORIGINAL / "capture_common.py", "capture_common")
    inputs = support.Inputs()
    for path, digest in derivation["fixed_source_inputs"].items():
        inputs.bind(Path(path), digest)
    for name, raw in artifacts.items():
        inputs.bind(admission_dir / name, sha(raw))
    module(raw_source(ORIGINAL / "capture.py", PINS["capture.py"]), ORIGINAL / "capture.py", "capture")
    gate = module(gate_raw, ORIGINAL / "gate.py", "gate")
    saved = module(reader_raw, ORIGINAL / "read_record.py", "successor_hard1044_complete_saved_reader")
    # The original audit hook also covers the independent source/build admission.
    sys.addaudithook(saved.forbid)
    need(gate.SOURCE == saved.SOURCE == SOURCE and gate.IMAGE == saved.IMAGE == IMAGE
         and saved.PARENT_IMAGE == PARENT_IMAGE, "only the declared exact successor image identities change")
    outer = outer_admission(args, inputs)
    intent = support.parse(inputs.bind(args.execution_directory / "intent.json"))
    argv = intent["argv"]
    names = ["repository", "build", "parent-source", "install-report", "output", "predecessor-build", "second-build"]
    need(len(argv) == 18 and argv[4::2] == ["--" + name for name in names],
         "the complete real original seven argument roles")
    values = dict(zip(names, argv[5::2], strict=True))
    need(Path(values["repository"]).resolve(strict=True) == ROOT
         and Path(values["output"]).resolve(strict=True) == args.recorded_output,
         "the actual captured output and repository roles")
    inputs.bind(Path(values["parent-source"]), PARENT_SOURCE)
    inputs.bind(Path(values["predecessor-build"]) / "runtime.hepta", PARENT_SOURCE)
    inputs.bind(Path(values["predecessor-build"]) / "heptatorch", PARENT_IMAGE)
    profile_path = ROOT / "tools/current_runtime/successor_admission/profile.py"
    profile_raw = inputs.bind(profile_path, PROFILE)
    inputs.bind(profile_path.with_name("frozen-inputs.json"), PROFILE_INPUTS)
    profile_module = module(profile_raw, profile_path, "successor_hard1044_pair_reader")
    project_raw = inputs.bind(CURRENT / "project.py", PROJECT)
    inputs.bind(CURRENT / "source-contract.json", CONTRACT)
    project = module(project_raw, CURRENT / "project.py", "successor_hard1044_complete_source")
    profile, physical = profile_module.admit_pair(Path(values["build"]), Path(values["second-build"]),
        project.verify_source, expected_build_sha256=(args.expected_first_build_sha256,
                                                     args.expected_second_build_sha256), bind=inputs.bind)
    need(profile["source_sha256"] == SOURCE and profile["native_sha256"] == IMAGE
         and profile["functions"] == 1009 and profile["units"] == 21
         and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True,
         "the same actual1009 source and complete original800 inverse with both physical cold builds")
    for name, value in (("profile.json", profile), ("two-cold-admission.json", physical),
                        ("outer-admission.json", outer)):
        path = admission_dir / name
        with path.open("xb") as stream:
            stream.write(encoded(value))
        inputs.bind(path)
    # Reuse the unchanged original Inputs object, augmented with the actual
    # adapter/derivations/source/pair/outer records. No bind/finish predicate is replaced.
    calls = []
    def all_bound_inputs():
        need(not calls, "one original complete reader input domain")
        calls.append(True)
        return inputs
    saved.Inputs = all_bound_inputs
    result = saved.run(types.SimpleNamespace(recorded_output=args.recorded_output,
        execution_directory=args.execution_directory, output=args.output))
    need(len(calls) == 1 and result["status"] == "PASS_SERIALIZED_RECORDS"
         and result["source_sha256"] == SOURCE and result["native_sha256"] == IMAGE
         and result["cases"] == 1044 and result["backward_cases"] == 814
         and result["complete_file_and_owner_census_verified"] is True
         and result["native_or_Torch_or_compiler_executed"] is False,
         "the whole frozen physical readback completed with every original predicate")
    live = support.parse(inputs.bind(args.recorded_output / "report.json"))
    need(live["view_backward_cases"] == 282 and live["backward_cases"] == 814,
         "both original view282 and total814 backward denominators")
    inputs.finish()
    summary = dict(schema="heptatorch.successor-hard1044.complete-physical-readback.v1",
        status="PASS_COMPLETE_ORIGINAL_HARD1044_PHYSICAL_READBACK",
        source_sha256=SOURCE, native_sha256=IMAGE, functions=1009, units=21,
        cases=1044, backward_cases=814, view_backward_cases=282,
        original67_live_assertions_preserved=True, whole_live_qualifier_inverse_verified=True,
        original_reader_full_file_inverse_verified=True, original_gate_full_file_inverse_verified=True,
        original_reader_report_sha256=sha(inputs.bind(args.output / "readback.json")),
        source_derivations_sha256=sha(encoded(derivation)),
        common_two_cold_admission_sha256=sha(encoded(physical)),
        outer_supervisor=outer, all_inputs_unchanged=True,
        original_physical_predicates_removed=False, complete_numerical_predicates_replayed=False,
        native_or_Torch_or_compiler_executed=False, earlier_failed_outer_status_reclassified=False,
        full_pytorch_rewrite_complete=False)
    with (args.output / "successor-admission.json").open("xb") as stream:
        stream.write(encoded(summary))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    controls = commands.add_parser("controls")
    controls.add_argument("--output", type=Path, required=True)
    reader = commands.add_parser("read")
    for name in ("recorded-output", "execution-directory", "output", "outer-terminal-status",
                 "outer-stdout", "outer-stderr"):
        reader.add_argument("--" + name, type=lambda value:Path(value).resolve(), required=True)
    for name in ("expected-outer-terminal-sha256", "expected-outer-job-id",
                 "expected-first-build-sha256", "expected-second-build-sha256"):
        reader.add_argument("--" + name, required=True)
    args = parser.parse_args()
    if args.command == "controls":
        _, _, result = source_controls()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as stream:
            stream.write(encoded(result))
    else:
        result = read(args)
    print(json.dumps(dict(status=result["status"], native_execution_performed=False,
                         original_physical_predicates_removed=False)), flush=True)


if __name__ == "__main__":
    main()
