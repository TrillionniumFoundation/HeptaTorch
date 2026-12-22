#!/usr/bin/env python3
"""Supervise the exact30/70/30/5 public populations on two new3991 cold images."""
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

def load_observation_modules(spec,inputs):
    result={}
    for name,pin in spec["population_modules"].items():
        if name=="cumsum_actions":
            continue
        result[name]=inputs.module(C.relative(ROOT,pin["path"]),pin,
                                  "training_source_"+name)
    C.need("population" not in sys.modules and "cumsum_population" in result,
           "fresh exact population import for unchanged original actions")
    sys.modules["population"]=result["cumsum_population"]
    try:
        pin=spec["population_modules"]["cumsum_actions"]
        result["cumsum_actions"]=inputs.module(C.relative(ROOT,pin["path"]),pin,
                                              "training_original_cumsum_actions")
    finally:
        del sys.modules["population"]
    return result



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
    script_relative="tests/public_tensor_training_f64_mse_reductions_v1/original_gates/training_worker.py"
    allow=False
    require(population in ("optimizer","linear","cumsum","training")
            and type(population) is str and type(contract_sha256) is str
            and len(contract_sha256)==64
            and all(ch in "0123456789abcdef" for ch in contract_sha256)
            and normalized_absolute(str(reference_python)),
            "exact unified worker population, source contract and reference interpreter")
    require(sha(bind(Path(repository)/"tools/public_tensor_training_f64_mse_reductions_v1/original_gates/execution-contract.json"))
            ==contract_sha256,"complete current unified worker source contract")
    repo,out,execution=map(Path,(repository,directory,execution));capsule=out/'reference-custody'
    require(script_relative=="tests/public_tensor_training_f64_mse_reductions_v1/original_gates/training_worker.py",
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
            and parent_script==bind(repo/PurePosixPath(script_relative).with_name('training_run.py'))
            and parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('training_run.py')),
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

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    for name in ("installation","build","dtype-runtime","repository","reference-python","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    spec,inputs=C.sources(a.contract_sha256)
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"new complete same-image training join")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.training-unified.actual-join.v1",status="FAIL",
        processes=[],complete_populations=[],old_image_qualification_transferred=False,
        actual_joint_native_complete=False,actual_joint_Torch_complete=False,
        full_training_qualified=False,full_Module_qualified=False,full_Optimizer_qualified=False)
    primary=None
    def bound(path,expected=None):
        if type(expected) is str:
            raw=inputs.read(path)
            C.need(C.identity(raw)["sha256"]==expected,"whole original helper digest binding")
            return raw
        return inputs.read(path,expected)
    def module(name,label):
        pin=spec["production_files"]["tests/public_tensor_training_f64_mse_reductions_v1/original_gates/"+name]
        return inputs.module(HERE/name,pin,label)
    try:
        S=inputs.module(C.relative(ROOT,spec["reference_dependencies"]["supervisor"]["path"]),
            spec["reference_dependencies"]["supervisor"],"training_original_supervisor")
        H=inputs.module(C.relative(ROOT,spec["reference_dependencies"]["custody"]["path"]),
            spec["reference_dependencies"]["custody"],"training_original_reference_custody")
        R=module("training_readback.py","training_complete_saved_reader")
        O=module("observe.py","training_exact_observation_sequence")
        modules=load_observation_modules(spec,inputs)
        modules["observer"]=O
        populations=("optimizer","linear","cumsum","training")
        C.need(list(spec["population_order"])==list(populations)
            and O.COUNTS==dict(optimizer=30,linear=70,cumsum=30,training=5)
            and O.OWNER_COUNTS==dict(optimizer=4,linear=2,cumsum=2,training=1),
            "all original populations and the five new same-Owner cases are mandatory")
        for population in populations:
            C.need(O.names(population,modules)==spec["populations"][population]["names"]
                and O.COUNTS[population]==spec["populations"][population]["count"],
                "complete fixed case names and count: "+population)
        installed=C.decode(inputs.read(a.installation))
        report["complete_installation_context"]=C.validate_installation_context(
            inputs,spec,installed,a.repository)
        C.need(installed["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
            and installed["source_contract"]==C.public_installation_identity(inputs,spec),
            "this exact unified-image installation receipt")
        package=Path(installed["package_root"]).resolve(strict=True)
        for name,fact in installed["installed_files"].items():
            C.need(C.whole(package/name,fact["identity"])[1]==fact,"all installed complete public sources")
        J=inputs.module(package/"heptatorch/_module_journal.py",
            spec["installed_package"]["heptatorch/_module_journal.py"],"training_original_event_reader")
        W=inputs.module(package/"heptatorch/_module_sources/tensor_objects/protocol.py",
            spec["installed_package"]["heptatorch/_module_sources/tensor_objects/protocol.py"],
            "training_original_wire_reader")
        A=inputs.module(package/"heptatorch/_training_admit.py",
            spec["installed_package"]["heptatorch/_training_admit.py"],"training_complete_image_readback")
        native_pin=spec["native_contract"]
        native_contract=inputs.read(C.relative(a.repository.resolve(strict=True),native_pin["path"]))
        template=inputs.read(package/"heptatorch/profiles/training-native-source-contract.json",
            spec["installed_package"]["heptatorch/profiles/training-native-source-contract.json"])
        proof=A.admit(Path(installed["native_gate"]),a.repository,C.identity(native_contract),
                      spec["candidate_source"],template_contract=template)
        C.need(proof==installed["complete_native_admission_report"]
            and proof["native"]==installed["native"] and proof["source"]==spec["candidate_source"],
            "complete newly built image admission is reapplied without running a producer")
        report["complete_new_image_admission_before"]=proof
        common=["--contract-sha256",a.contract_sha256,"--installation",str(a.installation),
            "--build",str(a.build),"--dtype-runtime",str(a.dtype_runtime),"--repository",str(a.repository)]
        for population in populations:
            family=dict(population=population,status="PENDING_ACTUAL_PROCESSES",
                        native={},reference=None,complete_comparisons=[],complete_result_receipt=None)
            report["complete_populations"].append(family)
            for label in ("a","b","reference"):
                process_root=out/"processes"/population/label
                process_root.mkdir(parents=True)
                child=out/population/label
                reference=label=="reference"
                argv=([str(a.reference_python.resolve(strict=True)),"-B"] if reference else
                      [sys.executable,"-I","-S","-B"])
                argv += [str(HERE/"training_worker.py"),*common,"--backend","reference" if reference else "native",
                    "--population",population,"--side","a" if reference else label,"--output",str(child)]
                receipt=None
                try:
                    receipt=(H.supervise(S,argv,process_root,600,ROOT,bound) if reference else
                             S.execute(argv,process_root,600,cwd=ROOT))
                    C.write(process_root/"process.json",receipt)
                finally:
                    runner=process_root/"runner.json"
                    if runner.is_file():
                        report["processes"].append(dict(population=population,label=label,argv=argv,
                            complete_original_runner=C.decode(inputs.read(runner))))
                C.need(receipt["started"] is True and receipt["exit_code"]==0
                    and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                    and not receipt["forced_cleanup"] and not receipt.get("timed_out")
                    and not receipt.get("execution_error") and not receipt["cleanup_errors"]
                    and not receipt["running_descendants_after_cleanup"]
                    and not receipt["terminated_process_groups"],
                    "whole original strict process tree "+population+"/"+label)
                for channel in ("stdout","stderr"):
                    raw=bound(process_root/("runner."+channel),receipt[channel+"_sha256"])
                    C.need(len(raw)==receipt[channel+"_bytes"],"whole original process stream length")
                    if channel=="stderr":
                        C.need(raw==b"","original empty-stderr policy remains exact")
                if reference:
                    value=R.read_reference(C,inputs,spec,child,modules,population)
                    custody=read_reference_custody(H,ROOT,child,process_root,value,bound,
                        reference_python=str(a.reference_python.resolve(strict=True)),
                        contract_sha256=a.contract_sha256,installation=a.installation,
                        build=a.build,dtype_runtime=a.dtype_runtime,
                        native_repository=a.repository,population=population)
                    family["reference"]=dict(complete_observations=value,complete_original_custody=custody)
                else:
                    observed,readback=R.read_worker(C,inputs,spec,child,J,W,modules,
                        proof["native"],spec["candidate_source"],population,label)
                    family["native"][label]=dict(complete_observations=observed,
                                                 complete_wire_readback=readback)
            C.need(set(family["native"])=={"a","b"} and family["reference"] is not None,
                   "two complete new-image executions and one exact fixed reference per population")
            for side in ("a","b"):
                compared=R.compare_population(C,population,
                    family["native"][side]["complete_observations"],
                    family["reference"]["complete_observations"],modules)
                C.need(len(compared)==O.COUNTS[population],
                       "every original or new case participates in the complete comparison")
                family["complete_comparisons"].append(dict(side=side,complete_results=compared))
            family["status"]="PASS_COMPLETE_FINITE_POPULATION_REQUIRES_FINAL_JOIN"
            # This immutable complete family is confirmed before starting the next population.
            value={key:item for key,item in family.items() if key!="complete_result_receipt"}
            fact=C.write(out/"population-results"/(population+".json"),value)
            C.need(C.whole(fact["path"],fact["identity"])[1]==fact
                and C.verify_complete_saved_value(inputs,fact,value),
                "whole population result is physically confirmed before its successor")
            family["complete_result_receipt"]=fact
        C.need(len(report["processes"])==12
            and [(r["population"],r["label"]) for r in report["processes"]]
                ==[(p,l) for p in populations for l in ("a","b","reference")]
            and [r["population"] for r in report["complete_populations"]]==list(populations)
            and all(r["status"]=="PASS_COMPLETE_FINITE_POPULATION_REQUIRES_FINAL_JOIN"
                and r["complete_result_receipt"] is not None for r in report["complete_populations"]),
            "all twelve supervised processes and four saved population terminals")
        count=sum(len(group["complete_results"]) for family in report["complete_populations"]
                  for group in family["complete_comparisons"])
        C.need(count==270,"all30/70/30/5 exact cases compared on both actual cold images")
        after=A.admit(Path(installed["native_gate"]),a.repository,C.identity(native_contract),
                      spec["candidate_source"],template_contract=template)
        C.need(after==proof,"all complete source/build/image/ELF/stack/process evidence remains unchanged")
        for name,fact in installed["installed_files"].items():
            C.need(C.whole(package/name,fact["identity"])[1]==fact,"all installed sources remain physically unchanged")
        report.update(status="PASS_FINITE_UNIFIED3997_PUBLIC135_TWO_COLD_AND_FIXED_REFERENCE",
            actual_joint_native_complete=True,actual_joint_Torch_complete=True,
            actual_comparisons=270,complete_source_owned_counts=O.COUNTS,
            actual_Original_Owners_per_side=sum(O.OWNER_COUNTS.values()),
            new_training_same_Owner=True,complete_new_image_admission_after=after,
            original_Torch_source_tag=spec["pinned_Torch_source_tag"],
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error;report["error"]=traceback.format_exc()
        raise
    finally:
        report["complete_inputs"]=inputs.rows
        try:
            C.write(out/"report.json",report)
            files={}
            for path in sorted(out.rglob("*")):
                C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
                       "whole actual output population contains only regular paths")
                if path.is_file():
                    files[path.relative_to(out).as_posix()]=C.whole(path)[1]
            C.write(out/"custody.json",dict(schema="heptatorch.training-unified.complete-actual-custody.v1",
                complete_files=files,files=len(files),bytes=sum(x["identity"]["bytes"] for x in files.values()),
                self_exclusions=["custody.json"]))
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete training report/custody persistence also failed: "+repr(error))
            else:
                raise
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
