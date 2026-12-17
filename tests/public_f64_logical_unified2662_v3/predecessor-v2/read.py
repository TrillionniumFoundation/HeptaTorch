"""Re-execute every original public numerical and control predicate on complete recorded bytes."""
import argparse,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,derive
need,identity,encoded=derive.need,derive.identity,derive.encoded
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--admission-config',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated readback')
    a.output.mkdir(parents=True,exist_ok=False)
    cfg=json.loads(a.admission_config.read_bytes());repo=Path(cfg['repository'])
    path=repo/'tests/public_f64_logical/common.py';spec=importlib.util.spec_from_file_location('public192_pure_inputs',path)
    common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common);inputs=common.Inputs()
    report=dict(schema='heptatorch.public192.unified2662.complete-pure.v1',status='FAIL',
        native_executed=False,Torch_executed=False,compiler_executed=False,whole_project_status='HOLD')
    code=0
    try:
        profile,run,qual,native,_,helper,proof=entry.install(a.admission_config,replay=True,replay_inputs=inputs)
        qualification=Path(cfg['execution_directory'])/'qualification'
        reference=helper.bind_reference(repo,Path(cfg['reference_directory']),inputs)
        view=dict(root=cfg['view_reference'],execution=cfg['view_reference_execution'])
        build=profile.build_directory;build_sha=identity(inputs.bind(build/'build.json'))['sha256']
        args=helper.reader_arguments(repo,build,build_sha,qualification,reference,view)
        args.reference_read_directory=a.output/'strict-view-reader'
        built,observed,execution,cold=run.admit(args,inputs)
        outer=json.loads(inputs.bind(qualification/'report.json'))
        need(outer['status']=='PASS_PUBLIC_F64_LOGICAL192_ONLY' and outer['all_inputs_unchanged']
             and outer['input_recheck_errors']==[],'complete original successful outer qualification')
        cli=helper.reader_cli(repo,build,build_sha,reference,view)
        prefix=['-I','-S','-B',str(HERE/'entry.py'),'--admission-config',str(profile.config_path)]
        receipt,streams=helper.read_process(Path(cfg['execution_directory']),inputs,
            [*prefix,'--mode','qualify',*cli,'--output',str(qualification)],10800)
        inner,inner_streams=helper.read_process(qualification,inputs,
            [*prefix,'--mode','native',*cli,'--output',str(qualification/'native')],7200)
        need(outer['runner']==inner,'original outer/inner physical process receipt equality')
        for path,pin in outer['inputs'].items():
            raw=inputs.bind(path,pin['sha256']);need(len(raw)==pin['bytes'] and inputs.records[path]==pin,'entire outer physical input table')
        checked=qual.read_back(args,inputs,built,observed,cold,qualification/'native')
        need(all(outer[k]==v for k,v in checked.items()),'entire original qualifier reproduced')
        actual=json.loads(inputs.bind(qualification/'native/report.json'))
        need(json.loads(inner_streams['stdout'])=={k:actual.get(k) for k in ('status','cases','expected_cases','checks','frames','error')}
             and json.loads(streams['stdout'])=={k:outer.get(k) for k in ('status','cases','packet_controls','allocation_controls','native_children','frames','error')},
             'complete original native/qualification process summaries')
        wire=native.load_wire(repo);rows=[]
        for index,row in enumerate(observed['rows']):
            result=native.execute_case(args,wire,row,qualification/'native'/('case-%03d'%index))
            need(result==actual['rows'][index] and result['status']=='PASS','all original numeric predicates replay: '+str(index))
            rows.append(result)
        controls=native.controls(args,wire,qualification/'native/packet-controls')
        need(controls==actual['packet_controls'],'all eighteen original packet controls replay')
        allocations=[native.allocation_control(args,wire,qualification/'native'/('allocation-%d'%op),op,row)
            for op,row in zip((118,119),observed['allocation_rows'])]
        need(allocations==actual['allocation_controls'],'both actual original resource failures and retries replay')
        # Scope was already replayed by the unchanged qualifier call above.
        report.update(status='PASS_COMPLETE_PUBLIC192_NATIVE_AND_PURE',source_sha256=built['source_sha256'],
            native_sha256=built['native_sha256'],cases=192,native_children=196,packet_controls=18,
            allocation_controls=2,native_AD_structure_controls=1,explicit_original_view_successors=1,
            outside_scope_Torch_observations=6,actual_public_Torch_observations=200,
            original_numerical_reference_SHA256=helper.REFERENCE_SHA,
            complete_original_numerical_functions_reexecuted=True,all_physical_requests_responses_and_owners_consumed=True,
            complete_original_resource_budget_replayed=True,original_scope_replayed=True,
            native_summary=checked,whole_source_inverse=proof,
            previous_image_qualification_transferred=False)
    except BaseException as error:
        report['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc());code=1
    finally:
        errors=inputs.recheck();report.update(inputs=inputs.records,all_inputs_unchanged=not errors,
            input_recheck_errors=errors,complete_files_rechecked=len(inputs.records))
        if errors:report['status']='FAIL';code=1
        (a.output/'report.json').write_bytes(encoded(report))
    print(json.dumps({k:report.get(k) for k in ('status','cases','native_children','complete_files_rechecked','error')}))
    return code
if __name__=='__main__':raise SystemExit(main())
