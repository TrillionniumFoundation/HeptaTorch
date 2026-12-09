#!/usr/bin/env python3
"""Reapply every original public F64 predicate to complete physical observations."""
import argparse
import ast
import json
import os
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from observation_common import Inputs, encoded, need, parse, regular, save_new, sha
from observation import QUALIFIER

STREAMS = ("oracle-inputs.bin", "torch-outputs.bin", "native-outputs.bin",
           "strict-torch-mismatches.jsonl", "rne-deviations.jsonl")


def entity(inputs, record, snapshot=None):
    need(set(record) == {"path", "bytes", "sha256", "mode"}
         and Path(record["path"]).is_absolute(), "complete absolute actual entity record")
    raw = inputs.bind(Path(record["path"]), record["sha256"])
    need(inputs.files[record["path"]] == record and len(raw) == record["bytes"], "exact actual entity mode and bytes")
    if snapshot is not None:
        need(inputs.bind(snapshot, record["sha256"]) == raw, "full supervisor entity snapshot equals actual source")
    return raw


def process_admission(recorded, execution, inputs):
    intent = parse(inputs.bind(execution / "intent.json"))
    process = parse(inputs.bind(execution / "process.json"))
    context = parse(inputs.bind(recorded / "observation/context.json"))
    actual = context["actual_process"]
    argv = intent["argv"]
    names = ["parent", "parent-source", "build", "second-build", "install-report", "output"]
    need(len(argv) == 16 and argv[1:3] == ["-I", "-B"]
         and argv[3] == str(HERE / "qualify.py")
         and argv[4::2] == ["--" + name for name in names], "complete original actual public qualifier argv")
    values = dict(zip(names, argv[5::2]))
    need(all(Path(value).is_absolute() for value in values.values())
         and values["output"] == str(recorded)
         and values["install-report"] == str(ROOT / "build/pytorch-install.json"), "exact actual positional file roles")
    environment = dict(PATH="/bin:/usr/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8",
        ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
        TORCHINDUCTOR_CACHE_DIR=str(recorded / "reference-custody/torchinductor-cache"))
    need(intent["schema"] == "heptatorch.current-f64-tensor.reference-intent.v1"
         and intent["cwd"] == str(ROOT) and intent["environment"] == environment
         and intent["timeout_seconds"] == 1800 and intent["started"] is False
         and intent["stdout_EOF"] is intent["stderr_EOF"] is False,
         "complete pre-spawn process intent with original strict environment")
    need(all(process[key] == value for key, value in intent.items()
             if key not in {"started", "stdout_EOF", "stderr_EOF"})
         and process["started"] is True and process["exit_code"] == 0
         and process["timed_out"] is process["forced_cleanup"] is False
         and process["stdout_EOF"] is process["stderr_EOF"] is True
         and type(process["pid"]) is int and process["pid"] > 0
         and type(process["seconds"]) in (int, float) and process["seconds"] >= 0,
         "same actual process completed normally with both physical EOF streams")
    python = entity(inputs, intent["python"])
    script = entity(inputs, intent["script"])
    need(python[:4] == b"\x7fELF" and intent["python"]["mode"] & 0o111
         and sha(script) == QUALIFIER and intent["script"]["path"] == argv[3]
         and Path(argv[0]).resolve(strict=True) == Path(intent["python"]["path"]), "actual pinned interpreter and qualifier")
    supervisor = intent["supervisor"]
    need(supervisor["name"] == "supervisor" and supervisor["environment"] is None
         and supervisor["flags"]["optimize"] == 0 and supervisor["script"]["path"] == str(HERE / "ci.py"),
         "actual original unoptimized CI supervisor")
    supervisor_python = entity(inputs, supervisor["python"], execution / "supervisor-python.bin")
    entity(inputs, supervisor["script"], execution / "supervisor-script.py")
    need(supervisor_python[:4] == b"\x7fELF" and supervisor["python"]["mode"] & 0o111,
         "complete original supervisor interpreter")
    flags = dict(isolated=1, no_site=0, no_user_site=1, ignore_environment=1, dont_write_bytecode=1, optimize=0)
    for observed in (context["initial_process"], actual):
        need(observed["schema"] == "heptatorch.pinned-reference.actual-process.v1"
             and observed["name"] == "fixed_reference" and observed["pid"] == process["pid"]
             and observed["ppid"] == supervisor["pid"] and observed["argv"] == argv
             and observed["cwd"] == str(ROOT) and observed["environment"] == environment
             and observed["python"] == intent["python"] and observed["script"] == intent["script"]
             and observed["flags"] == flags, "actual in-process reference identity equals outer supervised intent")
    streams = {}
    for name in ("stdout", "stderr"):
        raw = inputs.bind(execution / ("runner." + name), process[name + "_sha256"])
        need(len(raw) == process[name + "_bytes"], "complete actual child " + name)
        streams[name] = raw
    need(streams["stderr"] == b"", "actual strict child stderr is empty")
    for role, path in [("observation_manifest", recorded / "observation/manifest.json"),
                       ("qualification_report", recorded / "result.json")]:
        record = process[role]
        need(isinstance(record, dict) and set(record) == {"path", "bytes", "sha256"}
             and record["path"] == str(path), "outer receipt binds exact complete output role: " + role)
        raw = inputs.bind(path, record["sha256"])
        need(len(raw) == record["bytes"], "complete outer bound output entity")
    manifest = parse(inputs.bind(execution.parent / "input-manifest.json"))
    need(manifest["schema"] == "heptatorch.current-f64-tensor.original279-inputs.v1", "complete pre-run input freeze")
    snapshots = set()
    for original, record in manifest["files"].items():
        need(Path(original).resolve(strict=True) == Path(record["path"])
             and record["snapshot"] == "inputs/" + record["sha256"] + ".bin", "exact original source/snapshot role")
        current = entity(inputs, {key: record[key] for key in ("path", "bytes", "sha256", "mode")})
        snapshot = execution.parent / record["snapshot"]
        need(inputs.bind(snapshot, record["sha256"]) == current
             and inputs.files[str(snapshot)]["mode"] == 0o400, "complete original immutable input bytes")
        snapshots.add(record["snapshot"])
    need({str(p.relative_to(execution.parent)) for p in (execution.parent / "inputs").iterdir()} == snapshots,
         "complete exact input snapshot file census")
    args = SimpleNamespace(**{name.replace("-", "_"): Path(value) for name, value in values.items()})
    return args, process, streams, dict(actual_process_verified=True, actual_supervisor_intent_verified=True,
             actual_environment_transition_verified=True, full_supervisor_entities_verified=True,
             all_original_input_snapshots_verified=True, frozen_input_count=len(manifest["files"]))


def derive(source):
    edits = [
        ("observation_state = observation.begin(REPOSITORY, a.output, a.install_report, __file__)",
         "observation_state = observation.begin_replay(REPOSITORY, a.output, a.install_report, __file__, a.recorded_output)"),
        ('_, provenance = prod.observe(REPOSITORY, a.output / "oracle", a.install_report, [])',
         '_, provenance = observation_state.replay_provenance()'),
        ("    import torch\n    torch = observation_state.wrap_torch(torch)\n",
         "    torch = observation_state.replay_torch()\n"),
        ('profile = load(RUNTIME / "f64_packet_exha_amd/profile_guard.py", "exha_amd_profile_guard").observe(a.output / "profile")',
         'profile = observation_state.replay_profile()'),
    ]
    derived = source
    for before, after in edits:
        need(derived.count(before) == 1, "one declared original I/O role")
        derived = derived.replace(before, after, 1)
    restored = derived
    for before, after in reversed(edits):
        need(restored.count(after) == 1, "one declared inverse I/O role")
        restored = restored.replace(after, before, 1)
    need(restored == source, "entire original qualification source restored by inverse")
    original_asserts = [ast.dump(node, include_attributes=False) for node in ast.walk(ast.parse(source))
                        if isinstance(node, ast.Assert)]
    replay_asserts = [ast.dump(node, include_attributes=False) for node in ast.walk(ast.parse(derived))
                      if isinstance(node, ast.Assert)]
    need(original_asserts == replay_asserts and len(original_asserts) == 41,
         "all41 original numerical, layout, ownership, mutation and resource assert ASTs retained")
    return derived, dict(schema="heptatorch.current-f64-tensor.reader-derivation.v1",
        original_sha256=sha(source.encode()), derived_sha256=sha(derived.encode()),
        replacements=[dict(before=a, after=b) for a, b in edits], whole_file_inverse_exact=True,
        all_original_assert_ASTs_unchanged=True, original_assert_count=len(original_asserts),
        original_matrix_and_numeric_loops_unmodified=True,
        module_file_role="The original qualifier path resolves its unchanged source/data dependencies; this is explicit replay source, not an actual producer process.")


def run(args):
    need(sys.flags.isolated and not sys.flags.optimize and "torch" not in sys.modules,
         "isolated unoptimized pure reader with no imported Torch")
    need(os.environ.get("ATEN_CPU_CAPABILITY") == "avx2", "original qualifier dispatch environment label")
    recorded, execution, output = args.recorded_output.resolve(), args.execution_directory.resolve(), args.output.resolve()
    need(output != recorded and not output.is_relative_to(recorded), "independent new reader output directory")
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    original_args, process, actual_streams, process_proof = process_admission(recorded, execution, inputs)
    original = parse(inputs.bind(recorded / "result.json", process["qualification_report"]["sha256"]))
    wanted_stdout = {key: original[key] for key in ("status", "native_exact_torch_qualification", "case_count", "elements",
                                                   "protocol_frames", "native_sha256")}
    need(parse(actual_streams["stdout"]) == wanted_stdout, "complete original actual qualifier stdout")
    source = inputs.bind(HERE / "qualify.py", QUALIFIER).decode()
    derived, derivation = derive(source)
    save_new(output / "source-derivation.json", derivation)
    (output / "replayed-qualifier.py").write_text(derived)
    namespace = dict(__name__="explicit_current_f64_physical_replay", __file__=str(HERE / "qualify.py"))
    exec(compile(derived, str(output / "replayed-qualifier.py"), "exec", dont_inherit=True, optimize=0), namespace)
    original_args.recorded_output = recorded
    original_args.output = output / "replayed-qualification"
    observed = namespace["run"](original_args)
    need(observed == original, "every original qualification report field independently reproduced")
    save_new(original_args.output / "result.json", observed)
    proof = parse(inputs.bind(original_args.output / "observation/readback-state.json"))
    need(proof["status"] == "PASS" and proof["all_inputs_unchanged"] is True
         and proof["native_or_Torch_or_compiler_executed"] is False, "complete physical/Torch/resource/custody replay state")
    comparisons = []
    for name in STREAMS + ("strict-torch.json", "backend.json", "current-case.json"):
        expected = inputs.bind(recorded / name)
        replayed = inputs.bind(original_args.output / name)
        need(expected == replayed, "complete original output stream bytes: " + name)
        comparisons.append(dict(path=name, bytes=len(expected), sha256=sha(expected), exact_equal=True))
    for name in ("native", "parent", "resource"):
        need(inputs.bind(recorded / name / "raw/transport.json")
             == inputs.bind(original_args.output / name / "raw/transport.json"), "complete original transport receipt bytes")
    need(original["case_count"] == 279 and original["elements"] == 620524
         and original["strict_pytorch_bitwise_gate_closed"] is True
         and original["native_exact_torch_qualification"] == "PASS" and "torch" not in sys.modules,
         "original complete exact-word gate and pure replay execution scope")
    inputs.finish()
    report = dict(schema="heptatorch.current-f64-tensor.complete-physical-readback.v1", status="PASS",
                  case_count=279, elements=620524, complete_original_qualification_replayed=True,
                  native_or_Torch_or_compiler_executed=False, all_inputs_unchanged=True,
                  actual_report_sha256=sha(inputs.bind(recorded / "result.json")),
                  actual_observation_manifest_sha256=process["observation_manifest"]["sha256"],
                  source_derivation=derivation, process=process_proof, physical=proof,
                  whole_original_report_field_equality=True, complete_output_streams=comparisons,
                  all_five_original_numeric_streams_byte_identical=True,
                  reader_sha256=sha(inputs.bind(Path(__file__).resolve())), direct_bound_inputs=len(inputs.files),
                  full_pytorch_rewrite_complete=False, canonical_credit=False)
    save_new(output / "readback.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recorded-output", type=Path, required=True)
    parser.add_argument("--execution-directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = run(args)
        print(json.dumps({key: report[key] for key in ("status", "case_count", "elements", "actual_report_sha256",
                                                     "native_or_Torch_or_compiler_executed")}, sort_keys=True))
    except BaseException:
        if args.output.is_dir() and not (args.output / "readback.json").exists():
            save_new(args.output / "readback.json", dict(status="FAIL", traceback=traceback.format_exc(),
                     complete_original_qualification_replayed=False, canonical_credit=False))
        raise


if __name__ == "__main__":
    main()
