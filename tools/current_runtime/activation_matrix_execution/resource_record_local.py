#!/usr/bin/env python3
"""Pure local-process admission/finalization for sealed activation resource replays.

Callbacks consume original frames and predicates through session()/close_session().
This library never executes Torch or native processes and cannot award a fresh
reference qualification. Its completed output distinguishes saved-reference
numerical replay from physical replay only.
"""
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback
from collections import OrderedDict

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
COMMON="e2426da4ffff5659f4d0a15ad41e19135416818a52250d220731ec4c5b4ffb8a"


def _common():
    path=HERE/"read_main_local.py"
    raw=path.read_bytes()
    import hashlib
    if hashlib.sha256(raw).hexdigest()!=COMMON:raise ValueError("complete frozen common physical reader")
    spec=importlib.util.spec_from_file_location("activation_resource_common_physical_reader",path)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,path,raw


def failure(record):
    common=record["common"]
    common.dump(record["output"]/"failure.json",dict(status="FAIL",
        traceback=traceback.format_exc(),read_files=len(record["lib"].FILES),
        no_original_results_reclassified=True,native_executed_by_reader=False,Torch_executed_by_reader=False))


def open_record(args,caller_path,expected_caller_sha256,main_role,*,expected_library_sha256):
    common,common_path,common_raw=_common()
    need,load,sha=common.need,common.load,common.sha
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and "torch" not in sys.modules,"isolated unoptimized pure resource reader")
    sys.addaudithook(common.forbid)
    root=args.directory.absolute();output=args.output.absolute()
    need(output!=root and not output.is_relative_to(root) and not output.exists(),
         "fresh reader output outside original supervised evidence")
    output.mkdir(parents=True)
    sys.pycache_prefix=str(output/"NO_BYTECODE_CACHE")
    replay_path=ROOT/"tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    bootstrap=replay_path.read_bytes()
    need(sha(bootstrap)==common.REPLAY,"complete frozen original frame/Owner reader")
    spec_module=importlib.util.spec_from_file_location("activation_resource_original_replay",replay_path)
    lib=importlib.util.module_from_spec(spec_module);sys.modules[spec_module.name]=lib
    exec(compile(bootstrap,str(replay_path),"exec",dont_inherit=True,optimize=0),lib.__dict__)
    record=dict(common=common,lib=lib,root=root,output=output,args=args,replays=[],closed=[])
    try:
        lib.read(replay_path,common.REPLAY)
        need(lib.read(common_path,COMMON)==common_raw,"frozen common reader source unchanged")
        own=lib.read(Path(__file__).resolve(),expected_library_sha256)
        caller_path=Path(caller_path).resolve(strict=True)
        caller=lib.read(caller_path,expected_caller_sha256)
        runner=load(HERE/"run.py","activation_resource_original_supervisor",common.RUNNER,lib.read)
        seal=lib.jsonfile(root/"seal.json",args.expected_seal_sha256)
        need(seal["schema"]=="heptatorch.activation-matrix.live-seal.v1"
             and seal["status"]=="PASS_SUPERVISED_ACTUAL_WORKER_ONLY"
             and seal["kind"] in ("lifecycle","backward-resource","scalar-refusal")
             and seal["all_inputs_unchanged"] is True and seal["complete_terminal_evidence_census"] is True
             and seal["created_by_original_live_supervisor"] is True
             and seal["independent_physical_readback_completed"] is False
             and seal["numerical_qualification_transferred"] is False,
             "successful original resource live seal with no post-hoc substitute")
        spec=runner.validate_spec(lib.jsonfile(args.spec,seal["spec_sha256"]),root)
        need(all(seal[key]==spec[key] for key in ("label","kind","source_sha256","native_sha256","functions")),
             "one original resource source/build/spec scope")
        outer=common.outer_terminal(args,lib,seal,spec)
        census_before=common.complete_census(root,seal,lib)
        frozen,worker_sources=common.frozen_inputs(root,seal,lib)
        needed_spec=str(args.spec.absolute())
        need(needed_spec in frozen and frozen[needed_spec]["sha256"]==seal["spec_sha256"]
             and str(HERE/"run.py") in frozen and frozen[str(HERE/"run.py")]["sha256"]==common.RUNNER,
             "same original spec and supervisor frozen before spawning")
        qualifier_path=runner.source_role(spec["qualifier"])
        project_path=runner.source_role(spec["source_callback"])
        qualifier=load(qualifier_path,"activation_resource_actual_qualifier",spec["qualifier"]["sha256"],lib.read)
        need(type(main_role) is dict and set(main_role)=={"path","sha256"}
             and main_role in spec["preload_sources"],"complete main observer was preloaded before actual worker")
        main_path=runner.source_role(main_role)
        main=load(main_path,"activation_resource_original_main",main_role["sha256"],lib.read)
        if hasattr(qualifier,"MAIN"):
            need(qualifier.MAIN==main_role["sha256"],"actual resource observer names this exact main source")
        project=load(project_path,"activation_resource_actual_source_callback",spec["source_callback"]["sha256"],lib.read)
        need(main.PROJECT==spec["source_callback"]["sha256"] and main.SOURCE==spec["source_sha256"]
             and main.IMAGE==spec["native_sha256"] and main.ROOT==ROOT,
             "complete original main source binds this exact native image and repository")
        strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                    "activation_resource_original_strict_helpers",runner.STRICT,lib.read)
        helper=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py",
                    "activation_resource_original_capture_helpers",runner.HELPERS,lib.read)
        ctx=helper.helpers()
        profile_module=load(ROOT/"tools/current_runtime/successor_admission/profile.py",
                            "activation_resource_complete_cold_pair",runner.PROFILE,lib.read)
        first,second=spec["builds"]
        profile,admission=profile_module.admit_pair(Path(first["directory"]),Path(second["directory"]),
            project.verify_source,expected_build_sha256=(first["sha256"],second["sha256"]),bind=lib.read)
        target=root/"qualification"
        need(profile==lib.jsonfile(target/"profile.json") and profile["source_sha256"]==spec["source_sha256"]
             and profile["native_sha256"]==spec["native_sha256"] and profile["functions"]==spec["functions"]
             and admission["source_inverse"]["whole_actual_to_original800_source_chain_verified"],
             "actual complete physical pair and whole original800 inverse match original resource execution")
        preflight=lib.jsonfile(root/"preflight.json")
        need(preflight["status"]=="PASS_SOURCE_AND_TWO_COLD_ONLY"
             and all(preflight[key]==spec[key] for key in ("label","kind","source_sha256","native_sha256","functions"))
             and preflight["spec_sha256"]==seal["spec_sha256"] and preflight["frozen_inputs"]==len(frozen)
             and preflight["complete_two_cold_admission"]==admission
             and preflight["original_process_controls"]==dict(frozen_supervisor_sha256=runner.FROZEN_SUPERVISOR,
                 definitions=["identity","process","recheck"],whole_definition_bytes_identical=True),
             "complete original pre-spawn admission reproduced without weakening any predicate")
        actual=lib.jsonfile(target/"two-cold-admission.json")
        need(actual["profile"]==profile and actual["source_inverse"]==admission["source_inverse"]
             and actual["full_byte_comparisons"]==admission["full_byte_comparisons"],
             "whole source and physical pair proof remains identical to actual worker")
        report=lib.jsonfile(target/"report.json")
        need(all(report.get(key)==value for key,value in spec["expected_report_fields"].items())
             and report["source_sha256"]==spec["source_sha256"] and report["native_sha256"]==spec["native_sha256"]
             and report["all_inputs_unchanged"] is True and report["native_executed"] is True
             and report["Torch_executed"] is True,"all original scoped resource report predicates")
        processes=lib.jsonfile(target/"native-processes.json")
        need(processes==report["native_processes"] and len(processes)>0
             and len({row["pid"] for row in processes})==len(processes)
             and len({row["path"] for row in processes})==len(processes),
             "complete report-bound native process census with distinct PIDs and directories")
        owner_rows=report["owner_files"]
        class Owners(lib.OwnerReader):
            def __init__(self,directory,rows):
                self.directory=directory;self.rows=rows
                self.cache=OrderedDict();self.observed=set()
                need({p.relative_to(directory).as_posix() for p in (directory/"owners").iterdir()}==
                     {row["path"] for row in rows.values()},"all and only original physical Owner archives")
        owners=Owners(target,owner_rows)
        need(lib.NATIVE==common.ORIGINAL_REPLAY_NATIVE,"frozen replay starts at its original native identity")
        lib.NATIVE=spec["native_sha256"]
        Replay=lib.replay_class(ctx["wire"])
        record.update(runner=runner,seal=seal,spec=spec,outer=outer,census_before=census_before,
            frozen=frozen,worker_sources=worker_sources,qualifier_path=qualifier_path,qualifier=qualifier,
            main_path=main_path,main=main,project=project,strict=strict,helper=helper,ctx=ctx,
            profile=profile,admission=admission,target=target,report=report,processes=processes,
            owners=owners,Replay=Replay,library_source=own,library_sha256=expected_library_sha256,
            caller_path=caller_path,caller_source=caller,caller_sha256=expected_caller_sha256,
            main_role=main_role,state=dict(project=project,strict=strict,q=helper,ctx=ctx,
                profile=profile,physical=admission))
        return record
    except BaseException:
        failure(record);raise


def session(record,ordinal):
    common,lib,ctx=record["common"],record["lib"],record["ctx"]
    common.need(type(ordinal) is int and ordinal==len(record["replays"])==len(record["closed"])
                and ordinal<len(record["processes"]),"consume each original native process once in order")
    process=record["processes"][ordinal]
    common.need(process["exit_code"]==0 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
                and type(process["cases"]) is int and process["cases"]>0
                and type(process["first_case"]) is int and process["first_case"]>=0,
                "complete normal native process terminal and positive scoped case count")
    replay=record["Replay"](lib.inside(record["target"],process["path"]),process,record["owners"])
    baseline=ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
    record["replays"].append(dict(replay=replay,process=process,baseline=baseline,closed=False))
    return replay


def close_session(record,replay,*,details=None):
    common,ctx=record["common"],record["ctx"]
    ordinal=len(record["closed"])
    common.need(ordinal<len(record["replays"]),"one previously opened native session")
    active=record["replays"][ordinal]
    common.need(active["replay"] is replay and active["closed"] is False
                and replay.frames==active["process"]["frames"]-1,
                "every original case frame consumed before the one terminal public audit")
    terminal=ctx["life"].counts(replay.owner(),ctx["Memory"])
    ctx["life"].assert_results(active["baseline"],terminal,0)
    replay.phase="terminal-owner-audit"
    common.need(replay.run([(53,)])[0]["value"]==1,"original terminal public Owner audit")
    replay.finish()
    common.need(replay.frames==active["process"]["frames"],"all original request/response frames consumed")
    row=dict(path=active["process"]["path"],pid=active["process"]["pid"],frames=replay.frames,
             family=active["process"]["family"],first_case=active["process"]["first_case"],
             cases=active["process"]["cases"],refusal_frames=replay.refusals,
             terminal_counts=terminal,details=details)
    active["closed"]=True;record["closed"].append(row);record["owners"].cache.clear()
    return row


def finish_record(record,numerical_scope):
    common,lib,ctx=record["common"],record["lib"],record["ctx"]
    need,load,sha=common.need,common.load,common.sha
    args,root,output,spec,runner=(record[key] for key in ("args","root","output","spec","runner"))
    try:
        need(len(record["closed"])==len(record["processes"])==len(record["replays"])
             and all(row["closed"] is True for row in record["replays"])
             and record["owners"].observed==set(record["owners"].rows),
             "all original native processes, frames and physical Owner archives completely consumed")
        need(type(numerical_scope) is dict and numerical_scope.get("saved_reference_only") is True
             and type(numerical_scope.get("all_original_numerical_predicates_replayed")) is bool
             and type(numerical_scope.get("cases")) is int
             and numerical_scope["cases"]==sum(row["cases"] for row in record["closed"]),
             "explicit complete saved-reference replay scope; no fresh oracle claim")
        custody=load(ROOT/"tests/pinned_reference_custody.py","activation_resource_original_custody",
                     runner.CUSTODY,lib.read)
        capsule=record["target"]/"reference-capsule"
        def custody_bind(path,expected=None):
            path=Path(path).absolute()
            shared=(path==ROOT/custody.WHEEL_ARCHIVE_PATH or path.is_relative_to(ROOT/custody.INSTALLED_PATH))
            if not shared:return lib.read(path,expected)
            raw,metadata=custody.stable_bytes(path)
            need(expected is None or sha(raw)==expected,"complete shared official-wheel entity identity")
            row={key:metadata[key] for key in ("bytes","sha256","mode")}
            need(str(path) not in lib.FILES or lib.FILES[str(path)]==row,"official-wheel entity unchanged")
            lib.FILES[str(path)]=row
            return raw
        def reference_bind(relative,expected=None):
            if relative.startswith("pytorch76/"):path=capsule/relative.removeprefix("pytorch76/")
            elif relative=="inputs/runtime/python.bin":path=capsule/"reference-inputs/python.bin"
            elif relative.startswith("inputs/repository/"):path=ROOT/relative.removeprefix("inputs/repository/")
            else:raise AssertionError("unknown complete reference input role: "+relative)
            return custody_bind(path,expected)
        receipt=lib.jsonfile(capsule/"reference-inputs.json")
        process_binding=common.process_admission(root,spec,record["seal"],runner,lib,receipt,args.spec)
        provenance=lib.jsonfile(record["target"]/"oracle-provenance.json")
        need(provenance["status"]=="PASS" and len(provenance["checks"])==11
             and all(value is True for value in provenance["checks"].values())
             and record["report"]["reference_custody"]==dict(original_eleven_checks=provenance["checks"],
                    installed_before_members=12567,installed_after_members=12567),
             "all original eleven reference checks and complete before/after wheel cardinality")
        reference=custody.read_reference(reference_bind,
            dict(oracle_provenance=provenance,allow_unverified_local=False),
            dict(local_observed_oracle=False,paths=dict(repository=str(ROOT))),receipt["actual_process"])
        wheel=custody.read_wheel_entities(ROOT,capsule,custody_bind,receipt["actual_process"])
        need(not any(name=="torch" or name.startswith("torch.") for name in sys.modules)
             and not Path(sys.pycache_prefix).exists(),"no native/Torch execution or unbound bytecode cache")
        for spelling,row in list(lib.FILES.items()):
            raw=custody_bind(Path(spelling),row["sha256"])
            need(len(raw)==row["bytes"] and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],
                 "every source/evidence/official-wheel byte and mode unchanged through replay")
        need(common.complete_census(root,record["seal"],lib)==record["census_before"],
             "whole original live evidence file/directory census unchanged")
        common.frozen_inputs(root,record["seal"],lib)
        envelope=common.outer_census(root,record["census_before"],record["frozen"],lib)
        need(lib.read(Path(__file__).resolve(),record["library_sha256"])==record["library_source"]
             and lib.read(record["caller_path"],record["caller_sha256"])==record["caller_source"],
             "entire physical helper and operation-specific reader unchanged")
        common.dump(output/"read-files.json",lib.FILES)
        result=dict(schema="heptatorch.activation-resource.complete-readback.v1",
            status=("PASS_SAVED_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY"
                    if numerical_scope["all_original_numerical_predicates_replayed"]
                    else "PASS_COMPLETE_RESOURCE_PHYSICAL_REPLAY_ONLY"),
            label=spec["label"],kind=spec["kind"],source_sha256=spec["source_sha256"],
            native_sha256=spec["native_sha256"],functions=spec["functions"],
            numerical_scope=numerical_scope,native_processes=len(record["closed"]),
            frames=sum(row["frames"] for row in record["closed"]),
            refusal_frames=sum(row["refusal_frames"] for row in record["closed"]),
            physical_owner_files=len(record["owners"].rows),
            physical_owner_bytes=sum(row["bytes"] for row in record["owners"].rows.values()),
            all_original_requests_responses_and_owner_bytes_consumed=True,
            complete_prespawn_source_and_terminal_evidence_census_verified=True,
            actual_outer_supervisor=record["outer"],complete_supervisor_envelope=envelope,
            actual_reference_process_binding=process_binding,reference_custody=reference,
            installed_wheel_custody=wheel,actual_live_seal_sha256=args.expected_seal_sha256,
            library_sha256=record["library_sha256"],reader_sha256=record["caller_sha256"],
            frozen_common_reader_sha256=COMMON,frozen_replay_sha256=common.REPLAY,
            only_replay_constant_adapted="NATIVE",rows=record["closed"],
            read_files_manifest_sha256=sha((output/"read-files.json").read_bytes()),
            native_executed_by_reader=False,Torch_executed_by_reader=False,
            fresh_oracle_execution_claimed=False,numerical_qualification_transferred=False,
            full_pytorch_rewrite_complete=False)
        common.dump(output/"report.json",result)
        print(json.dumps({key:result[key] for key in ("status","label","kind","native_processes",
                    "frames","physical_owner_files")}),flush=True)
        return result
    except BaseException:
        failure(record);raise
