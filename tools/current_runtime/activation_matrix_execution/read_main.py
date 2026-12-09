#!/usr/bin/env python3
"""Pure complete activation-matrix replay from a live, pre-spawn-bound seal."""
import argparse
import ast
from collections import OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RUNNER="4ec9151f1ee53648ef4216a8696bea1563a187b7a7536e4ee2312b4d81978b65"
REPLAY="fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
ORIGINAL_REPLAY_NATIVE="cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"


def need(value,message):
    if not value:raise AssertionError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def load(path,name,expected,bind):
    path=Path(path).absolute()
    raw=bind(path,expected)
    module_spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(module_spec)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def forbid(event,args):
    if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty"):
        raise RuntimeError("pure activation reader forbids every child process")
    if event=="import" and args and str(args[0]).split(".")[0]=="torch":
        raise RuntimeError("pure activation reader forbids Torch imports")


def dump(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")


def outer_terminal(args,lib,seal,spec):
    terminal=lib.jsonfile(args.outer_terminal_status,args.expected_outer_terminal_sha256)
    need(terminal["job_id"]==args.expected_outer_job_id and terminal["state"]=="succeeded"
         and type(terminal["exit_code"]) is int and terminal["exit_code"]==0
         and terminal["cancelled"] is False and terminal["timed_out"] is False
         and terminal["output_complete"] is True and terminal["output_durable"] is True
         and terminal["terminal_publication_confirmed"] is True,
         "authoritative successful durable live supervisor; failed runs remain failures")
    streams={}
    for name,path,digest in (("stdout",args.outer_stdout,args.expected_outer_stdout_sha256),
                             ("stderr",args.outer_stderr,args.expected_outer_stderr_sha256)):
        raw=lib.read(path,digest)
        need(terminal["log_synced"][name] is True and terminal["log_truncated"][name] is False
             and terminal["log_errors"][name] is None and
             terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]==len(raw),
             "complete durable actual supervisor stream")
        streams[name]=dict(bytes=len(raw),sha256=sha(raw))
        if name=="stdout":
            lines=[json.loads(line) for line in raw.decode().splitlines()]
            need(lines==[
                dict(stage=spec["label"],status="STARTING_FROZEN_WORKER",
                     oracle_lock_owned_by_child=True,timeout_includes_lock_wait=True),
                {key:seal[key] for key in ("status","label","source_sha256","native_sha256",
                                         "actual_child_pid","actual_child_exit_code")}],
                 "the original live supervisor reached its exact declared terminal")
        else:need(raw==b"","successful live supervisor stderr is empty")
    return dict(job_id=terminal["job_id"],terminal_sha256=args.expected_outer_terminal_sha256,
                streams=streams,exit_code=0,failed_historical_runs_reclassified=False)


def physical_entity(lib,row):
    need(set(row)=={"path","bytes","sha256","mode"},"complete physical source entity")
    raw=lib.read(Path(row["path"]),row["sha256"])
    need(lib.FILES[row["path"]]=={key:row[key] for key in ("bytes","sha256","mode")},
         "all original entity bytes and physical mode")
    return raw


def process_admission(root,spec,seal,runner,lib,receipt,spec_path):
    execution=root/"execution"
    intent=lib.jsonfile(execution/"intent.json",seal["intent_sha256"])
    process=lib.jsonfile(execution/"process.json",seal["execution_sha256"])
    need(intent["schema"]==runner.PROCESS_SCHEMA and intent["argv"]==spec["argv"]
         and intent["cwd"]==str(ROOT) and intent["environment"]==spec["environment"]
         and intent["timeout_seconds"]==spec["timeout_seconds"] and intent["started"] is False
         and intent["stdout_EOF"] is False and intent["stderr_EOF"] is False,
         "complete live pre-spawn intent with the predeclared child argv and environment")
    need(all(process[key]==value for key,value in intent.items()
             if key not in ("started","stdout_EOF","stderr_EOF"))
         and process["started"] is True and type(process["pid"]) is int and process["pid"]>0
         and type(process["exit_code"]) is int and process["exit_code"]==0
         and process["timed_out"] is False and process["forced_cleanup"] is False
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["pid"]==seal["actual_child_pid"] and seal["actual_child_exit_code"]==0,
         "same actual child exited normally with complete stdout and stderr EOF")
    need(physical_entity(lib,intent["python"])[:4]==b"\x7fELF"
         and sha(physical_entity(lib,intent["script"]))==spec["qualifier"]["sha256"]
         and Path(spec["argv"][0]).resolve(strict=True)==Path(intent["python"]["path"])
         and intent["script"]["path"]==str(runner.source_role(spec["qualifier"])),
         "entire actual child interpreter and fixed qualifier source")
    supervisor=intent["supervisor"]
    need(supervisor["name"]=="supervisor" and supervisor["environment"] is None
         and supervisor["script"]["path"]==str(HERE/"run.py")
         and supervisor["script"]["sha256"]==RUNNER and supervisor["cwd"]==str(ROOT)
         and supervisor["flags"]==dict(isolated=1,no_site=1,no_user_site=1,ignore_environment=1,
                                      dont_write_bytecode=1,optimize=0),
         "actual isolated original live supervisor identity")
    supervisor_argv=supervisor["argv"]
    need(len(supervisor_argv)==13 and supervisor_argv[1:4]==["-I","-S","-B"]
         and supervisor_argv[4]==str(HERE/"run.py")
         and len(set(supervisor_argv[5::2]))==4
         and dict(zip(supervisor_argv[5::2],supervisor_argv[6::2]))==
             {"--spec":str(spec_path.absolute()),"--expected-spec-sha256":seal["spec_sha256"],
              "--expected-supervisor-sha256":RUNNER,"--output":str(root)}
         and Path(supervisor_argv[0]).resolve(strict=True)==Path(supervisor["python"]["path"]),
         "the original supervisor actually ran with this exact spec and frozen source identity")
    need({path.name for path in execution.iterdir()}==
         {"intent.json","process.json","supervisor-python.bin","supervisor-script.py","runner.stdout","runner.stderr"},
         "all and only original live process evidence files")
    for key,name in (("python","supervisor-python.bin"),("script","supervisor-script.py")):
        raw=physical_entity(lib,supervisor[key])
        need(raw==lib.read(execution/name,supervisor[key]["sha256"])
             and lib.FILES[str(execution/name)]["mode"]==0o444,
             "complete original supervisor interpreter/script snapshots")
    actual=receipt["actual_process"]
    need(actual["pid"]==process["pid"] and actual["ppid"]==supervisor["pid"]
         and actual["argv"]==spec["argv"] and actual["cwd"]==str(ROOT)
         and actual["environment"]==spec["environment"]
         and actual["flags"]==dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,
                                  dont_write_bytecode=1,optimize=0)
         and actual["python"]==intent["python"] and actual["script"]==intent["script"],
         "actual inside-Torch process equals the original outside intent in every identity role")
    streams={}
    for channel in ("stdout","stderr"):
        raw=lib.read(execution/("runner."+channel),process[channel+"_sha256"])
        need(len(raw)==process[channel+"_bytes"],"complete original worker stdout/stderr")
        streams[channel]=dict(bytes=len(raw),sha256=sha(raw))
        if channel=="stderr":need(raw==b"","successful strict child stderr is empty")
    return dict(pid=process["pid"],supervisor_pid=supervisor["pid"],streams=streams,
                actual_process=actual,whole_pre_spawn_identity_verified=True)


def complete_census(root,seal,lib):
    record=lib.jsonfile(root/"terminal-evidence.json",seal["terminal_evidence_sha256"])
    need(record["schema"]=="heptatorch.activation-matrix.terminal-evidence.v1"
         and record["root"]=="qualification" and record["created_after_worker_exit"] is True
         and record["worker_pid"]==seal["actual_child_pid"] and record["worker_exit_code"]==0
         and record["stdout_EOF"] is True and record["stderr_EOF"] is True
         and record["file_count"]==len(record["files"])
         and record["bytes"]==sum(row["bytes"] for row in record["files"].values()),
         "complete live-supervised terminal census")
    target=root/"qualification"
    files=set();directories=[]
    for path in sorted(target.rglob("*")):
        need(not path.is_symlink() and path.resolve(strict=True)==path,
             "no symlink in closed original qualification evidence")
        relative=path.relative_to(target).as_posix()
        if path.is_dir():directories.append(relative)
        else:
            need(path.is_file(),"only physical regular closed evidence files")
            files.add(relative)
    need(files==set(record["files"]) and directories==record["directories"],
         "all and only the original live-sealed files and directories")
    for relative,row in record["files"].items():
        need(set(row)=={"bytes","sha256","mode"},"complete terminal file entity")
        path=lib.inside(target,relative)
        raw=lib.read(path,row["sha256"])
        need(lib.FILES[str(path)]==row and len(raw)==row["bytes"],
             "complete live-sealed content extent and mode")
    return record


def frozen_inputs(root,seal,lib):
    manifest=lib.jsonfile(root/"input-manifest.json",seal["input_manifest_sha256"])
    need(manifest["schema"]=="heptatorch.activation-matrix.frozen-inputs.v1",
         "original pre-spawn input manifest")
    records=manifest["files"]
    snapshot_paths=set()
    for spelling,row in records.items():
        need(set(row)=={"path","bytes","sha256","mode","snapshot"} and spelling==row["path"]
             and row["snapshot"]=="inputs/"+row["sha256"]+".bin",
             "exact complete source/snapshot role")
        raw=physical_entity(lib,{key:row[key] for key in ("path","bytes","sha256","mode")})
        snapshot=root/row["snapshot"]
        need(lib.read(snapshot,row["sha256"])==raw and lib.FILES[str(snapshot)]["mode"]==0o400,
             "immutable complete pre-spawn source/build snapshot")
        snapshot_paths.add(row["snapshot"])
    need({path.relative_to(root).as_posix() for path in (root/"inputs").iterdir()}==snapshot_paths,
         "complete original frozen snapshot census")
    worker=lib.jsonfile(root/"qualification/source-input-manifest.json")
    need(set(worker)<=set(records),"every actual child source was prebound")
    for spelling,row in worker.items():
        need(all(row[key]==records[spelling][key] for key in ("bytes","sha256","mode")),
             "worker source identity equals its complete pre-spawn bytes/mode")
        path=lib.inside(root/"qualification",row["snapshot"])
        need(len(lib.read(path,row["sha256"]))==row["bytes"]
             and lib.FILES[str(path)]["mode"]==0o400,
             "complete immutable original worker source snapshot")
    need(seal["source_binding"]==dict(child_source_files=len(worker),all_child_inputs_prebound=True,
         source_manifest_sha256=sha(lib.read(root/"qualification/source-input-manifest.json"))),
         "original live seal contains the complete worker input binding")
    return records,worker


def outer_census(root,qualified,frozen,lib):
    expected={"input-manifest.json","preflight.json","terminal-evidence.json","seal.json"}
    expected.update("execution/"+name for name in
                    ("intent.json","process.json","supervisor-python.bin","supervisor-script.py",
                     "runner.stdout","runner.stderr"))
    expected.update(row["snapshot"] for row in frozen.values())
    expected.update("qualification/"+relative for relative in qualified["files"])
    actual=set();directories=set()
    for path in root.rglob("*"):
        need(not path.is_symlink() and path.resolve(strict=True)==path,
             "no symlink in the complete supervisor envelope")
        relative=path.relative_to(root).as_posix()
        if path.is_dir():directories.add(relative)
        else:
            need(path.is_file(),"only original regular supervisor evidence")
            actual.add(relative)
    needed_dirs={"inputs","execution","qualification"}
    needed_dirs.update("qualification/"+name for name in qualified["directories"])
    need(actual==expected and directories==needed_dirs,
         "all and only the complete live supervisor and worker files/directories")
    return dict(files=len(actual),directories=len(directories))


def matrix_contract(raw):
    tree=ast.parse(raw)
    main=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="main")
    calls=[node for node in ast.walk(main) if isinstance(node,ast.Call)
           and isinstance(node.func,ast.Attribute) and node.func.attr=="finish_session"]
    need(len(calls)==1 and len(calls[0].args)==7,"one complete native session finalizer in fixed qualifier")
    family=ast.literal_eval(calls[0].args[4])
    assignments=[node for node in ast.walk(main) if isinstance(node,ast.Assign)
        and any(isinstance(target,ast.Name) and target.id=="counters" for target in node.targets)]
    need(len(assignments)==1 and isinstance(assignments[0].value,ast.Call)
         and isinstance(assignments[0].value.func,ast.Name) and assignments[0].value.func.id=="dict"
         and not assignments[0].value.args,"complete declared numerical counter initialization")
    counters={keyword.arg:ast.literal_eval(keyword.value) for keyword in assignments[0].value.keywords}
    need(set(counters)=={"words","finite","NaN_classification","infinity","zero_sign",
                        "max_absolute_error","max_relative_error"} and all(value==0 for value in counters.values()),
         "all original numerical comparison categories begin at zero")
    need(isinstance(family,str) and family,"explicit original process family")
    return family,counters


def run(args):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
         not sys.flags.optimize and "torch" not in sys.modules,"isolated unoptimized pure reader")
    sys.addaudithook(forbid)
    root=args.directory.absolute()
    output=args.output.absolute()
    need(output!=root and not output.is_relative_to(root) and not output.exists(),
         "fresh reader output stays outside original live evidence")
    output.mkdir(parents=True)
    sys.pycache_prefix=str(output/"NO_BYTECODE_CACHE")
    replay_path=ROOT/"tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    bootstrap_raw=replay_path.read_bytes()
    need(sha(bootstrap_raw)==REPLAY,"complete frozen original frame and Owner replay library")
    module_spec=importlib.util.spec_from_file_location("activation_frozen_physical_replay",replay_path)
    lib=importlib.util.module_from_spec(module_spec)
    sys.modules[module_spec.name]=lib
    exec(compile(bootstrap_raw,str(replay_path),"exec",dont_inherit=True,optimize=0),lib.__dict__)
    try:
        lib.read(replay_path,REPLAY)
        this=lib.read(Path(__file__).resolve(),args.expected_reader_sha256)
        runner=load(HERE/"run.py","activation_original_live_supervisor",RUNNER,lib.read)
        seal=lib.jsonfile(root/"seal.json",args.expected_seal_sha256)
        need(seal["schema"]=="heptatorch.activation-matrix.live-seal.v1"
             and seal["status"]=="PASS_SUPERVISED_ACTUAL_WORKER_ONLY" and seal["kind"]=="main"
             and seal["all_inputs_unchanged"] is True and seal["complete_terminal_evidence_census"] is True
             and seal["created_by_original_live_supervisor"] is True
             and seal["independent_physical_readback_completed"] is False
             and seal["numerical_qualification_transferred"] is False,
             "original completed main-matrix live seal; no post-hoc substitute or failed run")
        spec=runner.validate_spec(lib.jsonfile(args.spec,seal["spec_sha256"]),root)
        need(all(seal[key]==spec[key] for key in ("label","kind","source_sha256","native_sha256","functions")),
             "one original source/build/spec scope")
        outer=outer_terminal(args,lib,seal,spec)
        census_before=complete_census(root,seal,lib)
        frozen,worker_sources=frozen_inputs(root,seal,lib)
        needed_spec=str(args.spec.absolute())
        need(needed_spec in frozen and frozen[needed_spec]["sha256"]==seal["spec_sha256"]
             and str(HERE/"run.py") in frozen and frozen[str(HERE/"run.py")]["sha256"]==RUNNER,
             "same original spec and supervisor were frozen before spawning")
        qualifier_path=runner.source_role(spec["qualifier"])
        project_path=runner.source_role(spec["source_callback"])
        q=load(qualifier_path,"activation_fixed_matrix_qualifier",spec["qualifier"]["sha256"],lib.read)
        project=load(project_path,"activation_actual_source_callback",spec["source_callback"]["sha256"],lib.read)
        need(q.PROJECT==spec["source_callback"]["sha256"] and q.SOURCE==spec["source_sha256"]
             and q.IMAGE==spec["native_sha256"] and q.ROOT==ROOT,
             "complete original matrix qualifier binds this exact native source and image")
        strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                    "activation_frozen_strict_helpers",runner.STRICT,lib.read)
        helper=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py",
                    "activation_frozen_capture_helpers",runner.HELPERS,lib.read)
        ctx=helper.helpers()
        profile_module=load(ROOT/"tools/current_runtime/successor_admission/profile.py",
                            "activation_complete_pair_reader",runner.PROFILE,lib.read)
        first,second=spec["builds"]
        profile,admission=profile_module.admit_pair(Path(first["directory"]),Path(second["directory"]),
            project.verify_source,expected_build_sha256=(first["sha256"],second["sha256"]),bind=lib.read)
        target=root/"qualification"
        need(profile==lib.jsonfile(target/"profile.json") and profile["source_sha256"]==spec["source_sha256"]
             and profile["native_sha256"]==spec["native_sha256"] and profile["functions"]==spec["functions"]
             and admission["source_inverse"]["whole_actual_to_original800_source_chain_verified"],
             "current complete physical pair equals the actual executed profile and complete original800 inverse")
        preflight=lib.jsonfile(root/"preflight.json")
        need(preflight["status"]=="PASS_SOURCE_AND_TWO_COLD_ONLY"
             and all(preflight[key]==spec[key] for key in
                     ("label","kind","source_sha256","native_sha256","functions"))
             and preflight["spec_sha256"]==seal["spec_sha256"] and preflight["frozen_inputs"]==len(frozen)
             and preflight["complete_two_cold_admission"]==admission
             and preflight["original_process_controls"]==dict(frozen_supervisor_sha256=runner.FROZEN_SUPERVISOR,
                  definitions=["identity","process","recheck"],whole_definition_bytes_identical=True),
             "complete original pre-spawn source/build admission reproduced independently")
        actual_admission=lib.jsonfile(target/"two-cold-admission.json")
        need(actual_admission["profile"]==profile and actual_admission["source_inverse"]==admission["source_inverse"]
             and actual_admission["full_byte_comparisons"]==admission["full_byte_comparisons"],
             "full original executed source and per-file physical pair proof remains identical")
        report=lib.jsonfile(target/"report.json")
        need(all(report.get(key)==value for key,value in spec["expected_report_fields"].items())
             and report["source_sha256"]==spec["source_sha256"] and report["native_sha256"]==spec["native_sha256"]
             and report["functions"]==spec["functions"] and report["two_cold_builds_checked"] is True
             and report["all_inputs_unchanged"] is True and report["native_executed"] is True
             and report["Torch_executed"] is True,"all original actual matrix report predicates")
        case_path=qualifier_path.with_name("cases.py")
        cases_module=load(case_path,"activation_complete_original_case_generator",q.CASES,lib.read)
        cases=lib.jsonfile(target/"cases-input.json")
        need(cases==cases_module.cases() and len(cases)==report["cases"]
             and sum(row["requires_grad"] for row in cases)==report["first_backwards"]
             and [row["index"] for row in cases]==list(range(len(cases))),
             "every deterministic original input case and backward is retained in order")
        actual_rows=lib.jsonlines(target/"actual-cases.jsonl")
        need(len(actual_rows)==len(cases) and [row["index"] for row in actual_rows]==list(range(len(cases))),
             "complete original actual numerical/metadata result rows")
        need({path.name for path in (target/"expected").iterdir()}==
             {"case-%04d.json"%i for i in range(len(cases))},"all and only original expected tensor snapshots")
        family,counters=matrix_contract(lib.read(qualifier_path,spec["qualifier"]["sha256"]))
        need(type(q.BATCH) is int and q.BATCH>0,"frozen bounded native matrix batch size")
        processes=lib.jsonfile(target/"native-processes.json")
        need(len(processes)==report["native_processes"]==(len(cases)+q.BATCH-1)//q.BATCH
             and len({row["pid"] for row in processes})==len(processes),
             "complete original native session census and distinct actual PIDs")
        owner_rows=report["owner_files"]
        class Owners(lib.OwnerReader):
            def __init__(self,directory,rows):
                self.directory=directory;self.rows=rows
                self.cache=OrderedDict();self.observed=set()
                need({p.relative_to(directory).as_posix() for p in (directory/"owners").iterdir()}==
                     {row["path"] for row in rows.values()},"complete original physical Owner archive census")
        owners=Owners(target,owner_rows)
        need(lib.NATIVE==ORIGINAL_REPLAY_NATIVE,"original replay library's native identity")
        lib.NATIVE=spec["native_sha256"]
        Replay=lib.replay_class(ctx["wire"])
        state=dict(project=project,strict=strict,q=helper,ctx=ctx,profile=profile,physical=admission,cases=cases)
        seen=0;replayed=[];refusals=0
        for ordinal,process in enumerate(processes):
            count=min(q.BATCH,len(cases)-seen)
            need(process["family"]==family and process["first_case"]==seen and process["cases"]==count
                 and process["path"]=="native-%03d"%ordinal and process["exit_code"]==0
                 and process["stdout_EOF"] is True and process["stderr_EOF"] is True,
                 "complete original native batch order, scope and normal EOF")
            replay=Replay(lib.inside(target,process["path"]),process,owners)
            ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
            for index in range(seen,seen+count):
                expected=lib.jsonfile(target/"expected"/("case-%04d.json"%index))
                need(expected["index"]==cases[index]["index"]==index,"same reference/input row")
                actual=q.execute(state,replay,cases[index],expected,counters)
                need(actual==actual_rows[index],"every original numerical, metadata, version and lifetime predicate")
            replay.phase="terminal-owner-audit"
            need(replay.run([(53,)])[0]["value"]==1,"original terminal public Owner audit")
            replay.finish()
            need(replay.frames==process["frames"],"every original request/response frame consumed exactly once")
            refusals+=replay.refusals
            replayed.append(dict(path=process["path"],pid=process["pid"],frames=replay.frames,
                cases=count,first_case=seen,all_original_predicates_replayed=True))
            seen+=count;owners.cache.clear()
            if (ordinal+1)%8==0:
                print(json.dumps(dict(stage="pure-activation-matrix-replay",
                                     sessions=ordinal+1,total=len(processes))),flush=True)
        need(seen==len(cases) and counters==report["numerical_checks"]
             and owners.observed==set(owner_rows),"complete matrix, all comparison counters and all raw Owner files")
        custody=load(ROOT/"tests/pinned_reference_custody.py","activation_original_reference_custody",
                     runner.CUSTODY,lib.read)
        capsule=target/"reference-capsule"
        def custody_bind(path,expected=None):
            path=Path(path).absolute()
            shared=(path==ROOT/custody.WHEEL_ARCHIVE_PATH or path.is_relative_to(ROOT/custody.INSTALLED_PATH))
            if not shared:return lib.read(path,expected)
            raw,record=custody.stable_bytes(path)
            need(expected is None or sha(raw)==expected,"complete shared official-wheel entity identity")
            row={key:record[key] for key in ("bytes","sha256","mode")}
            need(str(path) not in lib.FILES or lib.FILES[str(path)]==row,
                 "shared official wheel entity stays unchanged")
            lib.FILES[str(path)]=row
            return raw
        def reference_bind(relative,expected=None):
            if relative.startswith("pytorch76/"):path=capsule/relative.removeprefix("pytorch76/")
            elif relative=="inputs/runtime/python.bin":path=capsule/"reference-inputs/python.bin"
            elif relative.startswith("inputs/repository/"):path=ROOT/relative.removeprefix("inputs/repository/")
            else:raise AssertionError("unknown complete reference input role: "+relative)
            return custody_bind(path,expected)
        receipt=lib.jsonfile(capsule/"reference-inputs.json")
        process_binding=process_admission(root,spec,seal,runner,lib,receipt,args.spec)
        provenance=lib.jsonfile(target/"oracle-provenance.json")
        need(provenance["status"]=="PASS" and len(provenance["checks"])==11
             and all(value is True for value in provenance["checks"].values())
             and report["reference_custody"]==dict(original_eleven_checks=provenance["checks"],
                   installed_before_members=12567,installed_after_members=12567),
             "all eleven original predicates and complete before/after wheel cardinality")
        reference=custody.read_reference(reference_bind,
            dict(oracle_provenance=provenance,allow_unverified_local=False),
            dict(local_observed_oracle=False,paths=dict(repository=str(ROOT))),receipt["actual_process"])
        wheel=custody.read_wheel_entities(ROOT,capsule,custody_bind,receipt["actual_process"])
        need(not any(name=="torch" or name.startswith("torch.") for name in sys.modules)
             and not Path(sys.pycache_prefix).exists(),"no Torch, native execution or unbound bytecode cache")
        for spelling,row in list(lib.FILES.items()):
            raw=custody_bind(Path(spelling),row["sha256"])
            need(len(raw)==row["bytes"] and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],
                 "every full evidence/source/official-wheel entity unchanged through complete replay")
        need(complete_census(root,seal,lib)==census_before,"complete original live evidence census unchanged")
        frozen_inputs(root,seal,lib)
        envelope=outer_census(root,census_before,frozen,lib)
        need(lib.read(Path(__file__).resolve(),args.expected_reader_sha256)==this,"reader source unchanged")
        dump(output/"read-files.json",lib.FILES)
        result=dict(schema="heptatorch.activation-matrix.complete-readback.v1",
            status="PASS_ORIGINAL_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY",label=spec["label"],
            source_sha256=spec["source_sha256"],native_sha256=spec["native_sha256"],functions=spec["functions"],
            cases=len(cases),first_backwards=report["first_backwards"],native_processes=len(processes),
            frames=sum(row["frames"] for row in replayed),refusal_frames=refusals,
            physical_owner_files=len(owner_rows),physical_owner_bytes=sum(row["bytes"] for row in owner_rows.values()),
            all_original_numerical_and_metadata_predicates_replayed=True,
            all_original_requests_responses_and_owner_bytes_consumed=True,
            complete_prespawn_source_and_terminal_evidence_census_verified=True,
            actual_outer_supervisor=outer,complete_supervisor_envelope=envelope,actual_reference_process_binding=process_binding,
            reference_custody=reference,installed_wheel_custody=wheel,
            actual_live_seal_sha256=args.expected_seal_sha256,reader_sha256=sha(this),
            frozen_replay_sha256=REPLAY,only_replay_constant_adapted="NATIVE",
            numerical_checks=counters,read_files_manifest_sha256=sha((output/"read-files.json").read_bytes()),
            native_executed_by_reader=False,Torch_executed_by_reader=False,
            lifecycle_and_resource_qualification_transferred=False,full_pytorch_rewrite_complete=False,rows=replayed)
        dump(output/"report.json",result)
        print(json.dumps({key:result[key] for key in ("status","label","cases","first_backwards",
             "frames","native_processes","physical_owner_files")}),flush=True)
        return result
    except BaseException:
        dump(output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
             read_files=len(lib.FILES),no_original_results_reclassified=True))
        raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","spec","outer-terminal-status","outer-stdout","outer-stderr","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-seal-sha256","expected-reader-sha256","expected-outer-job-id",
                 "expected-outer-terminal-sha256","expected-outer-stdout-sha256","expected-outer-stderr-sha256"):
        parser.add_argument("--"+name,required=True)
    run(parser.parse_args())


if __name__=="__main__":main()
