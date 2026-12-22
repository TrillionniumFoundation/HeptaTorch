#!/usr/bin/env python3
"""Supervise independent MSE and shared-Parameter populations after all original same-image gates."""
import argparse
import hashlib
import sys
import traceback
import types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="2d6ddf813e4bfb9df54d7327094464bbfa7f340ea7da0032443096fb815e7e5e":
    raise ValueError("complete unified training custody helper")
C=types.ModuleType("training_actual_gate_common");C.__file__=str(HERE/"common.py")
exec(compile(raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)

def read_reference_custody(H,repository,directory,execution,report,bind,*,reference_python,
                           contract_sha256,installation,build,dtype_runtime,
                           native_repository,population):
    """Admit only this worker's real argv; retain the complete original custody reader."""
    import json
    import stat
    from pathlib import Path, PurePosixPath
    require=H.require;normalized_absolute=H.normalized_absolute;sha=H.sha
    BASE_ENVIRONMENT=H.BASE_ENVIRONMENT;SUPERVISOR=H.SUPERVISOR
    read_reference=H.read_reference;read_wheel_entities=H.read_wheel_entities
    script_relative="tests/public_tensor_training_f64_mse_reductions_v1/original_gates/mse_worker.py"
    allow=False
    require(population in ("mse","shared")
            and type(population) is str and type(contract_sha256) is str
            and len(contract_sha256)==64
            and all(ch in "0123456789abcdef" for ch in contract_sha256)
            and normalized_absolute(str(reference_python)),
            "exact unified worker population, source contract and reference interpreter")
    require(sha(bind(Path(repository)/"tools/public_tensor_training_f64_mse_reductions_v1/original_gates/execution-contract.json"))
            ==contract_sha256,"complete current unified worker source contract")
    repo,out,execution=map(Path,(repository,directory,execution));capsule=out/'reference-custody'
    require(script_relative=="tests/public_tensor_training_f64_mse_reductions_v1/original_gates/mse_worker.py",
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
        '--contract-sha256',contract_sha256,'--installation',str(installation),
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
            and parent_script==bind(repo/PurePosixPath(script_relative).with_name('mse_run.py'))
            and parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('mse_run.py')),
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


def verify_typed126_image_parts(C,inputs,spec,root,name,receipt,proof):
    """Read the entire typed126 proof through its exact bound physical-parts implementation."""
    root=Path(root)
    C.need(root.is_absolute() and root.resolve(strict=True)==root
        and name in ("new-image-before.json","new-image-after.json"),
        "exact typed126 proof role in its canonical original output directory")
    contract_pin=spec["cumsum126_gate"]["contract"]
    contract_path=C.relative(ROOT,contract_pin["path"])
    contract_raw=inputs.read(contract_path,contract_pin)
    C.need(hashlib.sha1(b"blob "+str(len(contract_raw)).encode("ascii")+b"\0"+contract_raw).hexdigest()
        ==contract_pin["blob_sha"],"whole typed126 declaration Git identity")
    typed=C.decode(contract_raw)
    common_path="tests/public_tensor_cumsum_typed_training3997_v1/common.py"
    pin=spec["production_files"][common_path]
    C.need(typed["production_files"][common_path]==pin,
        "the predecessor reader and typed126 producer bind the same complete parts implementation")
    path=C.relative(ROOT,common_path);body=inputs.read(path,pin)
    C.need(hashlib.sha1(b"blob "+str(len(body)).encode("ascii")+b"\0"+body).hexdigest()==pin["blob_sha"],
        "whole typed126 parts implementation Git identity")
    parts=inputs.module(path,pin,"original_mse_typed126_complete_parts")
    expected=C.encode(proof)
    C.need(parts.encode(proof)==expected,"both original encoders preserve every complete proof byte")
    manifest_path=root/name
    parts.verify_complete_json_parts(manifest_path,receipt,expected)
    manifest_fact=receipt["manifest"]
    manifest_raw=inputs.read(manifest_path,manifest_fact["identity"])
    C.need(C.whole(manifest_path,manifest_fact["identity"])[1]==manifest_fact,
        "the complete typed126 manifest enters original input custody unchanged")
    manifest=C.decode(manifest_raw)
    for row in manifest["parts"]:
        fact=row["file"]
        inputs.read(fact["path"],fact["identity"])
        C.need(C.whole(fact["path"],fact["identity"])[1]==fact,
            "each complete typed126 part enters original input custody unchanged")
    parts.verify_complete_json_parts(manifest_path,receipt,expected)
    return True


def prior_populations(C,inputs,spec,original135,typed126,proof):
    roots=[Path(original135).resolve(strict=True),Path(typed126).resolve(strict=True)]
    C.need(roots[0]!=roots[1] and not roots[0].is_relative_to(roots[1])
        and not roots[1].is_relative_to(roots[0]),"two separate complete original population directories")
    rows=[]
    for root in roots:
        report=C.decode(inputs.read(root/"report.json"))
        C.need(report["complete_inputs_after"]==report["complete_inputs"],
               "original gate inputs were fully rechecked")
        for path,fact in report["complete_inputs"].items():
            C.need(C.whole(path,fact["identity"])[1]==fact,"all original prerequisite bytes remain unchanged")
        custody=C.decode(inputs.read(root/"custody.json"))
        C.need(custody["self_exclusions"]==["custody.json"]
            and custody["files"]==len(custody["complete_files"])
            and custody["bytes"]==sum(fact["identity"]["bytes"] for fact in custody["complete_files"].values()),
            "whole original output inventory and exact totals")
        for name,fact in custody["complete_files"].items():
            path=C.relative(root,name)
            C.need(fact["path"]==str(path) and C.whole(path,fact["identity"])[1]==fact,
                   "every complete original output is still physically identical")
        rows.append(dict(path=str(root),report=report,complete_custody=custody))
    training,scan=[row["report"] for row in rows]
    C.need(training["schema"]=="heptatorch.training-unified.actual-join.v1"
        and training["status"]=="PASS_FINITE_UNIFIED3997_PUBLIC135_TWO_COLD_AND_FIXED_REFERENCE"
        and training["actual_joint_native_complete"] is True
        and training["actual_joint_Torch_complete"] is True
        and training["actual_comparisons"]==270
        and training["complete_source_owned_counts"]==dict(optimizer=30,linear=70,cumsum=30,training=5)
        and len(training["processes"])==12
        and training["complete_new_image_admission_before"]==proof
        and training["complete_new_image_admission_after"]==proof,
        "all original135 cases and270 comparisons on this exact new image")
    C.need([row["population"] for row in training["complete_populations"]]==
        ["optimizer","linear","cumsum","training"],"all four original populations in order")
    for row in training["complete_populations"]:
        C.need(row["status"]=="PASS_COMPLETE_FINITE_POPULATION_REQUIRES_FINAL_JOIN"
            and read_fact(C,inputs,row["complete_result_receipt"])==
                {key:value for key,value in row.items() if key!="complete_result_receipt"},
            "each entire original population was stored before its successor")
    gate=spec["cumsum126_gate"]
    binding_path=C.relative(ROOT,gate["image_binding_path"])
    binding_raw=inputs.read(binding_path);binding=C.decode(binding_raw)
    public_pin=spec["public_installation_contract"]
    public_path=C.relative(ROOT,public_pin["path"])
    public_raw=inputs.read(public_path,public_pin)
    C.need(hashlib.sha1(b"blob "+str(len(public_raw)).encode("ascii")+b"\0"+public_raw).hexdigest()
        ==public_pin["blob_sha"],"complete separate installation declaration identity")
    C.need(type(binding) is dict and set(binding)=={
            "schema","status","source_publication_commit","source_contract","native_contract",
            "public_contract","required_HIA_bodies","installed_roles","old_image_qualification_transferred"}
        and binding["schema"]=="heptatorch.cumsum-typed3997.exact-image-binding.v1"
        and binding["status"]=="EXACT_NEW_IMAGE_BINDING_REQUIRES_ACTUAL_ADMISSION"
        and binding["source_publication_commit"]==gate["source_publication_commit"]
        and binding["source_contract"]==spec["source_contract"]
        and binding["native_contract"]==spec["native_contract"]
        and binding["public_contract"]==dict(
            path=public_path.relative_to(ROOT).as_posix(),
            blob_sha=hashlib.sha1(b"blob "+str(len(public_raw)).encode("ascii")+b"\0"+public_raw).hexdigest(),
            **C.identity(public_raw))
        and binding["old_image_qualification_transferred"] is False,
        "the complete independent126 binding names this exact immutable public declaration")
    binding_fact=inputs.rows[str(binding_path)]
    C.need(scan["complete_inputs"][str(binding_path)]==binding_fact,
        "the exact same physically unchanged binding was consumed by the full126 gate")
    C.need(scan["schema"]=="heptatorch.cumsum-typed.actual-attempt.v1"
        and scan["status"]=="PASS_FINITE_CUMSUM_OLD30_PLUS_TYPED92_PLUS_BINARY4_SAME_NEW_IMAGE"
        and scan["contract"]=={key:gate["contract"][key] for key in ("bytes","sha256")}
        and scan["image_binding"]==C.identity(binding_raw)
        and scan["source"]==proof["source"] and scan["native"]==proof["native"]
        and scan["actual_native_qualified"] is True and scan["actual_Torch_qualified"] is True
        and scan["actual_comparisons"]==252 and len(scan["processes"])==10
        and [row["family"] for row in scan["families"]]==["legacy30","typed92","binary4"]
        and all(row["status"]=="COMPLETE_ORIGINAL_SUPERVISOR_RETURNED" for row in scan["processes"]),
        "separate126 gate has all252 comparisons and ten actual process terminals")
    C.need(verify_typed126_image_parts(C,inputs,spec,roots[1],"new-image-before.json",
            scan["complete_new_image_admission_before"],proof)
        and verify_typed126_image_parts(C,inputs,spec,roots[1],"new-image-after.json",
            scan["complete_new_image_admission_after"],proof),
        "126 original gate uses this exact same installed source and image")
    for row in scan["families"]:
        C.need(row["status"]=="PASS_COMPLETE_FINITE_FAMILY_REQUIRES_FINAL_JOIN"
            and read_fact(C,inputs,row["complete_terminal"])==
                {key:value for key,value in row.items() if key!="complete_terminal"},
            "each entire typed cumsum family terminal remains bound")
    return rows


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    for name in ("installation","build","dtype-runtime","repository","reference-python",
                 "original135","typed126","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    spec,inputs=C.sources(a.contract_sha256)
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh complete independent MSE actual join")
    for name in ("installation","build","dtype_runtime","repository","reference_python","original135","typed126"):
        path=getattr(a,name).absolute()
        C.need(path.resolve(strict=True)==path,"canonical prerequisite "+name)
        C.need(not out.is_relative_to(path) and not path.is_relative_to(out),"separate actual prerequisite "+name)
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.f64-mse.actual-join.v1",status="FAIL",
        processes=[],complete_populations=[],actual_comparisons=0,
        actual_joint_native_complete=False,actual_joint_Torch_complete=False,
        full_PyTorch_qualified=False,full_MSE_qualified=False,
        old_image_qualification_transferred=False,original_135_or_126_populations_replaced=False)
    primary=None
    def bound(path,expected=None):
        if type(expected) is str:
            raw=inputs.read(path)
            C.need(C.identity(raw)["sha256"]==expected,"whole original helper digest binding")
            return raw
        return inputs.read(path,expected)
    def module(role):
        pin=spec["mse_modules"][role]
        return inputs.module(C.relative(ROOT,pin["path"]),pin,"mse_gate_"+role)
    try:
        S=inputs.module(C.relative(ROOT,spec["reference_dependencies"]["supervisor"]["path"]),
            spec["reference_dependencies"]["supervisor"],"mse_original_supervisor")
        H=inputs.module(C.relative(ROOT,spec["reference_dependencies"]["custody"]["path"]),
            spec["reference_dependencies"]["custody"],"mse_original_reference_custody")
        RW=module("wire_reader")
        R=module("mse_reader")
        SR=module("shared_reader")
        original_pin=spec["production_files"]["tests/public_tensor_training_f64_mse_reductions_v1/original_gates/training_readback.py"]
        original=inputs.module(HERE/"training_readback.py",original_pin,"mse_unchanged_complete_owner_reader")
        populations={}
        for name,role in (("mse","fixed21"),("shared","shared_fixture")):
            pin=spec["mse_modules"][role]
            populations[name]=C.decode(inputs.read(C.relative(ROOT,pin["path"]),pin))
        installed=C.decode(inputs.read(a.installation))
        report["complete_installation_context"]=C.validate_installation_context(
            inputs,spec,installed,a.repository)
        C.need(installed["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
            and installed["source_contract"]==C.public_installation_identity(inputs,spec),
            "this exact same-image installation receipt")
        package=Path(installed["package_root"]).resolve(strict=True)
        for name,fact in installed["installed_files"].items():
            C.need(C.whole(package/name,fact["identity"])[1]==fact,"all installed complete public sources")
        J=inputs.module(package/"heptatorch/_module_journal.py",
            spec["installed_package"]["heptatorch/_module_journal.py"],"mse_original_event_reader")
        W=inputs.module(package/"heptatorch/_module_sources/tensor_objects/protocol.py",
            spec["installed_package"]["heptatorch/_module_sources/tensor_objects/protocol.py"],"mse_original_wire_reader")
        A=inputs.module(package/"heptatorch/_training_admit.py",
            spec["installed_package"]["heptatorch/_training_admit.py"],"mse_complete_image_readback")
        native_pin=spec["native_contract"]
        native_contract=inputs.read(C.relative(a.repository.resolve(strict=True),native_pin["path"]))
        template=inputs.read(package/"heptatorch/profiles/training-native-source-contract.json",
            spec["installed_package"]["heptatorch/profiles/training-native-source-contract.json"])
        proof=A.admit(Path(installed["native_gate"]),a.repository,C.identity(native_contract),
                      spec["candidate_source"],template_contract=template)
        C.need(proof==installed["complete_native_admission_report"]
            and proof["native"]==installed["native"] and proof["source"]==spec["candidate_source"],
            "complete new image admission is reapplied before any process")
        report["source"],report["native"]=proof["source"],proof["native"]
        report["complete_new_image_admission_before"]=proof
        report["complete_original_population_prerequisites"]=prior_populations(
            C,inputs,spec,a.original135,a.typed126,proof)
        common=["--contract-sha256",a.contract_sha256,"--installation",str(a.installation),
            "--build",str(a.build),"--dtype-runtime",str(a.dtype_runtime),"--repository",str(a.repository)]

        for population in ("mse","shared"):
            family=dict(population=population,status="PENDING_ACTUAL_PROCESSES",
                        native={},reference=None,complete_comparison=None,complete_result_receipt=None)
            report["complete_populations"].append(family)
            for label in ("a","b","reference"):
                process_root=out/"processes"/population/label
                process_root.mkdir(parents=True)
                child=out/population/label
                reference=label=="reference"
                argv=([str(a.reference_python.resolve(strict=True)),"-B"] if reference else
                      [sys.executable,"-I","-S","-B"])
                argv += [str(HERE/"mse_worker.py"),*common,"--backend","reference" if reference else "native",
                    "--population",population,"--side","a" if reference else label,"--output",str(child)]
                process_row=dict(population=population,label=label,argv=argv,status="ENTERED_OUTCOME_PENDING")
                report["processes"].append(process_row)
                receipt=None
                try:
                    receipt=(H.supervise(S,argv,process_root,600,ROOT,bound) if reference else
                             S.execute(argv,process_root,600,cwd=ROOT))
                    process_row["complete_return"]=receipt
                    C.write(process_root/"process.json",receipt)
                finally:
                    runner=process_root/"runner.json"
                    if runner.is_file():
                        process_row["complete_original_runner"]=C.decode(inputs.read(runner))
                C.need(receipt["started"] is True and receipt["exit_code"]==0
                    and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                    and not receipt["forced_cleanup"] and not receipt.get("timed_out")
                    and not receipt.get("execution_error") and not receipt["cleanup_errors"]
                    and not receipt["running_descendants_after_cleanup"]
                    and not receipt["terminated_process_groups"],
                    "whole original strict process tree "+population+"/"+label)
                for channel in ("stdout","stderr"):
                    raw=bound(process_root/("runner."+channel),receipt[channel+"_sha256"])
                    C.need(len(raw)==receipt[channel+"_bytes"],"complete original process stream")
                    if channel=="stderr":
                        C.need(raw==b"","original strict empty-stderr policy")
                if reference:
                    value=RW.read_reference(C,inputs,child,population)
                    custody=read_reference_custody(H,ROOT,child,process_root,value,bound,
                        reference_python=str(a.reference_python.resolve(strict=True)),contract_sha256=a.contract_sha256,
                        installation=a.installation,build=a.build,dtype_runtime=a.dtype_runtime,
                        native_repository=a.repository,population=population)
                    family["reference"]=dict(complete_observations=value,complete_original_custody=custody)
                else:
                    value,readback=RW.read_native(C,inputs,original,J,W,child,population,label,
                        spec["candidate_source"],proof["native"])
                    family["native"][label]=dict(complete_observations=value,complete_wire_readback=readback)
                process_row["status"]="COMPLETE_ORIGINAL_SUPERVISOR_AND_WHOLE_READBACK"
            C.need(set(family["native"])=={"a","b"} and family["reference"] is not None,
                   "two cold images and one complete original reference")
            native=[family["native"][side]["complete_observations"]["complete_component_result"] for side in ("a","b")]
            reference=family["reference"]["complete_observations"]["complete_component_result"]
            binding=dict(source=proof["source"],native=proof["native"],complete_population=populations["mse"],
                         shared_population=populations["shared"])
            if population=="mse":
                compared=R.compare_mse_observations(reference,*native,binding)
                C.need(compared["counts"]==dict(reference=21,native_per_cold=15,comparisons=30),
                       "all fixed21 reference and exact15 native cases participate")
            else:
                compared=SR.compare_shared_linear(reference["complete_observations"],*native,binding,R)
                C.need(compared["counts"]==dict(shared_reference_cases=1,native_per_cold=1,comparisons=2),
                       "the separate shared-Parameter case compared on both cold images")
            family["complete_comparison"]=compared
            C.need(compared["complete"] is True and compared["passed"] is True
                and all(row["passed"] is True for row in compared["complete_checks"]),
                "every full numerical result agrees with the unchanged fixed reference")
            report["actual_comparisons"]+=compared["counts"]["comparisons"]
            family["status"]="PASS_COMPLETE_FINITE_MSE_FAMILY_REQUIRES_FINAL_JOIN"
            value={key:item for key,item in family.items() if key!="complete_result_receipt"}
            fact=C.write(out/"population-results"/(population+".json"),value)
            C.need(C.verify_complete_saved_value(inputs,fact,value),"complete family is physically confirmed before its successor")
            family["complete_result_receipt"]=fact

        C.need(report["actual_comparisons"]==32
            and [(row["population"],row["label"]) for row in report["processes"]]
                ==[(population,label) for population in ("mse","shared") for label in ("a","b","reference")]
            and all(row["status"]=="COMPLETE_ORIGINAL_SUPERVISOR_AND_WHOLE_READBACK"
                    for row in report["processes"])
            and [row["population"] for row in report["complete_populations"]]==["mse","shared"]
            and all(row["status"]=="PASS_COMPLETE_FINITE_MSE_FAMILY_REQUIRES_FINAL_JOIN"
                    and row["complete_result_receipt"] is not None for row in report["complete_populations"]),
            "all six processes and both fully stored new populations are complete")
        after=A.admit(Path(installed["native_gate"]),a.repository,C.identity(native_contract),
                      spec["candidate_source"],template_contract=template)
        C.need(after==proof,"all original image/source/ELF/stack/process evidence remains identical")
        for name,fact in installed["installed_files"].items():
            C.need(C.whole(package/name,fact["identity"])[1]==fact,
                   "all installed public sources remain physically unchanged")
        report.update(status="PASS_FINITE_UNIFIED3997_MSE15_SHARED1_TWO_COLD_FIXED_REFERENCE",
            actual_joint_native_complete=True,actual_joint_Torch_complete=True,
            complete_new_image_admission_after=after,
            complete_source_owned_counts=dict(fixed21_reference=21,native_mse=15,shared_training=1),
            original135_comparisons=270,separate126_comparisons=252,
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error
        report["complete_primary"]=dict(type=type(error).__name__,message=str(error),
                                       traceback=traceback.format_exc())
        raise
    finally:
        report["primary_present"]=primary is not None
        report["complete_inputs"]=inputs.rows
        try:
            C.write(out/"report.json",report)
            files={}
            for path in sorted(out.rglob("*")):
                C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
                       "whole MSE output population contains only regular paths")
                if path.is_file():
                    files[path.relative_to(out).as_posix()]=C.whole(path)[1]
            C.write(out/"custody.json",dict(schema="heptatorch.f64-mse.complete-actual-custody.v1",
                complete_files=files,files=len(files),bytes=sum(
                    row["identity"]["bytes"] for row in files.values()),self_exclusions=["custody.json"]))
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete MSE report/custody persistence also failed: "+repr(error))
            else:
                raise
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
