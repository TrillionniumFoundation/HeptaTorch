#!/usr/bin/env python3
"""Pure replay of all four Expm C/F resource roles, whole Owner and original resource predicates."""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FROZEN_REPLAY = 'fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea'
ORIGINAL_REPLAY_NATIVE = 'cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c'
FROZEN_CASES = '3ae3497f081028d42697e1e916fd88dcad86facea6d18bb5715a7dfbe307ed5b'


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, 'complete source pin: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def census(directory):
    rows = set()
    for path in directory.rglob('*'):
        need(not path.is_symlink(), 'no symbolic link in original evidence')
        if path.is_file():
            rows.add(str(path.relative_to(directory)))
        else:
            need(path.is_dir(), 'no special file in original evidence')
    return rows


def pure_audit(event, arguments):
    if event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.posix_spawnp',
                 'os.fork', 'os.forkpty', 'resource.prlimit', 'resource.setrlimit'):
        raise RuntimeError('pure GELU reader refuses live execution or limit changes')
    if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
        raise RuntimeError('pure GELU reader refuses Torch import')
    if event == 'open' and arguments and isinstance(arguments[0], (str, bytes)):
        spelling = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if spelling == '/proc' or spelling.startswith('/proc/'):
            raise RuntimeError('pure GELU reader refuses live process observations')


def run(args):
    need(sys.version_info[:2] == (3, 12) and __debug__ and not sys.flags.optimize
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and "torch" not in sys.modules,"pure isolated unoptimized CPython3.12 -I -S -B")
    need(sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"entire resource-only reader externally pinned")
    sys.addaudithook(pure_audit)
    directory=args.directory.resolve(strict=True);output=args.output.absolute()
    need(output.resolve()==output and output!=directory and directory not in output.parents,
         "fresh pure output outside the complete original execution")
    output.mkdir(parents=True,exist_ok=False);sys.pycache_prefix=str(output/"NO_BYTECODE_CACHE")
    library_path=ROOT/"tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
    lib=load(library_path,"capacity_original_physical_replay",FROZEN_REPLAY)
    try:
        lib.read(library_path,FROZEN_REPLAY)
        this=lib.read(Path(__file__).resolve(),args.expected_reader_sha256)
        report=lib.jsonfile(directory/"report.json",args.expected_report_sha256)
        need(report["schema"]=="heptatorch.expm1-preserve.capacity-resource-qualification.v1"
             and report["status"]=="PASS_FOUR_EXPM1_C_F_CAPACITY_RESOURCE_CASES_ONLY"
             and report["resource_cases"]==report["native_processes"]==4
             and report["functions"]==1104 and report["operator"]=="expm1"
             and report["native_sha256"]==args.expected_native_sha256
             and len(args.expected_native_sha256)==64 and all(c in "0123456789abcdef" for c in args.expected_native_sha256)
             and report["resource_reference_report_sha256"]==args.expected_resource_reference_sha256
             and report["fixed_capacity_algorithm_unchanged"] is True
             and report["budget_adaptive_retries_allowed"] is False
             and report["original_6394_and42_gate_unchanged"] is report["external_actual_native_sha256_required"] is True
             and report["fixture_contract_sha256"]==args.expected_fixture_contract_sha256
             and report["fixed_original_references_unchanged"] is report["all_inputs_unchanged"] is True
             and report["two_cold_builds_checked"] is report["whole_actual_to_original800_source_chain_verified"] is True
             and report["raw_F32_words_exact"] is report["metadata_exact"] is True
             and report["relative_tolerance"]==report["absolute_tolerance"]==0
             and report["native_executed"] is report["Torch_executed"] is True
             and report["mkldnn_enabled"] is False and report["original_fixed_65536_window_changed"] is True
             and report["original_loop128_and_successful_pressure_requirement_unchanged"] is True
             and report["original_whole_Owner_rollback_and_exact_recovery_predicates_unchanged"] is True
             and report["main_matrix_rerun"] is report["lifecycle_rerun"] is report["rejection_matrix_rerun"] is False
             and report["original_failed_qualification_reclassified"] is False
             and report["qualification_of_other_candidates_transferred"] is False
             and report["reference_custody"]["installed_before_members"]==
                 report["reference_custody"]["installed_after_members"]==12567
             and len(report["reference_custody"]["original_eleven_checks"])==11
             and all(x is True for x in report["reference_custody"]["original_eleven_checks"].values()),
             "four newly scoped resources, unchanged original semantics and complete strict provenance")
        actual_files=census(directory);evidence_manifest={}
        for relative in sorted(actual_files):
            raw=lib.read(lib.inside(directory,relative));evidence_manifest[relative]=dict(bytes=len(raw),sha256=sha(raw))
        sources=lib.jsonfile(directory/"source-input-manifest.json",report["source_input_manifest_sha256"])
        for spelling,row in sources.items():
            snapshot=lib.read(lib.inside(directory,row["snapshot"]),row["sha256"])
            current=lib.read(Path(spelling),row["sha256"])
            need(snapshot==current and len(current)==row["bytes"]
                 and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],
                 "every original executed source/build byte and physical mode remains identical")
        own=lib.jsonfile(HERE/"source-contract.json",args.expected_fixture_contract_sha256)
        for name,pin in own["local_inputs"].items():
            need(sources[str(HERE/name)]["sha256"]==pin,"every complete new reader/producer/fixture input captured")
            lib.read(HERE/name,pin)
        support=load(HERE/"support.py","capacity_pure_support",own["local_inputs"]["support.py"])
        need(support.fixture(args.expected_fixture_contract_sha256)==own,"all new and original source contract fields")
        for name in ("support.py","qualify.py","read_record.py","source_controls.py"):
            support.restore_framework(name,lib.read(HERE/name,own["local_inputs"][name]),lib.read)
        for name in ("capacity.py","forward_resources.py","backward_resources.py"):
            support.restore_initial(name,lib.read(HERE/name,own["local_inputs"][name]),lib.read)
        need(args.expected_resource_reference_sha256==own["fixed_resource_reference_report_sha256"]
             and report["resource_input_contract_sha256"]==support.INPUT,"whole fixed resource inputs and premeasurement")
        operator=report["operator"];old=support.ORIGINAL[operator];original= support.TOOLS/old["directory"]
        need(report["source_sha256"]==support.SOURCE and report["native_sha256"]==args.expected_native_sha256 and support.NATIVE is None
             and report["original_source_contract_sha256"]==old["source_contract_sha256"]
             and report["original_qualifier_sha256"]==old["qualifier_sha256"]
             and report["qualifier_sha256"]==own["local_inputs"]["qualify.py"],
             "exact original admission and new producer on the only allowed ELF")
        contract=lib.jsonfile(original/"source-contract.json",old["source_contract_sha256"])
        frozen=lib.jsonfile(original/"input-contract.json",report["original_input_contract_sha256"])
        producer=load(original/"qualify.py",operator+"_capacity_original_producer",old["qualifier_sha256"])
        common=producer.common
        gate=load(original/"gate.py",operator+"_capacity_original_gate",contract["local_inputs"]["gate.py"])
        helper=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py",
                    "capacity_original_capture_dependencies",common.HELPERS)
        ctx=helper.helpers()
        project=load(original/"project.py",operator+"_capacity_original_project",contract["local_inputs"]["project.py"])
        strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                    "capacity_original_strict_reference",common.STRICT)
        controls=load(HERE/"forward_resources.py","expm1_capacity_physical_controls",
                      own["local_inputs"]["forward_resources.py"])
        extra=load(HERE/"backward_resources.py","expm1_capacity_physical_resources",
                   own["local_inputs"]["backward_resources.py"])
        capacity=load(HERE/"capacity.py","capacity_physical_accounting",own["local_inputs"]["capacity.py"])
        reference=load(original/"frozen_reference.py",operator+"_capacity_frozen_reference",
                       contract["local_inputs"]["frozen_reference.py"])
        cases_module=load(original/"cases.py","capacity_original_frozen_expm_cases",contract["local_inputs"]["cases.py"])
        fixed_reference=reference.read(lib.read,report["reference_directories"]["original"],cases_module,frozen)
        resource_reference=support.resource_reference(lib.read,report["reference_directories"]["resources"],
                                                     args.expected_resource_reference_sha256)
        profile=lib.jsonfile(directory/"profile.json");physical=lib.jsonfile(directory/"two-cold-admission.json")
        need(profile["source_sha256"]==report["source_sha256"]==contract["candidate_source_sha256"]
             and profile["native_sha256"]==report["native_sha256"]
             and profile["functions"]==report["functions"]==contract["candidate_functions"],
             "exact complete final HIA source, image and actual function count")
        profile_module=load(ROOT/"tools/current_runtime/successor_admission/profile.py",
                            "capacity_pure_complete_cold_admission",common.PROFILE)
        replay_profile,replay_physical=profile_module.admit_pair(
            Path(profile["build_directory"]),Path(profile["second_build_directory"]),project.verify_source,
            expected_build_sha256=(profile["build_sha256"],profile["second_build_sha256"]),bind=lib.read)
        need(replay_profile==profile and replay_physical==physical,"entire two-cold and actual-to-original800 inverse equality")
        accounting=capacity.authority(profile,args.expected_native_sha256,lib.read)
        need(accounting==lib.jsonfile(directory/"capacity-source-authority.json",report["capacity_source_authority_sha256"])
             and report["capacity_policy"]==capacity.POLICY,"complete actual emitted allocator and whole source accounting")
        processes=lib.jsonfile(directory/"native-processes.json",report["native_processes_sha256"])
        need(len(processes)==4 and len({p["pid"] for p in processes})==4,"four complete distinct original native processes")
        modes=support.modes(operator)
        roles=[direction+":"+label for label,_ in modes for direction in ("forward","backward")]
        need(report["roles"]==roles and set(report["capacities"])==set(roles)
             and set(report["actual_forward_allocation_refusal"])=={x[0] for x in modes}
             and set(report["actual_backward_allocation_refusal"])=={x[0] for x in modes},
             "all and only original two modes by two resource directions")
        class Owners(lib.OwnerReader):
            def __init__(self,root,rows):
                self.directory=root;self.rows=rows;self.cache=OrderedDict();self.observed=set()
                actual={str(p.relative_to(root)) for p in (root/"owners").iterdir()}
                need(actual=={row["path"] for row in rows.values()},"all and only physical Owner archives")
        owners=Owners(directory,report["owner_files"])
        need(lib.NATIVE==ORIGINAL_REPLAY_NATIVE,"unchanged original complete physical library")
        lib.NATIVE=report["native_sha256"];OriginalReplay=lib.replay_class(ctx["wire"])
        state=dict(ctx=ctx,project=project,strict=strict,gate=gate,compare=gate.compare,check_result=gate.check_result,
                   controls=controls,extra=extra,resource_capacity=capacity,fixed_reference=fixed_reference,resource_reference=resource_reference)
        counters=gate.counter();controls.configure(state,counters)
        expected_resources=support.references(state,operator);rows=[];refusals=0
        for ordinal,process in enumerate(processes):
            label,parameter=modes[ordinal//2];direction=("forward","backward")[ordinal%2]
            prefix="resource" if direction=="forward" else "backward-resource"
            family=operator+"-"+prefix+"-"+label;expected_path=prefix+"-"+label+"-native"
            need(process["exit_code"]==0 and process["stdout_EOF"] is process["stderr_EOF"] is True
                 and (process["path"],process["family"],process["first_case"],process["cases"])==(expected_path,family,0,1),
                 "exact original native role, bounded count, path order and complete EOF")
            resource_directory=directory/("resource-"+label)
            expected=lib.jsonfile(resource_directory/(prefix+"-reference.json"))
            need(expected==expected_resources[label][direction],"entire frozen resource observation unchanged")
            result=lib.jsonfile(resource_directory/(prefix+".json"))
            budget=lib.jsonfile(resource_directory/(prefix+"-capacity.json"))
            need(budget==report["capacities"][direction+":"+label]
                 and result==report["actual_"+direction+"_allocation_refusal"][label]
                 and result["native_limit_bytes"]==budget["native_limit_bytes"] and result["status"]==3,
                 "whole actual original resource result and independently bound capacity record")
            parameter_key="seed_layout"
            need(result[parameter_key]==parameter,"exact original mode/raw64 alpha belongs to this role")
            expected_keys=({"attempt","frame","status","request_sha256","native_limit_bytes",
                "successful_pressure_allocations",parameter_key,"recovery_forward_succeeded",
                "recovery_backward_succeeded","terminal_counts"} if direction=="forward" else
                {"status","frame","request_sha256",parameter_key,"native_limit_bytes","recovery_backward_succeeded","terminal_counts"})
            need(set(result)==expected_keys,"entire resource result has no missing or unknown fields")
            evidence={key:lib.read(resource_directory/(prefix+suffix)) for key,suffix in (
                ("before_limits","-limits-before.txt"),("restricted_limits","-limits-restricted.txt"),
                ("after_limits","-limits-after.txt"),("before_status","-status-before.txt"),("before_auxv","-auxv-before.bin"))}
            Replay=capacity.replay_guard(OriginalReplay,budget,evidence)
            replay=Replay(lib.inside(directory,process["path"]),process,owners)
            ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
            if direction=="forward":
                need(result["successful_pressure_allocations"]>0,"real successful pressure precedes original bounded refusal")
                controls.replay_resource(state,replay,expected,result,counters)
                gate.audit(state,replay,"real allocation refusal, recovery and final release")
            else:extra.replay_backward_resource(state,replay,expected,result,counters)
            need(replay.capacity_checks==1,"the complete Owner capacity is checked at its exact first pressure request")
            replay.phase="terminal-owner-audit"
            need(replay.run([(53,)])[0]["value"]==1,"original independent terminal whole Owner audit")
            replay.finish();need(replay.frames==process["frames"],"every complete original physical frame consumed once")
            refusals+=replay.refusals
            rows.append(dict(path=process["path"],pid=replay.pid,frames=replay.frames,family=family,
                original_numeric_predicates_replayed=True,whole_Owner_and_capacity_verified=True))
            owners.cache.clear()
        need(owners.observed==set(owners.rows) and counters==report["numerical_checks"],
             "all physical Owner files and the entire original numerical counter dictionary")
        custody = load(ROOT / 'tests/pinned_reference_custody.py', 'gelu_replayed_official_custody', common.CUSTODY)
        capsule = directory / 'reference-capsule'

        def custody_bind(path, expected=None):
            path = Path(path).absolute()
            shared = path == ROOT / custody.WHEEL_ARCHIVE_PATH or path.is_relative_to(ROOT / custody.INSTALLED_PATH)
            if not shared:
                return lib.read(path, expected)
            raw, record = custody.stable_bytes(path)
            need(expected is None or sha(raw) == expected, 'complete shared custody entity identity')
            row = {key: record[key] for key in ('bytes', 'sha256', 'mode')}
            need(str(path) not in lib.FILES or lib.FILES[str(path)] == row, 'shared original wheel entity unchanged')
            lib.FILES[str(path)] = row
            return raw

        def reference_bind(relative, expected=None):
            if relative.startswith('pytorch76/'):
                path = capsule / relative.removeprefix('pytorch76/')
            elif relative == 'inputs/runtime/python.bin':
                path = capsule / 'reference-inputs/python.bin'
            elif relative.startswith('inputs/repository/'):
                path = ROOT / relative.removeprefix('inputs/repository/')
            else:
                raise AssertionError('unknown original reference input role: ' + relative)
            return custody_bind(path, expected)

        receipt = json.loads(custody_bind(capsule / 'reference-inputs.json'))
        provenance = lib.jsonfile(directory / 'oracle-provenance.json')
        reference_result = custody.read_reference(reference_bind,
            dict(oracle_provenance=provenance, allow_unverified_local=False),
            dict(local_observed_oracle=False, paths=dict(repository=str(ROOT))), receipt['actual_process'])
        wheel_result = custody.read_wheel_entities(ROOT, capsule, custody_bind, receipt['actual_process'])
        need(not any(name == 'torch' or name.startswith('torch.') for name in sys.modules), 'reader never imported Torch')
        need(not Path(sys.pycache_prefix).exists(), 'reader used no bytecode cache')
        for spelling, row in list(lib.FILES.items()):
            raw = custody_bind(Path(spelling), row['sha256'])
            need(len(raw) == row['bytes'] and stat.S_IMODE(Path(spelling).stat().st_mode) == row['mode'],
                 'every complete source, evidence and wheel entity unchanged after replay')
        need(census(directory) == actual_files and lib.read(Path(__file__).resolve()) == this,
             'complete original evidence census and reader source unchanged')
        dump(output/"evidence-files.json",evidence_manifest)
        dump(output/"read-files.json",lib.FILES)
        result=dict(schema="heptatorch.expm1-preserve.capacity-resource-pure-readback.v1",
            status="PASS_FOUR_EXPM1_C_F_CAPACITY_RESOURCE_CASES_AND_COMPLETE_PHYSICAL_REPLAY_ONLY",
            operator=operator,resource_cases=4,native_processes=4,source_sha256=report["source_sha256"],
            native_sha256=report["native_sha256"],functions=1104,
            fixed_capacity_algorithm_unchanged=True,budget_adaptive_retries_allowed=False,
            original_6394_and42_gate_unchanged=True,external_actual_native_sha256_required=True,
            resource_reference_report_sha256=args.expected_resource_reference_sha256,
            resource_input_contract_sha256=support.INPUT,
            native_report_sha256=args.expected_report_sha256,reader_sha256=sha(this),
            fixture_contract_sha256=args.expected_fixture_contract_sha256,
            frozen_replay_source_sha256=FROZEN_REPLAY,only_replay_constant_adapted="NATIVE",
            frames=sum(row["frames"] for row in rows),refusal_frames=refusals,
            complete_numerical_checks=counters,physical_owner_files=len(owners.rows),
            physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
            original_resource_predicates_reused=True,all_original_requests_responses_and_owners_consumed=True,
            complete_execution_directory_verified=True,complete_capacity_evidence_recomputed=True,
            original_fixed_65536_window_changed=True,original_failed_qualification_reclassified=False,
            native_executed_by_reader=False,Torch_executed_by_reader=False,
            process_execution_and_proc_access_refused_by_audit_hook=True,
            main_matrix_rerun=False,lifecycle_rerun=False,rejection_matrix_rerun=False,
            reference_custody=reference_result,installed_wheel_custody=wheel_result,
            rows=rows,full_pytorch_rewrite_complete=False,
            read_files_manifest_sha256=sha((output/"read-files.json").read_bytes()),
            evidence_files_manifest_sha256=sha((output/"evidence-files.json").read_bytes()))
        dump(output/"report.json",result)
        print(json.dumps({k:result[k] for k in ("status","operator","resource_cases","frames","physical_owner_files")},sort_keys=True),flush=True)
        return result
    except BaseException:
        dump(output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
            completed_read_files=len(lib.FILES),no_original_result_reclassified=True))
        raise

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","output"):parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-report-sha256","expected-reader-sha256","expected-fixture-contract-sha256","expected-native-sha256","expected-resource-reference-sha256"):
        parser.add_argument("--"+name,required=True)
    run(parser.parse_args())
