"""Verify complete L1 F32 histories, native products, and the fixed same-image regressions."""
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
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--weighted-restored',type=Path,required=True);p.add_argument('--weighted-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    index=json.loads((packet/'EXECUTION_INPUTS.json').read_bytes());assert index['schema']=='heptatorch.l1-f32.public-execution-inputs.v1'
    paths=set();before={}
    for row in index['files']:
        name=row['path'];q=PurePosixPath(name);assert str(q)==name and name and not q.is_absolute()and '..'not in q.parts and '\\'not in name and name not in paths;paths.add(name)
        path=packet/name;ph=physical(path);b=path.read_bytes();assert physical(path)==ph and pin(b)=={k:row[k]for k in('bytes','sha256')}
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_oid']
        before[str(path)]={'physical':ph,**pin(b)}
    assert {'run.py','restore.py','replay_mse_histories_v2.py','replay_current_regressions_v1.py','offline.py','history-plan.json','transport.json'}.issubset(paths)
    restored=out/'restore/restored'
    def original(path):return restored/'originals'/path.lstrip('/')
    qualification=json.loads((packet/'qualification.json').read_bytes())
    assert qualification['schema']=='heptatorch.l1-f32.final-qualified-populations.v1'
    checker=qualification['product_checker'];product_reader=original(checker['path'])
    assert qualification['final_image_sha256']=='482da50ac3ef3e6f6be299c9069541edbc5e9678faf31bafdeecf7da40eab7db'
    commands=[
      ('restore',[packet/'restore.py','--packet',packet,'--weighted-restored',a.weighted_restored,'--weighted-manifest',a.weighted_manifest,'--output',out/'restore']),
      ('history',[packet/'replay_mse_histories_v2.py','--restored',restored,'--manifest',out/'restore/manifest.json','--runs',packet/'history-plan.json','--offline',packet/'offline.py','--output',out/'history']),
      ('products',[packet/'offline.py','--sha256',checker['sha256'],product_reader,'--output',out/'products','--image-sha256',qualification['final_image_sha256'],'--identity-manifest',out/'restore/product-identity-manifest.json','--historical-inputs',original(qualification['product_historical_inputs'])]),
      ('regressions',[packet/'replay_current_regressions_v1.py','--restored',restored,'--manifest',out/'restore/manifest.json','--output',out/'regressions']),
      ('entry-records',[packet/'verify_entry_records.py','--packet',packet,'--core-output',out,'--output',out/'entry-records'])]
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
    restore=report('restore');history=report('history');products=report('products');regressions=report('regressions')
    assert (restore['files'],restore['bytes'])==(qualification['scientific_files'],qualification['scientific_bytes'])and restore['all_logical_files_fully_restored']
    assert (history['run_count'],history['replayed_cases'],history['replayed_sessions'],history['replayed_frames'])==(5,1496,1496,150821)
    hr={r['name']:r for r in history['runs']}
    for name,n,passed,frames in [('l1-baseline',410,0,16865),('l1-v1-composition',410,371,49751),('l1-v2-layout',410,410,52561),('weighted173-l1-image',173,173,23218),('f64-93-l1-image',93,93,8426)]:
        assert hr[name]['cases']==n and hr[name]['semantic_passed']==passed and hr[name]['frames']==frames
    assert (regressions['cases'],regressions['sessions'],regressions['frames'])==(471,472,54103)
    assert products['complete_products']==66 and products['cold_processes']==32 and len(products['limits'])==14
    assert products['core_bodies']==3845 and products['unchanged_bodies']==3842 and products['new_bodies']==0
    assert products['changed_bodies']==['opt_in_abs_f32','expm1_previous_incoming_describe','scalar_previous_incoming_mark_preserve_targets']
    assert products['external_calls']==32753 and products['baseline_external_calls']==32755 and products['headroom']==15
    assert products['unit_placement_unchanged']and products['whole_runtime_31_units_manifest_inverse']
    assert products['image']=={'bytes':14417920,'sha256':'482da50ac3ef3e6f6be299c9069541edbc5e9678faf31bafdeecf7da40eab7db'}
    assert products['source']=={'bytes':12499664,'sha256':'7f58ee5eb188f387997f253f14cee1e1d7767902024f624d32b16ad63fe1c9fa'}
    assert products['no_native_Torch_compiler_execution']and products['not_numerical_qualification']and products['original_229_closure_complete']
    assert products['historical_identity_separate_from_current']and products['child_37_current_equals_independent_history']is False
    cold=products['cold_input_populations']
    assert cold['controller_historical_physical9']==69 and cold['cold_child_historical_byte_inputs']==37
    assert cold['all_69_historical_physical9_exact']and cold['all_37_child_historical_bytes_sha256_exact']
    assert len(cold['intersection'])==32 and len(cold['child_only'])==5 and cold['child_only_historical_physical9_recorded']is False
    assert before=={s:{'physical':physical(Path(s)),**pin(Path(s).read_bytes())}for s in before}
    for row in json.loads((out/'restore/new-identities.json').read_bytes()):
        p=restored/row['path'];s=p.lstat();current={k:str(getattr(s,k))for k in row['restored']}
        assert current==row['restored']and pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
    save(out/'packet-inputs-before-after.json',{'files':before,'all_unchanged':True})
    result=json.loads("{\"schema\":\"heptatorch.l1-f32.complete-public-entry.v1\",\"status\":\"PASS_COMPLETE_PUBLIC_L1_F32_AND_SAME_IMAGE_REGRESSIONS\",\"all_scientific_logical_files_fully_restored_and_rechecked\":true,\"historical_replay_runs\":5,\"historical_replayed_cases\":1496,\"historical_replayed_sessions\":1496,\"historical_replayed_frames\":150821,\"historical_original_comparison_failures_exactly_preserved\":true,\"L1_history_passed\":[0,371,410],\"all_executed_replay_cases\":1967,\"all_executed_replay_sessions\":1968,\"all_executed_replay_frames\":204924,\"final_qualified_cases\":1147,\"final_qualified_sessions\":1148,\"final_qualified_frames\":138308,\"final_same_frontend_cases\":984,\"final_same_frontend_sessions\":985,\"final_same_frontend_frames\":122776,\"final_same_frontend_populations\":{\"L1_F32\":410,\"weighted_F32_MSE\":173,\"unweighted_F64_MSE\":93,\"current12_regressions\":308},\"separate_frozen11_population\":{\"cases\":163,\"sessions\":163,\"frames\":15532},\"shared_native_image_sha256\":\"482da50ac3ef3e6f6be299c9069541edbc5e9678faf31bafdeecf7da40eab7db\",\"frontend_functional_sha256\":\"54c2d0469539d22151316816fecf963f4c47178a645c314f41f24b8c6ac37dc3\",\"frontend_nn_sha256\":\"62bf9b16ba186a689c6c0874c327f54a2b57557b5be481c3181eb77685346ccb\",\"frontend_tensor_sha256\":\"f7aefc3f38d77a262c221a2b4c2ceba158d0046471f77d81025cd04b638d0868\",\"product_input_closure\":229,\"complete_products\":66,\"units\":31,\"cold_processes\":32,\"limits_unchanged\":14,\"changed_function_bodies\":3,\"unchanged_function_bodies\":3842,\"new_function_bodies\":0,\"unit_placement_unchanged\":true,\"cold_controller_historical_physical9\":69,\"cold_child_historical_byte_inputs\":37,\"cold_intersection\":32,\"cold_child_only_inputs\":5,\"cold_child_only_historical_physical9_recorded\":false,\"L1_explicit_API_qualified\":true,\"L1_star_import_export_qualified\":false,\"new_native_Torch_compiler_execution\":false,\"full_PyTorch_rewrite_complete\":false,\"all17_full_contract_gates_remain_open\":true,\"source33_original35_default_promoted\":false,\"private_operator_SDK_excluded\":true}")
    result.update({'scientific_files':restore['files'],'scientific_bytes':restore['bytes'],'published_entry_records':json.loads((out/'entry-records/report.json').read_bytes()),'packet_files_verified':len(before),'terminals':terminals,'seconds':time.monotonic()-started})
    save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
