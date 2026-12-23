"""Exercise the paired launcher, actual native sessions, and one-byte refusal controls.

--native is a completed cold-build directory. --client directly contains the
thirteen Python modules. Only independent copies receive deliberate mutations.
"""
import argparse
import ast
import hashlib
import json
import math
import os
import stat
from pathlib import Path
import shutil
import sys
import traceback
import types

ROOT = OUT = NATIVE = CLIENT = ENTRY = IMAGE_SHA = M = ARGS = None
watched = {}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise AssertionError(message)


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def module(path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(watch(path)[0], str(path), "exec"), result.__dict__)
    return result


def watch(path, expected=None):
    need(path.is_absolute() and ".." not in path.parts
         and not any(p.is_symlink() for p in (path, *path.parents)), "absolute direct input: " + str(path))
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular input")
    raw = path.read_bytes()
    after = path.stat()
    physical = {key: str(getattr(before, key)) for key in FIELDS}
    need(physical == {key: str(getattr(after, key)) for key in FIELDS}
         and len(raw) == before.st_size, "stable complete input")
    identity = {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                "physical": physical}
    if expected is not None:
        need(identity["sha256"] == expected["sha256"]
             and ("bytes" not in expected or identity["bytes"] == expected["bytes"]), "fixed input identity")
    old = watched.get(str(path))
    need(old is None or old == identity, "input changed: " + str(path))
    watched[str(path)] = identity
    return raw, identity


def setup():
    for name in ("run.py", "runtime_template.py", "python_template.py", "example_template.py", "test_launcher.py"):
        watch(ENTRY / name)
    watch(ROOT / "tools/current_runtime/rankn_f64_frontend_r41_v1/self-mul-after-index.json")
    positive = OUT / "distribution"
    (positive / "native").mkdir(parents=True)
    (positive / "client/heptatorch").mkdir(parents=True)
    native, products = NATIVE, {}
    for key, filename in (("build", "build.json"), ("runtime", "runtime.hepta"),
                          ("manifest", "manifest.json"), ("image", "heptatorch")):
        raw, identity = watch(native / filename, {"sha256": IMAGE_SHA} if key == "image" else None)
        products[key] = identity
        if key == "image":
            (positive / "native/heptatorch").write_bytes(raw)
            (positive / "native/heptatorch").chmod(0o700)
            products[key] = M.read(positive / "native/heptatorch", {"sha256": IMAGE_SHA})[1]
    build = json.loads((native / "build.json").read_bytes())
    need(build["native_sha256"] == IMAGE_SHA and build["status"] == "PASS_NATIVE_BUILD_ONLY",
         "actual successful cold image binding")
    need(build["source_sha256"] == products["runtime"]["sha256"]
         and build["manifest_sha256"] == products["manifest"]["sha256"],
         "whole source and manifest bound to the actual image build")
    for path in sorted(CLIENT.iterdir()):
        raw, _ = watch(path)
        (positive / "client/heptatorch" / path.name).write_bytes(raw)
    args = types.SimpleNamespace(repository=ROOT, output=positive, timeout=ARGS.timeout,
                                 compiler=None, linker=None, supervisor_children=ARGS.supervisor_children)
    joint = module(ROOT / "tools/current_runtime/rankn_f64_complex_joint_r41_v1/run.py", "tested_joint_entry")
    watch(ROOT / "tools/current_runtime/rankn_f64_complex_joint_r41_v1/frontend-after-index.json", joint.CLIENT_INDEX)
    entry = joint.JointEntryRun(args)
    entry.install_launcher(products)
    entry.report.update(status="CREATED_SOURCE_MATCHED_LAUNCHER_CONTROL_DISTRIBUTION",
                        full_entry_qualification_claimed=False)
    entry.save()
    supervisor_path = ROOT / M.SUPERVISOR
    supervisor_raw, supervisor_pin = watch(supervisor_path, M.SUPERVISOR_PIN)
    if ARGS.supervisor_children == "proc-stat":
        adapter_path = ENTRY / "proc_supervisor_adapter.py"
        adapter_raw, adapter_pin = watch(adapter_path)
        adapter = M.load_module(adapter_path, adapter_raw, "launcher_control_adapter")
        supervisor, metadata = adapter.prepare(supervisor_path, supervisor_raw)
        checks = adapter.qualify(supervisor, OUT / "supervisor-adapter-controls")
        need(checks["status"] == "PASS_EXPLICIT_PROC_STAT_ADAPTER_CONTROLS" and checks["case_count"] == 10
             and all(row["status"] == "PASS" for row in checks["cases"]), "all ten supervisor controls")
        metadata = {"selection": "proc-stat", "source": supervisor_pin, "adapter": adapter_pin,
                    "transformation": metadata, "control_report": M.pin((OUT / "supervisor-adapter-controls/report.json").read_bytes())}
    else:
        supervisor = M.load_module(supervisor_path, supervisor_raw, "launcher_control_original_supervisor")
        metadata = {"selection": "native", "source": supervisor_pin,
                    "executed_supervisor_source_is_original_bytes": True}
    return positive, supervisor, metadata


def execute(supervisor, name, argv):
    folder = OUT / name
    folder.mkdir()
    save(folder / "request.json", {"argv": [str(v) for v in argv], "timeout_seconds": ARGS.timeout,
                                   "environment": {"PATH": ""}, "automatic_retry": False})
    with (folder / "stdout.bin").open("xb") as stdout, (folder / "stderr.bin").open("xb") as stderr:
        receipt = supervisor.supervise([str(v) for v in argv], stdout, stderr, ARGS.timeout)
    save(folder / "supervision.json", receipt)
    need(receipt["cleanup_complete"] and receipt["all_owned_children_reaped"]
         and receipt["all_child_stream_descriptors_closed"] and receipt["supervisor_reaped"],
         name + " complete supervised cleanup")
    return folder, receipt


def positive_result(supervisor, report, name, argv, trace):
    folder, receipt = execute(supervisor, name, argv)
    need(receipt["status"] == "PASS" and receipt["exit_code"] == 0, name + " process success")
    result = json.loads((folder / "stdout.bin").read_bytes())
    need(result["status"] == "PASS", name + " actual result")
    transport = json.loads((trace / "transport.json").read_bytes())
    need(transport["clean_eof"] and transport["exit_code"] == 0
         and transport["process_stopped"] and transport["cleanup_errors"] == [], name + " real EOF")
    row = {"name": name, "status": "PASS", "native_started": True,
           "transport": str(trace / "transport.json"), "result": result}
    report["cases"].append(row)
    save(OUT / "report.json", report)
    return row


def controls(report):
    positive, supervisor, metadata = setup()
    report["supervisor"] = metadata
    code = ("from pathlib import Path\nimport json,sys\n"
            "from heptatorch_runtime import open_session\n"
            "with open_session(trace_directory=Path(sys.argv[1])) as session:\n"
            "    session.audit()\n"
            "print(json.dumps({'status':'PASS','actual_open_session':True}))\n")
    (OUT / "code-input.py").write_text(code)
    observer = OUT / "observe-launcher.py"
    observer.write_text("import json,runpy,sys\nfrom pathlib import Path\n"
        "log=Path(sys.argv[1]);launcher=Path(sys.argv[2])\n"
        "def observe(event,args):\n"
        "    if event in ('subprocess.Popen','os.exec','os.posix_spawn','os.system'):\n"
        "        with log.open('a') as stream: stream.write(json.dumps({'event':event,'arguments':repr(args)})+'\\n')\n"
        "sys.addaudithook(observe)\n"
        "sys.argv=[str(launcher),*sys.argv[3:]]\n"
        "runpy.run_path(str(launcher),run_name='__main__')\n")
    py = [sys.executable, "-I", "-S", "-B"]
    positive_result(supervisor, report, "code", py + [positive / "python.py", "-c", code, OUT / "code-native"], OUT / "code-native")
    positive_result(supervisor, report, "script", py + [positive / "python.py", positive / "example.py", OUT / "script-native"], OUT / "script-native")
    audit_positive = OUT / "positive-subprocess-events.jsonl"
    audit_positive.write_bytes(b"")
    row = positive_result(supervisor, report, "observed-positive", py + [observer, audit_positive, positive / "python.py",
                          "-c", code, OUT / "observed-native"], OUT / "observed-native")
    events = [json.loads(line) for line in audit_positive.read_bytes().splitlines()]
    need(len(events) == 1 and events[0]["event"] == "subprocess.Popen"
         and str(positive / "native/heptatorch") in events[0]["arguments"], "positive process observer control")
    row["observed_native_starts"] = 1
    plain_code = "import sys\nassert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize\n" + code
    plain_code = plain_code.replace("'actual_open_session':True", "'actual_open_session':True,'isolated':sys.flags.isolated,'no_site':sys.flags.no_site,'dont_write_bytecode':sys.dont_write_bytecode,'optimize':sys.flags.optimize")
    positive_result(supervisor, report, "ordinary-python-reexec", py[:1] + [positive / "python.py",
                    "-c", plain_code, OUT / "ordinary-native"], OUT / "ordinary-native")
    negative_controls(report, positive, supervisor, observer, py, code)


def negative_controls(report, positive, supervisor, observer, py, code):
    for name, relative in (("image-byte", "native/heptatorch"), ("module-byte", "client/heptatorch/_functional_complex.py")):
        altered = OUT / name / "distribution"
        altered.parent.mkdir()
        shutil.copytree(positive, altered)
        changed = altered / relative
        before = changed.read_bytes()
        index = len(before) // 2 if name == "image-byte" else len(before) - 1
        after = bytearray(before)
        after[index] = after[index] ^ 1 if name == "image-byte" else 32
        changed.write_bytes(after)
        need(sum(a != b for a, b in zip(before, after)) == 1 and len(before) == len(after), "exactly one changed byte")
        if name == "module-byte":
            ast.parse(after)
        marker, trace = altered.parent / "user-code-entered", altered.parent / "native"
        audit = altered.parent / "subprocess-events.jsonl"
        audit.write_bytes(b"")
        negative_code = "from pathlib import Path\nPath(" + repr(str(marker)) + ").write_text('entered')\n" + code
        folder, receipt = execute(supervisor, name + "-attempt", py + [observer, audit, altered / "python.py", "-c", negative_code, trace])
        error = (folder / "stderr.bin").read_text()
        need(receipt["exit_code"] != 0 and not receipt["timed_out"], name + " rejected")
        need("runtime input differs from this build: " + str(changed) in error, name + " exact pin failure")
        need(audit.read_bytes() == b"" and not marker.exists() and not trace.exists(),
             name + " refusal precedes user code and native process")
        report["cases"].append({"name": name, "status": "PASS", "expected_refusal": True,
            "native_started": False, "process_events": 0, "user_code_entered": False,
            "changed_file": relative, "changed_offset": index, "changed_bytes": 1,
            "original": M.pin(before), "altered": M.pin(after), "exit_code": receipt["exit_code"]})
        save(OUT / "report.json", report)


def main():
    global ROOT, OUT, NATIVE, CLIENT, ENTRY, IMAGE_SHA, M, ARGS
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "native", "client", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--supervisor-children", choices=("native", "proc-stat"), default="native")
    ARGS = parser.parse_args()
    ROOT, OUT, NATIVE, CLIENT = ARGS.repository, ARGS.output, ARGS.native, ARGS.client
    ENTRY = ROOT / "tools/current_runtime/rankn_f64_entry_r41_v1"
    for path in (ROOT, OUT, NATIVE, CLIENT):
        need(path.is_absolute() and ".." not in path.parts
             and not any(p.is_symlink() for p in (path, *path.parents)), "absolute direct paths required")
    need(Path(__file__).absolute() == ROOT / "tools/current_runtime/rankn_f64_complex_joint_r41_v1/test_launcher.py", "execute the selected repository launcher controls")
    need(ROOT.is_dir() and NATIVE.is_dir() and CLIENT.is_dir() and OUT.parent.is_dir()
         and not OUT.exists(), "existing inputs and fresh output required")
    need(math.isfinite(ARGS.timeout) and ARGS.timeout > 0, "finite positive timeout")
    os.umask(0o077)
    OUT.mkdir(mode=0o700)
    report = {"schema": "heptatorch.rankn-f64-launcher-controls.r41.v1", "status": "RUNNING",
              "native_image_sha256": IMAGE_SHA, "cases": [], "full_entry_qualification_claimed": False,
              "original_inputs_modified": False, "native_negative_controls_are_real_copy_mutations": True}
    try:
        watch(Path(__file__).absolute())
        M = module(ENTRY / "run.py", "tested_entry")
        cold = json.loads(watch(NATIVE / "build.json")[0])
        IMAGE_SHA = cold["native_sha256"]
        report["native_image_sha256"] = IMAGE_SHA
        controls(report)
        for path, identity in watched.items():
            need(watch(Path(path))[1] == identity, "original input unchanged: " + path)
        report.update(status="PASS", cases_passed=6, ordinary_native_sessions_passed=4,
                      single_byte_refusals_before_native_start=2, original_inputs_unchanged=True,
                      input_files=watched)
        save(OUT / "report.json", report)
        print(json.dumps({k: report[k] for k in ("status", "cases_passed", "ordinary_native_sessions_passed",
                                               "single_byte_refusals_before_native_start", "original_inputs_unchanged")}, sort_keys=True))
    except BaseException:
        report.update(status="FAILURES_PRESERVED", error=traceback.format_exc(), input_files=watched)
        save(OUT / "report.json", report)
        raise


if __name__ == "__main__":
    main()
