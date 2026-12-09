#!/usr/bin/env python3
"""Execute the unchanged original279 public F64 predicates on the admitted final972 image."""
import argparse
import ast
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import struct
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE = "ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
PARENT_SOURCE = "54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
PARENT_IMAGE = "955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"
PARENT_BUILD = "f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"
PROJECT = "d917b46ab7693c45343964519de2977d6f0f45623683fe714919321f9de059a8"
QUALIFY = "8b2999b72660a0763cf653f79c3f0d23a70592798016b4ee11303764f0fc70aa"
ADMISSION = "59840c9ab0ad72677bf072d0e7ddd035873fe16e94bcc6f93ccf9a0f0e06e1a3"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ORIGINAL_CI = "a51b002b72b25c4f0a08ad9d6001e6819b6f999312f1ffa8fc474ccda75ba748"
CLEAN = dict(PATH="/bin:/usr/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        stream.write(raw)


def identity(path):
    path = Path(path).resolve(strict=True)
    need(path.is_file(), "regular complete input: " + str(path))
    first = path.stat()
    raw = path.read_bytes()
    last = path.stat()
    sig = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(sig(first) == sig(last), "stable read: " + str(path))
    return dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(last.st_mode))


def module(path, expected, name):
    path = Path(path)
    raw = path.read_bytes()
    need(sha(raw) == expected, "complete source binding: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def build(path, source_hash, image_hash, functions, units):
    path = Path(path)
    report = json.loads((path / "build.json").read_bytes())
    source = (path / "runtime.hepta").read_bytes()
    image = (path / "heptatorch").read_bytes()
    need(report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["source_sha256"] == sha(source) == source_hash
         and report["native_sha256"] == sha(image) == image_hash
         and report["functions"] == functions
         and report["units_planned"] == len(report["units"]) == units
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True,
         "same complete actual cold build")
    need(report["compiler_sha256"] == "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
         and report["linker_sha256"] == "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
         "unchanged actual native compiler and session linker")
    objects = []
    for row in report["units"]:
        body = (path / (row["name"] + ".hepta")).read_bytes()
        obj = (path / (row["name"] + ".o")).read_bytes()
        need(sha(body) == row["source_sha256"] and sha(obj) == row["object_sha256"]
             and len(obj) == row["object_bytes"] and row["compiler_exit"] == 0
             and (path / (row["name"] + ".stderr")).read_bytes() == b"",
             "each complete native source, object and compiler stream")
        objects.append(obj)
    request = b"HIACGS01" + struct.pack("<3Q", units, 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    need((path / "link.request.bin").read_bytes() == request
         and (path / "link.stderr").read_bytes() == b""
         and report["link_exit"] == 0 and identity(path / "heptatorch")["mode"] == 0o500,
         "complete actual link request and executable")
    processes = report["processes"]
    need(len(processes) == units + 1
         and all(p["started"] is True and p["exit_code"] == 0
                 and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                 and p["stderr_bytes"] == 0 for p in processes),
         "every actual tool process and complete EOF")
    for row, p in zip(report["units"], processes[:-1], strict=True):
        need(p["name"] == row["name"] and p["input_sha256"] == row["source_sha256"]
             and p["stdout_sha256"] == row["object_sha256"]
             and p["stdout_bytes"] == row["object_bytes"], "complete process/object binding")
    p = processes[-1]
    need(p["name"] == "link" and p["input_sha256"] == sha(request)
         and p["input_bytes"] == len(request) and p["stdout_sha256"] == sha(image)
         and p["stdout_bytes"] == len(image), "complete linker process binding")
    return report


def native_inputs(args, project):
    parent = args.parent_build
    need(sha((parent / "build.json").read_bytes()) == PARENT_BUILD, "exact current933 build receipt")
    old = build(parent, PARENT_SOURCE, PARENT_IMAGE, 933, 17)
    first = build(args.first_build, SOURCE, IMAGE, 972, 21)
    second = build(args.second_build, SOURCE, IMAGE, 972, 21)
    need(first["units"] == second["units"]
         and (args.first_build / "heptatorch").read_bytes()
         == (args.second_build / "heptatorch").read_bytes(),
         "two independently cold-built identical native images")
    actual, cold_reader_derivation = project.admit_builds(args.first_build, args.second_build, args.two_cold_report)
    source_proof = project.verify((parent / "runtime.hepta").read_bytes(),
                                 (args.first_build / "runtime.hepta").read_bytes())
    need(actual["status"] == "PASS_TWO_INDEPENDENT_972_COLD_BUILDS" and actual["functions"] == 972
         and actual["units"] == 21 and actual["native_tool_processes"] == 44
         and actual["source_sha256"] == SOURCE and actual["native_sha256"] == IMAGE
         and actual["all_inputs_unchanged"] is True
         and actual["native_runtime_executed_by_this_reader"] is False
         and actual["Torch_executed"] is False and actual["compiler_executed_by_this_reader"] is False
         and actual["numerical_qualification_transferred"] is False
         and actual["complete_source_ancestry"] == source_proof,
         "actual final972 two-cold-build report and complete source proof")
    return dict(parent_build_sha256=PARENT_BUILD,
                first_build_sha256=sha((args.first_build / "build.json").read_bytes()),
                second_build_sha256=sha((args.second_build / "build.json").read_bytes()),
                two_cold_build_sha256=sha(args.two_cold_report.read_bytes()),
                source_proof=source_proof, two_cold_reader_derivation=cold_reader_derivation)


def freeze(args, project):
    paths = set(project.verify_inputs())
    for relative in ("f64_tensor_exha_972", "f64_sqrt", "f64_sqrt_exha_amd",
                     "opt_in_integral_prod", "opt_in_count_nonzero", "opt_in_round_rne",
                     "half_view_arithmetic", "f64_packet_exha_amd"):
        folder = HERE.parent / relative
        paths.update(p for p in folder.iterdir() if p.is_file()
                     and p.suffix in (".py", ".json", ".hepta", ".c", ".h", ".bin"))
    for relative in ("tests/half_logical", "tests/integer_tensor_review/wire",
                     "tests/differentiable_view_native_review"):
        paths.update(p for p in (ROOT / relative).iterdir() if p.is_file() and p.suffix == ".py")
    paths.update(ROOT / name for name in (
        "tests/f64_sqrt_integer.py", "tests/pytorch_oracle.py", "tests/pinned_reference_custody.py",
        "compatibility/pytorch-oracle-lock.json", "compatibility/upstream-lock.json",
        "compatibility/pytorch-reference-requirements.txt", "build/pytorch-install.json",
        "build/pytorch-reference-support-install.json"))
    for folder in (args.parent_build, args.first_build, args.second_build):
        paths.update(p for p in folder.iterdir() if p.is_file())
    paths.update((args.two_cold_report, args.install_report,
                  args.oracle_python.resolve(strict=True), Path(sys.executable).resolve(strict=True)))
    destination = args.output / "inputs"
    destination.mkdir()
    records = {}
    for path in sorted(paths):
        record = identity(path)
        raw = Path(record["path"]).read_bytes()
        need(sha(raw) == record["sha256"], "exact complete input snapshot")
        copy = destination / (record["sha256"] + ".bin")
        if not copy.exists():
            copy.write_bytes(raw)
            copy.chmod(0o400)
        need(copy.read_bytes() == raw, "lossless immutable original input bytes")
        records[str(path)] = dict(record, snapshot=str(copy.relative_to(args.output)))
    dump(args.output / "input-manifest.json",
         dict(schema="heptatorch.current-f64-tensor.original279-inputs.v1", files=records))
    return records


def recheck(args, records):
    for path, row in records.items():
        need(identity(path) == {key: row[key] for key in ("path", "bytes", "sha256", "mode")}
             and sha((args.output / row["snapshot"]).read_bytes()) == row["sha256"],
             "every original frozen input unchanged: " + path)


def process(directory, argv, environment, timeout, custody, schema):
    directory.mkdir()
    supervisor = custody.actual_process(Path(__file__).resolve(), include_environment=False)
    supervisor["name"] = "supervisor"
    for name, entity in (("supervisor-python.bin", supervisor["python"]),
                         ("supervisor-script.py", supervisor["script"])):
        raw = Path(entity["path"]).read_bytes()
        need(len(raw) == entity["bytes"] and sha(raw) == entity["sha256"], "actual supervisor entity")
        (directory / name).write_bytes(raw)
    intent = dict(schema=schema, argv=argv, cwd=str(ROOT), environment=environment,
                  timeout_seconds=timeout, python=identity(Path(argv[0]).resolve(strict=True)),
                  script=identity(argv[3] if argv[2] == "-B" else argv[4]),
                  supervisor=supervisor, started=False, stdout_EOF=False, stderr_EOF=False)
    dump(directory / "intent.json", intent)
    started = time.monotonic()
    child = subprocess.Popen(argv, cwd=ROOT, env=environment, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(child.pid, signal.SIGKILL)
        stdout, stderr = child.communicate()
    (directory / "runner.stdout").write_bytes(stdout)
    (directory / "runner.stderr").write_bytes(stderr)
    row = dict(intent, started=True, pid=child.pid, exit_code=child.returncode,
               timed_out=timed_out, forced_cleanup=timed_out, seconds=time.monotonic() - started,
               stdout_EOF=True, stderr_EOF=True, stdout_bytes=len(stdout), stdout_sha256=sha(stdout),
               stderr_bytes=len(stderr), stderr_sha256=sha(stderr))
    if schema == "heptatorch.current-f64-tensor.reference-intent.v1":
        recorded = Path(argv[argv.index("--output") + 1])
        for role, path in (("observation_manifest", recorded / "observation/manifest.json"),
                           ("qualification_report", recorded / "result.json")):
            row[role] = ({key: value for key, value in identity(path).items() if key != "mode"}
                         if path.is_file() else None)
    dump(directory / "process.json", row)
    need(identity(Path(argv[0]).resolve(strict=True)) == intent["python"], "actual interpreter unchanged")
    return row


def original_result_gate(result, exit_code):
    path = HERE.parent / "f64_sqrt_exha_amd/ci.py"
    raw = path.read_bytes()
    need(sha(raw) == ORIGINAL_CI, "complete original279 CI source")
    source = raw.decode()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "run")
    start = next(n for n in node.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "strict" for t in n.targets))
    following = node.body[node.body.index(start) + 1]
    need(isinstance(following, ast.If), "whole original result gate")
    segment = "".join(source.splitlines(keepends=True)[start.lineno - 1:following.end_lineno])
    namespace = {}
    exec(compile("def gate(result, exit_code):\n" + segment, str(path) + "#original-result-gate",
                 "exec", dont_inherit=True, optimize=0), namespace)
    namespace["gate"](result, exit_code)
    return dict(original_ci_sha256=ORIGINAL_CI, complete_gate_sha256=sha(segment.encode()),
                complete_gate_unmodified=True, original_cases=279, original_elements=620524)


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site, "isolated unoptimized supervisor")
    need(not args.output.is_relative_to(ROOT), "fresh evidence outside the source repository")
    args.output.mkdir(parents=True, exist_ok=False)
    need(args.install_report == ROOT / "build/pytorch-install.json", "same original strict installation receipt")
    project = module(HERE / "project.py", PROJECT, "current_f64_source_admission")
    custody = module(ROOT / "tests/pinned_reference_custody.py", CUSTODY, "current_f64_original_custody")
    for path, expected in ((HERE / "qualify.py", QUALIFY), (HERE / "admission.py", ADMISSION),
                           (HERE / "observation.py", args.expected_observation_sha256),
                           (HERE / "readback.py", args.expected_readback_sha256)):
        need(sha(path.read_bytes()) == expected, "explicit executed implementation source")
    built = native_inputs(args, project)
    frozen = freeze(args, project)
    dump(args.output / "preflight.json", dict(status="PASS_SOURCE_AND_BUILD_ONLY",
         built=built, original_cases=279, original_elements=620524, bound_inputs=len(frozen),
         native_execution_performed=False, full_pytorch_rewrite_complete=False))
    requested = time.monotonic()
    dump(args.output / "oracle-lock.waiting.json", dict(path=str(args.oracle_lock), status="WAITING",
         numeric_timeout_started=False, numeric_timeout_seconds=1800, supervisor_pid=os.getpid()))
    with args.oracle_lock.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        dump(args.output / "oracle-lock.acquired.json", dict(path=str(args.oracle_lock), status="ACQUIRED",
             seconds_waited=time.monotonic() - requested, wait_excluded_from_numeric_timeout=True,
             numeric_timeout_seconds=1800, supervisor_pid=os.getpid()))
        recheck(args, frozen)
        need(native_inputs(args, project) == built, "same native inputs after lock acquisition")
        target = args.output / "qualification"
        argv = [str(args.oracle_python), "-I", "-B", str(HERE / "qualify.py"),
                "--parent", str(args.parent_build / "heptatorch"),
                "--parent-source", str(args.parent_build / "runtime.hepta"),
                "--build", str(args.first_build),
                "--second-build", str(args.second_build),
                "--install-report", str(args.install_report), "--output", str(target)]
        environment = dict(CLEAN, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                           MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                           TORCHINDUCTOR_CACHE_DIR=str(target / "reference-custody/torchinductor-cache"))
        actual = process(args.output / "execution", argv, environment, 1800, custody,
                         "heptatorch.current-f64-tensor.reference-intent.v1")
        recheck(args, frozen)
        fcntl.flock(lock, fcntl.LOCK_UN)
    dump(args.output / "oracle-lock.released.json", dict(path=str(args.oracle_lock), status="RELEASED",
         actual_pid=actual["pid"], exit_code=actual["exit_code"], timed_out=actual["timed_out"]))
    need(actual["exit_code"] == 0 and not actual["timed_out"] and actual["stderr_bytes"] == 0,
         "actual original279 qualification completed normally")
    report_raw = (target / "result.json").read_bytes()
    result = json.loads(report_raw)
    original_gate = original_result_gate(result, actual["exit_code"])
    need(result["source_sha256"] == SOURCE and result["native_sha256"] == IMAGE, "actual same972 image")
    output = args.output / "physical-readback"
    replay_argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", str(HERE / "readback.py"),
                   "--recorded-output", str(target), "--execution-directory", str(args.output / "execution"),
                   "--output", str(output)]
    replay = process(args.output / "reader-execution", replay_argv,
                     dict(CLEAN, ATEN_CPU_CAPABILITY="avx2"), 1800, custody,
                     "heptatorch.current-f64-tensor.reader-intent.v1")
    need(replay["exit_code"] == 0 and not replay["timed_out"] and replay["stderr_bytes"] == 0,
         "actual independent pure physical replay completed normally")
    readback_raw = (output / "readback.json").read_bytes()
    readback = json.loads(readback_raw)
    need(readback["status"] == "PASS" and readback["case_count"] == 279 and readback["elements"] == 620524
         and readback["complete_original_qualification_replayed"] is True
         and readback["native_or_Torch_or_compiler_executed"] is False
         and readback["all_inputs_unchanged"] is True
         and readback["actual_report_sha256"] == sha(report_raw),
         "complete exact original279 independent replay")
    recheck(args, frozen)
    need(native_inputs(args, project) == built, "all actual source/build inputs unchanged after replay")
    final = dict(schema="heptatorch.current-f64-tensor-original279-ci.v1", status="SCOPED_PASS",
        source_sha256=SOURCE, native_sha256=IMAGE, functions=972, objects=21,
        case_count=279, elements=620524, protocol_frames=result["protocol_frames"],
        native_exact_torch_qualification=result["native_exact_torch_qualification"],
        native_rne_qualification=result["native_rne_qualification"], rne_deviations=result["rne_deviations"],
        actual_reference_process=actual, actual_readback_process=replay,
        actual_report_sha256=sha(report_raw), readback_sha256=sha(readback_raw),
        original_result_gate=original_gate, original_matrix_and_numerical_assertions_changed=False,
        all_inputs_unchanged=True, frozen_inputs=len(frozen),
        canonical_credit=False, full_pytorch_rewrite_complete=False)
    dump(args.output / "ci.json", final)
    print(json.dumps({key: final[key] for key in
          ("status", "case_count", "elements", "protocol_frames", "native_sha256",
           "native_rne_qualification", "rne_deviations")}, sort_keys=True))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first-build", "second-build", "two-cold-report", "parent-build", "oracle-python", "oracle-lock", "install-report", "output"):
        parser.add_argument("--" + name, required=True, type=lambda value: Path(value).absolute())
    for name in ("expected-observation-sha256", "expected-readback-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    try:
        return run(args)
    except Exception:
        if args.output.is_dir() and not (args.output / "failure.json").exists():
            dump(args.output / "failure.json", dict(status="FAIL", traceback=traceback.format_exc(),
                                                   full_pytorch_rewrite_complete=False))
        raise


if __name__ == "__main__":
    raise SystemExit(main())
