"""Observe the complete original full35 materialization; no numerical process."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
SUPERVISOR=Path('/tmp/HeptaTorch-I64-full35-original-tool-source-cache-v1/repository/tests/current_runtime_process.py')
SUPERVISOR_PIN=(9586,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
RUNTIME_REPORT={'bytes':496942,'sha256':'800402d71472e7343dcb4c3e0e85e52f26302fb4dc4f34db0cd999b7979b075b','mode':0o644}


def need(value,message):
    if not value:raise ValueError('observed complete original full35 input materialization: '+message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value
    spec.loader.exec_module(value)
    return value


def mem_available():
    rows=[x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')]
    need(len(rows)==1 and rows[0].split()[2]=='kB','actual unique MemAvailable in kB')
    return int(rows[0].split()[1])*1024


def run(output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'original -I -S -B and all assertions')
    output=Path(output).absolute()
    need(output.resolve()==output and not output.exists(),'fresh independent outer output')
    output.mkdir(parents=True)
    report=dict(schema='heptatorch.I64-full35-complete-materialization-observed.v1',
        status='RUNNING',stages=[],native_executed=False,Torch_executed=False,
        new_source33_executed=False,old_source33_qualification_transferred=False,
        original35_qualified=False)
    try:
        adapter=module(HERE/'adapter.py','I64_full35_complete_materializer_adapter')
        data=adapter.source_pins()
        ctrl_raw,controller_inverse=adapter.controller(data['basis-original-joint-controller.py'])
        ctrl=adapter.load(HERE/'basis-original-joint-controller.py',ctrl_raw,'I64_full35_complete_materializer_controller')
        inputs=ctrl.Inputs()
        own_lock_raw=inputs.bind(HERE/'source-lock.json')
        own_lock=json.loads(own_lock_raw)
        need(own_lock['schema']=='heptatorch.I64-full35-complete-materializer-source-lock.v1','complete package source lock')
        for name,pin in own_lock['files'].items():
            raw=inputs.bind(HERE/name)
            need((len(raw),sha(raw))==(pin['bytes'],pin['sha256']),'every complete frozen producer source: '+name)
        report['resources_before']=ctrl.resources(output)
        report['resources_before']['available_memory_bytes']=mem_available()
        need(report['resources_before']['available_memory_bytes']>=3*(1<<30),'original3 GiB startup memory')
        runtime=ctrl.load(HERE/'runtime_admission.py',inputs,'I64_full35_complete_python_runtime',adapter.BASE_PINS['runtime_admission.py'][1])
        report['complete_runtime_before']=runtime.admit(adapter.TOOLCHAIN,RUNTIME_REPORT,inputs.bind)
        report['controller_inverse']=controller_inverse
        supervisor_raw=inputs.bind(SUPERVISOR,SUPERVISOR_PIN[1])
        need(len(supervisor_raw)==SUPERVISOR_PIN[0],'entire original9586 process supervisor')
        supervisor=adapter.load(SUPERVISOR,supervisor_raw,'I64_full35_original_process_supervisor')
        base=adapter.base_module(data)
        source_inputs=base.Inputs()
        for name,pin in adapter.BASE_PINS.items():source_inputs.scan(HERE/name,pin[1])
        generated=output/'effective-original-materializer'
        generated.mkdir()
        _,source_proof=adapter.actual_lock(base,data,source_inputs,generated)
        report['source_admission']=dict(path=str(generated/'source-admission.json'),
            sha256=sha((generated/'source-admission.json').read_bytes()),
            original206=206,validation2829=2829,actual_candidate_files=source_proof['actual_candidate_files'])
        report['complete_lock_derivation']=dict(path=str(generated/'whole-original-derivation.json'),
            sha256=sha((generated/'whole-original-derivation.json').read_bytes()))
        (output/'report.json').write_bytes(encoded(report))
        target=output/'materialized'
        argv=[str(adapter.TOOLCHAIN),'-I','-S','-B',str(generated/'materialize.py'),
            '--candidate',str(adapter.CANDIDATE),'--original-repository',str(adapter.ORIGINAL),
            '--capsule',str(HERE/'inputs/fixed-original-inputs.tar.xz'),
            '--validation-source',str(adapter.V),'--output',str(target)]
        ctrl.stage(supervisor,output,report,'complete-original-materialization',argv,3600,generated)
        materialized_raw=inputs.bind(target/'report.json')
        materialized=json.loads(materialized_raw)
        need(materialized['status']=='PASS_COMPLETE_ORIGINAL_INPUT_MATERIALIZATION_ONLY'
             and materialized['inputs_rechecked'] is True
             and (materialized['validation_files'],materialized['validation_bytes'],
                  materialized['original_execution_inputs'],materialized['original_source_inverses'])
                  ==(2829,708963896,221,206)
             and all(materialized[k] is False for k in ('source33_executed','F64_executed','native_executed','Torch_executed','all35_qualified')),
             'entire original materializer result and scope')
        cfg_path=target/'candidate'/adapter.PREFIX/'run-config.json'
        cfg_raw=inputs.bind(cfg_path,materialized['actual_config_sha256'])
        cfg=json.loads(cfg_raw)
        need(cfg['original_repository']==str(target/'original')
             and cfg['full_original35_execution_inputs_complete'] is True
             and cfg['full_validation2829_materialized'] is True
             and cfg['all33_source_gates_executed'] is False
             and cfg['independently_required_family_observation']=='PENDING',
             'new complete physical configuration still requires capture and all33/F64/35')
        source_inputs.recheck()
        report['complete_runtime_after']=runtime.admit(adapter.TOOLCHAIN,RUNTIME_REPORT,inputs.bind)
        report['resources_after']=ctrl.resources(output)
        report['resources_after']['available_memory_bytes']=mem_available()
        need(report['resources_after']['available_memory_bytes']>=2*(1<<30),'original separate2 GiB memory reserve')
        inputs.recheck()
        report.update(status='PASS_COMPLETE_ORIGINAL_INPUT_MATERIALIZATION_ONLY',
            actual_config=dict(path=str(cfg_path),bytes=len(cfg_raw),sha256=sha(cfg_raw)),
            materialized_report=dict(path=str(target/'report.json'),bytes=len(materialized_raw),sha256=sha(materialized_raw)),
            materialized_candidate_files=materialized['candidate_files'],
            full_original_source_inverses=206,complete_execution_inputs=221,complete_validation_files=2829,
            complete_validation_bytes=708963896,inputs=inputs.records,inputs_rechecked=True,
            pending=['three complete original capture preparers','new all33 source gates',
                     'same-source full originalF64 1124/1175','full original35/16365 and independent family observation'])
        (output/'report.json').write_bytes(encoded(report))
        print(json.dumps({k:report[k] for k in ('status','actual_config','materialized_report','materialized_candidate_files','full_original_source_inverses','complete_execution_inputs','complete_validation_files')},sort_keys=True),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_COMPLETE_INPUT_MATERIALIZATION',error=repr(error),traceback=traceback.format_exc())
        (output/'report.json').write_bytes(encoded(report))
        raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    return run(parser.parse_args().output)


if __name__=='__main__':raise SystemExit(main())
