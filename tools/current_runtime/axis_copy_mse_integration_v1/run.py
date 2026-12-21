"""Verify the public packet, restore scientific records, and replay the frozen joint result."""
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
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--mse-restored',type=Path,required=True);p.add_argument('--mse-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    index=json.loads((packet/'EXECUTION_INPUTS.json').read_bytes());assert index['schema']=='heptatorch.joint.public-execution-inputs.v1'
    paths=set();before={}
    for row in index['files']:
        name=row['path'];q=PurePosixPath(name);assert str(q)==name and name and not q.is_absolute()and '..'not in q.parts and '\\'not in name and name not in paths;paths.add(name)
        path=packet/name;ph=physical(path);b=path.read_bytes();assert physical(path)==ph and pin(b)=={k:row[k]for k in('bytes','sha256')}
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_oid']
        before[str(path)]={'physical':ph,**pin(b)}
    assert {'run.py','restore.py','replay_joint_v1.py','offline.py','transport.json'}.issubset(paths)
    commands=[('restore',[packet/'restore.py','--packet',packet,'--mse-restored',a.mse_restored,'--mse-manifest',a.mse_manifest,'--output',out/'restore']),
              ('replay',[packet/'replay_joint_v1.py','--restored',out/'restore/restored','--identity-manifest',out/'restore/product-identity-manifest.json','--manifest',out/'restore/manifest.json','--output',out/'replay']),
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
    restore=json.loads((out/'restore/report.json').read_bytes());replay=json.loads((out/'replay/report.json').read_bytes())
    assert restore['files']==4845 and restore['bytes']==239249786 and restore['private_files_or_mixed_containers_excluded']==6
    assert replay['cases']==471 and replay['sessions']==472 and replay['frames']==54103
    assert before=={s:{'physical':physical(Path(s)),**pin(Path(s).read_bytes())}for s in before}
    save(out/'packet-inputs-before-after.json',{'files':before,'all_unchanged':True})
    result={'status':'PASS_COMPLETE_PUBLIC_AXIS_COPY_MSE_INTEGRATION','scientific_files':restore['files'],'scientific_bytes':restore['bytes'],
      'published_entry_records':json.loads((out/'entry-records/report.json').read_bytes()),
      'cases':replay['cases'],'sessions':replay['sessions'],'frames':replay['frames'],'current12':replay['current12'],'frozen11':replay['frozen11'],
      'source_products':replay['source_products'],'historical_failures_and_gaps_preserved':True,'private_operator_SDK_excluded':True,
      'native_Torch_compiler_executed':False,'same_native_image_qualified_only_for_listed_finite_populations':True,
      'original35_source33_default_qualified':False,'packet_files_verified':len(before),'terminals':terminals,'seconds':time.monotonic()-started}
    save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
