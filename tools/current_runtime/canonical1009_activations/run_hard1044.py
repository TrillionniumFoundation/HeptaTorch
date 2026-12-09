#!/usr/bin/env python3
"""Supervise the original67 Hard assertions on the complete1009 image.

The process and input recheck functions are copied byte-for-byte from the
frozen Hard CI supervisor. Its physical reader can bind the resulting intent,
actual child pid, complete streams, source snapshots and captured report.
"""
import argparse
import ast
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
IMAGE = "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
INVERSE = "344ba167a325e95f3ff162b3df3486c1b93efd07a5a46421495b78adc5862cf1"
QUALIFIER = "b655c9ab22e4a8828b2248346bd4fe08256ba1cf98fd027f78649ab65291e48d"
CAPTURE = "2fc8a0a832a04aa44f39f9cc980eb691eb3db715fd713b38bca43f3c588a59df"
CAPTURE_COMMON = "05c1fe6b1dfe7ca3f6b201c93fcd1411c1ec958805a640906f4c3ec4e0b41477"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
CLEAN = dict(PATH="/bin:/usr/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8")


def bootstrap(path, role, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("complete frozen support bytes: " + str(path))
    spec = importlib.util.spec_from_file_location("complete1009_hard_" + role, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


support = bootstrap(ROOT / "tools/current_runtime/hard_sigmoid_swish_layout_f32/capture_common.py",
                    "capture_common", CAPTURE_COMMON)
Inputs, encoded, load, need, parse, regular, save_new, sha, write_new = (
    getattr(support, name) for name in
    ("Inputs", "encoded", "load", "need", "parse", "regular", "save_new", "sha", "write_new"))

def identity(path):
    return regular(Path(path).resolve(strict=True))[1]


def process(directory,argv,environment,timeout,custody,schema):
    directory.mkdir()
    supervisor=custody.actual_process(Path(__file__).resolve(),include_environment=False)
    supervisor['name']='supervisor'
    for name,row in (('supervisor-python.bin',supervisor['python']),('supervisor-script.py',supervisor['script'])):
        raw=regular(row['path'],row['sha256'])[0]
        need(len(raw)==row['bytes'],'complete original supervisor snapshot')
        write_new(directory/name,raw)
    intent=dict(schema=schema,argv=argv,cwd=str(ROOT),environment=environment,timeout_seconds=timeout,
        python=identity(argv[0]),script=identity(argv[3] if argv[2]=='-B' else argv[4]),
        supervisor=supervisor,started=False,stdout_EOF=False,stderr_EOF=False)
    save_new(directory/'intent.json',intent)
    started=time.monotonic()
    child=subprocess.Popen(argv,cwd=ROOT,env=environment,stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed_out=False
    try:
        stdout,stderr=child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out=True
        os.killpg(child.pid,signal.SIGTERM)
        try:
            stdout,stderr=child.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid,signal.SIGKILL)
            stdout,stderr=child.communicate()
    write_new(directory/'runner.stdout',stdout)
    write_new(directory/'runner.stderr',stderr)
    row=dict(intent,started=True,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,
        forced_cleanup=timed_out,seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,
        stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr))
    if schema=='heptatorch.hard-activation.reference-intent.v1':
        output=Path(argv[argv.index('--output')+1])
        for key,path in (('capture_manifest',output/'capture/manifest.json'),('qualification_report',output/'report.json')):
            row[key]=({k:v for k,v in identity(path).items() if k!='mode'} if path.is_file() else None)
    save_new(directory/'process.json',row)
    need(identity(argv[0])==intent['python'] and identity(intent['script']['path'])==intent['script'],
         'actual child interpreter and script remained unchanged')
    return row



def recheck(output,records):
    for path,row in records.items():
        raw,record=regular(path,row['sha256'])
        need(record=={k:row[k] for k in ('path','bytes','sha256','mode')},'complete original input mode and bytes unchanged')
        snapshot,stored=regular(output/row['snapshot'],row['sha256'])
        need(snapshot==raw and stored['mode']==0o400,'complete original frozen snapshot remains unchanged')




def freeze(args, inputs, capture):
    paths = {Path(path) for path in inputs.files}
    paths.update(capture.implementation_paths(ROOT))
    paths.update(p for p in HERE.iterdir() if p.is_file())
    original = ROOT / "tools/current_runtime/hard_sigmoid_swish_layout_f32"
    paths.update(p for p in original.iterdir() if p.is_file())
    paths.update(p for p in (original / "validation").iterdir() if p.is_file())
    paths.update((args.oracle_python.resolve(strict=True), Path(sys.executable).resolve(strict=True),
                  args.install_report, args.parent_source, Path(__file__).resolve()))
    for directory in (args.build, args.second_build, args.predecessor_build):
        paths.update(p for p in directory.iterdir() if p.is_file())
    destination = args.output / "inputs"
    destination.mkdir()
    records = {}
    for path in sorted(paths):
        path = path.resolve(strict=True)
        raw = inputs.bind(path)
        row = inputs.files[str(path)]
        snapshot = destination / (row["sha256"] + ".bin")
        if not snapshot.exists():
            write_new(snapshot, raw, 0o400)
        need(regular(snapshot, row["sha256"])[0] == raw, "complete immutable input snapshot")
        records[str(path)] = dict(row, snapshot=str(snapshot.relative_to(args.output)))
    save_new(args.output / "input-manifest.json",
             dict(schema="heptatorch.hard-activation.frozen-inputs.v1", files=records))
    return records


def run(args):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated unoptimized stdlib supervisor")
    args.output = args.output.absolute()
    need(not args.output.is_relative_to(ROOT) and not args.output.exists(), "fresh evidence outside source repository")
    need(args.install_report == ROOT / "build/pytorch-install.json", "actual strict installation report")
    args.output.mkdir(parents=True)
    inputs = Inputs()
    custody = load(ROOT / "tests/pinned_reference_custody.py", "complete1009_process_custody", CUSTODY, inputs)
    profile = load(ROOT / "tools/current_runtime/successor_admission/profile.py",
                   "complete1009_hard_physical_pair", PROFILE, inputs)
    inverse = load(HERE / "source_inverse.py", "complete1009_hard_inverse", INVERSE, inputs)
    admitted, proof = profile.admit_pair(args.build, args.second_build, inverse.verify,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256),
        bind=inputs.bind)
    need(admitted["source_sha256"] == SOURCE and admitted["native_sha256"] == IMAGE
         and admitted["functions"] == 1009, "this exact complete1009 image and independent pair")
    inputs.bind(HERE / "qualify_hard1044.py", QUALIFIER)
    capture = load(ROOT / "tools/current_runtime/hard_sigmoid_swish_layout_f32/capture.py",
                   "complete1009_hard_capture", CAPTURE, inputs)
    frozen = freeze(args, inputs, capture)
    save_new(args.output / "preflight.json", dict(status="PASS_SOURCE_AND_TWO_COLD_ONLY",
        source_sha256=SOURCE, native_sha256=IMAGE, functions=1009, units=admitted["units"],
        frozen_inputs=len(frozen), actual_physical_builds_reread=True,
        original_hard_assertion_ASTs=67, planned_cases=1044, planned_backward_cases=814,
        complete_source_and_build_admission=proof, numerical_qualification_transferred=False))
    target = args.output / "qualification"
    argv = [str(args.oracle_python), "-I", "-B", str(HERE / "qualify_hard1044.py"),
            "--repository", str(ROOT), "--build", str(args.build),
            "--parent-source", str(args.parent_source), "--install-report", str(args.install_report),
            "--output", str(target), "--predecessor-build", str(args.predecessor_build),
            "--second-build", str(args.second_build)]
    environment = dict(CLEAN, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
                       OPENBLAS_NUM_THREADS="1",
                       TORCHINDUCTOR_CACHE_DIR=str(target / "reference-custody/torchinductor-cache"))
    requested = time.monotonic()
    save_new(args.output / "oracle-lock.waiting.json",
             dict(path=str(args.oracle_lock), status="WAITING", worker_timeout_started=False,
                  worker_timeout_seconds=1800, supervisor_pid=os.getpid()))
    print(json.dumps(dict(stage="hard1044", status="WAITING_ORACLE_LOCK")), flush=True)
    with args.oracle_lock.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        save_new(args.output / "oracle-lock.acquired.json",
                 dict(path=str(args.oracle_lock), status="ACQUIRED",
                      seconds_waited=time.monotonic() - requested, wait_excluded_from_worker_timeout=True,
                      worker_timeout_seconds=1800, supervisor_pid=os.getpid()))
        recheck(args.output, frozen)
        print(json.dumps(dict(stage="hard1044", status="RUNNING")), flush=True)
        worker = process(args.output / "execution", argv, environment, 1800, custody,
                         "heptatorch.hard-activation.reference-intent.v1")
    need(worker["exit_code"] == 0 and not worker["timed_out"] and not worker["forced_cleanup"]
         and worker["stderr_bytes"] == 0, "actual Hard1044 worker exits normally with complete empty stderr")
    result = parse(inputs.bind(target / "report.json"))
    need(result["cases"] == 1044 and result["view_backward_cases"] == 814
         and result["source_sha256"] == SOURCE and result["native_sha256"] == IMAGE,
         "all original live Hard1044 cases and814 backwards on the same image")
    need(worker["qualification_report"] == {k:v for k,v in identity(target / "report.json").items() if k != "mode"},
         "complete numerical report is bound to actual worker exit")
    recheck(args.output, frozen)
    save_new(args.output / "live-summary.json", dict(schema="heptatorch.canonical1009.hard1044-live.v1",
        status="PASS_ACTUAL_HARD1044_LIVE_ONLY", source_sha256=SOURCE, native_sha256=IMAGE, functions=1009,
        cases=1044, backward_cases=814, original67_live_assertions_preserved=True,
        original_report_sha256=sha(inputs.bind(target / "report.json")),
        actual_child_pid=worker["pid"], native_and_Torch_executed=True,
        all_inputs_unchanged=True, independent_physical_readback_completed=False,
        full_pytorch_rewrite_complete=False))
    print(json.dumps(dict(status="PASS_ACTUAL_HARD1044_LIVE_ONLY", cases=1044,
                          backward_cases=814, native_sha256=IMAGE)), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "second-build", "parent-source", "predecessor-build",
                 "oracle-python", "install-report", "oracle-lock", "output"):
        parser.add_argument("--" + name, required=True, type=lambda p: Path(p).absolute())
    for name in ("expected-first-build-sha256", "expected-second-build-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    try:
        run(args)
    except BaseException:
        if args.output.is_dir() and not (args.output / "supervisor-failure.json").exists():
            save_new(args.output / "supervisor-failure.json",
                     dict(status="FAIL", traceback=traceback.format_exc(), numerical_qualification_transferred=False))
        raise


if __name__ == "__main__":
    main()
