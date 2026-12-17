#!/usr/bin/env python3
"""Conjoin the unchanged original35 execution with every independent process and V5.

No native, Torch, numerical or Owner routine is launched by this reader.
Original checked-input files are completely reread without a payload cache.
Expected births and every wire occurrence come from original producers, never
from discovery of hardware trace rows.
"""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
PREFIX = "tools/current_runtime/successor_admission/"
EXTRA = "tools/current_runtime/successor_image16_v1/"
GENERATOR = "tools/current_runtime/generator131_full35_tools_v1/"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
IMAGES = {IMAGE,
 "2f68bf2ff9457e4e4eb9324dcb6e8d59caa2dbbebae34cd38e601c8623c8d8b1",
 "b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893"}
PROFILE_BUNDLE = "5639671b0622b236e5826cd931b1cc735487d132814358b8515584b1846d0b2e"
OBSERVER = "74f283f6854f4ec54a7c73173c9ba316519cd8aac925dfbf372190048444331c"
CONSUMER = "f382cf2ef3532900280de6ede89c19f035c394975fbb311a33331d97ac2e5cf6"
F64_READER = "1f64dae91dae43cdb8d897fa62c7973f630671af662c1593e41140a04b63f8c7"
FIXED = {
 "full35_archived_process_identity.py":"5848d45858b16e20c61722e6c83126c77b8318dd0885862406f9821dbb87ada4",
 "full35_archived_process_basis.json":"02cf458d97b8220502abc30781a0a2d8d9783b0b304067c214b28e86e3f6d167",
 "full35_archived_process_sources.py":"f204aa75e17b10059438f422f34275ce376330c648098a7bc7ca461ff90415e9",
 "prepare_archived_process_sources.py":"10b3aa509017374c9a09d52efdf349fb9660ce0ab48c437cb32483b5ad8235a1",
 "full35_execution_custody.py":"e8fb38791bf7ffb4e8578be6ea67c953c714ed1718de95558c7865f300be6f39",
 "full35_process_expectations.py":"9cbf9d51bb6bd285c47cdf46d4ffd2729972ddb301018dadddd56cfbc57604ad",
 "full35_entry_classifier.py":"7fd5bcd4730cc8a920a3e80c906cf211f9592c561ad16ed986229aa0647900e7",
 "full35_entry_classifier_basis.json":"cb1f451e4fbfabb5803abb638420119b4140b5d35d5afb8e0d2e53f1186b4c63",
 "f64_process_family_binding.py":F64_READER,
 "joint_f64_process_family_binding.py":"73aa054d7d335ab2d5cb33807f1e1ead010a6c823e4ec13c2bd68cace080d260",
 "joint_standard_process_sources.py":"1e55729d057cc666f14c99a0301ac856801bd50f7414bbc2960b5bb183c5a785",
 "joint_capture_domains.py":"75570f31070611d4f646e9277ee04e48f9b3371976257e3b6f7369aa0b6add5a",
 "full35_standard_process_sources.py":"7d022bad064b9371147671fbf920eca315fca4afbe62aed5cad7b5edd6515666",
 "full35_standard_process_identity.py":"2306411c4e320103057032a5c5e912f3991dc935c6b77c6deeca828660985abb",
 "full35_packet_process_sources.py":"57208872a58b3612e226e28f73d8f3b641fc03c61ec7cd8d2aa24e5b2df1886e",
 "full35_packet_process_identity.py":"aba3fb3b0b179d79508ce19f74f8395bba9773743e496b71d69060a656e59e24",
 "full35_legacy_process_identity.py":"fc82a263324992c3a34f4444ffce820c8ff49793b559891133b9acf48c43f3ce",
 "resource_process_identity.py":"e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b",
 "resource_process_sources.py":"4c05ab4e1dac06893772c3df2f8fec3b60e5c22b09096c8cc79969fdc1426a0e",
}
ARCHIVED_COUNTS = {"bool27":36,"original76":76,"integral24":29,"sum_f32_17":33,
                   "sum32":32,"asstrided16":16,"f64_48":48,"half47":47}
ARCHIVED_GROUPS = tuple(ARCHIVED_COUNTS)


def need(value, message):
    if not value:
        raise ValueError("complete original35 process-family join: " + message)


def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def same(left,right):
    return encoded(left)==encoded(right)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"no duplicate complete JSON field")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value:(_ for _ in ()).throw(ValueError(value)))


def canonical(path,directory=False):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path and not path.is_symlink(),
         "one canonical physical original path")
    need(path.is_dir() if directory else path.is_file(),"complete original file/directory type")
    return path


def load(path,raw,name):
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def source_paths():
    root=HERE.parents[2]
    return [Path(__file__).resolve(),*[HERE/name for name in FIXED],
        HERE/"prepare_full35_process_sources.py",
        HERE/"joint_f64_process_family_binding.py",
        root/GENERATOR/"process_population.py",root/GENERATOR/"process_births.py",
        root/GENERATOR/"common.py",
        root/"tools/current_runtime/family_word_watchpoint_v5_v1/watchpoint.py",
        root/"tools/current_runtime/family_word_watchpoint_v5_v1/family_observation.py"]


def frozen_module(candidate,name,bind,config):
    path=candidate/EXTRA/name
    expected=FIXED.get(name,config["helper_inputs"].get(EXTRA+name))
    need(type(expected)is str and len(expected)==64,"explicit complete helper source identity")
    raw=bind(path,expected)
    need(config["helper_inputs"][EXTRA+name]==expected,"source33 configuration binds the actual helper")
    return load(path,raw,"full35_complete_"+name[:-3])


def gate_sources(candidate,gate,config,paths,bind):
    rows={}
    for path in paths:
        path=canonical(path)
        need(path.is_relative_to(candidate),"candidate contains every final consumer source")
        relative=path.relative_to(candidate).as_posix()
        expected=config["helper_inputs"][relative]
        raw=bind(path,expected)
        row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
        need(same(gate["inputs"][str(path)],row),
             "the shared original33 gate actually read every complete final consumer source")
        rows[relative]=row
    return rows


def recheck_complete_inputs(report,utility,bind):
    need(type(report["inputs"])is dict and report["inputs"],"complete original report input census")
    utility.recheck_original_inputs(report["inputs"],bind)


def read_f64_family(path,expected_sha,execution,policy,utility,bind):
    path=canonical(path)
    compressed=bind(path,expected_sha)
    raw=gzip.decompress(compressed)
    report=strict(raw)
    need(report["status"]=="PASS_JOINT_F64_COMPLETE_ORIGINAL_REPLAY_AND_FROZEN_DOMAINS"
         and same([report["cases"],report["native_sessions"]],[1124,1175])
         and report["source_sha256"]==SOURCE and report["native_sha256"]==IMAGE
         and report["actual_build_sha256"]==execution["actual_build_sha256"]
         and report["source_gate_sha256"]==execution["source_gate_sha256"]
         and report["original35_qualified"]is False and report["all_inputs_unchanged"]is True
         and report["prior_source_gate_transferred"]is False,
         "complete actual joint F64 qualification of this same source gate and cold image")
    inner=report["complete_original_F64_result"]
    need(inner["status"]=="PASS_COMPLETE_F64_ORIGINAL_PHYSICAL_AND1175_FAMILY_PROCESS_JOIN"
         and inner["source_gate_sha256"]==report["source_gate_sha256"]
         and inner["source_sha256"]==SOURCE and inner["native_sha256"]==IMAGE
         and inner["actual_build_sha256"]==report["actual_build_sha256"]
         and same([inner["cases"],inner["native_sessions"]],[1124,1175])
         and inner["original35_qualified"]is False,
         "the whole unchanged original F64 physical, Owner and family result")
    args=execution["complete_original_arguments"]
    coordinator=strict(bind(Path(args["--f64-execution-report"]),args["--expected-f64-execution-sha256"]))
    need(same(inner["original_coordinator"],coordinator),"the entire original F64 execution joins the original35 dependency")
    need(same(report["complete_domain_population"]["policy"],policy)
         and same(report["complete_joint_source_readback"]["policy"],policy)
         and report["complete_domain_population"]["role"]=="f64",
         "the complete F64 result uses exactly the frozen separate capture domain")
    population=inner["complete_original_process_population"]
    need(population["process_capture_root"]==policy["domains"]["f64"]["capture_root"]
         and population["complete_original_population"]["complete_native_processes"]==1175,
         "all1175 independent F64 children remain in their frozen source domain")
    family=inner["complete_family_replay"]
    expected=population["expected_native_processes"]
    need(len(expected)==1175 and family["status"]=="PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN"
         and family["family_preconditions_observed_for_all_expected_processes"]is True
         and same(family["complete_native_processes"],1175)
         and family["observer_source_sha256"]==OBSERVER
         and same(family["original_minimum_entry_calls"],sum(r["minimum_entry_calls"]for r in expected))
         and same(family["original_required_wire_occurrences"],sum(sum(r["wire_sha256_counts"].values())for r in expected)),
         "the full frozen F64 family record covers every original occurrence")
    utility.recheck_original_inputs(family["whole_file_reads"],bind)
    recheck_complete_inputs(report,utility,bind)
    recheck_complete_inputs(inner,utility,bind)
    return dict(path=str(path),compressed_bytes=len(compressed),compressed_sha256=sha(compressed),
        complete_json_bytes=len(raw),complete_json_sha256=sha(raw),complete_result=report,
        original_F64_numerical_reader_reexecuted_here=False,
        full_prior_input_census_independently_reread=True)

def standard_populations(custody,policy,modules,bind):
    authority=custody["original_standard_transport_population"]
    directories=authority["original_transports"]
    capture=canonical(policy["domains"]["full35"]["capture_root"],True)
    complete=modules["full35_standard_process_sources.py"].readback_all(capture,directories,bind)
    domain=modules["joint_capture_domains.py"].verify_population(
        Path(policy["candidate"])/EXTRA/"joint-capture-policy.json",
        modules["standard_policy_sha256"],"full35",directories,complete,bind)
    sessions=complete["complete_original_population"]["sessions"]
    need([r["transport_directory"] for r in sessions]==directories,
         "complete standard population follows independently bound original transport order")
    by_path={r["transport_directory"]:r for r in sessions}
    need(len(by_path)==len(sessions),"one original constructor per original transport")
    group_rows,group_proofs={},{}
    consumed=set()
    expectation=modules["full35_process_expectations.py"]
    for group in authority["original_suite_groups"]:
        name=group["name"];rows=[];proofs=[]
        for path in group["original_transport_directories"]:
            need(path in by_path and path not in consumed,"each group consumes its own complete constructor")
            consumed.add(path);session=by_path[path]
            original=session["complete_original_identity"]["sessions"][0]
            need(same(original["expected_native_process"],session["expected_native_process"]),
                 "whole original session identity preserved by the standard wrapper")
            proof=expectation.session_expectation(session["expected_native_process"],
                [original["files"]["requests"]],modules["resource_process_identity.py"],
                modules["full35_entry_classifier.py"],bind)
            rows.append(proof["expected_native_process"]);proofs.append(proof)
        group_rows[name]=rows;group_proofs[name]=proofs
    need(consumed==set(directories) and len(group_rows)==21,
         "all twenty-one groups and every standard process consumed exactly once")
    return group_rows,dict(complete_original_population=complete,
        complete_domain_population=domain,complete_source_entry_obligations=group_proofs)


def exact_capture_roots(root,expected):
    root=canonical(root,True)
    need(set(p.name for p in root.iterdir())==set(expected),"all fixed capture kinds without extra root")
    for kind,names in expected.items():
        path=canonical(root/kind,True)
        need({p.name for p in path.iterdir()}==set(names)
             and all(p.is_dir() and not p.is_symlink() for p in path.iterdir()),
             "capture set equals independently derived output identities")

def packet_populations(candidate,native_root,policy,modules,bind):
    root=canonical(policy["packet_capture_root"],True)
    rows,proofs={},{}
    expected={kind:[sha(str(native_root/kind).encode())] for kind in ("cat4","base270")}
    exact_capture_roots(root,expected)
    for kind,count,wires in (("cat4",4,4),("base270",270,284)):
        result=modules["full35_packet_process_sources.py"].readback_population(
            kind,root,native_root/kind,candidate,IMAGE,bind)
        need(result["status"]=="PASS_COMPLETE_ORIGINAL_PACKET_PROCESS_POPULATION"
             and same([result["native_processes"],result["original_wire_frames"]],[count,wires]),
             "complete original packet children and success/refusal-prefix packets")
        processes=result["complete_independent_population"]["processes"]
        need(len(processes)==count and same([p["expected_native_process"] for p in processes],
             result["expected_native_processes"]),"complete original packet process order")
        obligations=[modules["full35_process_expectations.py"].session_expectation(
            p["expected_native_process"],[p["files"]["requests"]],
            modules["resource_process_identity.py"],modules["full35_entry_classifier.py"],bind)
            for p in processes]
        rows[kind]=[p["expected_native_process"] for p in obligations]
        proofs[kind]=dict(complete_original_population=result,complete_source_entry_obligations=obligations)
    return rows,proofs


def legacy_layout(native_root):
    current=Path(native_root)/"current35"
    live=Path(native_root)/"live32"/"original"
    return {"current35":dict(capture_output=current/"observer",
                            original_report=current/"original-report.json",
                            population_report=current/"observer-report.json"),
            "live32":dict(capture_output=live,original_report=live/"original-report.json",
                          population_report=live/"report.json")}


def legacy_populations(native_root,policy,modules,bind):
    root=canonical(policy["legacy_capture_root"],True)
    layout=legacy_layout(native_root)
    expected={kind:[sha(str(row["capture_output"]).encode())] for kind,row in layout.items()}
    exact_capture_roots(root,expected)
    groups,proofs={},{}
    for kind,count in (("current35",35),("live32",32)):
        original=layout[kind]["original_report"]
        population=layout[kind]["population_report"]
        capture=root/kind/expected[kind][0]
        result=modules["full35_legacy_process_identity.py"].readback_population(capture,original,population,bind)
        need(result["status"]=="PASS_COMPLETE_INDEPENDENT_ORIGINAL_LEGACY_PROCESS_IDENTITIES"
             and result["kind"]==kind and type(result["complete_native_processes"])is int
             and result["complete_native_processes"]==count,"all original legacy trajectories and births")
        processes=result["processes"]
        need(len(processes)==count and same([p["expected_native_process"] for p in processes],
             result["expected_native_processes"]),"complete legacy process order")
        obligations=[]
        for process in processes:
            wire=process["actual_wire"]
            requests=([wire["files"]["requests"]] if kind=="current35" else
                      [frame["files"]["request"] for frame in wire["frames"]])
            proof=modules["full35_process_expectations.py"].session_expectation(
                process["expected_native_process"],requests,
                modules["resource_process_identity.py"],modules["full35_entry_classifier.py"],bind)
            obligations.append(proof)
        groups[kind]=[p["expected_native_process"] for p in obligations]
        proofs[kind]=dict(complete_original_population=result,complete_source_entry_obligations=obligations)
    return groups,proofs

def resource_population(native_root,modules,bind):
    root=native_root/"resource7"
    report=strict(bind(root/"report.json"))
    expected={"r4":["entry_guards_and_relative_tokens","saved_scalar_and_temporary_lifetime",
                    "result_allocation_oom_recovery"],
              "backward":["backward_private_preserve_allocation_oom_recovery"],
              "r3":["tail_release_reuse","preserve_capacity_oom_recovery","tail_then_saved_error_prefix"]}
    need(report["status"]=="PASS_CURRENT_RESOURCE7" and report["source_sha256"]==SOURCE
         and report["native_sha256"]==IMAGE and same(report["cases"],7)
         and same(report["selected_suites"],list(expected))
         and [r["suite"]for r in report["suites"]]==list(expected),
         "complete original resource7 case/source population")
    all_rows,results=[],[]
    for row in report["suites"]:
        name=row["suite"];folder=root/name
        need(row["status"]=="PASS" and same(row["cases"],len(expected[name]))
             and same(row["case_names"],expected[name]),"original resource cases and strict counters")
        actual=strict(bind(folder/"actual/report.json",row["report_sha256"]))
        source=strict(bind(folder/"adaptation/source-bindings.json"))
        need(type(actual["case_count"])is int and type(actual["passed"])is int
             and actual["case_count"]==actual["passed"]==len(expected[name]),
             "strict original resource execution case counts")
        identity=modules["resource_process_identity.py"].readback(folder/"adaptation/actual-process-identities",bind)
        need(same(identity,source["actual_process_identities"])
             and same(identity,row["actual_process_identities"]),
             "entire actual resource source and numerical reader identity records")
        joined=modules["resource_process_sources.py"].join_original_cases(
            identity,actual,folder/"actual",row["native_transports"],bind)
        need(same(joined,row["actual_case_process_join"]),
             "complete original case/transport/process join remains unchanged")
        obligations=[modules["full35_process_expectations.py"].session_expectation(
            session["expected_native_process"],[session["files"]["requests"]],
            modules["resource_process_identity.py"],modules["full35_entry_classifier.py"],bind)
            for session in identity["sessions"]]
        all_rows.extend(p["expected_native_process"]for p in obligations)
        results.append(dict(suite=name,complete_identity=identity,complete_case_join=joined,
            complete_source_entry_obligations=obligations))
    need(len(all_rows)==7,"exactly the seven original resource processes")
    return {"resource7":all_rows},results

def archived_populations(candidate,native_root,qualification,modules,bind):
    reader=modules["full35_archived_process_identity.py"]
    result=reader.readback_population(candidate,native_root,qualification,bind,
                                      modules["full35_entry_classifier.py"].classify_session_body)
    need(type(result)is dict
         and result["status"]=="PASS_COMPLETE_EIGHT_ARCHIVED_PROCESS_POPULATIONS"
         and type(result["groups"])is dict and set(result["groups"])==set(ARCHIVED_GROUPS)
         and result["all_original_inputs_unchanged"]is True,
         "all eight archived original suite populations and unchanged complete input custody")
    groups={}
    collected=[]
    for name,proof in result["groups"].items():
        rows=proof["expected_native_processes"]
        need(type(rows)is list and len(rows)==ARCHIVED_COUNTS[name],
             "every archived group retains its full original application population")
        for row in rows:modules["full35_process_expectations.py"].identity(row)
        groups[name]=rows;collected.extend(rows)
    expected=result["expected_native_processes"]
    need(type(expected)is list and len(expected)==317
         and same(sorted(collected,key=lambda x:(x["pid"],x["start_ticks"])),
         sorted(expected,key=lambda x:(x["pid"],x["start_ticks"]))),
         "complete grouped and aggregate archived process populations agree")
    return groups,result


def generator_population(candidate,native_root,config,modules,bind):
    path=candidate/GENERATOR/"process_population.py"
    expected="886f0e100acc7c9e8c149e7a27cb8c70c0a121daa7760d0a966cc0d16732ec42"
    need(config["helper_inputs"][GENERATOR+"process_population.py"]==expected,
         "the source33-gated final original Generator process reader")
    reader=load(path,bind(path,expected),"complete_original_generator_population")
    result=reader.readback_population(native_root/"generator131",bind=bind,
                                     classify=modules["full35_entry_classifier.py"].classify)
    need(result["status"]=="PASS_COMPLETE_INDEPENDENT_NATIVE_POPULATION"
         and result["original_group"]=="all" and result["expected_population_classified"]is True
         and result["hardware_observer_used_for_expected_population"]is False
         and result["all_raw_streams_and_owners_read"]is True
         and same([result["independent_births"],result["applications"],
                   len(result["original_sessions"]),len(result["original_ABI_probes"]),
                   len(result["original_tool_processes"])],[139,115,37,78,24]),
         "all original131 cases,115 applications and24 separately classified tool processes")
    rows=result["expected_native_processes"]
    need(type(rows)is list and len(rows)==115,"complete actual Generator application denominator")
    for row in rows:modules["full35_process_expectations.py"].identity(row)
    return {"generator131":rows},result


def merge_groups(target,addition):
    need(type(addition)is dict and not set(target).intersection(addition),
         "every original group has exactly one independently determined process authority")
    target.update(addition)


def file_input_records(value,utility,bind):
    need(type(value)is dict and value,"nonempty full physical input records")
    utility.recheck_original_inputs(value,bind)

def verify(candidate,execution_report,trace_directory,*,profile_path,observer_source_path,
           consumer_source_path,expected_root_argv,expected_root_cwd,
           f64_family_report,expected_f64_family_sha256):
    need(__debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled original Python3.12")
    need(type(expected_f64_family_sha256)is str and len(expected_f64_family_sha256)==64
         and all(c in "0123456789abcdef"for c in expected_f64_family_sha256),
         "complete fixed expected F64 gzip identity")
    candidate=canonical(candidate,True);execution_report=canonical(execution_report)
    need(Path(__file__).resolve()==candidate/EXTRA/"full35_process_family_binding.py",
         "execute the same consumer copy bound by the shared source33 gate")
    need(type(expected_root_cwd)is str and canonical(expected_root_cwd,True)==candidate,
         "original scoped coordinator and trace use the actual candidate cwd")
    utility_path=HERE/"f64_process_family_binding.py"
    utility_raw=utility_path.read_bytes()
    need(len(utility_raw)==20815 and sha(utility_raw)==F64_READER,"whole unchanged streaming physical reader")
    utility=load(utility_path,utility_raw,"complete35_original_streaming_utilities")
    inputs=utility.StreamingInputs();bind=inputs.bind
    own=bind(Path(__file__).resolve());bind(utility_path,F64_READER)
    config=strict(bind(candidate/PREFIX/"run-config.json"))
    modules={name:frozen_module(candidate,name,bind,config) for name in FIXED if name.endswith(".py")}
    preparer=frozen_module(candidate,"prepare_full35_process_sources.py",bind,config)
    archives=frozen_module(candidate,"full35_archived_process_identity.py",bind,config)
    modules["full35_archived_process_identity.py"]=archives
    source_before=preparer.verify_sources(candidate,bind)
    need(source_before["status"]=="PASS_EIGHT_COMPLETE_SOURCE_INVERSES_ONLY"
         and same([source_before["registered_original_sources"],
                   source_before["explicit_additional_source_subjects"]],[206,1]),
         "all original206 plus the explicit additional launcher whole inverses")
    standard_source=source_before["all_original_three_standard_sources"]
    policy=standard_source["policy"]
    modules["standard_policy_sha256"]=standard_source["policy_sha256"]
    eight_policy=strict(bind(candidate/EXTRA/"full35-process-policy.json",source_before["policy_sha256"]))
    execution=modules["full35_execution_custody.py"].verify(candidate,execution_report,
        expected_root_argv=expected_root_argv,inputs=inputs)
    need(execution["status"]=="PASS_COMPLETE_ORIGINAL35_EXECUTION_CUSTODY_ONLY",
         "entire original execution, exact gate, all checked inputs, four stages and35 suites")
    args=execution["complete_original_arguments"]
    native_root=canonical(execution_report.parent/"native",True)
    need(policy["candidate"]==str(candidate)
         and policy["domains"]["full35"]["transport_root"]==str(native_root),
         "the complete original35 output is the predeclared independent transport domain")
    gate=strict(bind(Path(args["--source-gate"]),args["--expected-source-gate-sha256"]))
    closure=set(source_paths())
    for module in [preparer,archives,*[v for v in modules.values()if isinstance(v,types.ModuleType)]]:
        if hasattr(module,"source_paths"):
            closure.update(module.source_paths())
    closure.add(candidate/EXTRA/"full35_archived_process_identity.py")
    source_gate_proof=gate_sources(candidate,gate,config,sorted(closure,key=str),bind)
    build=Path(strict(bind(candidate/PREFIX/"actual-profile.json",config["actual_profile_sha256"]))["build_directory"])
    classification_source=modules["full35_entry_classifier.py"].prove_source(
        bind(build/"runtime.hepta",SOURCE),
        bind(build/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"),
        bind(build/"heptatorch",IMAGE))
    need(classification_source["complete_native_startup_bytes_bound"]is True,
         "all fixed source classification bodies, linked owners and actual startup bytes")
    f64=read_f64_family(f64_family_report,expected_f64_family_sha256,execution,policy,utility,bind)
    groups,parts={},{}
    rows,parts["standard21"]=standard_populations(execution,policy,modules,bind);merge_groups(groups,rows)
    rows,parts["packet2"]=packet_populations(candidate,native_root,eight_policy,modules,bind);merge_groups(groups,rows)
    rows,parts["legacy2"]=legacy_populations(native_root,eight_policy,modules,bind);merge_groups(groups,rows)
    rows,parts["resource7"]=resource_population(native_root,modules,bind);merge_groups(groups,rows)
    rows,parts["archives8"]=archived_populations(candidate,native_root,
        execution["complete_original_qualification"],modules,bind);merge_groups(groups,rows)
    rows,parts["generator131"]=generator_population(candidate,native_root,config,modules,bind);merge_groups(groups,rows)

    order=execution["complete_original_qualification"]["required_suites"]
    combined=modules["full35_process_expectations.py"].combine(groups,order,IMAGES)
    f64_expected=f64["complete_result"]["complete_original_F64_result"]["complete_original_process_population"]["expected_native_processes"]
    f64_keys={modules["full35_process_expectations.py"].identity(row) for row in f64_expected}
    expected=combined["expected_native_processes"]
    need(len(f64_keys)==1175 and not f64_keys.intersection(
         modules["full35_process_expectations.py"].identity(row) for row in expected),
         "distinct original F64 and original35 process lifetimes in separate capture domains")
    profile_path=canonical(profile_path);observer_source_path=canonical(observer_source_path)
    consumer_source_path=canonical(consumer_source_path);trace_directory=canonical(trace_directory,True)
    profile_raw=bind(profile_path,PROFILE_BUNDLE)
    observer_raw=bind(observer_source_path,OBSERVER)
    consumer_raw=bind(consumer_source_path,CONSUMER)
    v5=candidate/"tools/current_runtime/family_word_watchpoint_v5_v1"
    need(observer_raw==bind(v5/"watchpoint.py",OBSERVER)
         and consumer_raw==bind(v5/"family_observation.py",CONSUMER),
         "actual V5 producer/consumer are whole-byte equal to source33-gated copies")
    consumer=load(consumer_source_path,consumer_raw,"complete_original35_fixed_V5_reader")
    need(set(consumer.profiles(strict(profile_raw)))==IMAGES,
         "the entire fixed three-image linked entry/return ABI profile bundle")
    family=consumer.verify_trace(trace_directory,profile_path=profile_path,
        observer_source_path=observer_source_path,expected_root_argv=expected_root_argv,
        expected_root_cwd=expected_root_cwd,expected_native_processes=expected)
    need(family["status"]=="PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN"
         and family["family_preconditions_observed_for_all_expected_processes"]is True
         and same(family["complete_native_processes"],len(expected))
         and same(family["original_minimum_entry_calls"],combined["complete_required_entry_occurrences"])
         and same(family["original_required_wire_occurrences"],combined["complete_required_entry_occurrences"]),
         "all original expected children, every required wire and every actual internal family write")
    utility.recheck_original_inputs(family["whole_file_reads"],bind)
    source_after=preparer.verify_sources(candidate,bind)
    need(same(source_before,source_after),"every complete source stage remains unchanged after all readers")
    need(same(source_gate_proof,gate_sources(candidate,gate,config,sorted(closure,key=str),bind)),
         "the same source33 consumer closure remains unchanged")
    need(bind(Path(__file__).resolve())==own,"complete final reader bytes unchanged")
    need(sha(bind(f64_family_report,expected_f64_family_sha256))==expected_f64_family_sha256,
         "complete frozen mandatory F64 result unchanged")
    inputs.recheck()
    return dict(schema="heptatorch.full35.complete-original-execution-process-family-join.v1",
        status="PASS_COMPLETE_ORIGINAL35_AND_ALL_PROCESS_FAMILY_JOIN",
        original_groups=35,original_cases=16365,mandatory_F64_cases=1124,mandatory_F64_sessions=1175,
        source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=execution["actual_build_sha256"],
        source_gate_sha256=execution["source_gate_sha256"],
        complete_original_execution=execution,complete_frozen_F64_family_result=f64,
        complete_source_readback=source_after,complete_shared_source_gate_consumer_inputs=source_gate_proof,
        complete_entry_classification_source=classification_source,
        complete_original_process_populations=parts,complete_all35_process_population=combined,
        complete_family_replay=family,all_inputs_unchanged=True,
        inputs=inputs.records,physical_input_identities=inputs.identities,
        complete_input_reads=inputs.complete_reads,input_payloads_retained_in_reader_cache=False,
        original_numerical_readers_reexecuted_by_this_reader=False,
        native_executed_by_this_reader=False,Torch_executed_by_this_reader=False,
        expected_process_identity_or_wire_counts_from_hardware_trace=False,
        universal_source_noninterference_proved=False,qualification_transferred_between_candidates=False,
        original35_qualified=True,full_pytorch_rewrite_complete=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("candidate","execution-report","trace-directory","profile-path",
                 "observer-source-path","consumer-source-path","original-argv","f64-family-report","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--original-cwd",required=True)
    parser.add_argument("--expected-f64-family-sha256",required=True)
    args=parser.parse_args()
    need(args.output.is_absolute() and args.output.resolve(strict=False)==args.output
         and not args.output.exists() and not args.output.is_symlink(),
         "fresh canonical complete final gzip result")
    need(not args.output.is_relative_to(args.candidate.resolve(strict=True)),
         "the final result never mutates the source33 candidate")
    utility_path=HERE/"f64_process_family_binding.py"
    raw=utility_path.read_bytes()
    need(sha(raw)==F64_READER,"whole original read-only audit policy")
    utility=load(utility_path,raw,"complete35_readonly_audit_policy")
    sys.addaudithook(utility.audit)
    argv=strict(args.original_argv.read_bytes())
    result=verify(args.candidate,args.execution_report,args.trace_directory,
        profile_path=args.profile_path,observer_source_path=args.observer_source_path,
        consumer_source_path=args.consumer_source_path,expected_root_argv=argv,
        expected_root_cwd=args.original_cwd,f64_family_report=args.f64_family_report,
        expected_f64_family_sha256=args.expected_f64_family_sha256)
    raw=encoded(result)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(gzip.compress(raw,compresslevel=6,mtime=0))
    need(gzip.decompress(args.output.read_bytes())==raw,"entire final JSON and gzip CRC/EOF reread")
    print(json.dumps(dict(status=result["status"],original_groups=35,original_cases=16365,
        mandatory_F64_cases=1124,mandatory_F64_sessions=1175,
        complete_native_processes=result["complete_all35_process_population"]["complete_native_processes"],
        complete_report_bytes=len(raw),complete_report_sha256=sha(raw))),flush=True)


if __name__=="__main__":
    main()
