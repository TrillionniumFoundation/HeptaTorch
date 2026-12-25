"""Append installation and finite use to the exact completed nine-stage F64 profile."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback

PREFIX = "continuation/integrated_root_seed_profile_v1/actual-f64-installed-v1/"
PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
PHASES = ("python-install", "python-loader-source", "installed-functional", "installation-complete-read")
CAPS = (600, 300, 600, 600)
BASE3 = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load_program(raw, path, name):
    import types
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def bootstrap(repository, input_path, input_sha256, scope, mode):
    repository, input_path, scope = [Path(p).absolute() for p in (repository, input_path, scope)]
    need(repository.resolve(strict=True) == repository and Path.cwd() == repository
         and input_path == repository / PREFIX / "workflow-input.json"
         and scope.resolve(strict=True) == scope, "exact complete installation workflow roots")
    raw = input_path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == input_sha256, "whole installation workflow input")
    W = json.loads(raw)
    need(W["schema"] == "heptatorch.integrated-f64-installed-workflow.input.v1"
         and W["profile"] == PROFILE, "explicit installed F64 successor")
    p = W["programs"]["build"]
    source = (repository / p["path"]).read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(source)).encode() + b"\0" + source).hexdigest(),
                    bytes=len(source), sha256=hashlib.sha256(source).hexdigest())
    need(identity == {k:p[k] for k in identity}, "whole frozen portable profile program")
    A = load_program(source, repository / p["path"], "f64_installed_profile")
    custody = A.Custody()
    custody.read(input_path, A.identity(raw), 1 << 20)
    need([p["path"] for p in W["files"]] == sorted({p["path"] for p in W["files"]})
         and len(W["files"]) == W["file_count"]
         and sum(p["bytes"] for p in W["files"]) == W["full_file_bytes"]
         and sum(p["path"].endswith(".py") for p in W["files"]) == W["python_count"],
         "entire installation closure exact census")
    bodies = {p["path"]:A.read_fixed(repository,custody,p) for p in W["files"]}
    for p in list(W["programs"].values()) + list(W["inputs"].values()):
        need(p["path"] in bodies and A.identity(bodies[p["path"]]) ==
             {k:p[k] for k in ("blob_sha","bytes","sha256")}, "all installed execution roles in closure")
    need(Path(__file__).absolute() == repository / W["programs"]["extension"]["path"],
         "same complete extension program")
    modules = {role:load_program(bodies[p["path"]],repository/p["path"],"f64_installed_"+role)
               for role,p in W["programs"].items() if role not in ("build","preflight","extension")}
    B, S = modules["original_workflow"], modules["supervisor"]
    old_pin = W["inputs"]["original_workflow"]
    old = A.decode(bodies[old_pin["path"]])
    factory = A.decode(bodies[W["inputs"]["factory"]["path"]])
    need(A.same(old["files"],W["original_files"]) and A.same(factory["files"],W["factory_files"])
         and A.same(old["programs"]["build"],W["programs"]["build"])
         and A.same(old["inputs"]["build"],W["inputs"]["build"])
         and A.same(factory["producer"]["program"],W["programs"]["build"])
         and A.same(factory["producer"]["input"],W["inputs"]["build"]),
         "same exact profile and complete original/factory source domains")
    need(W["phase_seconds"] == dict(zip(PHASES,CAPS))
         and W["extension_seconds"] == 2400 and W["extension_step_minutes"] == 42
         and W["job_minutes"] == 320 and W["second_cold_build"] is False,
         "four separate finite phases; no second build")
    if mode == "read":
        need(dict(os.environ) == BASE3, "exact original BASE3 read child")
        context = None
    else:
        context = {key:os.environ[key] for key in B.FIELDS}
        need(context["GITHUB_ACTIONS"] == "true" and context["GITHUB_JOB"] == B.JOB
             and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
             and context["RUNNER_OS"] == "Linux"
             and repository == Path(context["GITHUB_WORKSPACE"]) / B.CURRENT
             and scope == Path(context["RUNNER_TEMP"]) /
                 ("heptatorch-f64-leaf-version-"+context["GITHUB_RUN_ID"]+"-"+context["GITHUB_RUN_ATTEMPT"]),
             "real unchanged job/root/scope for the same profile")
        if mode == "run":
            checked = B.setup(repository,repository/old_pin["path"],old_pin["sha256"],scope)
            need(A.same(checked[2],old) and A.same(checked[-1],context),
                 "complete original parent setup unchanged")
    custody.stable()
    return repository,scope,W,A,custody,modules,old,context


def read_prior(A,custody,modules,repository,scope,old,context):
    B,S = modules["original_workflow"],modules["supervisor"]
    report = B.complete_json(A,custody,scope/"workflow-report.json")
    value = report["value"]
    need(value["status"] == "PASS_ACTUAL_F64_PRIVATE_LEAF_FIXED28_TWO_COLD"
         and value["native_numeric_qualification"] is True
         and value["full_PyTorch_qualification"] is False
         and value["native_failures"] == value["retention_failures"] == []
         and value["native_image_qualified"] == {"native-a":True,"native-b":True}
         and A.same(value["current_job"],context),
         "entire original nine-stage workflow passed before installation")
    preflight=B.complete_json(A,custody,scope/"preflight-report.json")
    need(A.same(value["preflight"],{k:preflight[k] for k in ("path","blob_sha","bytes","sha256")})
         and preflight["value"]["status"]=="PASS_ACTUAL_COMPLETE_OPERATOR_PROFILE_PREFLIGHT"
         and preflight["value"]["files"]==old["file_count"]
         and preflight["value"]["compiled_python"]==old["python_count"]
         and preflight["value"]["full_file_bytes"]==old["full_file_bytes"]
         and preflight["value"]["failures"]==[],
         "complete unchanged original runtime preflight")
    need(value["actual_HIA_compilation"] is True and value["actual_Torch"] is True
         and value["finite_case_count_each"]==28 and value["backward_attempts_each"]==46
         and value["original_before_None_refusals_each"]==2
         and value["historical_qualification_transferred"] is False
         and value["default_main800_changed"] is False and value["original775_profile_changed"] is False,
         "original finite qualification fields and protected profiles")
    summary=B.complete_json(A,custody,scope/"workflow-summary.json")
    expected_summary=dict(status=value["status"],profile=PROFILE,
        phases=[dict(label=r["label"],status=r["status"]) for r in value["phases"]],
        error=value.get("error"),actual_HIA_compilation=value["actual_HIA_compilation"],
        actual_Torch=value["actual_Torch"],native_image_observations=value["native_image_observations"],
        native_image_qualified=value["native_image_qualified"],
        native_numeric_qualification=value["native_numeric_qualification"],
        full_PyTorch_qualification=False,historical_qualification_transferred=False)
    need(A.same(summary["value"],expected_summary),"whole original summary derives from complete report")
    old_input = repository / B.PREFIX / "workflow-input.json"
    need(A.same(value["input"],dict(path=str(old_input),**A.identity(custody.read(old_input,limit=1<<20)))),
         "original report bound to complete original workflow input")
    interpreter = value["interpreter"]
    need(interpreter["path"] == str(Path(sys.executable).resolve(strict=True))
         and A.same({k:interpreter[k] for k in ("blob_sha","bytes","sha256")},
                    A.identity(custody.read(Path(interpreter["path"]),limit=32<<20))),
         "same actual complete interpreter")
    original_modules = B.load_workflow_modules(repository,old,{
        p["path"]:A.read_fixed(repository,custody,p) for p in old["files"]})
    need([r["label"] for r in value["phases"]] == list(B.PHASES), "all nine original phase records")
    previous, final = {}, []
    for row,label,seconds in zip(value["phases"],B.PHASES,B.CAPS):
        need(row["status"] == "PASS" and row["seconds"] == seconds, "original phase passed at original deadline")
        argv = B.phase_command(repository,scope,old,label,interpreter["path"],previous,A,value["input"]["sha256"])
        need(A.same(row["argv"],argv), "original phase exact actual argv")
        selected = original_modules["outer_supervisor"] if label in ("reference-prepare","actual-reference") else S
        terminal = A.stopped(A.api(),A.Custody(),selected,scope/"stages"/label,
            argv,seconds,row["terminal"]["value"],{0,1} if label.startswith("native-") else {0},
            not label.startswith("native-"))
        need(A.same(terminal,row["terminal"]), "entire original stopped receipt and streams reread")
        stdout_raw = custody.read(scope/"stages"/label/"runner.stdout",limit=64<<20)
        stdout = None if label == "reference-prepare" else A.decode(stdout_raw)
        need(A.same(stdout,row["stdout"]), "whole original phase stdout")
        result = B.check_phase(A,A.Custody(),repository,scope,old,original_modules,label,stdout,previous)
        need(custody.read(Path(row["evidence"]["path"]),row["evidence"],64<<20) == A.encode(result),
             "entire original phase evidence independently rederived")
        previous[label] = result
        if label.startswith("native-"):
            for role,current in (("profile",previous["read"]["profile"]),
                                 ("reference",previous["actual-reference"]["readback"])):
                p=row["post_child_complete_profile_and_reference"][role]
                need(custody.read(Path(p["path"]),p,64<<20)==A.encode(current),
                     "original full post-child profile/reference evidence")
        final.append(dict(label=label,terminal=terminal,complete_evidence=row["evidence"]))
    pin=value["complete_final_phase_readbacks"]
    need(custody.read(Path(pin["path"]),pin,64<<20)==A.encode(final),"all original final phase readbacks")
    left,right=[previous[n]["readback"]["phases"]["after"]["complete_cases"] for n in ("native-a","native-b")]
    need(len(left)==len(right)==28 and A.same([x["case_result"] for x in left],[x["case_result"] for x in right]),
         "original complete28 cross-image equality retained")
    custody.stable()
    return dict(report={k:report[k] for k in ("path","blob_sha","bytes","sha256")},
                summary={k:summary[k] for k in ("path","blob_sha","bytes","sha256")},
                original_profile=previous["read"]["profile"],complete_final_phase_readbacks=pin)


def read_installation(A,custody,modules,repository,scope,W):
    I=modules["installer"]
    root=scope/"python-installation"
    programs={name:I.read_program(repository,pin) for name,pin in I.PROGRAMS.items()}
    with I.package_from_complete_bytes(repository,programs) as package:
        wrapper=sys.modules[package.__name__+"._profile"]
        saved,checked_repository,profile_root,before=wrapper._installation(root)
        need(checked_repository==repository and profile_root==scope/"profile",
             "installation retains this same original profile and repository")
        current,raw=wrapper._read_full_profile(repository,profile_root)
        need(wrapper._same(before,current) and raw==custody.read(root/"install-readback.json",limit=64<<20),
             "entire original install-time and current profile readbacks match")
        wrapper._validate_binding(current,profile_root)
        installed_files={}
        for name,pin in I.PROGRAMS.items():
            path=root/"heptatorch_integrated"/name
            data=custody.read(path,{k:pin[k] for k in ("blob_sha","bytes","sha256")},1<<20)
            installed_files[name]=dict(path=str(path),**A.identity(data))
        with package.open_profile(root,profile=PROFILE) as bound:
            need(bound.profile==PROFILE and A.same(bound.binary,current["binary"])
                 and A.same(bound.qualification,current["qualification"]),
                 "public factory reopens all14 and forces this same binary without a session")
            bound_values=dict(profile=bound.profile,binary=bound.binary,qualification=bound.qualification)
    stdout=A.decode(custody.read(scope/"installation-stages/python-install/runner.stdout",limit=64<<20))
    expected=dict(schema="heptatorch.integrated-operator-profile.python-install-result.v1",
        status="PASS_COMPLETE_EXPLICIT_PROFILE_PYTHON_INSTALLATION",profile=PROFILE,
        installation_root=str(root),retained_root=current["full_report"]["value"]["retained_root"],
        binary=current["binary"],complete_client14=current["complete_client14"],
        qualification=current["qualification"],complete_install_readback=saved["complete_install_readback"],
        imported_exact_client14=True,native_process_started_by_installer=False,
        default_heptatorch_package_modified=False,default_main800_profile_modified=False)
    need(A.same(stdout,expected),"complete original installer stdout shape and values")
    custody.stable()
    return dict(installation=saved,installed_files=installed_files,
        complete_profile=current,public_factory=bound_values,stdout=stdout)


def read_loader_source(A,custody,modules,repository,scope):
    S=modules["loader_source"]
    report_path=scope/"python-loader-source/report.json"
    raw=custody.read(report_path,limit=64<<20)
    value=A.decode(raw)
    need(A.same(value,A.decode(custody.read(scope/"installation-stages/python-loader-source/runner.stdout",limit=64<<20))),
         "SOURCE stdout is the entire saved original report")
    need(value["schema"]=="heptatorch.integrated-operator-profile.python-loader-source.v1"
         and value["status"]=="PASS_COMPLETE_PROFILE_PYTHON_LOADER_SOURCE_ONLY"
         and value["total"]==21 and len(value["controls"])==21
         and value["actual_CPython"] is True and value["source_only"] is True
         and value["session_constructor_stub_used_only_for_SOURCE"] is True
         and all(value[k] is False for k in ("actual_profile_build_readback_executed",
             "actual_HIA_execution","actual_Torch_execution","native_numeric_qualification","full_PyTorch_qualification")),
         "all original21 controls retain their limited SOURCE status")
    import ast
    source=custody.read(Path(S.__file__),limit=1<<20)
    tree=ast.parse(source,filename=S.__file__)
    assignments=[node for node in ast.walk(tree) if isinstance(node,ast.Assign)
                 and any(isinstance(t,ast.Name) and t.id=="expected_names" for t in node.targets)]
    need(len(assignments)==1,"one original complete expected21 list")
    names=ast.literal_eval(assignments[0].value)
    need(type(names) is list and len(names)==21 and [r["case"] for r in value["controls"]]==names
         and all(r["outcome"] in ("accepted","rejected") for r in value["controls"]),
         "complete original21 ordered records")
    inputs=[]
    for pin in [S.FIXED["program"],S.FIXED["legacy_import"],*S.FIXED["client14"].values()]:
        path=repository/pin["path"]
        body=custody.read(path,pin,1<<20)
        inputs.append(dict(path=str(path),**A.identity(body)))
    need(A.same(inputs,value["complete_inputs"]),"all original SOURCE whole input identities")
    custody.stable()
    return dict(report=dict(path=str(report_path),**A.identity(raw)),value=value)


def read_functional(A,custody,modules,scope,profile):
    F=modules["functional"]
    path=scope/"installed-functional/functional-report.json"
    raw=custody.read(path,limit=64<<20)
    value=A.decode(raw)
    need(value["schema"]=="heptatorch.installed-integrated-operator-profile.functional-smoke.v1"
         and value["status"]=="PASS_INSTALLED_PROFILE_FUNCTIONAL_SMOKE"
         and value["profile"]==PROFILE and value["installation"]==str(scope/"python-installation")
         and value["passed_cases"]==value["native_processes_observed"]==3
         and value["error"] is None and value["profile_context_closed_normally"] is True
         and value["complete_trace_readback"] is True
         and value["original_profile_qualification_unchanged"] is True
         and value["expected_case_names"]==[c["name"] for c in F.CASES]
         and len(value["cases"])==3
         and all(value[k] is False for k in ("actual_Torch_execution","source506_qualification",
             "complete_native_workload_qualification","full_PyTorch_qualification",
             "new_protocol_test_cases","new_memory_stress_cases")),
         "all three original installed finite examples with no broader qualification")
    need(A.same(value["profile_binary"],profile["binary"])
         and A.same(value["profile_qualification_before"],profile["qualification"])
         and A.same(value["profile_qualification_after"],profile["qualification"]),
         "functional process uses same actual profile binary and unchanged qualification")
    expected_stdout=dict(status=value["status"],cases=3,
        report={k:A.identity(raw)[k] for k in ("bytes","sha256")})
    need(A.same(expected_stdout,A.decode(custody.read(
        scope/"installation-stages/installed-functional/runner.stdout",limit=64<<20))),
        "complete original functional stdout summary")
    traces=[]
    for row,case in zip(value["cases"],F.CASES):
        root=scope/"installed-functional"/case["name"]
        record=custody.read(root/"case.json",limit=64<<20)
        saved={k:v for k,v in row.items() if k!="complete_case_report"}
        need(A.same(A.decode(record),saved) and A.same(row["expected"],case)
             and row["name"]==case["name"] and row["status"]=="PASS"
             and row["error"] is None and row["retention_errors"]==[]
             and row["session_closed_after_context"] is True
             and bool(row["checks"]) and all(v is True for v in row["checks"].values()),
             "complete original case report and all original checks")
        need(row["complete_case_report"]==dict(path=str(root/"case.json"),
             **{k:A.identity(record)[k] for k in ("bytes","sha256")}),"whole original case identity")
        expected=dict(loss_bytes_hex=struct.pack("<"+case["format"],case["loss"]).hex(),
            loss_item_repr=repr(case["loss"]),loss_shape=[],loss_dtype=case["dtype"],
            gradient_present=True,
            gradient_bytes_hex=struct.pack("<"+case["format"]*len(case["gradient"]),*case["gradient"]).hex(),
            gradient_values_repr=repr(case["gradient"]),gradient_shape=[len(case["values"])],
            gradient_dtype=case["dtype"],backward_returned_none=True)
        need(A.same(row["observed"],expected),"same original finite exact values and metadata")
        transport=F.read_transport(root/"native",profile["binary"],row["pid"])
        need(A.same(transport,row["transport"]) and all(v is True for v in transport["checks"].values()),
             "whole original native trace and actual clean stopped process")
        for filename,field in F.TRACE_FILES:
            custody.read(root/"native"/filename,limit=64<<20)
        custody.read(root/"native/transport.json",limit=64<<20)
        traces.append(transport)
    custody.stable()
    return dict(report=dict(path=str(path),**A.identity(raw)),value=value,complete_trace_readbacks=traces)


def read_installed_state(A,custody,modules,repository,scope,W):
    installation=read_installation(A,custody,modules,repository,scope,W)
    source=read_loader_source(A,custody,modules,repository,scope)
    functional=read_functional(A,custody,modules,scope,installation["complete_profile"])
    pin=W["inputs"]["build"]
    current=A.read_profile(repository,repository/pin["path"],pin["sha256"],scope/"profile",profile=PROFILE)
    need(A.same(current,installation["complete_profile"]),"complete same profile still unchanged after installed use")
    return dict(schema="heptatorch.integrated-f64.complete-installed-state.v1",
        status="PASS_COMPLETE_INSTALLED_PROFILE_SOURCE21_FUNCTIONAL3",
        installation=installation,loader_source=source,functional=functional,
        second_cold_build=False,profile_qualification_unchanged=True,
        full_PyTorch_qualification=False)


def stage_command(repository,scope,W,label,interpreter,input_sha256):
    common=[interpreter,"-I","-S","-B"]
    if label=="python-install":
        return common+[str(repository/W["programs"]["installer"]["path"]),
            "--repository",str(repository),"--profile-root",str(scope/"profile"),
            "--profile",PROFILE,"--output",str(scope/"python-installation")]
    if label=="python-loader-source":
        return common+[str(repository/W["programs"]["loader_source"]["path"]),
            "--repository",str(repository),"--output",str(scope/"python-loader-source")]
    if label=="installed-functional":
        return common+[str(repository/W["programs"]["functional"]["path"]),
            "--installation",str(scope/"python-installation"),"--output",str(scope/"installed-functional")]
    need(label=="installation-complete-read","one exact new final read phase")
    return common+[str(repository/W["programs"]["extension"]["path"]),"--mode","read",
        "--repository",str(repository),"--input",str(repository/PREFIX/"workflow-input.json"),
        "--input-sha256",input_sha256,"--scope",str(scope)]


def run_stage(A,custody,S,argv,directory,seconds,repository):
    need(not directory.exists() and directory.parent.is_dir(),"fresh added isolated stage")
    directory.mkdir(mode=0o700)
    with (directory/"supervisor-mirror.stdout").open("x",encoding="utf-8") as mirror:
        with contextlib.redirect_stdout(mirror):
            returned=S.execute(argv,directory,seconds,cwd=repository,mirror_stderr=False)
    frozen=A.decode(A.encode(returned))
    value=A.decode(custody.read(directory/"runner.json",limit=4<<20))
    need(A.same(value,frozen) and "timed_out" not in value and "execution_error" not in value,
         "complete added-stage original supervisor receipt")
    terminal=A.stopped(A.api(),custody,S,directory,argv,seconds,frozen,{0},True)
    need(custody.read(directory/"supervisor-mirror.stdout",limit=64<<20)==
         custody.read(directory/"runner.stdout",limit=64<<20),"complete added-stage stdout mirror")
    return terminal


def stage_evidence(A,custody,modules,repository,scope,W,label):
    if label=="python-install":
        return read_installation(A,custody,modules,repository,scope,W)
    if label=="python-loader-source":
        return read_loader_source(A,custody,modules,repository,scope)
    if label=="installed-functional":
        pin=W["inputs"]["build"]
        profile=A.read_profile(repository,repository/pin["path"],pin["sha256"],scope/"profile",profile=PROFILE)
        return read_functional(A,custody,modules,scope,profile)
    need(label=="installation-complete-read","one exact final read evidence")
    current=read_installed_state(A,custody,modules,repository,scope,W)
    path=scope/"installation-workflow/complete-installed-readback.json"
    raw=custody.read(path,limit=64<<20)
    need(raw==A.encode(current),"whole final BASE3 read and parent replay identical")
    stdout=A.decode(custody.read(scope/"installation-stages"/label/"runner.stdout",limit=64<<20))
    need(A.same(stdout,dict(status=current["status"],report=dict(path=str(path),**A.identity(raw)))),
         "complete final read stdout")
    return current


def run_extension(repository,scope,W,A,custody,modules,old,context):
    area=scope/"installation-workflow"
    need(not area.exists(),"fresh independent installation evidence directory")
    area.mkdir(mode=0o700)
    report=dict(schema="heptatorch.integrated-f64.installed-workflow.v1",status="RUNNING",
        profile=PROFILE,current_job=context,stages=[],error=None,
        same_profile_reused=True,second_cold_build=False,
        original28_46_passed=False,installed_source21_passed=False,installed_functional3_passed=False,
        native_numeric_qualification=False,full_PyTorch_qualification=False)
    active=None
    try:
        preflight=modules["original_workflow"].complete_json(A,custody,scope/"installed-preflight-report.json")
        need(preflight["value"]["status"]=="PASS_ACTUAL_COMPLETE_F64_INSTALLED_PREFLIGHT"
             and preflight["value"]["files"]==W["file_count"]
             and preflight["value"]["compiled_python"]==W["python_count"]
             and preflight["value"]["full_file_bytes"]==W["full_file_bytes"]
             and preflight["value"]["failures"]==[],"all added runtime Python compiled before original project entry")
        need(A.same(A.decode(custody.read(scope/"installed-current-job.json",limit=1<<20)),context),
             "same complete genuine parent context")
        prior=read_prior(A,custody,modules,repository,scope,old,context)
        A.put_report(area/"complete-original-nine-before.json",prior)
        report["original_nine_before"]=dict(path=str(area/"complete-original-nine-before.json"),
            **A.identity(custody.read(area/"complete-original-nine-before.json",limit=64<<20)))
        report["original28_46_passed"]=True
        (scope/"installation-stages").mkdir(mode=0o700)
        interpreter=str(Path(sys.executable).resolve(strict=True))
        input_sha256=A.identity(custody.read(repository/PREFIX/"workflow-input.json",limit=1<<20))["sha256"]
        for label,seconds in zip(PHASES,CAPS):
            active=label
            argv=stage_command(repository,scope,W,label,interpreter,input_sha256)
            row=dict(label=label,seconds=seconds,argv=argv,status="RUNNING")
            report["stages"].append(row)
            row["terminal"]=run_stage(A,custody,modules["supervisor"],argv,
                scope/"installation-stages"/label,seconds,repository)
            evidence=stage_evidence(A,A.Custody(),modules,repository,scope,W,label)
            path=area/(label+".json")
            A.put_report(path,evidence)
            row["evidence"]=dict(path=str(path),**A.identity(custody.read(path,limit=64<<20)))
            row["status"]="PASS"
            if label=="python-loader-source":
                report["installed_source21_passed"]=True
            if label=="installed-functional":
                report["installed_functional3_passed"]=True
        for row in report["stages"]:
            terminal=A.stopped(A.api(),A.Custody(),modules["supervisor"],
                scope/"installation-stages"/row["label"],row["argv"],row["seconds"],
                row["terminal"]["value"],{0},True)
            need(A.same(terminal,row["terminal"]),"entire added-stage stopped receipt replay")
            evidence=stage_evidence(A,A.Custody(),modules,repository,scope,W,row["label"])
            need(custody.read(Path(row["evidence"]["path"]),row["evidence"],64<<20)==A.encode(evidence),
                 "complete added-stage evidence replay")
        after=read_prior(A,A.Custody(),modules,repository,scope,old,context)
        need(A.same(prior,after),"entire original nine-stage source native and two-cold evidence unchanged")
        A.put_report(area/"complete-original-nine-after.json",after)
        report["original_nine_after"]=dict(path=str(area/"complete-original-nine-after.json"),
            **A.identity(custody.read(area/"complete-original-nine-after.json",limit=64<<20)))
        custody.stable()
        report.update(status="PASS_COMPLETE_F64_FIXED28_AND_INSTALLED_SOURCE21_FUNCTIONAL3",
            native_numeric_qualification=True)
    except BaseException as error:
        report.update(status="FAIL_COMPLETE_F64_INSTALLED_WORKFLOW",failed_phase=active,
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),
            native_numeric_qualification=False)
        if report["stages"] and report["stages"][-1]["status"]=="RUNNING":
            report["stages"][-1]["status"]="FAIL"
    A.put_report(area/"report.json",report)
    summary={k:report[k] for k in ("status","profile","same_profile_reused","second_cold_build",
        "original28_46_passed","installed_source21_passed","installed_functional3_passed",
        "native_numeric_qualification","full_PyTorch_qualification","error")}
    summary["stages"]=[dict(label=r["label"],status=r["status"]) for r in report["stages"]]
    A.put_report(area/"summary.json",summary)
    return summary


def emit_extension(repository,scope,W,A,custody,modules):
    E=modules["emitter_original"]
    B=modules["original_workflow"]
    need(E.LIMIT==W["console_bytes"]==2<<20,"one original shared console budget")
    need(len(W["emission_roles"])==W["emission_role_count"] and
         len({r["role"] for r in W["emission_roles"]})==W["emission_role_count"],
         "complete original plus installed emission roster")
    roles=[]
    for row in W["emission_roles"]:
        p=Path(row["path"])
        need(not p.is_absolute() and ".." not in p.parts,"emission remains inside this actual scope")
        roles.append((row["role"],row["path"]))
    result=B.emit_priority(E,scope,roles,sys.stdout.buffer,W["priority_roles"])
    A.put_report(scope/"installed-emission-index.json",result)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode",choices=("run","read","emit"),required=True)
    for name in ("repository","input","input-sha256","scope"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1
         and sys.flags.optimize==0,"actual isolated CPython3.12")
    repository,scope,W,A,custody,modules,old,context=bootstrap(
        args.repository,args.input,args.input_sha256,args.scope,args.mode)
    if args.mode=="emit":
        emit_extension(repository,scope,W,A,custody,modules)
        return 0
    if args.mode=="read":
        try:
            result=read_installed_state(A,custody,modules,repository,scope,W)
            path=scope/"installation-workflow/complete-installed-readback.json"
            A.put_report(path,result)
            print(json.dumps(dict(status=result["status"],
                report=dict(path=str(path),**A.identity(custody.read(path,limit=64<<20)))),
                sort_keys=True,allow_nan=False),flush=True)
            return 0
        except BaseException as error:
            A.put_report(scope/"installation-workflow/final-read-FAILURE.json",
                dict(status="FAIL_COMPLETE_INSTALLED_READ",type=type(error).__name__,
                     message=str(error),traceback=traceback.format_exc()))
            raise
    result=run_extension(repository,scope,W,A,custody,modules,old,context)
    print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
    return 0 if result["status"]=="PASS_COMPLETE_F64_FIXED28_AND_INSTALLED_SOURCE21_FUNCTIONAL3" else 1


if __name__=="__main__":
    raise SystemExit(main())
