#!/usr/bin/env python3
"""Same-job backward(inputs) SOURCE, two fresh53-module builds and complete stopped readback."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_backward_inputs_v1/reachable-blocks-v1/native-workflow-v1/"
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

def read_python(A, custody, root, retained, scope, W, input_sha256):
    pin = W["programs"]["syntax_preflight"]
    P = module(custody.read(root / pin["path"], pin), root / pin["path"],
               "union_complete_python_preflight")
    complete = P.read_complete(root, retained, root / PREFIX / "workflow-input.json",
                               input_sha256, scope)
    report = complete["value"]
    require(report["schema"] == "heptatorch.backward-inputs.python-preflight.v1"
            and report["status"] == "PASS_COMPLETE_FIXED_RUNTIME_PYTHON_COMPILE_ONLY"
            and report["actual_CPython_compilation"] is True
            and report["project_module_imports"] == 0
            and report["project_code_executed"] is False and report["pycache_written"] is False,
            "actual complete compilation before project imports")
    raw = custody.read(scope / "python-compile-report.json", complete["report"], 64 << 20)
    require(A.same(A.decode(raw), report)
            and custody.read(scope / "python-compile.exit") == b"0\n",
            "whole stopped Python compile report and successful original exit")
    stdout = A.decode(custody.read(scope / "python-compile.stdout", limit=64 << 20))
    require(A.same(stdout, dict(status=report["status"], report=complete["report"],
                actual_CPython_compilation=True, actual_HIA=False, actual_Torch=False,
                numeric_qualification=False))
            and custody.read(scope / "python-compile.stderr", limit=64 << 20) == b"",
            "complete preflight stdout and empty original stderr")
    return complete


def bootstrap(args):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0, "actual unchanged isolated CPython3.12")
    require(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
            "actual x86-64 same-job SOURCE, two-cold and public backward comparison")
    root, retained, scope = (Path(getattr(args, name)) for name in ("repository", "retained_root", "scope"))
    for path in (root, retained, scope):
        require(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir()
                and not any(part.is_symlink() for part in (path, *path.parents)), "canonical actual roots")
    require(root != retained and Path.cwd() == root, "separate exact current and retained checkouts")
    context = {}
    for name in PUBLIC_FIELDS:
        value = os.environ.get(name)
        require(type(value) is str and value and "\0" not in value, "complete actual public job context")
        context[name] = value
    require(context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_JOB"] == "backward-inputs-native"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized joint SOURCE job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".backward-inputs-native-current" and retained == workspace / ".backward-inputs-native-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-backward-inputs-native-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"python-compile.stdout", "python-compile.stderr", "python-compile.exit",
                "python-compile-report.json", "workflow.stdout", "workflow.stderr"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.backward-inputs.native-workflow-input.v1",
            "fixed four-repair SOURCE workflow schema")
    pin = W["core_program"]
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
            and W["compilation_only"] is False and W["native_numeric_qualification"] is False,
            "entire fixed dependency population; numerical qualification requires all actual stages")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "fixed complete workflow controller")
    require(A.same(W["public_context_fields"], list(PUBLIC_FIELDS))
            and W["deadlines_seconds"] == {"recovery": 2040, "apply": 600, "read": 600, "cold": 2040},
            "all ten public fields and the unchanged bounded recovery/SOURCE deadlines")
    require(custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode()
            and custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
            "exact current and immutable retained detached checkout heads")
    recovery = A.decode(files[W["recovery_input"]["path"]])
    require(A.same(recovery["files"], W["recovery_program_files"])
            and A.same(recovery["programs"], W["recovery_programs"])
            and A.same(recovery["retained_files"], W["retained_files"])
            and recovery["retained_commit"] == W["retained_commit"]
            and len(recovery["retained_files"]) == 68, "unchanged original source carrier contract")
    for pin in recovery["retained_files"]:
        custody.read(A.relative(retained, pin["path"]), pin)
    I = A.decode(files[W["core_input"]["path"]])
    checked_root, checked, core_compile = A.bind_input(
        root, root / W["core_input"]["path"], W["core_input"]["sha256"], custody)
    require(checked_root == root and A.same(I, checked)
            and A.same(I["programs"]["apply"], W["core_program"])
            and I["file_count"] == 151 and I["python_count"] == 80
            and I["complete_file_bytes"] == 8154977
            and A.same(core_compile, dict(path=str(root / W["core_input"]["path"]),
                **{key: W["core_input"][key] for key in ("blob_sha", "bytes", "sha256")})),
            "entire exact ordered151/80 core closure and whole input")
    registry = {pin["path"]: pin for pin in W["files"]}
    require(all(pin["path"] in registry and A.same(registry[pin["path"]], pin) for pin in I["fixed_dependencies"])
            and A.same(registry[W["core_input"]["path"]], W["core_input"]),
            "complete union closure retained without substituting any fixed dependency")
    original = A.decode(files[W["original_source_workflow_input"]["path"]])
    require(original["deadlines_seconds"] == {"recovery": 2040, "apply": 600}
            and original["execution"]["architecture"] == "aarch64"
            and original["execution"]["runner"] == "ubuntu-24.04-arm"
            and W["execution"]["architecture"] == "x86_64"
            and W["execution"]["runner"] == "ubuntu-24.04"
            and A.same({key: W["budgets"][key] for key in original["budgets"]}, original["budgets"])
            and all(pin["path"] in registry and A.same(registry[pin["path"]], pin)
                    for pin in original["files"]),
            "every original integrated SOURCE dependency, architecture and budget retained")
    for key in ("recovery_input", "recovery_program_files", "recovery_programs",
                "retained_commit", "retained_tree", "retained_files", "public_context_fields"):
        require(A.same(W[key], original[key]), "complete unchanged recovery/source contract " + key)
    for key in ("outer", "phase_reader", "supervisor", "original_emitter"):
        require(A.same(W["programs"][key], original["programs"][key]),
                "complete unchanged original supervision/helper " + key)
    pin = W["programs"]["outer"]
    S = module(files[pin["path"]], root / pin["path"], "clone_original_outer_supervisor")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **context),
            "only the exact original ten public fields and BASE3 environment")
    pin = W["programs"]["phase_reader"]
    R = module(files[pin["path"]], root / pin["path"], "clone_original_stopped_phase_reader")
    cold = A.decode(files[W["cold_input"]["path"]])
    require(A.same(cold["source_input"], W["core_input"])
            and A.same(cold["programs"]["apply"], W["core_program"])
            and A.same(cold["programs"]["cold"], W["programs"]["cold"])
            and all(A.same(registry.get(pin["path"]), pin) for pin in cold["files"])
            and cold["cold_count"] == 2 and cold["processes_each"] == 54
            and cold["products_each"] == 57 and cold["external_source_call_sites"] == 22396
            and cold["unchanged_object_count"] == 46
            and A.same(cold["runtime_counts"], I["runtime_counts"]),
            "complete same-job two-cold closure and exact new union source")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable, limit=32 << 20)
    syntax = read_python(A, custody, root, retained, scope, W, args.input_sha256)
    return A, custody, S, R, root, retained, scope, W, I, context, executable, compiled, syntax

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

def recovered_source(A, custody, R, scope):
    complete = R.read_json(A, custody, scope / "recovered/report.json")
    value = complete["value"]
    require(value["schema"] == "heptatorch.retained-r46.source-recovery.v1"
            and value["status"] == "PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"
            and A.same({key: value[key] for key in ("source70_count", "hardsigmoid_client14_count",
                        "retained_toolchain_count", "selected_file_count")},
                       dict(source70_count=70, hardsigmoid_client14_count=14,
                            retained_toolchain_count=2, selected_file_count=86))
            and value["actual_original_restore_executed"] is True
            and value["actual_HIA_compilation"] is False and value["actual_HIA_execution"] is False
            and value["historical_numerical_qualification_transferred"] is False,
            "complete original recovery86 without qualification transfer")
    require(len(value["selected_rows"]) == 86, "complete selected recovery population")
    for row in value["selected_rows"]:
        fact = row["current_source_fact"]
        require(Path(fact["path"]).is_relative_to(scope / "recovered"), "actual current recovery destination")
        custody.read(Path(fact["path"]), fact["identity"])
        require(A.same(custody.files[fact["path"]]["stat"], fact["physical"]),
                "complete original recovery bytes and nine physical fields")
    custody.stable()
    return complete

def read_source(A, custody, R, root, scope, W, I):
    pin = W["programs"]["source_phase"]
    source = module(custody.read(root / pin["path"], pin, 1 << 20),
                    root / pin["path"], "backward_inputs_pure_stopped_source")
    require(A.same(source.CORE_INPUT, W["core_input"])
            and A.same(source.CORE_APPLY, W["core_program"]),
            "same complete unchanged original SOURCE producer and input")
    return source.read_source(A, custody, R, root, scope, W, I)


def read_cold(A, custody, S, R, root, scope, W, I):
    pin = W["cold_input"]
    J = A.decode(custody.read(root / pin["path"], pin, 2 << 20))
    require(A.same(J["source_input"], W["core_input"])
            and A.same(J["programs"]["apply"], W["core_program"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and J["cold_count"] == 2 and J["processes_each"] == 54
            and J["products_each"] == 57 and J["external_source_call_sites"] == 22396
            and J["unchanged_object_count"] == 46,
            "same complete current union cold input")
    p = W["programs"]["cold"]
    Q = module(custody.read(root / p["path"], p, 1 << 20), root / p["path"], "union_complete_cold_reader")
    value = Q.read_complete(A, custody, root, J, I, scope / "cold", R, S)
    require(value["status"] == "PASS_COMPLETE_STOPPED_BACKWARD_INPUTS_TWO_COLD_ONLY"
            and value["actual_HIA_compilation"] is True
            and value["actual_native_application_executed"] is False and value["actual_Torch"] is False
            and value["numeric_qualification"] is False and value["full_PyTorch_qualification"] is False
            and value["all108_processes_stopped"] is True and value["all114_product_instances_read"] is True
            and value["all46_original_objects_exact_each"] is True and value["physical_relocations_each"] == 22396,
            "entire actual current compilation and whole stopped products")
    saved = value["report"]
    expected = dict(status=saved["value"]["status"],
        report={key: saved[key] for key in ("path", "blob_sha", "bytes", "sha256")},
        actual_HIA_compilation=True, actual_native_application_executed=False,
        actual_Torch=False, numeric_qualification=False, full_PyTorch_qualification=False)
    require(A.same(A.decode(custody.read(scope / "cold-process/runner.stdout", limit=64 << 20)), expected),
            "whole original cold stdout names the exact full report")
    custody.stable()
    return value


def bind_numeric(A, custody, root, W):
    require(W["phase_deadlines_seconds"] == {
        "reference_source":600,"native_source":600,"reference_prepare":2040,
        "actual_reference_each":2040,"native_each":600}
        and W["native_images"] == 2
        and W["numeric_population"] == dict(original_None_refusals_each=2,
            original_None_cases_each=28,original_None_attempts_each=46,
            inputs_cases_each=35,inputs_attempts_each=48,inputs_steps_each=57),
        "both complete public populations and unchanged individual deadlines")
    registry = {pin["path"]:pin for pin in W["files"]}
    np,ni = W["native_program"],W["native_input"]
    N = module(custody.read(root/np["path"],np,1<<20),root/np["path"],"inputs_complete_native_gate")
    native_input = A.decode(custody.read(root/ni["path"],ni,1<<20))
    require(A.same(native_input["programs"]["native"],np)
            and A.same(native_input["dependencies"],N.FIXED)
            and A.same(N.FIXED["core"],W["core_program"])
            and A.same(N.FIXED["core_input"],W["core_input"]),
            "whole collector binds exactly this ordered SOURCE and both references")
    require(set(W["reference_families"]) == {"none","inputs"},
            "exact two complete fixed reference families")
    references = {}
    for role,prefix,cases,attempts in (("none","none_",28,46),("inputs","",35,48)):
        item=W["reference_families"][role]
        require(set(item)=={"program","input","cases","case_count","backward_attempts"}
                and item["case_count"]==cases and item["backward_attempts"]==attempts
                and A.same(item["program"],N.FIXED[prefix+"reference"])
                and A.same(item["input"],N.FIXED[prefix+"reference_input"])
                and A.same(item["cases"],N.FIXED[prefix+"cases"]),
                "all complete fixed same-job reference identities")
        FI=A.decode(custody.read(root/item["input"]["path"],item["input"],1<<20))
        require(A.same(FI["programs"]["reference"],item["program"])
                and A.same(FI["cases"],item["cases"])
                and FI["case_count"]==cases and FI["backward_attempts"]==attempts
                and FI["reference_children"]==1 and FI["child_deadline_seconds"]==600,
                "same complete original reference parent and child contract")
        references[role]=FI
    def pins(value):
        if type(value) is dict:
            if set(value)=={"path","blob_sha","bytes","sha256"}:
                yield value
            else:
                for child in value.values():
                    yield from pins(child)
        elif type(value) is list:
            for child in value:
                yield from pins(child)
    for value in (native_input,*references.values()):
        for pin in pins(value):
            require(A.same(registry.get(pin["path"]),pin),
                    "every transitive current native/reference input pin is present whole")
    custody.stable()
    return N,native_input


def read_reference_source(A,custody,root,scope,W,role):
    item=W["reference_families"][role]
    R=module(custody.read(root/item["program"]["path"],item["program"],1<<20),
             root/item["program"]["path"],"inputs_plan_reference_"+role)
    K=module(custody.read(root/item["cases"]["path"],item["cases"],1<<20),
             root/item["cases"]["path"],"inputs_plan_cases_"+role)
    expected=A.decode(A.encode(R.source_controls(A,K,root,custody)))
    path=scope/("reference-"+role+"-source")/"report.json"
    raw=custody.read(path,limit=64<<20)
    require(A.same(A.decode(raw),expected)
            and expected["status"]=="PASS_COMPLETE_REFERENCE_PLAN_SOURCE_ONLY"
            and expected["case_count"]==item["case_count"]
            and expected["backward_attempts"]==item["backward_attempts"]
            and expected["actual_Torch_executed"] is False
            and expected["terminal_contract"]["status"]=="PASS_COMPLETE_TERMINAL_CONTRACT_SOURCE_ONLY"
            and expected["terminal_contract"]["control_count"]==16
            and expected["terminal_contract"]["rejected_mutations"]==14,
            "complete original plan and all16 original terminal controls re-read")
    return dict(report=dict(path=str(path),**A.identity(raw)),value=expected)


def read_native_source(A,custody,root,scope,W,N):
    modules={}
    for role in ("original_worker","cases"):
        pin=N.FIXED[role]
        modules[role]=module(custody.read(root/pin["path"],pin,1<<20),
                             root/pin["path"],"inputs_native_SOURCE_"+role)
    expected=A.decode(A.encode(N.source_controls(A,modules["original_worker"],modules["cases"])))
    path=scope/"native-source/report.json"
    raw=custody.read(path,limit=64<<20)
    require(A.same(A.decode(raw),expected)
            and expected["status"]=="PASS_COMPLETE_BACKWARD_INPUTS_NATIVE_FORMAT_SOURCE_ONLY"
            and expected["native_format_total"]==16
            and expected["complete_original_owner_diagnostic_controls"]["control_count"]==10
            and expected["case_count"]==35 and expected["all_steps"]==57
            and expected["backward_attempts"]==48
            and expected["actual_HIA"] is False and expected["actual_Torch"] is False,
            "all original10 Owner serialization and16 new packet controls, without native execution")
    return dict(report=dict(path=str(path),**A.identity(raw)),value=expected)


def current_reference(A,custody,root,scope,W,role):
    item=W["reference_families"][role]
    pin,ip=item["program"],item["input"]
    F=module(custody.read(root/pin["path"],pin,1<<20),root/pin["path"],"inputs_fixed_reference_"+role)
    value=F.read_complete_reference(str(root),str(root/ip["path"]),ip["sha256"],
        str(scope/"private-reference"),scope/("reference-"+role))
    require(value["status"]=="PASS_COMPLETE_STOPPED_BACKWARD_REFERENCE_ONLY"
            and value["family"]["case_count"]==item["case_count"]
            and value["family"]["backward_attempts"]==item["backward_attempts"]
            and value["actual_Torch_executed"] is True
            and value["actual_native_HIA"] is False
            and value["native_numeric_qualification"] is False,
            "all actual same-job original fixed-wheel observations and complete private custody")
    return value


def current_native(A,custody,root,scope,W,label,image,admission,references):
    pin,ip=W["native_program"],W["native_input"]
    N=module(custody.read(root/pin["path"],pin,1<<20),root/pin["path"],"inputs_actual_native_reader_"+label)
    I=A.decode(custody.read(root/ip["path"],ip,1<<20))
    binary_pin={key:image[key] for key in ("blob_sha","bytes","sha256")}
    value=N.read_native(A,custody,I,root,Path(image["path"]),binary_pin,references,
                       scope/("native-"+label),admission)
    require(value["status"]=="PASS_COMPLETE_STOPPED_BACKWARD_INPUTS35_48_AND_NONE28_46"
            and value["actual_native_HIA"] is True and value["native_numeric_qualification"] is True
            and value["full_PyTorch_qualification"] is False
            and value["no_process_started_by_reader"] is True,
            "all complete original and selected-input native gates independently re-read")
    stdout=A.decode(custody.read(scope/("native-"+label+"-process")/"runner.stdout",limit=64<<20))
    require(A.same(stdout,dict(status=value["status"],report=value["report"])),
            "actual native child returned the exact whole stopped report")
    return value


def current_failed_native(A,custody,root,scope,W,label,image,admission,references):
    pin,ip=W["native_program"],W["native_input"]
    N=module(custody.read(root/pin["path"],pin,1<<20),root/pin["path"],"inputs_failed_native_reader_"+label)
    I=A.decode(custody.read(root/ip["path"],ip,1<<20))
    value=N.read_failed_native(A,custody,I,root,Path(image["path"]),
        {key:image[key] for key in ("blob_sha","bytes","sha256")},references,
        scope/("native-"+label),admission)
    require(value["status"]=="FAIL_PRESERVED_ALL_STARTED_PHASES_STOPPED"
            and value["all_started_phases_stopped"] is True
            and value["safe_to_start_independent_next_image"] is True
            and value["native_numeric_qualification"] is False
            and value["full_PyTorch_qualification"] is False
            and value["no_process_started_by_reader"] is True,
            "complete failed image remains failed with exact stopped evidence")
    return value


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","input","input-sha256","retained-root","scope"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    A,custody,S,R,root,retained,scope,W,I,context,exe,compiled,syntax=bootstrap(args)
    N,native_input=bind_numeric(A,custody,root,W)
    put=lambda path,value:A.put_report(path,A.encode(value))
    context_pin=A.put(scope/"current-job.json",A.encode(context),mode=0o444)
    require(A.same(A.decode(custody.read(scope/"current-job.json",context_pin)),context),
            "all and only actual ten public context fields retained")
    report=dict(schema="heptatorch.backward-inputs.actual-native-workflow.v1",
        status="ENTERED_ONCE",actual_context=context,context_record=context_pin,
        complete_compiled_python=compiled,complete_prior_python_preflight=syntax,
        phases={},phase_intents={},readbacks={},primary_failure=None,retention_failures=[],
        native_image_failures=[], native_image_stop_proofs={},
        complete_same_job_SOURCE=False,complete_same_job_two_cold=False,
        actual_CPython_SOURCE=True,actual_HIA_compilation=False,actual_HIA_execution=False,
        actual_Torch=False,actual_reference_states={"none":False,"inputs":False},
        actual_native_states={"a":False,"b":False},physical_relocation_verification=False,
        native_numeric_qualification=False,full_PyTorch_qualification=False,
        all14_original_limits_unchanged=True,
        HIA_and_client_qualification_not_inherited_from_ancestor=True)
    primary,images=None,None
    def phase(name,argv,directory,seconds,*,base=False,shell=False,allowed=(0,),empty_stderr=True):
        report["phase_intents"][name]=dict(argv=argv,directory=str(directory),seconds=seconds,
                                           allowed=list(allowed),empty_stderr=empty_stderr)
        report["phases"][name]=run_phase(A,custody,S,R,W,root,argv,directory,seconds,allowed,
                                         base_environment=base,shell=shell,empty_stderr=empty_stderr)
    def keep(name,value):
        frozen=A.decode(A.encode(value))
        report["readbacks"][name]=put(scope/("readback-"+name+".json"),frozen)
        return frozen
    try:
        rp,ri=W["recovery_programs"]["recover"],W["recovery_input"]
        phase("recovery",[str(exe),"-I","-S","-B",str(root/rp["path"]),
            "--repository",str(root),"--input",str(root/ri["path"]),"--input-sha256",ri["sha256"],
            "--retained-root",str(retained),"--output",str(scope/"recovered")],
            scope/"recovery-process",2040)
        recovered=keep("recovery",recovered_source(A,custody,R,scope))
        sp,ci=W["programs"]["source_phase"],W["core_input"]
        argv=[str(exe),"-I","-S","-B",str(root/sp["path"]),"run",
              "--repository",str(root),"--input",str(root/ci["path"]),"--input-sha256",ci["sha256"],
              "--program-sha256",sp["sha256"],"--source",str(scope/"recovered/source70"),
              "--client",str(scope/"recovered/hardsigmoid-client14"),"--output",str(scope/"repair")]
        phase("apply",argv,scope/"apply-process",600)
        read_argv=list(argv)
        require(read_argv[5]=="run","one fixed producer mode")
        read_argv[5]="read"
        phase("read",read_argv,scope/"read-process",600)
        source=keep("source",read_source(A,custody,R,root,scope,W,I))
        report["complete_same_job_SOURCE"]=True
        sf=source["original_report"]["fact"]
        admission=dict(path=sf["path"],pin={key:sf[key] for key in ("blob_sha","bytes","sha256")})
        reference_sources={}
        for role in ("none","inputs"):
            item=W["reference_families"][role]
            fp,fi=item["program"],item["input"]
            phase("reference-"+role+"-source",[str(exe),"-I","-S","-B",str(root/fp["path"]),"source",
                "--repository",str(root),"--input",str(root/fi["path"]),"--input-sha256",fi["sha256"],
                "--output",str(scope/("reference-"+role+"-source"))],
                scope/("reference-"+role+"-source-process"),600,base=True)
            reference_sources[role]=keep("reference-"+role+"-source",
                read_reference_source(A,custody,root,scope,W,role))
        np,ni=W["native_program"],W["native_input"]
        phase("native-source",[str(exe),"-I","-S","-B",str(root/np["path"]),"source",
            "--repository",str(root),"--input",str(root/ni["path"]),"--input-sha256",ni["sha256"],
            "--output",str(scope/"native-source")],scope/"native-source-process",600,base=True)
        native_source=keep("native-source",read_native_source(A,custody,root,scope,W,N))
        pin=W["programs"]["private_cache_source"]
        cache=module(custody.read(root/pin["path"],pin),root/pin["path"],"inputs_original_private_cache")
        cache_value=A.decode(A.encode(cache.run_source(A,custody,root,scope/"private-cache-source")))
        require(A.same(cache_value,cache.read_source(A,custody,root,scope/"private-cache-source")),
                "complete original private-cache SOURCE and stopped reader")
        keep("private-cache-source",cache_value)
        cp,ji=W["programs"]["cold"],W["cold_input"]
        report["actual_HIA_compilation"]=None
        phase("cold",[str(exe),"-I","-S","-B",str(root/cp["path"]),
            "--repository",str(root),"--input",str(root/ji["path"]),"--input-sha256",ji["sha256"],
            "--repair",str(scope/"repair"),"--compiler",str(scope/"recovered/toolchain/stack-module-compiler"),
            "--linker",str(scope/"recovered/toolchain/stack-linker-session"),"--output",str(scope/"cold")],
            scope/"cold-process",2040)
        cold=keep("cold",read_cold(A,custody,S,R,root,scope,W,I))
        report["actual_HIA_compilation"]=True
        report["complete_same_job_two_cold"]=True
        report["physical_relocation_verification"]=True
        images=[cold["observed_images"][label] for label in ("cold-a","cold-b")]
        require(len(images)==2 and all(images[0][key]==images[1][key] for key in ("blob_sha","bytes","sha256")),
                "two actual complete53-module images have equal full identities")
        report["observed_images"]=images
        pp=W["programs"]["prepare_reference"]
        phase("reference-prepare",["/bin/bash",str(root/pp["path"]),str(root),str(scope/"private-reference")],
              scope/"reference-prepare-process",2040,shell=True)
        complete_references,references={},{}
        for role in ("none","inputs"):
            item=W["reference_families"][role]
            fp,fi=item["program"],item["input"]
            report["actual_reference_states"][role]=None
            phase("reference-"+role,[str(exe),"-I","-S","-B",str(root/fp["path"]),"run",
                "--repository",str(root),"--input",str(root/fi["path"]),"--input-sha256",fi["sha256"],
                "--reference-root",str(scope/"private-reference"),"--output",str(scope/("reference-"+role))],
                scope/("reference-"+role+"-process"),2040)
            complete_references[role]=keep("reference-"+role,current_reference(A,custody,root,scope,W,role))
            report["actual_reference_states"][role]=True
            path=scope/("reference-"+role)/"reference.json"
            references[role]=dict(path=str(path),pin=A.identity(custody.read(path,limit=64<<20)))
        report["actual_Torch"]=True
        native_results,failed_native_results={},{}
        for label,image in zip(("a","b"),images):
            report["actual_native_states"][label]=None
            phase_name="native-"+label
            try:
                phase(phase_name,[str(exe),"-I","-S","-B",str(root/np["path"]),"run",
                    "--repository",str(root),"--input",str(root/ni["path"]),"--input-sha256",ni["sha256"],
                    "--binary",image["path"],"--binary-pin",json.dumps({key:image[key] for key in ("blob_sha","bytes","sha256")},sort_keys=True),
                    "--references",json.dumps(references,sort_keys=True),"--client-admission",json.dumps(admission,sort_keys=True),
                    "--output",str(scope/("native-"+label))],scope/("native-"+label+"-process"),600,
                    base=True,allowed=(0,1),empty_stderr=False)
                terminal=report["phases"][phase_name]
                if terminal["value"]["exit_code"] != 0:
                    raise ValueError("independent native worker refused its original gates: "+label)
                require(terminal["value"]["stderr_bytes"]==0,
                        "successful native worker retains original empty stderr gate")
                native_results[label]=keep(phase_name,
                    current_native(A,custody,root,scope,W,label,image,admission,references))
                report["actual_native_states"][label]=True
                report["actual_HIA_execution"]=True
            except BaseException as error:
                failure=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
                item=dict(image=label,failure=failure,complete_outer_stop_proven=False,
                          independent_worker_gates_remain_failed=True)
                report["native_image_failures"].append(item)
                if phase_name in report["phases"]:
                    try:
                        intent=report["phase_intents"][phase_name]
                        stopped=R.stopped(A,custody,S,Path(intent["directory"]),intent["argv"],intent["seconds"],
                            report["phases"][phase_name]["value"],set(intent["allowed"]),intent["empty_stderr"])
                        require(A.same(stopped,report["phases"][phase_name]),
                                "complete original stopped outer tree before another independent image")
                        item["complete_outer_stop_proven"]=True
                        report["native_image_stop_proofs"][label]=keep(phase_name+"-failed-parent-stop",stopped)
                        try:
                            failed_native_results[label]=keep(phase_name+"-failed",
                                current_failed_native(A,custody,root,scope,W,label,image,admission,references))
                            item["original_worker_failure"]=failed_native_results[label]["primary_failure"]
                            item["complete_failed_worker_readback"]=report["readbacks"][phase_name+"-failed"]
                        except BaseException as read_error:
                            item["failed_worker_readback_error"]=dict(type=type(read_error).__name__,
                                message=str(read_error),traceback=traceback.format_exc())
                    except BaseException as stop_error:
                        item["outer_stop_evidence_error"]=dict(type=type(stop_error).__name__,
                            message=str(stop_error),traceback=traceback.format_exc())
                if primary is None:
                    primary=error
                    report["primary_failure"]=(item["original_worker_failure"]
                        if "original_worker_failure" in item else failure)
                if not item["complete_outer_stop_proven"]:
                    break
        if report["native_image_failures"]:
            for label,value in failed_native_results.items():
                image=images[0 if label=="a" else 1]
                require(A.same(current_failed_native(A,custody,root,scope,W,label,image,admission,references),value),
                        "all retained failed phase evidence repeats after the independent image attempts")
            raise primary
        left=native_results["a"]["complete_numerical_observations"]
        right=native_results["b"]["complete_numerical_observations"]
        require(A.same(left,right) and len(left["original_None_before"])==2
                and len(left["original_None_after"])==28 and len(left["selected_inputs"])==35
                and sum(len(row["steps"]) for row in left["selected_inputs"])==57,
                "all complete old and new observations agree between independent images")
        report["complete_two_image_comparison"]=put(scope/"comparison.json",
            dict(schema="heptatorch.backward-inputs.two-image-comparison.v1",
                population=W["numeric_population"],complete_numerical_observations=left,
                complete_native_readbacks={label:report["readbacks"]["native-"+label] for label in ("a","b")},
                complete_fixed_reference_readbacks={role:report["readbacks"]["reference-"+role] for role in ("none","inputs")},
                both_whole_comparable_values_equal=True,all57_step_states_per_image_preserved=True,
                original_None_regressions_complete=True,all_Owner_and_transport_originals_retained=True,
                exact_error_text_between_Torch_and_HIA_qualified=False,actual_HIA=True,actual_Torch=True,
                native_numeric_qualification=True,full_PyTorch_qualification=False))
        require(A.same(recovered_source(A,custody,R,scope),recovered)
                and A.same(read_source(A,custody,R,root,scope,W,I),source)
                and A.same(read_cold(A,custody,S,R,root,scope,W,I),cold)
                and A.same(read_python(A,custody,root,retained,scope,W,args.input_sha256),syntax)
                and A.same(read_native_source(A,custody,root,scope,W,N),native_source)
                and A.same(cache.read_source(A,custody,root,scope/"private-cache-source"),cache_value),
                "all complete original recovery, SOURCE, compile, native-format and cold readbacks remain unchanged")
        for role in ("none","inputs"):
            require(A.same(read_reference_source(A,custody,root,scope,W,role),reference_sources[role])
                    and A.same(current_reference(A,custody,root,scope,W,role),complete_references[role]),
                    "both original complete plan/private-reference readbacks repeat unchanged")
        for label,image in zip(("a","b"),images):
            require(A.same(current_native(A,custody,root,scope,W,label,image,admission,references),
                           native_results[label]),
                    "both complete native public returns repeat after all processes stopped")
        expected_phases={"recovery","apply","read","reference-none-source","reference-inputs-source",
            "native-source","cold","reference-prepare","reference-none","reference-inputs","native-a","native-b"}
        require(set(report["phase_intents"])==set(report["phases"])==expected_phases,
                "every complete required phase executed once without retry")
        stopped_phases={}
        for name,intent in report["phase_intents"].items():
            value=R.stopped(A,custody,S,Path(intent["directory"]),intent["argv"],intent["seconds"],
                            report["phases"][name]["value"],set(intent["allowed"]),intent["empty_stderr"])
            require(A.same(value,report["phases"][name]),
                    "each original complete terminal receipt, exact process identities and EOFs are unchanged")
            stopped_phases[name]=value
        report["complete_stopped_workflow"]=put(scope/"complete-stopped-native-workflow.json",
            dict(schema="heptatorch.backward-inputs.complete-stopped-workflow.v1",
                complete_phases=stopped_phases,complete_readbacks=report["readbacks"],
                exact_context_record=context_pin,complete_preflight=syntax["report"],
                complete_native_comparison=report["complete_two_image_comparison"],
                all108_tool_processes_stopped=True,all114_product_instances_read=True,
                physical_relocations_each=22396,all46_original_objects_exact_each=True,
                all14_original_limits_unchanged=True,all57_states_each_preserved=True,
                actual_CPython_SOURCE=True,actual_HIA_compilation=True,actual_HIA_execution=True,
                actual_Torch=True,native_numeric_qualification=True,full_PyTorch_qualification=False))
        report["native_numeric_qualification"]=True
        report["status"]="PASS_ACTUAL_BACKWARD_INPUTS35_48_NONE28_46_TWO_COLD_FIXED_TORCH"
    except BaseException as error:
        if primary is None:
            primary=error
            report["primary_failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        elif error is not primary:
            report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                    traceback=traceback.format_exc()))
        put(scope/"FAILURE.json",report["primary_failure"])
    finally:
        if (scope/"cold/REPORT.json").is_file():
            try:
                raw=custody.read(scope/"cold/REPORT.json",limit=64<<20)
                observed=A.decode(raw)
                require(observed["actual_HIA_compilation"] is None
                        or type(observed["actual_HIA_compilation"]) is bool,
                        "complete original compilation execution tri-state")
                report["actual_HIA_compilation"]=observed["actual_HIA_compilation"]
                report["retained_cold_report"]=dict(path=str(scope/"cold/REPORT.json"),**A.identity(raw))
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                        traceback=traceback.format_exc()))
                if primary is None:
                    primary=error
        for role in ("none","inputs"):
            path=scope/("reference-"+role)/"report.json"
            if path.is_file():
                try:
                    raw=custody.read(path,limit=64<<20)
                    value=A.decode(raw)
                    flag=value["actual_Torch_executed"]
                    require(flag is None or type(flag) is bool,
                            "whole original private execution three-state evidence")
                    report["actual_reference_states"][role]=flag
                    report.setdefault("retained_reference_reports",{})[role]=dict(path=str(path),**A.identity(raw))
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary=error
        for label in ("a","b"):
            path=scope/("native-"+label)/"report.json"
            if path.is_file():
                try:
                    raw=custody.read(path,limit=64<<20)
                    value=A.decode(raw)
                    require(type(value["actual_native_HIA"]) is bool,
                            "whole actual native execution evidence from complete retained report")
                    report["actual_native_states"][label]=value["actual_native_HIA"]
                    report.setdefault("retained_native_reports",{})[label]=dict(path=str(path),**A.identity(raw))
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary=error
        for field,states in (("actual_Torch",report["actual_reference_states"]),
                             ("actual_HIA_execution",report["actual_native_states"])):
            report[field]=(True if any(value is True for value in states.values()) else
                           None if any(value is None for value in states.values()) else False)
        try:
            custody.stable()
            report["complete_input_custody"]=custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"]=True
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary=error
        if primary is not None:
            report["native_numeric_qualification"]=False
            report["status"]="FAIL_ACTUAL_BACKWARD_INPUTS_NATIVE_WORKFLOW_PRESERVED"
        pin=put(scope/"workflow-report.json",report)
        summary=dict(schema="heptatorch.backward-inputs.native-workflow-summary.v1",
            status=report["status"],report=pin,primary_failure=report["primary_failure"],
            retention_failures=report["retention_failures"],population=W["numeric_population"],
            native_image_failures=report["native_image_failures"],
            native_image_stop_proofs=report["native_image_stop_proofs"],
            native_images=2,complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
            complete_same_job_two_cold=report["complete_same_job_two_cold"],
            fixed_runtime=I["expected_runtime"],fixed_runtime_counts=I["runtime_counts"],
            observed_images=report.get("observed_images"),
            actual_reference_states=report["actual_reference_states"],
            actual_native_states=report["actual_native_states"],
            actual_CPython_SOURCE=True,actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_HIA_execution=report["actual_HIA_execution"],actual_Torch=report["actual_Torch"],
            physical_relocation_verification=report["physical_relocation_verification"],
            native_numeric_qualification=report["native_numeric_qualification"],full_PyTorch_qualification=False)
        put(scope/"workflow-summary.json",summary)
        print(json.dumps(summary,sort_keys=True,allow_nan=False),flush=True)
    return 0 if primary is None else 1


if __name__=="__main__":
    raise SystemExit(main())
