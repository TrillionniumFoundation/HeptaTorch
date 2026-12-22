"""Recheck saved Shrink numeric histories, frontend derivations and unchanged native products."""
import argparse,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
    b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def physical(p):
    s=p.lstat();assert p.is_file()and not p.is_symlink()and s.st_nlink==1
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--activation-restored',type=Path,required=True);p.add_argument('--activation-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    def identity(path):
        s=path.lstat();v=physical(path);assert v==[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
        return v+[s.st_uid,s.st_gid]
    index_path=packet/'EXECUTION_INPUTS.json';index=json.loads(index_path.read_bytes());assert index['schema']=='heptatorch.shrink-f32.public-execution-inputs.v1'
    paths=set();before={}
    for row in index['files']:
        name=row['path'];q=PurePosixPath(name);assert str(q)==name and name and not q.is_absolute()and '..'not in q.parts and '\\'not in name and name not in paths;paths.add(name)
        path=packet/name;ph=identity(path);b=path.read_bytes();assert identity(path)==ph and pin(b)=={k:row[k]for k in('bytes','sha256')}
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_oid']
        before[str(path)]={'physical':ph,**pin(b)}
    before[str(index_path)]={'physical':identity(index_path),**pin(index_path.read_bytes())}
    assert {p.relative_to(packet).as_posix()for p in packet.rglob('*')if p.is_file()}==paths|{'EXECUTION_INPUTS.json'}
    assert {'run.py','restore.py','histories/recheck_histories_v1.py','offline.py','history-plan.json','transport.json','qualification.json'}.issubset(paths)
    restored=out/'restore/restored'
    def original(path):return restored/'originals'/path.lstrip('/')
    qualification=json.loads((packet/'qualification.json').read_bytes());spec=json.loads((packet/'history-plan.json').read_bytes())
    assert qualification['schema']=='heptatorch.shrink-f32.final-qualified-populations.v1'
    commands=[
      ('restore',[packet/'restore.py','--packet',packet,'--activation-restored',a.activation_restored,'--activation-manifest',a.activation_manifest,'--output',out/'restore']),
      ('history',[packet/'histories/recheck_histories_v1.py','--restored',restored,'--manifest',out/'restore/manifest.json','--runs',packet/'history-plan.json','--offline',packet/'offline.py','--output',out/'history'])]
    for label in ('J',):
        product=qualification['products'][label];checker=product['checker']
        commands.append(('products-'+label,[packet/'offline.py','--sha256',checker['sha256'],original(checker['path']),'--output',out/('products-'+label),'--image-sha256',product['image']['sha256'],'--identity-manifest',out/'restore/product-identity-manifest.json','--historical-inputs',original(product['historical_inputs'])]))
    commands.append(('entry-records',[packet/'verify_entry_records.py','--packet',packet,'--core-output',out,'--output',out/'entry-records']))
    terminals=[]
    for name,args in commands:
        control=out/'controls'/name;control.mkdir(parents=True,exist_ok=False);argv=[sys.executable,'-I','-S','-B',*map(str,args)]
        save(control/'request.json',{'argv':argv,'cwd':str(out),'stdin_bytes':0,'timeout_seconds':240,'new_native_Torch_compiler_allowed':False})
        t=time.monotonic();proc=subprocess.Popen(argv,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        save(control/'started.json',{'pid':proc.pid,'started_ns':time.time_ns()});timed_out=False
        try:stdout,stderr=proc.communicate(timeout=240)
        except subprocess.TimeoutExpired:
            timed_out=True;os.killpg(proc.pid,signal.SIGTERM)
            try:stdout,stderr=proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);stdout,stderr=proc.communicate()
        save(control/'stdout.bin',stdout);save(control/'stderr.bin',stderr)
        terminal={'name':name,'exit_code':proc.returncode,'timed_out':timed_out,'stdout':pin(stdout),'stderr':pin(stderr),'stdout_EOF':True,'stderr_EOF':True,'process_stopped':True,'seconds':time.monotonic()-t}
        save(control/'terminal.json',terminal);terminals.append(terminal);print(json.dumps(terminal,sort_keys=True),flush=True)
        assert proc.returncode==0 and not timed_out and not stderr,(name,terminal)
    def report(name):return json.loads((out/name/'report.json').read_bytes())
    restore=report('restore');history=report('history');products={k:report('products-'+k)for k in('J',)}
    assert (restore['files'],restore['bytes'])==(qualification['scientific_files'],qualification['scientific_bytes'])and restore['all_logical_files_fully_restored']
    assert (history['run_count'],history['replayed_cases'],history['replayed_sessions'],history['replayed_frames'])==(2,1648,1648,115862)
    assert (history['control_checks'],history['control_sessions'],history['control_frames'])==(0,0,0)and len(history['terminals'])==4
    expected={r['name']:r for r in qualification['history_expected']};actual={r['name']:r for r in history['runs']};assert set(expected)==set(actual)
    for name,r in expected.items():
        h=actual[name];assert {k:h[k]for k in('name','cases','sessions','frames','semantic_passed','prequalification_invalid_observer','acceptance_coverage_claimed')}==r
        assert h['same_original_observer_plan_reference_comparer']and h['all_original_comparison_differences_exactly_preserved']
    for label in ('J',):
        product=products[label]
        assert product['complete_products']==66 and product['cold_processes']==32 and product['cold_inputs']==37 and len(product['limits'])==14
        for key,value in qualification['product_invariants'][label].items():assert product[key]==value,(label,key)
        assert product['compiler_native_Torch_executed']is False and product['original_input_closure_complete']
        assert product['historical_identity_separate_from_current']and product['all_inputs_nine_physical_fields_unchanged']
        assert product['complete_runtime_manifest_31_unit_inverse']
    cp=qualification['current_profile'];path=original(cp['path']);assert pin(path.read_bytes())=={k:cp[k]for k in('bytes','sha256')}
    current=json.loads(path.read_bytes());assert current['modules']==qualification['final_frontend_modules']and len(current['modules'])==12
    for filename,want in current['modules'].items():assert pin(original(current['bindings']+'/'+filename).read_bytes())==want
    runs={r['name']:r for r in spec['runs']};assert set(runs)=={'shrink-baseline','shrink-final-frontend'}and spec['controls']==[]
    final=actual['shrink-final-frontend'];baseline=actual['shrink-baseline']
    assert (baseline['semantic_passed'],final['semantic_passed'],final['cases'],final['sessions'],final['frames'])==(0,824,824,824,84990)
    assert baseline['acceptance_coverage_claimed']is False and final['acceptance_coverage_claimed']is True
    for item in runs.values():
        profile=json.loads(original(item['profile']).read_bytes())
        for key,value in profile['products'].items():assert {k:value[k]for k in('bytes','sha256')}==qualification['final_products'][key]
        assert item['reference']==qualification['reference']['root']and item['reference_case_results']==qualification['reference']['case_results']
    assert runs['shrink-final-frontend']['profile']==cp['path']
    baseline_bytes=original(runs['shrink-baseline']['profile']).read_bytes();base=json.loads(baseline_bytes)
    assert set(base['modules'])==set(current['modules'])and len(base['modules'])==12
    appends=qualification['frontend_append'];assert set(appends)=={'_functional.py','nn.py'}
    for name,want in base['modules'].items():
        old=original(base['bindings']+'/'+name).read_bytes();new=original(current['bindings']+'/'+name).read_bytes()
        assert pin(old)==want and new==old+appends.get(name,'').encode()
    reverse=dict(current);reverse['bindings']=base['bindings'];reverse['modules']=base['modules'];reverse['variant']=base['variant']
    assert (json.dumps(reverse,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()==baseline_bytes
    exports=spec['exports_smoke']
    for key in('source','source_input','source_report','observation'):
        want=exports[key];assert pin(original(want['path']).read_bytes())=={k:want[k]for k in('bytes','sha256')}
    smoke=json.loads(original(exports['observation']['path']).read_bytes());assert smoke==qualification['exports_saved_observation']and smoke['cases']==exports['cases']and len(smoke['cases'])==5
    controller_input=json.loads(original(exports['source_input']['path']).read_bytes());assert controller_input['append']==appends
    source_report=json.loads(original(exports['source_report']['path']).read_bytes())
    assert source_report['modules']==current['modules']and source_report['other10_modules_byte_identical']and source_report['complete_prefix_and_profile_inverses']
    assert not source_report['native_image_changed']and not source_report['native_executed']and not source_report['Torch_executed']
    reference=qualification['reference'];archive=reference['archive'];assert pin(original(archive['path']).read_bytes())=={k:archive[k]for k in('bytes','sha256')}
    assert (reference['cases'],reference['returns'],reference['raises'])==(824,682,142)and reference['recaptured']is False
    root_check=qualification['root_independent'];assert pin(original(root_check['report']['path']).read_bytes())=={k:root_check['report'][k]for k in('bytes','sha256')}
    root_report=json.loads(original(root_check['report']['path']).read_bytes());assert (root_report['cases'],root_report['sessions'],root_report['frames'],root_report['compared_fields'])==(824,824,84990,455506)
    assert root_report['comparison']['passed']==824 and root_report['input_physical9_unchanged']and not root_report['native_executed']and not root_report['Torch_executed']and not root_report['compiler_executed']
    assert original(root_check['root']+'/wire/case-results.json').read_bytes()==(out/'history/shrink-final-frontend-wire/case-results.json').read_bytes()
    assert original(root_check['root']+'/comparison/case-comparisons.json').read_bytes()==(out/'history/shrink-final-frontend-compare/case-comparisons.json').read_bytes()
    assert json.loads((out/'history/shrink-final-frontend-compare/report.json').read_bytes())==root_report['comparison']
    assert before=={s:{'physical':identity(Path(s)),**pin(Path(s).read_bytes())}for s in before}
    for row in json.loads((out/'restore/new-identities.json').read_bytes()):
        p=restored/row['path'];s=p.lstat();current={k:str(getattr(s,k))for k in row['restored']}
        assert current==row['restored']and pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
    save(out/'packet-inputs-before-after.json',{'files':before,'all_nine_physical_fields_and_complete_bytes_unchanged':True})
    result={
      'schema':'heptatorch.shrink-f32.complete-public-entry.v1','status':'PASS_COMPLETE_SAVED_SHRINK_F32_RECORD_RECHECK',
      'all_scientific_logical_files_fully_restored_and_rechecked':True,
      'historical_saved_numeric_runs':2,'historical_saved_numeric_cases':1648,'historical_saved_numeric_sessions':1648,'historical_saved_numeric_frames':115862,
      'historical_original_comparison_failures_exactly_preserved':True,'history_passed':[0,824],
      'final_numeric_cases':824,'final_numeric_sessions':824,'final_numeric_frames':84990,'final_compared_fields':455506,
      'final_reference_operation_returns':682,'final_reference_operation_raises':142,
      'separate_saved_export_observations':5,'new_star_import_smoke_execution':False,'saved_export_observations_exactly_preserved':True,
      'two_frontend_complete_prefix_inverses':True,'other10_frontend_modules_byte_identical':True,'complete_profile_inverse':True,
      'same_unique_frozen_reference_for_baseline_and_final':True,'reference_recaptured':False,'root_independent_saved_results_equal':True,
      'final_frontend_and_unchanged_native_image_bound':True,'final_image':qualification['products']['J']['image'],
      'product_input_closure':225,'complete_products':66,'units':31,'cold_processes':32,'cold_inputs':37,'limits_unchanged':14,
      'native_functions_changed_in_shrink_increment':0,'new_native_functions_in_shrink_increment':0,'whole_function_moves_in_shrink_increment':0,
      'new_copy_physical_identities_separate_from_historical_metadata':True,
      'new_native_execution':False,'new_Torch_execution':False,'new_compiler_linker_execution':False,
      'new_native_Torch_compiler_execution':False,'saved_record_recheck_is_not_new_native_capture':True,
      'full_PyTorch_rewrite_complete':False,'all17_full_contract_gates_remain_open':True,'source33_original35_default_promoted':False,'private_operator_SDK_excluded':True}
    result.update({'scientific_files':restore['files'],'scientific_bytes':restore['bytes'],'published_entry_records':json.loads((out/'entry-records/report.json').read_bytes()),'packet_files_verified':len(before),'saved_record_python_worker_processes':4,'terminals':terminals,'seconds':time.monotonic()-started})
    save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
