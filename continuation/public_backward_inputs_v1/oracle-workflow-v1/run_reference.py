#!/usr/bin/env python3
"""One bounded actual fixed-Torch backward(inputs) reference; no HIA execution."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_backward_inputs_v1/oracle-workflow-v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")



def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def bootstrap(args):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0, "actual unchanged isolated CPython3.12")
    require(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
            "actual x86-64 fixed-Torch reference-only job")
    root, scope = (Path(getattr(args, name)) for name in ("repository", "scope"))
    for path in (root, scope):
        require(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir()
                and not any(part.is_symlink() for part in (path, *path.parents)), "canonical actual roots")
    require(Path.cwd() == root, "exact current checkout and working directory")
    context = {}
    for name in PUBLIC_FIELDS:
        value = os.environ.get(name)
        require(type(value) is str and value and "\0" not in value, "complete actual public job context")
        context[name] = value
    require(context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_JOB"] == "backward-inputs-oracle"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized reference-only job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".backward-inputs-oracle-current"
            and scope.parent == temporary and scope.name
            == "heptatorch-backward-inputs-oracle-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr",
            "preflight-report.json", "preflight.stdout", "preflight.stderr", "preflight.exit"},
            "fresh evidence scope with only the exact completed stdlib preflight outputs")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.public-backward-inputs.oracle-workflow-input.v1",
            "fixed reference-only workflow schema")
    pin = W["programs"]["utilities"]
    body = (root / pin["path"]).read_bytes()
    require(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "whole fixed core utility before import")
    A = module(body, root / pin["path"], "clone_complete_core_source")
    custody = A.Custody()
    require(A.same(A.decode(custody.read(path)), W), "strict original whole workflow JSON")
    files, compiled = {}, []
    for pin in W["files"]:
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int and pin["bytes"] >= 0 and pin["path"] not in files,
                "unique typed full dependency pin")
        source = custody.read(A.relative(root, pin["path"]), pin)
        files[pin["path"]] = source
        if pin["path"].endswith(".py"):
            compile(source, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(len(files) == W["file_count"] and len(compiled) == W["python_count"]
            and sum(len(body) for body in files.values()) == W["full_file_bytes"]
            and W["reference_only"] is True and W["actual_HIA_allowed"] is False,
            "entire fixed dependency population and reference-only scope")
    preflight_raw = custody.read(scope / "preflight-report.json", limit=2 << 20)
    preflight = A.decode(preflight_raw)
    require(preflight["schema"] == "heptatorch.public-backward-inputs.oracle-runtime-preflight.v1"
            and preflight["status"] == "PASS_ACTUAL_COMPLETE_RUNTIME_CPYTHON_COMPILE_ONLY"
            and preflight["actual_CPython"] is True and preflight["primary"] is None
            and preflight["failures"] == []
            and all(preflight[key] is False for key in ("actual_SOURCE_controls", "actual_HIA",
                "actual_Torch", "native_numeric_qualification", "full_PyTorch_qualification"))
            and A.same(preflight["actual_context"], context)
            and A.same(preflight["input_fact"], custody.files[str(path)])
            and A.same(preflight["complete_compiled_python"], compiled)
            and A.same([row["pin"] for row in preflight["files"]], W["files"])
            and preflight["complete_runtime_file_count"] == W["file_count"] == 34
            and preflight["compiled_python_count"] == W["python_count"] == 26
            and preflight["complete_file_bytes"] == W["full_file_bytes"],
            "full actual stdlib-only runtime compilation precedes every project import")
    for row in preflight["files"]:
        require(row["complete_read"] is True and row["error"] is None
                and row["python"] is row["pin"]["path"].endswith(".py")
                and row["compiled"] is row["python"]
                and A.same(row["fact"], custody.files[str(root / row["pin"]["path"])]),
                "each complete preflight file retains all nine fields and its actual compile outcome")
    require(custody.read(scope / "preflight.stderr", limit=2 << 20) == b""
            and custody.read(scope / "preflight.exit", limit=32) == b"0\n"
            and A.same(A.decode(custody.read(scope / "preflight.stdout", limit=2 << 20)),
                dict(status=preflight["status"], report=A.identity(preflight_raw),
                     files=34, compiled=26, failures=0,
                     actual_SOURCE_controls=False, actual_HIA=False, actual_Torch=False)),
            "complete successful preflight stdout/stderr/original exit are independently read")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "fixed complete workflow controller")
    require(A.same(W["public_context_fields"], list(PUBLIC_FIELDS))
            and A.same(W["phase_deadlines_seconds"],
                {"reference_source":600,"reference_prepare":2040,"actual_reference":2040})
            and W["case_count"] == 35 and W["backward_attempts"] == 48
            and W["reference_children"] == 1 and W["child_deadline_seconds"] == 600
            and W["actual_HIA_allowed"] is False
            and W["native_numeric_qualification"] is False
            and W["full_PyTorch_qualification"] is False,
            "exact complete35/48 reference-only scope and original process budgets")
    require(custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode(),
            "exact actual detached current checkout")
    declared = {pin["path"]:pin for pin in W["files"]}
    require(list(declared) == sorted(declared), "complete runtime input ordering")
    for pin in W["programs"].values():
        require(A.same(declared.get(pin["path"]),pin), "every fixed program belongs to the complete input")
    fp,ip=W["reference_program"],W["reference_input"]
    require(A.same(declared.get(fp["path"]),fp) and A.same(declared.get(ip["path"]),ip),
            "complete current reference program and input are in this runtime")
    F=module(files[fp["path"]],root / fp["path"],"backward_inputs_oracle_reference")
    FA,fcustody,RI,froot,parent,K,supervisor,bodies=F.bootstrap(
        str(root),str(root / ip["path"]),ip["sha256"])
    require(froot == root and A.same(RI,A.decode(files[ip["path"]]))
            and A.same(RI["programs"]["reference"],fp)
            and A.same(RI["dependencies"]["utilities"],W["programs"]["utilities"])
            and A.same(RI["dependencies"]["supervisor"],W["programs"]["supervisor"]),
            "complete immutable reference bootstrap and utility/supervisor identities")
    for pin in [RI["parent_reference"],RI["cases"],RI["layout_custody"],
                *RI["dependencies"].values(),*RI["terminal_contract"].values()]:
        require(A.same(declared.get(pin["path"]),pin),
                "all original private dependencies and terminal-contract inputs are physically bound")
    fcustody.stable()
    pin=W["programs"]["outer"]
    S=module(files[pin["path"]],root / pin["path"],"backward_inputs_original_outer")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment()
                == dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8",**context),
            "all ten original public context fields and exactly BASE3")
    pin=W["programs"]["phase_reader"]
    R=module(files[pin["path"]],root / pin["path"],"backward_inputs_original_stopped_reader")
    exe=Path(sys.executable).resolve(strict=True)
    custody.read(exe,limit=32<<20)
    return A,custody,S,R,F,K,root,scope,W,RI,context,exe,compiled

def run_phase(A, custody, S, R, W, root, argv, directory, seconds,
              allowed=(0,), *, base_environment=False, empty_stderr=True, shell=False):
    require(not directory.exists() and directory.parent.is_dir(), "fresh complete phase directory")
    if base_environment:
        require(seconds == 600 and not shell, "unchanged original BASE3 SOURCE/native worker600")
        pin = W["programs"]["supervisor"]
        original = module(custody.read(root / pin["path"], pin), root / pin["path"], "_expanded_original_BASE3")
        directory.mkdir(mode=0o700)
        with (directory / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = original.execute(argv, directory, seconds, cwd=root, mirror_stderr=False)
        require(custody.read(directory / "parent-mirror.stdout", limit=64 << 20)
                == custody.read(directory / "runner.stdout", limit=64 << 20),
                "original complete BASE3 stdout mirror")
    elif shell:
        require(seconds == 2040 and argv[0] == "/bin/bash" and len(argv) == 4,
                "one unchanged complete fixed-wheel preparation")
        directory.mkdir(mode=0o700)
        returned = S.execute(argv, directory, seconds, cwd=str(root),
                             mirror_stderr=False, mirror_stdout=False)
    else:
        require(seconds in (600, 2040), "bounded source, recovery, cold and reference phases")
        returned = S.supervise_parent(argv, directory, seconds, cwd=str(root))
    return R.stopped(A, custody, S, directory, argv, seconds, returned, set(allowed), empty_stderr)


def read_source(A,custody,F,K,R,root,scope,W):
    current=R.read_json(A,custody,scope / "reference-source/report.json")
    expected=F.source_controls(A,K,root,custody)
    require(A.same(current["value"],expected)
            and expected["status"] == "PASS_COMPLETE_REFERENCE_PLAN_SOURCE_ONLY"
            and expected["case_count"] == 35 and expected["backward_attempts"] == 48
            and expected["actual_Torch_executed"] is False
            and expected["actual_native_HIA"] is False
            and expected["native_numeric_qualification"] is False
            and expected["terminal_contract"]["status"] == "PASS_COMPLETE_TERMINAL_CONTRACT_SOURCE_ONLY"
            and expected["terminal_contract"]["control_count"] == 16
            and expected["terminal_contract"]["rejected_mutations"] == 14,
            "all original SOURCE plan and strict original terminal contract are recomputed")
    raw=custody.read(scope / "reference-source-process/runner.stdout",limit=64<<20)
    report_raw=custody.read(scope / "reference-source/report.json",limit=64<<20)
    require(A.same(A.decode(raw),dict(status=expected["status"],
        report=dict(path=str(scope / "reference-source/report.json"),**A.identity(report_raw)),
        case_count=35,backward_attempts=48)), "whole original SOURCE stdout matches its complete report")
    return current

def read_reference(A,custody,F,root,scope,W):
    ip=W["reference_input"]
    value=F.read_complete_reference(str(root),str(root / ip["path"]),ip["sha256"],
                                   str(scope / "private-reference"),scope / "reference")
    require(value["status"] == "PASS_COMPLETE_STOPPED_BACKWARD_REFERENCE_ONLY"
            and value["family"]["schema"] == "heptatorch.public-backward-inputs.actual-torch-reference.v1"
            and value["family"]["status"] == "PASS_COMPLETE_ACTUAL_TORCH_BACKWARD_INPUTS35_48"
            and value["family"]["case_count"] == 35 and value["family"]["backward_attempts"] == 48
            and value["actual_Torch_executed"] is True and value["actual_native_HIA"] is False
            and value["native_numeric_qualification"] is False and value["full_PyTorch_qualification"] is False,
            "all35/48 actual fixed reference observations and original private evidence independently read")
    return value


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","input","input-sha256","scope"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    A,custody,S,R,F,K,root,scope,W,RI,context,exe,compiled=bootstrap(args)
    put=lambda path,value:F.put_report(A,path,A.encode(value))
    context_pin=put(scope / "current-job.json",context)
    report=dict(schema="heptatorch.public-backward-inputs.actual-oracle-workflow.v1",
        status="ENTERED_ONCE",context=context,context_record=context_pin,
        complete_compiled_python=compiled,
        complete_preflight=A.decode(custody.read(scope / "preflight-report.json",limit=2<<20)),
        phases={},phase_intents={},readbacks={},primary_failure=None,retention_failures=[],
        actual_CPython=True,actual_HIA_compilation=False,actual_HIA_execution=False,actual_Torch=False,
        native_numeric_qualification=False,full_PyTorch_qualification=False,
        reference_only=True,case_count=35,backward_attempts=48,reference_children=1)
    primary=None
    def phase(name,argv,directory,seconds,*,base=False,shell=False):
        report["phase_intents"][name]=dict(argv=argv,directory=str(directory),seconds=seconds)
        report["phases"][name]=run_phase(A,custody,S,R,W,root,argv,directory,seconds,
                                         base_environment=base,shell=shell)
    def keep(name,value):
        frozen=A.decode(A.encode(value))
        report["readbacks"][name]=put(scope / ("readback-"+name+".json"),frozen)
        return frozen
    try:
        fp,fi=W["reference_program"],W["reference_input"]
        phase("reference-source",[str(exe),"-I","-S","-B",str(root / fp["path"]),"source",
            "--repository",str(root),"--input",str(root / fi["path"]),"--input-sha256",fi["sha256"],
            "--output",str(scope / "reference-source")],scope / "reference-source-process",600,base=True)
        source=keep("reference-source",read_source(A,custody,F,K,R,root,scope,W))
        pin=W["programs"]["private_cache_source"]
        cache=module(custody.read(root / pin["path"],pin),root / pin["path"],"inputs_private_cache_source")
        cache_value=A.decode(A.encode(cache.run_source(A,custody,root,scope / "private-cache-source")))
        require(A.same(cache_value,cache.read_source(A,custody,root,scope / "private-cache-source")),
                "complete original24 cache SOURCE controls and pure stopped readback")
        keep("private-cache-source",cache_value)
        pp=W["programs"]["prepare_reference"]
        phase("reference-prepare",["/bin/bash",str(root / pp["path"]),str(root),str(scope / "private-reference")],
            scope / "reference-prepare-process",2040,shell=True)
        phase("actual-reference",[str(exe),"-I","-S","-B",str(root / fp["path"]),"run",
            "--repository",str(root),"--input",str(root / fi["path"]),"--input-sha256",fi["sha256"],
            "--reference-root",str(scope / "private-reference"),"--output",str(scope / "reference")],
            scope / "reference-process",2040)
        reference=keep("reference",read_reference(A,custody,F,root,scope,W))
        report["actual_Torch"]=True
        require(A.same(read_source(A,custody,F,K,R,root,scope,W),source)
                and A.same(cache.read_source(A,custody,root,scope / "private-cache-source"),cache_value)
                and A.same(read_reference(A,custody,F,root,scope,W),reference),
                "all complete SOURCE, private-cache and actual reference originals stable after stop")
        for name,intent in report["phase_intents"].items():
            value=R.stopped(A,custody,S,Path(intent["directory"]),intent["argv"],intent["seconds"],
                            report["phases"][name]["value"],{0})
            require(A.same(value,report["phases"][name]),
                    "every original phase receipt and complete stdout/stderr re-read after stop")
        report["status"]="PASS_ACTUAL_FIXED_TORCH_BACKWARD_INPUTS35_48_ONLY"
    except BaseException as error:
        primary=error
        report["primary_failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        put(scope / "FAILURE.json",report["primary_failure"])
    finally:
        path=scope / "reference/report.json"
        if path.is_file():
            try:
                value=A.decode(custody.read(path,limit=64<<20))
                state=value["actual_Torch_executed"]
                require(type(state) is bool or state is None,
                        "complete actual execution evidence retains false/unknown/true")
                report["actual_Torch"]=state
                report["complete_reference_parent"]=dict(path=str(path),**A.identity(custody.read(path,limit=64<<20)))
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                    traceback=traceback.format_exc()))
                if primary is None:
                    primary=error
        elif "actual-reference" in report["phase_intents"]:
            report["actual_Torch"]=None
        try:
            custody.stable()
            report["all_input_bytes_and_nine_fields_unchanged"]=True
            report["complete_input_custody"]=custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                traceback=traceback.format_exc()))
            if primary is None:
                primary=error
        if primary is not None:
            report["status"]="FAIL_ACTUAL_BACKWARD_INPUTS_ORACLE_PRESERVED"
        pin=put(scope / "workflow-report.json",report)
        summary=dict(schema="heptatorch.public-backward-inputs.oracle-workflow-summary.v1",
            status=report["status"],report=pin,primary_failure=report["primary_failure"],
            retention_failures=report["retention_failures"],case_count=35,backward_attempts=48,
            reference_children=1,actual_CPython=True,actual_Torch=report["actual_Torch"],
            actual_HIA_compilation=False,actual_HIA_execution=False,native_numeric_qualification=False,
            full_PyTorch_qualification=False,reference_only=True)
        put(scope / "workflow-summary.json",summary)
        print(json.dumps(summary,sort_keys=True,allow_nan=False),flush=True)
    return 0 if primary is None else 1

if __name__ == "__main__":
    raise SystemExit(main())
