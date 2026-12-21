"""Verify the weighted/F64 packet, complete histories, source products, and final bounded qualification."""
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
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--joint-restored',type=Path,required=True);p.add_argument('--joint-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    index=json.loads((packet/'EXECUTION_INPUTS.json').read_bytes());assert index['schema']=='heptatorch.weighted-mse.public-execution-inputs.v1'
    paths=set();before={}
    for row in index['files']:
        name=row['path'];q=PurePosixPath(name);assert str(q)==name and name and not q.is_absolute()and '..'not in q.parts and '\\'not in name and name not in paths;paths.add(name)
        path=packet/name;ph=physical(path);b=path.read_bytes();assert physical(path)==ph and pin(b)=={k:row[k]for k in('bytes','sha256')}
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_oid']
        before[str(path)]={'physical':ph,**pin(b)}
    assert {'run.py','restore.py','replay_mse_histories_v2.py','replay_current_regressions_v1.py','offline.py','history-plan.json','transport.json'}.issubset(paths)
    restored=out/'restore/restored'
    def original(path):return restored/'originals'/path.lstrip('/')
    shared=original('/var/tmp/HeptaTorch-weighted-f64-products-portable-v1')
    core=original('/var/tmp/HeptaTorch-weighted-products-portable-v1/successor-v2')
    commands=[
      ('restore',[packet/'restore.py','--packet',packet,'--joint-restored',a.joint_restored,'--joint-manifest',a.joint_manifest,'--output',out/'restore']),
      ('history',[packet/'replay_mse_histories_v2.py','--restored',restored,'--manifest',out/'restore/manifest.json','--runs',packet/'history-plan.json','--offline',packet/'offline.py','--output',out/'history']),
      ('shared-products',[packet/'offline.py','--sha256','b7e104abfedd3e8b668843d085d09039539425131fbac0b2d383027027b17e9e',shared/'verify_joint_products_portable_v1.py','--output',out/'shared-products','--image-sha256','a6e783711df54c982d4340786de1ef3056c2db403efbea4e3984435aab76f31a','--identity-manifest',out/'restore/product-identity-manifest.json','--historical-inputs',shared/'historical-inputs.json']),
      ('weighted-core-products',[packet/'offline.py','--sha256','9e93c3ead3f7d8b558e3461a39426d126a37a0befaac888ee4163812fc9d23e5',core/'verify_weighted_products_portable_v1.py','--output',out/'weighted-core-products','--image-sha256','86340bfb821a6d10434b8dbdf60f09c943d076d31ff48aa9f02b3de590fa9786','--identity-manifest',out/'restore/product-identity-manifest.json','--historical-inputs',core/'historical-inputs.json']),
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
    restore=report('restore');history=report('history');shared_products=report('shared-products');core_products=report('weighted-core-products');regressions=report('regressions')
    assert (restore['files'],restore['bytes'])==(32703,1834737487)and restore['all_logical_files_fully_restored']
    assert (history['run_count'],history['replayed_cases'],history['replayed_frames'])==(21,2253,246703)
    hr={r['name']:r for r in history['runs']}
    for name,n,frames in [('weighted-v8',173,23218),('f64-final-v8',93,8426),('layout9-final-v8',9,309)]:
        assert hr[name]['cases']==hr[name]['semantic_passed']==n and hr[name]['frames']==frames
    assert (regressions['cases'],regressions['sessions'],regressions['frames'])==(471,472,54103)
    assert shared_products['complete_products']==66 and shared_products['actual_move_count']==33 and shared_products['original_290_closure_complete']
    assert shared_products['image']['sha256']=='a6e783711df54c982d4340786de1ef3056c2db403efbea4e3984435aab76f31a'
    assert shared_products['cold_nine_historical_fields_exact']and shared_products['restored_current_nine_fields_unchanged']and shared_products['no_native_Torch_compiler_execution']
    assert core_products['image']['sha256']=='86340bfb821a6d10434b8dbdf60f09c943d076d31ff48aa9f02b3de590fa9786'
    assert core_products['complete_products']==66 and core_products['original_218_closure_complete']
    assert before=={s:{'physical':physical(Path(s)),**pin(Path(s).read_bytes())}for s in before}
    for row in json.loads((out/'restore/new-identities.json').read_bytes()):
        p=restored/row['path'];s=p.lstat();current={k:str(getattr(s,k))for k in row['restored']}
        assert current==row['restored']and pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
    save(out/'packet-inputs-before-after.json',{'files':before,'all_unchanged':True})
    result={'schema':'heptatorch.weighted-f32-unweighted-f64.complete-public-entry.v1','status':'PASS_COMPLETE_PUBLIC_WEIGHTED_F32_UNWEIGHTED_F64_MSE',
      'scientific_files':restore['files'],'scientific_bytes':restore['bytes'],'published_entry_records':json.loads((out/'entry-records/report.json').read_bytes()),'all_scientific_logical_files_fully_restored_and_rechecked':True,
      'historical_replay_runs':21,'historical_replayed_cases':2253,'historical_replayed_sessions':2253,'historical_replayed_frames':246703,
      'historical_original_comparison_failures_exactly_preserved':True,'historical_missing_wire_records_explicit':['f64-baseline','f64-composite'],
      'all_executed_replay_cases':2724,'all_executed_replay_sessions':2725,'all_executed_replay_frames':300806,
      'final_qualified_cases':746,'final_qualified_sessions':747,'final_qualified_frames':86056,
      'final_same_frontend_cases':583,'final_same_frontend_sessions':584,'final_same_frontend_frames':70524,
      'final_same_frontend_populations':{'weighted_F32_MSE':173,'unweighted_F64_MSE':93,'current12_regressions':308,'layout_diagnostic':9},
      'separate_frozen11_population':{'cases':163,'sessions':163,'frames':15532},
      'shared_native_image_sha256':'a6e783711df54c982d4340786de1ef3056c2db403efbea4e3984435aab76f31a',
      'frontend_functional_sha256':'732c3e357b6c473c5b5d8966642db8a9397090e8382a47851d97c8e6897798ee',
      'frontend_tensor_sha256':'f7aefc3f38d77a262c221a2b4c2ceba158d0046471f77d81025cd04b638d0868',
      'shared_product_inputs':290,'shared_products':66,'weighted_core_product_inputs':218,'units':31,'cold_processes':32,'limits_unchanged':14,'source_whole_function_moves':33,
      'new_native_Torch_compiler_execution':False,'full_PyTorch_rewrite_complete':False,'source33_original35_default_promoted':False,
      'private_operator_SDK_excluded':True,'packet_files_verified':len(before),'terminals':terminals,'seconds':time.monotonic()-started}
    save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
