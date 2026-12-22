"""Recheck saved activation, mode, regression and product records without new native execution."""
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
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--f64-restored',type=Path,required=True);p.add_argument('--f64-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    def identity(path):
        s=path.lstat();v=physical(path);assert v==[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
        return v+[s.st_uid,s.st_gid]
    index_path=packet/'EXECUTION_INPUTS.json';index=json.loads(index_path.read_bytes());assert index['schema']=='heptatorch.activation-mode.public-execution-inputs.v1'
    paths=set();before={}
    for row in index['files']:
        name=row['path'];q=PurePosixPath(name);assert str(q)==name and name and not q.is_absolute()and '..'not in q.parts and '\\'not in name and name not in paths;paths.add(name)
        path=packet/name;ph=identity(path);b=path.read_bytes();assert identity(path)==ph and pin(b)=={k:row[k]for k in('bytes','sha256')}
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_oid']
        before[str(path)]={'physical':ph,**pin(b)}
    before[str(index_path)]={'physical':identity(index_path),**pin(index_path.read_bytes())}
    assert {p.relative_to(packet).as_posix()for p in packet.rglob('*')if p.is_file()}==paths|{'EXECUTION_INPUTS.json'}
    assert {'run.py','restore.py','histories/recheck_histories_v1.py','regressions/replay_current_regressions_v1.py','offline.py','history-plan.json','transport.json'}.issubset(paths)
    restored=out/'restore/restored'
    def original(path):return restored/'originals'/path.lstrip('/')
    qualification=json.loads((packet/'qualification.json').read_bytes());spec=json.loads((packet/'history-plan.json').read_bytes())
    assert qualification['schema']=='heptatorch.activation-mode.final-qualified-populations.v1'
    commands=[
      ('restore',[packet/'restore.py','--packet',packet,'--f64-restored',a.f64_restored,'--f64-manifest',a.f64_manifest,'--output',out/'restore']),
      ('history',[packet/'histories/recheck_histories_v1.py','--restored',restored,'--manifest',out/'restore/manifest.json','--runs',packet/'history-plan.json','--offline',packet/'offline.py','--output',out/'history'])]
    for label in ('M','J'):
        product=qualification['products'][label];checker=product['checker']
        commands.append(('products-'+label,[packet/'offline.py','--sha256',checker['sha256'],original(checker['path']),'--output',out/('products-'+label),'--image-sha256',product['image']['sha256'],'--identity-manifest',out/'restore/product-identity-manifest.json','--historical-inputs',original(product['historical_inputs'])]))
    commands.append(('regressions',[packet/'regressions/replay_current_regressions_v1.py','--restored',restored,'--manifest',out/'restore/manifest.json','--output',out/'regressions']))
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
    restore=report('restore');history=report('history');products={k:report('products-'+k)for k in('M','J')};regression=report('regressions')
    assert (restore['files'],restore['bytes'])==(qualification['scientific_files'],qualification['scientific_bytes'])and restore['all_logical_files_fully_restored']
    assert (history['run_count'],history['replayed_cases'],history['replayed_sessions'],history['replayed_frames'])==(16,2800,2800,261872)
    assert (history['control_checks'],history['control_sessions'],history['control_frames'])==(22,6,244)and len(history['terminals'])==34
    expected={r['name']:r for r in qualification['history_expected']};actual={r['name']:r for r in history['runs']};assert set(expected)==set(actual)
    for name,r in expected.items():
        h=actual[name];assert {k:h[k]for k in('name','cases','sessions','frames','semantic_passed','prequalification_invalid_observer','acceptance_coverage_claimed')}==r
        assert h['same_original_observer_plan_reference_comparer']and h['all_original_comparison_differences_exactly_preserved']
    control_expected={r['name']:r for r in qualification['controls_expected']};controls={r['name']:r for r in history['controls']};assert set(control_expected)==set(controls)
    for name,r in control_expected.items():
        h=controls[name];assert {k:h[k]for k in('name','checks','sessions','frames')}==r
        assert h['same_original_control_runner_and_plan']and h['all_original_control_results_and_complete_wire_exactly_preserved']
    for label in ('M','J'):
        product=products[label]
        assert product['complete_products']==66 and product['cold_processes']==32 and product['cold_inputs']==37 and len(product['limits'])==14
        for key,value in qualification['product_invariants'][label].items():assert product[key]==value,(label,key)
        assert product['compiler_native_Torch_executed']is False and product['original_input_closure_complete']
        assert product['historical_identity_separate_from_current']and product['all_inputs_nine_physical_fields_unchanged']
        assert product['complete_runtime_manifest_31_unit_inverse']
    assert products['M']['limits']==products['J']['limits']
    assert (regression['cases'],regression['sessions'],regression['frames'])==(471,472,54412)and len(regression['processes'])==20
    assert regression['current12']=={'cases':308,'sessions':309,'frames':38880}and regression['frozen11']=={'cases':163,'sessions':163,'frames':15532}
    assert regression['same_image']==qualification['products']['J']['image']and regression['new_native_Torch_compiler_execution']is False
    assert regression['final_current12_bytes_bound_to_native_capture']and regression['historical_093_original_policy_failure_preserved']
    assert regression['historical_outer39_frame_failure_preserved']and regression['two_actual_mode_setter_frames_verified']
    assert regression['old_RNG18_custody_gap_recovered']is False and regression['all_original_observers_comparers_and_numeric_expectations_preserved']
    cp=qualification['current_profile'];path=original(cp['path']);assert pin(path.read_bytes())=={k:cp[k]for k in('bytes','sha256')}
    current=json.loads(path.read_bytes());assert current['modules']==qualification['final_frontend_modules']and len(current['modules'])==12
    for filename,want in current['modules'].items():assert pin(original(current['bindings']+'/'+filename).read_bytes())==want
    runs={r['name']:r for r in spec['runs']};control_specs={r['name']:r for r in spec['controls']}
    final_sources=[runs[name]['profile']for name in qualification['final_history_profiles']]
    final_sources.append(control_specs['mode-final-joint-controls']['profile']);final_sources.extend(qualification['regression_current_profiles'])
    for source in final_sources:
        profile=json.loads(original(source).read_bytes());mods=profile['modules']
        if isinstance(mods,list):mods={r['name']:{k:r[k]for k in('bytes','sha256')}for r in mods}
        assert mods==current['modules']
        bound=profile['products']if'products'in profile else{k:profile[k]for k in('image','runtime','build')}
        for key,value in bound.items():assert {k:value[k]for k in('bytes','sha256')}==qualification['final_products'][key]
    final_rows=[actual[name]for name in qualification['final_history_profiles']]
    assert (sum(r['cases']for r in final_rows),sum(r['sessions']for r in final_rows),sum(r['frames']for r in final_rows))==(1359,1359,157945)
    final_control=controls['mode-final-joint-controls']
    assert sum(r['cases']for r in final_rows)+regression['cases']+final_control['checks']==1841
    assert sum(r['sessions']for r in final_rows)+regression['sessions']+final_control['sessions']==1834
    assert sum(r['frames']for r in final_rows)+regression['frames']+final_control['frames']==212479
    assert before=={s:{'physical':identity(Path(s)),**pin(Path(s).read_bytes())}for s in before}
    for row in json.loads((out/'restore/new-identities.json').read_bytes()):
        p=restored/row['path'];s=p.lstat();current={k:str(getattr(s,k))for k in row['restored']}
        assert current==row['restored']and pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
    save(out/'packet-inputs-before-after.json',{'files':before,'all_nine_physical_fields_and_complete_bytes_unchanged':True})
    result={
      'schema':'heptatorch.activation-mode.complete-public-entry.v1','status':'PASS_COMPLETE_SAVED_RECORD_RECHECK_ACTIVATION_AND_SESSION_MODE',
      'all_scientific_logical_files_fully_restored_and_rechecked':True,
      'historical_saved_numeric_runs':16,'historical_saved_numeric_cases':2800,'historical_saved_numeric_sessions':2800,'historical_saved_numeric_frames':261872,
      'historical_control_checks':22,'historical_control_sessions':6,'historical_control_frames':244,
      'historical_original_comparison_failures_exactly_preserved':True,'valid_softsign_history_passed':[4,186,188,188],'tanhshrink_history_passed':[4,84,186,188],
      'invalid_softsign_introspection_history':{'observed_passed':98,'cases':188,'accepted_as_final_functional_coverage':False},
      'all_executed_saved_numeric_cases':3271,'all_executed_saved_checks':3293,'all_executed_saved_sessions':3278,'all_executed_saved_frames':316528,
      'final_combined':{'checks':1841,'numeric_or_regression_cases':1830,'native_controls':11,'sessions':1834,'frames':212479},
      'final_same_current12':{'checks':1678,'numeric_or_regression_cases':1667,'native_controls':11,'sessions':1671,'frames':196947},
      'final_current12_populations':{'softsign_F32':188,'tanhshrink_F32':188,'L1_F32':410,'weighted_F32_MSE':173,'strict_weighted_F64_MSE':173,'unweighted_F64_MSE_original_policy':93,'current12_regressions':308,'layout_diagnostic':9,'session_modes':125,'native_protocol_controls':11},
      'separate_frozen11_population':{'cases':163,'sessions':163,'frames':15532},
      'final_current_frontend_and_image_bound_for_each_named_population':True,
      'standalone_mode_image':qualification['products']['M']['image'],'final_joint_image':qualification['products']['J']['image'],
      'product_input_closures':{'M':232,'J':225},'complete_products_per_image':66,'units_per_image':31,'cold_processes_per_image':32,'cold_inputs_per_image':37,'limits_unchanged':14,
      'new_copy_physical_identities_separate_from_historical_metadata':True,
      'historical_outer39_frame_failure_preserved':True,'two_actual_mode_setter_frames_verified':True,
      'old_RNG18_custody_gap_recovered':False,'new_native_execution':False,'new_Torch_execution':False,'new_compiler_linker_execution':False,
      'new_native_Torch_compiler_execution':False,'saved_record_recheck_is_not_new_native_capture':True,
      'full_PyTorch_rewrite_complete':False,'all17_full_contract_gates_remain_open':True,'source33_original35_default_promoted':False,'private_operator_SDK_excluded':True}
    result.update({'scientific_files':restore['files'],'scientific_bytes':restore['bytes'],'published_entry_records':json.loads((out/'entry-records/report.json').read_bytes()),'packet_files_verified':len(before),'saved_record_python_worker_processes':54,'terminals':terminals,'seconds':time.monotonic()-started})
    save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
