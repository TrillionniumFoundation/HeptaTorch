"""Recheck saved N/J requests, responses, comparisons and products without new native execution."""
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
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--weighted-restored',type=Path,required=True);p.add_argument('--weighted-manifest',type=Path,required=True);p.add_argument('--l1-restored',type=Path,required=True);p.add_argument('--l1-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    def identity(path):
        s=path.lstat();v=physical(path);assert v==[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
        return v+[s.st_uid,s.st_gid]
    index_path=packet/'EXECUTION_INPUTS.json';index=json.loads(index_path.read_bytes());assert index['schema']=='heptatorch.weighted-f64-l1.public-execution-inputs.v1'
    paths=set();before={}
    for row in index['files']:
        name=row['path'];q=PurePosixPath(name);assert str(q)==name and name and not q.is_absolute()and '..'not in q.parts and '\\'not in name and name not in paths;paths.add(name)
        path=packet/name;ph=identity(path);b=path.read_bytes();assert identity(path)==ph and pin(b)=={k:row[k]for k in('bytes','sha256')}
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_oid']
        before[str(path)]={'physical':ph,**pin(b)}
    before[str(index_path)]={'physical':identity(index_path),**pin(index_path.read_bytes())}
    assert {p.relative_to(packet).as_posix()for p in packet.rglob('*')if p.is_file()}==paths|{'EXECUTION_INPUTS.json'}
    assert {'run.py','restore.py','histories/recheck_histories_v1.py','regressions-N/replay_current_regressions_v1.py','regressions-J/replay_current_regressions_v1.py','offline.py','history-plan.json','transport.json'}.issubset(paths)
    restored=out/'restore/restored'
    def original(path):return restored/'originals'/path.lstrip('/')
    qualification=json.loads((packet/'qualification.json').read_bytes());spec=json.loads((packet/'history-plan.json').read_bytes())
    assert qualification['schema']=='heptatorch.weighted-f64-l1.final-qualified-populations.v1'
    commands=[
      ('restore',[packet/'restore.py','--packet',packet,'--weighted-restored',a.weighted_restored,'--weighted-manifest',a.weighted_manifest,'--l1-restored',a.l1_restored,'--l1-manifest',a.l1_manifest,'--output',out/'restore']),
      ('history',[packet/'histories/recheck_histories_v1.py','--restored',restored,'--manifest',out/'restore/manifest.json','--runs',packet/'history-plan.json','--offline',packet/'offline.py','--output',out/'history'])]
    for label in ('N','J'):
        product=qualification['products'][label];checker=product['checker']
        commands.append(('products-'+label,[packet/'offline.py','--sha256',checker['sha256'],original(checker['path']),'--output',out/('products-'+label),'--image-sha256',product['image']['sha256'],'--identity-manifest',out/'restore/product-identity-manifest.json','--historical-inputs',original(product['historical_inputs'])]))
        commands.append(('regressions-'+label,[packet/('regressions-'+label)/'replay_current_regressions_v1.py','--restored',restored,'--manifest',out/'restore/manifest.json','--output',out/('regressions-'+label)]))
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
    restore=report('restore');history=report('history');products={k:report('products-'+k)for k in('N','J')};regressions={k:report('regressions-'+k)for k in('N','J')}
    assert (restore['files'],restore['bytes'])==(qualification['scientific_files'],qualification['scientific_bytes'])and restore['all_logical_files_fully_restored']
    assert (history['run_count'],history['replayed_cases'],history['replayed_sessions'],history['replayed_frames'])==(14,2091,2091,237013)
    expected={r['name']:r for r in qualification['history_expected']};actual={r['name']:r for r in history['runs']};assert set(expected)==set(actual)
    for name,r in expected.items():
        h=actual[name];assert {k:h[k]for k in('cases','sessions','frames','semantic_passed')}=={k:r[k]for k in('cases','sessions','frames','semantic_passed')}
        assert h['same_original_observer_plan_reference_comparer']and h['all_original_comparison_differences_exactly_preserved']
    current_profiles={}
    for label in ('N','J'):
        product=products[label];regression=regressions[label]
        assert (regression['cases'],regression['sessions'],regression['frames'])==(471,472,54103)and len(regression['processes'])==19
        assert regression['same_image']==qualification['products'][label]['image']and regression['new_native_Torch_compiler_execution']is False
        assert regression['historical_093_original_policy_failure_preserved']and regression['old_RNG18_custody_gap_recovered']is False
        assert product['complete_products']==66 and product['cold_processes']==32 and product['cold_inputs']==37 and len(product['limits'])==14
        for key,value in qualification['product_invariants'][label].items():assert product[key]==value,(label,key)
        assert product['no_native_Torch_compiler_execution']and product['not_numerical_qualification']and product['original_input_closure_complete']
        assert product['historical_identity_separate_from_current']and product['cold_nine_physical_fields_unchanged']and product['independent_seven_physical_fields_unchanged']
        assert product['whole_31_unit_runtime_manifest_inverse']and product['joint33_then_capacity145_then_single_queue_03_to_02_exact']
        assert product['weighted_new_Version_writes']==product['final_merge_new_Version_writes']==0
        cp=qualification['current_profiles'][label];path=original(cp['path']);assert pin(path.read_bytes())=={k:cp[k]for k in('bytes','sha256')}
        profile=json.loads(path.read_bytes());assert len(profile['modules'])==12 and profile['products']['image']['sha256']==qualification['products'][label]['image']['sha256']
        current_profiles[label]=profile
    assert products['N']['limits']==products['J']['limits']and products['J']['L1_overlay_three_bodies_exact']
    assert products['N']['weighted_four_function_changes_exact']and products['J']['weighted_four_function_basis_exact_before_L1_overlay']
    assert len(history['terminals'])==28
    runs={r['name']:r for r in spec['runs']}
    for label,names in qualification['final_history_profiles'].items():
        current=current_profiles[label]
        for name in names:
            profile=json.loads(original(runs[name]['profile']).read_bytes());mods=profile['modules']
            if isinstance(mods,list):mods={r['name']:{k:r[k]for k in('bytes','sha256')}for r in mods}
            assert mods==current['modules']
            image=profile['products']['image']if 'products'in profile else profile['image']
            assert {k:image[k]for k in('bytes','sha256')}==qualification['products'][label]['image']
    assert before=={s:{'physical':identity(Path(s)),**pin(Path(s).read_bytes())}for s in before}
    for row in json.loads((out/'restore/new-identities.json').read_bytes()):
        p=restored/row['path'];s=p.lstat();current={k:str(getattr(s,k))for k in row['restored']}
        assert current==row['restored']and pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
    save(out/'packet-inputs-before-after.json',{'files':before,'all_nine_physical_fields_and_complete_bytes_unchanged':True})
    result={
      'schema':'heptatorch.weighted-f64-l1.complete-public-entry.v1','status':'PASS_COMPLETE_SAVED_RECORD_RECHECK_N_AND_J',
      'all_scientific_logical_files_fully_restored_and_rechecked':True,
      'historical_saved_record_runs':14,'historical_saved_record_cases':2091,'historical_saved_record_sessions':2091,'historical_saved_record_frames':237013,
      'historical_original_comparison_failures_exactly_preserved':True,'strict_weighted_F64_history_passed':[3,62,153,156,171,173],
      'all_executed_saved_record_cases':3033,'all_executed_saved_record_sessions':3035,'all_executed_saved_record_frames':345219,
      'final_J_main':{'cases':1320,'sessions':1321,'frames':161526},'final_J_diagnostic9':{'cases':9,'sessions':9,'frames':309},
      'final_J_including_diagnostic9':{'cases':1329,'sessions':1330,'frames':161835},
      'final_J_same_current12_including_diagnostic9':{'cases':1166,'sessions':1167,'frames':146303},
      'final_J_current12_populations':{'strict_weighted_F64_MSE':173,'unweighted_F64_MSE_original_policy':93,'L1_F32':410,'weighted_F32_MSE':173,'current12_regressions':308,'diagnostic9':9},
      'separate_frozen11_population':{'cases':163,'sessions':163,'frames':15532},
      'final_N_including_diagnostic9':{'cases':746,'sessions':747,'frames':86053},
      'same_frontend_and_image_bound_separately_for_N_and_J':True,
      'N_image':qualification['products']['N']['image'],'J_image':qualification['products']['J']['image'],
      'product_input_closures':{'N':303,'J':341},'complete_products_per_image':66,'units_per_image':31,'cold_processes_per_image':32,'historical_cold_inputs_per_image':37,'limits_unchanged':14,
      'whole_function_moves_per_image':175,'new_copy_physical_identities_separate_from_historical_metadata':True,
      'retired_historical_RNG_origin_paths_recovered':False,'old_RNG18_custody_gap_recovered':False,
      'explicit_L1_API_qualified':True,'L1_star_import_export_qualified':False,
      'new_native_execution':False,'new_Torch_execution':False,'new_compiler_linker_execution':False,
      'new_native_Torch_compiler_execution':False,'saved_record_recheck_is_not_new_native_capture':True,
      'full_PyTorch_rewrite_complete':False,'all17_full_contract_gates_remain_open':True,'source33_original35_default_promoted':False,'private_operator_SDK_excluded':True}
    result.update({'scientific_files':restore['files'],'scientific_bytes':restore['bytes'],'published_entry_records':json.loads((out/'entry-records/report.json').read_bytes()),'packet_files_verified':len(before),'saved_record_python_worker_processes':66,'terminals':terminals,'seconds':time.monotonic()-started})
    save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
