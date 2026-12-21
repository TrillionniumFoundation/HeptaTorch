#!/usr/bin/env python3
"""Supervise scalar61 only after all original same-image population gates."""
import argparse
import hashlib
import importlib
import runpy
import sys
import traceback
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
raw=(HERE/"execution_context.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="374636b714ae66f56a5cea9ee8d0d056a33c9996d0304118f6d0ac38c7bc0e19":
    raise ValueError("complete fixed scalar execution context")
X=types.ModuleType("scalar61_execution_context");X.__file__=str(HERE/"execution_context.py")
exec(compile(raw,X.__file__,"exec",dont_inherit=True,optimize=0),X.__dict__)
C=None


def source_inputs(expected, reference, execution_sha256):
    global C
    C,spec,inputs,execution=X.load(ROOT,expected,execution_sha256,reference)
    return spec,inputs,execution


def complete_error(error):
    return dict(type_module=type(error).__module__, type_name=type(error).__qualname__,
        message=str(error), repr=repr(error), notes=list(getattr(error, "__notes__", [])),
        complete_traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def read_reference_custody(H,repository,directory,execution,report,bind,*,reference_python,
                           contract_sha256,execution_sha256,installation,build,dtype_runtime,
                           native_repository,population,public_contract_path):
    """Admit only this worker's real argv; retain the complete original custody reader."""
    import json
    import stat
    from pathlib import Path, PurePosixPath
    require=H.require;normalized_absolute=H.normalized_absolute;sha=H.sha
    BASE_ENVIRONMENT=H.BASE_ENVIRONMENT;SUPERVISOR=H.SUPERVISOR
    read_reference=H.read_reference;read_wheel_entities=H.read_wheel_entities
    script_relative="tests/public_tensor_mse_scalar_broadcast_cases_v1/scalar_worker.py"
    allow=False
    require(population=="scalar61"
            and type(population) is str and type(contract_sha256) is str
            and len(contract_sha256)==64
            and all(ch in "0123456789abcdef" for ch in contract_sha256)
            and type(execution_sha256) is str and len(execution_sha256)==64
            and all(ch in "0123456789abcdef" for ch in execution_sha256)
            and normalized_absolute(str(reference_python)),
            "exact unified worker population, source contract and reference interpreter")
    require(sha(bind(Path(repository)/public_contract_path))
            ==contract_sha256,"complete current unified worker source contract")
    require(sha(bind(Path(repository)/"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json"))
            ==execution_sha256,"complete separate fixed19 execution contract")
    repo,out,execution=map(Path,(repository,directory,execution));capsule=out/'reference-custody'
    require(script_relative=="tests/public_tensor_mse_scalar_broadcast_cases_v1/scalar_worker.py",
            'fixed unified reference worker role')
    context=json.loads(bind(capsule/'context.json'))
    require(context['schema']=='heptatorch.pinned-reference.context.v1'
            and context['local_observed_oracle'] is allow and type(allow) is bool
            and set(context['paths'])=={'repository','output','script'}
            and all(normalized_absolute(value) for value in context['paths'].values()),
            'complete original reference producer labels and explicit mode')
    paths=context['paths'];initial=context['initial_process'];actual=context['initialized_process']
    expected_environment=dict(BASE_ENVIRONMENT,ATEN_CPU_CAPABILITY='avx2',
        TORCHINDUCTOR_CACHE_DIR=paths['output']+'/reference-custody/torchinductor-cache')
    require(initial['environment']==BASE_ENVIRONMENT
            and actual==dict(initial,environment=expected_environment),
            'only the two exact declared child environment initializations are permitted')
    require(actual['schema']=='heptatorch.pinned-reference.actual-process.v1'
            and actual['name']=='fixed_reference' and actual['cwd']==paths['repository']
            and actual['flags']==dict(isolated=0,no_site=0,no_user_site=0,ignore_environment=0,dont_write_bytecode=1,optimize=0)
            and type(actual['pid']) is int and actual['pid']>0
            and type(actual['ppid']) is int and actual['ppid']>0,
            'complete exact actual non-optimized reference process')
    intent=json.loads(bind(execution/'reference-intent.json'))
    argv=intent['argv']
    expected=[str(reference_python),'-B',paths['repository']+'/'+script_relative,
        '--contract-sha256',contract_sha256,'--execution-sha256',execution_sha256,
        '--installation',str(installation),
        '--build',str(build),'--dtype-runtime',str(dtype_runtime),
        '--repository',str(native_repository),'--backend','reference',
        '--population',population,'--side','a','--output',paths['output']]
    require(argv==expected==actual['argv'] and normalized_absolute(argv[0])
            and paths['script']==expected[2] and intent['schema']=='heptatorch.pinned-reference.intent.v1'
            and intent['cwd']==paths['repository'] and intent['environment']==BASE_ENVIRONMENT
            and intent['started'] is False and intent['stdout_EOF'] is False and intent['stderr_EOF'] is False
            and intent['python']==actual['python'] and intent['timeout_seconds']==600,
            'exact pre-spawn reference argv cwd interpreter environment timeout and mode')
    source=bind(repo/script_relative,actual['script']['sha256'])
    require(actual['script']==dict(path=paths['script'],bytes=len(source),sha256=sha(source),mode=stat.S_IMODE((repo/script_relative).stat().st_mode)),
            'actual reference script equals complete current source entity')
    helper=bind(Path(H.__file__))
    require(context['helper']==dict(path=paths['repository']+'/tests/pinned_reference_custody.py',
        bytes=len(helper),sha256=sha(helper),mode=stat.S_IMODE(Path(H.__file__).stat().st_mode)),
        'same complete reference custody implementation entity')
    parent=intent['supervisor'];parent_python=bind(execution/'supervisor-python.bin',parent['python']['sha256'])
    parent_script=bind(execution/'supervisor-script.py',parent['script']['sha256'])
    require(parent['schema']=='heptatorch.pinned-reference.actual-process.v1' and parent['name']=='supervisor'
            and parent['environment'] is None and parent['pid']==actual['ppid']
            and type(parent['ppid']) is int and parent['ppid']>0 and parent['flags']['optimize']==0
            and len(parent_python)==parent['python']['bytes'] and parent_python[:4]==b'\x7fELF'
            and parent['python']['mode']&0o111 and len(parent_script)==parent['script']['bytes']
            and parent_script==bind(repo/PurePosixPath(script_relative).with_name('scalar_run.py'))
            and parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('scalar_run.py')),
            'actual supervising Python process and complete runner executable/source entities')
    supervisor_source=bind(repo/'tests/current_runtime_process.py',SUPERVISOR)
    require(intent['source_supervisor']==dict(path=paths['repository']+'/tests/current_runtime_process.py',
        bytes=len(supervisor_source),sha256=SUPERVISOR,mode=stat.S_IMODE((repo/'tests/current_runtime_process.py').stat().st_mode)),
        'exact unchanged process-tree supervisor implementation')
    process=json.loads(bind(execution/'process.json'))
    require(process==json.loads(bind(execution/'runner.json')) and process['argv']==argv
            and process['pid']==actual['pid'] and process['timeout_seconds']==intent['timeout_seconds']
            and process['started'] is True and process['exit_code']==0
            and process['stdout_EOF'] is True and process['stderr_EOF'] is True
            and process['forced_cleanup'] is False and not process.get('timed_out')
            and not process.get('error') and not process.get('execution_error')
            and process['cleanup_errors']==[] and process['running_descendants_after_cleanup']==[]
            and process['terminated_process_groups']==[],
            'same actual child exited normally with both complete EOF streams')
    for channel in ('stdout','stderr'):
        stream=bind(execution/('runner.'+channel),process[channel+'_sha256'])
        require(len(stream)==process[channel+'_bytes'],'complete actual reference '+channel)
        if channel=='stderr':require(stream==b'','clean actual reference process stderr')
    require(report['actual_process']==dict(pid=actual['pid'],argv=argv,python=actual['python']),
            'original actual numerical-reference receipt matches full process custody')
    def read_raw(relative,expected=None):
        if relative.startswith('pytorch76/'):
            path=capsule/relative.removeprefix('pytorch76/')
        elif relative=='inputs/runtime/python.bin':path=capsule/'reference-inputs/python.bin'
        elif relative.startswith('inputs/repository/'):
            label=relative.removeprefix('inputs/repository/')
            aliases={'build/pytorch-install.json':'pip-install.json',
                     'build/pytorch-reference-support-install.json':'numpy-pip-install.json'}
            path=capsule/'reference-inputs'/aliases[label] if label in aliases else repo/label
        else:raise ValueError('unknown fixed reference raw-input role: '+relative)
        return bind(path,expected)
    core_context=dict(local_observed_oracle=allow,paths=dict(repository=paths['repository']),script_relative=script_relative)
    core_report=dict(oracle_provenance=report['oracle_provenance'],allow_unverified_local=allow)
    result=read_reference(read_raw,core_report,core_context,actual)
    installed=read_wheel_entities(repo,capsule,bind,actual)
    receipt=json.loads(bind(capsule/'reference-inputs.json'))
    require(receipt['distribution']['root']==json.loads(bind(capsule/'installed-before.json'))['distribution_root'],
            'the original core entities and every complete installed member came from the same actual distribution')
    result.update(installed)
    receipt_raw=bind(capsule/'reference-inputs.json')
    require(report['reference_custody']==dict(path='reference-custody/reference-inputs.json',sha256=sha(receipt_raw),
        original_eleven_checks_recomputed_from_raw_inputs=True,
        full_installation_provenance_verified=not allow,production_oracle_qualified=not allow),
        'numerical report binds the same complete original raw reference custody receipt')
    result.update(actual_supervisor_intent_verified=True,actual_environment_transition_verified=True,
        original_reference_script_bytes_verified=True,portable_producer_path_roles=True,
        native_executed_by_reader=False,Torch_executed_by_reader=False)
    return result

def read_fact(C,inputs,fact):
    C.need(type(fact) is dict and {"path","identity","physical"} <= set(fact)
        and C.whole(fact["path"],fact["identity"])[1]==fact,"complete original physical output receipt")
    return C.decode(inputs.read(fact["path"],fact["identity"]))


def read_complete_directory(inputs, root):
    root=Path(root).resolve(strict=True)
    report=C.decode(inputs.read(root/"report.json"))
    C.need(report["complete_inputs_after"]==report["complete_inputs"],
           "every original input was completely rechecked")
    for path,fact in report["complete_inputs"].items():
        C.need(C.whole(path,fact["identity"])[1]==fact,
               "every original prerequisite physical entity remains unchanged")
    custody=C.decode(inputs.read(root/"custody.json"))
    C.need(custody["self_exclusions"]==["custody.json"]
        and custody["files"]==len(custody["complete_files"])
        and custody["bytes"]==sum(fact["identity"]["bytes"]
            for fact in custody["complete_files"].values())
        and "report.json" in custody["complete_files"],
        "complete original output inventory and exact totals")
    actual=[]
    for path in sorted(root.rglob("*")):
        C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
               "original output directory contains only regular paths")
        if path.is_file() and path!=root/"custody.json":
            actual.append(path.relative_to(root).as_posix())
    C.need(sorted(actual)==sorted(custody["complete_files"]),
           "the original complete custody has no omitted or additional output")
    for name,fact in custody["complete_files"].items():
        path=C.relative(root,name)
        C.need(fact["path"]==str(path) and C.whole(path,fact["identity"])[1]==fact,
               "each entire original output is still physically identical")
        inputs.read(path,fact["identity"])
    return dict(path=str(root),report=report,complete_custody=custody)


def prior_populations(inputs, execution, original135, typed126, original_mse, proof):
    roots=[Path(value).resolve(strict=True) for value in (original135,typed126,original_mse)]
    C.need(len(set(roots))==3 and all(not left.is_relative_to(right)
        for i,left in enumerate(roots) for j,right in enumerate(roots) if i!=j),
        "three distinct and non-overlapping original population directories")
    parent_pin=execution["basis_files"]["parent_execution_contract"]
    parent=C.decode(inputs.read(C.relative(ROOT,parent_pin["path"]),parent_pin))
    C.need(parent["public_installation_contract"]==execution["public_installation_contract"]
        and parent["candidate_source"]==execution["candidate_source"]
        and parent["native_contract"]==execution["native_contract"],
        "all predecessor gates bind this same exact installation/source/native template")
    gate_pin=execution["basis_files"]["parent_mse_gate"]
    gate=inputs.module(C.relative(ROOT,gate_pin["path"]),gate_pin,"scalar61_prior_mse_gate")
    rows=gate.prior_populations(C,inputs,parent,roots[0],roots[1],proof)
    C.need(type(rows) is list and len(rows)==2,
           "the complete original135 and typed126 reader returned both original populations")
    previous=read_complete_directory(inputs,roots[2])
    mse=previous["report"]
    C.need(mse["schema"]=="heptatorch.f64-mse.actual-join.v1"
        and mse["status"]=="PASS_FINITE_UNIFIED3997_MSE15_SHARED1_TWO_COLD_FIXED_REFERENCE"
        and mse["actual_joint_native_complete"] is True
        and mse["actual_joint_Torch_complete"] is True
        and mse["old_image_qualification_transferred"] is False
        and mse["original_135_or_126_populations_replaced"] is False
        and mse["full_PyTorch_qualified"] is False and mse["full_MSE_qualified"] is False
        and mse["source"]==proof["source"] and mse["native"]==proof["native"]
        and mse["actual_comparisons"]==32
        and mse["complete_source_owned_counts"]==
            dict(fixed21_reference=21,native_mse=15,shared_training=1)
        and mse["original135_comparisons"]==270 and mse["separate126_comparisons"]==252
        and mse["complete_new_image_admission_before"]==proof
        and mse["complete_new_image_admission_after"]==proof
        and mse["complete_original_population_prerequisites"]==rows,
        "all fixed21/native15/shared1 results follow the unchanged270+252 prerequisite comparisons")
    C.need([(row["population"],row["label"]) for row in mse["processes"]]==
            [(population,label) for population in ("mse","shared") for label in ("a","b","reference")]
        and all(row["status"]=="COMPLETE_ORIGINAL_SUPERVISOR_AND_WHOLE_READBACK"
            for row in mse["processes"])
        and [row["population"] for row in mse["complete_populations"]]==["mse","shared"],
        "the old MSE and shared populations retain all six original complete process terminals")
    for family in mse["complete_populations"]:
        compared=family["complete_comparison"]
        wanted=(dict(reference=21,native_per_cold=15,comparisons=30)
            if family["population"]=="mse"
            else dict(shared_reference_cases=1,native_per_cold=1,comparisons=2))
        C.need(family["status"]=="PASS_COMPLETE_FINITE_MSE_FAMILY_REQUIRES_FINAL_JOIN"
            and set(family["native"])=={"a","b"} and type(family["reference"]) is dict
            and compared["counts"]==wanted and compared["complete"] is True
            and compared["passed"] is True
            and all(row["passed"] is True for row in compared["complete_checks"])
            and read_fact(C,inputs,family["complete_result_receipt"])==
                {key:value for key,value in family.items() if key!="complete_result_receipt"},
            "both complete original mean/shared results and every numerical check remain bound")
    return rows+[previous]


def prior_reductions19(inputs, execution, original19, proof, prior, public_spec):
    """Read the unchanged full19 result after its complete predecessor gates."""
    ep = execution["basis_files"]["parent_reductions19_execution"]
    parent = C.decode(inputs.read(C.relative(ROOT, ep["path"]), ep))
    C.need(parent["schema"] == "heptatorch.f64-mse.reductions19.execution-source.v1"
        and parent["public_installation_contract"] == execution["public_installation_contract"]
        and parent["candidate_source"] == execution["candidate_source"]
        and parent["native_contract"] == execution["native_contract"]
        and parent["runtime_profile"] == public_spec["f64_mse_reductions"]
        and parent["basis_files"]["parent_execution_contract"] == execution["basis_files"]["parent_execution_contract"]
        and parent["basis_files"]["parent_mse_gate"] == execution["basis_files"]["parent_mse_gate"]
        and parent["counts"] == dict(reference_cases=19,native_per_cold=19,comparisons=38,
            MSE_calls_per_cold=21,backward_calls_per_cold=20,Saved_refusals_per_cold=3),
        "complete unchanged19 declaration binds this same image and predecessor gates")
    gp = execution["basis_files"]["parent_reductions19_gate"]
    gate = inputs.module(C.relative(ROOT,gp["path"]),gp,"scalar61_original_reductions19_gate")
    previous = gate.read_complete_directory(inputs, original19)
    value = previous["report"]
    C.need(value["schema"] == "heptatorch.f64-mse.reductions19.actual-join.v1"
        and value["status"] == "PASS_FINITE_UNIFIED3997_REDUCTIONS19_TWO_COLD_FIXED_REFERENCE"
        and value["actual_joint_native_complete"] is True and value["actual_joint_Torch_complete"] is True
        and value["old_image_qualification_transferred"] is False
        and value["original_135_126_21_and_shared_populations_replaced"] is False
        and value["full_PyTorch_qualified"] is False and value["full_MSE_qualified"] is False
        and value["source"] == proof["source"] and value["native"] == proof["native"]
        and value["public_installation_contract"] == execution["public_installation_contract"]
        and value["execution_contract"] == C.identity(inputs.read(C.relative(ROOT,ep["path"]),ep))
        and value["actual_comparisons"] == 38
        and value["original135_comparisons"] == 270 and value["separate126_comparisons"] == 252
        and value["original_fixed_MSE_and_shared_comparisons"] == 32
        and value["complete_new_image_admission_before"] == proof
        and value["complete_new_image_admission_after"] == proof
        and value["complete_original_population_prerequisites"] == prior,
        "old19 is an additional completed same-image prerequisite")
    C.need([(r["population"],r["label"]) for r in value["processes"]] ==
        [("reductions19",s) for s in ("a","b","reference")]
        and all(r["status"] == "COMPLETE_ORIGINAL_SUPERVISOR_AND_WHOLE_READBACK"
                for r in value["processes"])
        and len(value["complete_populations"]) == 1,
        "all three original19 complete process terminals")
    family = value["complete_populations"][0]
    comparison = family["complete_comparison"]
    C.need(family["population"] == "reductions19"
        and family["status"] == "PASS_COMPLETE_FINITE_REDUCTIONS19_REQUIRES_FINAL_JOIN"
        and set(family["native"]) == {"a","b"} and type(family["reference"]) is dict
        and comparison["counts"] == dict(parent["counts"],shared_training_steps_per_cold=4)
        and comparison["complete"] is True and comparison["passed"] is True
        and len(comparison["complete_checks"]) == 38
        and all(r["passed"] is True for r in comparison["complete_checks"])
        and comparison["numeric_tolerance_added"] is False
        and comparison["original_21_135_126_and_shared_mean_changed"] is False
        and gate.read_fact(C,inputs,family["complete_result_receipt"]) ==
            {k:v for k,v in family.items() if k != "complete_result_receipt"},
        "all thirty-eight original whole comparisons and complete saved family")
    op = parent["basis_files"]["observer_contract"]
    en = parent["basis_files"]["entry"]
    entry = inputs.module(C.relative(ROOT,en["path"]),en,"scalar61_original19_entry")
    prepared = entry.prepare(ROOT,op["path"],op["sha256"])
    binding = dict(source=proof["source"],native=proof["native"],runtime_profile=parent["runtime_profile"])
    for side in ("a","b","reference"):
        backend = "reference" if side == "reference" else "native"
        child = Path(original19)/"reductions19"/side
        original = gate.read_worker(inputs,child,backend,"a" if side == "reference" else side,
            parent["public_installation_contract"],value["execution_contract"],prepared,binding)
        retained = (family["reference"]["complete_observations"] if side == "reference"
                    else family["native"][side]["complete_observations"])
        C.need(original == retained, "all complete original19 worker returns remain identical")
    return previous


def read_worker(inputs, child, backend, side, public_pin, execution_pin, prepared, binding):
    value=C.decode(inputs.read(child/"report.json"))
    C.need(value["schema"]=="heptatorch.f64-mse.scalar61.actual-worker.v1"
        and value["status"]=="PASS_COMPLETE_SCALAR61_"+backend.upper()
        and value["population"]=="scalar61" and value["backend"]==backend and value["side"]==side
        and value["primary_present"] is False and value["secondary"]==[]
        and value["old_image_qualification_transferred"] is False
        and value["original_19_135_126_21_and_shared_populations_replaced"] is False
        and value["public_installation_contract"]==public_pin
        and value["execution_contract"]==execution_pin
        and value["observers_contract"]==prepared.contract_identity
        and value["complete_observer_inputs_before"]==value["complete_observer_inputs_after"]==prepared.recheck()
        and value["complete_inputs_after"]==value["complete_inputs"],
        "complete successful independent worker and exact installation/execution/observer contracts")
    for path,fact in value["complete_inputs"].items():
        C.need(C.whole(path,fact["identity"])[1]==fact,
               "every complete worker input still has the original physical identity")
    complete=value["complete_component_result"]
    retention=value["complete_component_retention"]
    C.need(type(complete) is dict and complete["complete"] is True
        and read_fact(C,inputs,value["complete_result_receipt"])==complete
        and retention["status"]=="COMPLETE" and retention["primary_present"] is False
        and retention["complete_original_return"]==complete
        and retention["complete_inputs_before"]==retention["complete_inputs_after"]==prepared.recheck(),
        "whole actual observation and full original collector return retained without projection")
    if backend=="native":
        C.need(value["actual_native_executed"] is True and value["actual_Torch_executed"] is False
            and value["source"]==binding["source"] and value["native"]==binding["native"]
            and value["complete_actual_binding"]==binding
            and value["native_default_before"]==value["native_default_after"]=="float32"
            and value["oracle_provenance"] is None and value["actual_process"] is None
            and value["reference_custody"] is None and len(value["complete_Owner_journals"])==1
            and value["complete_Owner_journals"][0]["root"]==str(child/"native"/"owner-0")
            and complete["native_source"]==binding["source"] and complete["native_image"]==binding["native"],
            "one real same-image native Owner with the original F32 default and no reference execution")
    else:
        C.need(value["actual_native_executed"] is False and value["actual_Torch_executed"] is True
            and value["source"] is None and value["native"] is None
            and value["complete_Owner_journals"]==[] and complete["defaults_restored"] is True
            and type(value["actual_process"]) is dict and type(value["reference_custody"]) is dict
            and value["oracle_provenance"]["status"]=="PASS",
            "fixed reference worker preserves original process provenance and profile restoration")
    return value


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--execution-sha256",required=True)
    for name in ("installation","build","dtype-runtime","repository","reference-python",
                 "original135","typed126","original-mse","original19","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    spec,inputs,execution=source_inputs(a.contract_sha256,False,a.execution_sha256)
    C.need(execution["production_files"]["supervisor"]["path"]==
        Path(__file__).resolve().relative_to(ROOT).as_posix(),
        "this exact physical nineteen-case supervisor")
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh complete independent nineteen-case join")
    for name in ("installation","build","dtype_runtime","repository","reference_python",
                 "original135","typed126","original_mse","original19"):
        path=getattr(a,name).absolute()
        C.need(path.resolve(strict=True)==path,"canonical prerequisite "+name)
        C.need(not out.is_relative_to(path) and not path.is_relative_to(out),
               "separate actual prerequisite "+name)
    out.mkdir(parents=True)
    execution_pin=C.identity(inputs.read(
        ROOT/"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json"))
    report=dict(schema="heptatorch.f64-mse.scalar61.actual-join.v1",status="FAIL",
        processes=[],complete_populations=[],actual_comparisons=0,
        complete_comparison_retention={},
        actual_joint_native_complete=False,actual_joint_Torch_complete=False,
        full_PyTorch_qualified=False,full_MSE_qualified=False,
        old_image_qualification_transferred=False,
        original_19_135_126_21_and_shared_populations_replaced=False,
        public_installation_contract=execution["public_installation_contract"],
        execution_contract=execution_pin)
    primary=None
    def bound(path,expected=None):
        if type(expected) is str:
            raw=inputs.read(path)
            C.need(C.identity(raw)["sha256"]==expected,"whole original helper digest binding")
            return raw
        return inputs.read(path,expected)
    try:
        S=inputs.module(C.relative(ROOT,spec["reference_dependencies"]["supervisor"]["path"]),
            spec["reference_dependencies"]["supervisor"],"scalar61_original_supervisor")
        H=inputs.module(C.relative(ROOT,spec["reference_dependencies"]["custody"]["path"]),
            spec["reference_dependencies"]["custody"],"scalar61_original_reference_custody")
        ep=execution["basis_files"]["entry"]
        entry=inputs.module(C.relative(ROOT,ep["path"]),ep,"scalar61_original_entry")
        op=execution["basis_files"]["observer_contract"]
        prepared=entry.prepare(ROOT,op["path"],op["sha256"])
        C.need(prepared.population["case_count"]==61,"the complete independent sixty-one-case population")
        report["complete_observer_inputs_before"]=prepared.recheck()
        installed=C.decode(inputs.read(a.installation))
        C.need(installed["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
            and installed["source_contract"]==C.identity(inputs.read(
                C.relative(ROOT,execution["public_installation_contract"]["path"]))),
            "this exact public installation precedes the separate execution declaration")
        C.need(installed["source_root"]==str(ROOT)
            and installed["native_source_repository"]==str(a.repository.resolve(strict=True)),
            "immutable observer source root and active native repository are distinct roles")
        for path,fact in installed["complete_inputs_after"].items():
            C.need(C.whole(path,fact["identity"])[1]==fact,"complete installation input custody")
        package=Path(installed["package_root"]).resolve(strict=True)
        for name,fact in installed["installed_files"].items():
            C.need(C.whole(package/name,fact["identity"])[1]==fact,
                   "all complete installed public sources before any process")
        J=inputs.module(package/"heptatorch/_module_journal.py",
            spec["installed_package"]["heptatorch/_module_journal.py"],"scalar61_original_journal")
        W=inputs.module(package/"heptatorch/_module_sources/tensor_objects/protocol.py",
            spec["installed_package"]["heptatorch/_module_sources/tensor_objects/protocol.py"],
            "scalar61_original_wire")
        A=inputs.module(package/"heptatorch/_training_admit.py",
            spec["installed_package"]["heptatorch/_training_admit.py"],"scalar61_full_image_admission")
        native_pin=spec["native_contract"]
        native_contract=inputs.read(C.relative(a.repository.resolve(strict=True),native_pin["path"]))
        template=inputs.read(package/"heptatorch/profiles/training-native-source-contract.json",
            spec["installed_package"]["heptatorch/profiles/training-native-source-contract.json"])
        proof=A.admit(Path(installed["native_gate"]),a.repository,C.identity(native_contract),
            spec["candidate_source"],template_contract=template)
        C.need(proof==installed["complete_native_admission_report"]
            and proof["source"]==spec["candidate_source"] and proof["native"]==installed["native"],
            "the original complete image/source/ELF/stack/Owner/82 admission is reapplied")
        binding=dict(source=proof["source"],native=proof["native"],
                     runtime_profile=spec["f64_mse_scalar_broadcast"])
        prepared._binding(binding)
        report.update(source=proof["source"],native=proof["native"],
            complete_actual_binding=binding,complete_new_image_admission_before=proof)
        report["complete_original_population_prerequisites"]=prior_populations(
            inputs,execution,a.original135,a.typed126,a.original_mse,proof)
        prior=report["complete_original_population_prerequisites"]
        report["complete_original_reductions19_prerequisite"]=prior_reductions19(
            inputs,execution,a.original19,proof,prior,spec)
        common=["--contract-sha256",a.contract_sha256,"--execution-sha256",a.execution_sha256,
            "--installation",str(a.installation),"--build",str(a.build),
            "--dtype-runtime",str(a.dtype_runtime),"--repository",str(a.repository)]
        family=dict(population="scalar61",status="PENDING_ACTUAL_PROCESSES",
                    native={},reference=None,complete_comparison=None,complete_result_receipt=None)
        report["complete_populations"].append(family)
        for label in ("a","b","reference"):
            process_root=out/"processes"/"scalar61"/label
            process_root.mkdir(parents=True)
            child=out/"scalar61"/label
            reference=label=="reference"
            argv=([str(a.reference_python.resolve(strict=True)),"-B"] if reference else
                  [sys.executable,"-I","-S","-B"])
            argv += [str(HERE/"scalar_worker.py"),*common,
                "--backend","reference" if reference else "native",
                "--population","scalar61","--side","a" if reference else label,
                "--output",str(child)]
            process_row=dict(population="scalar61",label=label,argv=argv,
                status="ENTERED_OUTCOME_PENDING",complete_worker_terminal_before_validation=None)
            report["processes"].append(process_row)
            receipt=None
            process_primary=None
            try:
                receipt=(H.supervise(S,argv,process_root,600,ROOT,bound) if reference else
                         S.execute(argv,process_root,600,cwd=ROOT))
                process_row["complete_return"]=receipt
                C.write(process_root/"process.json",receipt)
            except BaseException as error:
                process_primary=error
                process_row["complete_process_primary"]=complete_error(error)
                raise
            finally:
                retention_primary=None
                process_row["complete_retention_errors"]=[]
                for field,path in (
                    ("complete_original_runner",process_root/"runner.json"),
                    ("complete_worker_terminal_before_validation",child/"report.json")):
                    try:
                        if path.is_file():
                            process_row[field]=C.decode(inputs.read(path))
                    except BaseException as error:
                        process_row["complete_retention_errors"].append(
                            dict(field=field,complete_error=complete_error(error)))
                        if process_primary is not None:
                            process_primary.add_note("whole process retention also failed: "+repr(error))
                        elif retention_primary is None:
                            retention_primary=error
                if process_primary is None and retention_primary is not None:
                    raise retention_primary
            C.need(type(receipt) is dict and receipt["started"] is True and receipt["exit_code"]==0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and not receipt["forced_cleanup"] and not receipt.get("timed_out")
                and not receipt.get("error") and not receipt.get("execution_error")
                and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
                and not receipt["terminated_process_groups"],
                "whole original strict process-tree terminal scalar61/"+label)
            for channel in ("stdout","stderr"):
                raw=bound(process_root/("runner."+channel),receipt[channel+"_sha256"])
                C.need(len(raw)==receipt[channel+"_bytes"],"whole original process stream")
                if channel=="stderr":
                    C.need(raw==b"","original strict empty-stderr policy")
            backend="reference" if reference else "native"
            side="a" if reference else label
            value=read_worker(inputs,child,backend,side,execution["public_installation_contract"],
                              execution_pin,prepared,binding)
            C.need(value==process_row["complete_worker_terminal_before_validation"],
                   "the complete retained original child terminal is unchanged")
            if reference:
                custody=read_reference_custody(H,ROOT,child,process_root,value,bound,
                    reference_python=str(a.reference_python.resolve(strict=True)),
                    contract_sha256=a.contract_sha256,execution_sha256=a.execution_sha256,
                    installation=a.installation,build=a.build,dtype_runtime=a.dtype_runtime,
                    native_repository=a.repository,population="scalar61",
                    public_contract_path=execution["public_installation_contract"]["path"])
                family["reference"]=dict(complete_observations=value,complete_original_custody=custody)
            else:
                owner_root=child/"native"/"owner-0"
                readback=prepared.read_native(C,inputs,J,W,owner_root,
                    value["complete_component_result"],binding)
                family["native"][label]=dict(complete_observations=value,
                                             complete_wire_readback=readback)
            process_row["status"]="COMPLETE_ORIGINAL_SUPERVISOR_AND_WHOLE_READBACK"
        C.need(set(family["native"])=={"a","b"} and family["reference"] is not None,
               "two complete independent cold Owners and one complete fixed-wheel reference")
        reference=family["reference"]["complete_observations"]["complete_component_result"]
        cold=[family["native"][side]["complete_wire_readback"] for side in ("a","b")]
        compared=prepared.compare(reference,*cold,binding,report["complete_comparison_retention"])
        family["complete_comparison"]=compared
        C.need(compared["counts"]==prepared.modules["scenario"].COUNTS
            and compared["complete"] is True and compared["passed"] is True
            and len(compared["complete_checks"])==122
            and all(row["passed"] is True for row in compared["complete_checks"])
            and compared["numeric_tolerance_added"] is False
            and compared["original_population_19_135_126_21_and_shared_changed"] is False,
            "all122 complete scalar comparisons use exact words and unchanged original Owner parsing")
        report["actual_comparisons"]=122
        family["status"]="PASS_COMPLETE_FINITE_SCALAR61_REQUIRES_FINAL_JOIN"
        value={key:item for key,item in family.items() if key!="complete_result_receipt"}
        fact=C.write(out/"population-results"/"scalar61.json",value)
        saved=inputs.read(fact["path"],fact["identity"])
        C.decode(saved)
        C.need(C.whole(fact["path"],fact["identity"])[1]==fact and saved==C.encode(value),
               "complete nineteen-case family encoded bytes and physical readback")
        family["complete_result_receipt"]=fact
        C.need([(row["population"],row["label"]) for row in report["processes"]]==
            [("scalar61",label) for label in ("a","b","reference")]
            and all(row["status"]=="COMPLETE_ORIGINAL_SUPERVISOR_AND_WHOLE_READBACK"
                for row in report["processes"]),
            "all three exact original supervisor and process readbacks completed")
        after=A.admit(Path(installed["native_gate"]),a.repository,C.identity(native_contract),
            spec["candidate_source"],template_contract=template)
        C.need(after==proof,"complete original image/source/ELF/stack/process evidence unchanged")
        for name,fact in installed["installed_files"].items():
            C.need(C.whole(package/name,fact["identity"])[1]==fact,
                   "all installed public sources remain physically unchanged")
        report["complete_observer_inputs_after"]=prepared.recheck()
        C.need(report["complete_observer_inputs_after"]==report["complete_observer_inputs_before"],
               "every complete observer source remains unchanged after all three processes")
        report.update(status="PASS_FINITE_SCALAR61_TWO_COLD_FIXED_REFERENCE",
            actual_joint_native_complete=True,actual_joint_Torch_complete=True,
            complete_new_image_admission_after=after,
            complete_source_owned_counts=dict(reference_cases=61,native_per_cold=61,
                MSE_calls_per_cold=63,backward_calls_per_cold=62,Saved_refusals_per_cold=3),
            original135_comparisons=270,separate126_comparisons=252,
            original_fixed_MSE_and_shared_comparisons=32,original_reductions19_comparisons=38,
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error
        report["complete_primary"]=complete_error(error)
        raise
    finally:
        report["primary_present"]=primary is not None
        report["complete_inputs"]=inputs.rows
        try:
            C.write(out/"report.json",report)
            files={}
            for path in sorted(out.rglob("*")):
                C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
                       "whole nineteen-case output population contains only regular paths")
                if path.is_file():
                    files[path.relative_to(out).as_posix()]=C.whole(path)[1]
            C.write(out/"custody.json",dict(
                schema="heptatorch.f64-mse.scalar61.complete-actual-custody.v1",
                complete_files=files,files=len(files),bytes=sum(
                    row["identity"]["bytes"] for row in files.values()),self_exclusions=["custody.json"]))
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete nineteen-case report/custody persistence also failed: "+repr(error))
            else:
                raise
    print(report["status"],flush=True)


if __name__=="__main__":
    main()

