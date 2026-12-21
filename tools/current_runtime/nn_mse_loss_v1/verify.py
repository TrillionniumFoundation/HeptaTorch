#!/usr/bin/env python3
"""One portable restore, source/cold inspection, and complete frozen wire replay."""
import argparse,hashlib,importlib.util,json,os,subprocess,sys,time
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write(path,v):
    with path.open('xb')as f:b=(json.dumps(v,sort_keys=True,indent=2)+'\n').encode();assert f.write(b)==len(b)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--loadstate-package',type=Path,required=True);p.add_argument('--loadstate-objects',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--compare-originals',action='store_true');a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);started=time.monotonic();snapshots=[]
    spec=importlib.util.spec_from_file_location('mse_public_restore',packet/'restore.py');R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
    index=json.loads((packet/'files.json').read_bytes())
    for row in index['files']:
        path=R.checked_path(packet,row['path']);got=R.digest(path);assert (got['bytes'],got['sha256'],got['mode'])==(row['bytes'],row['sha256'],0o644),row['path']
        raw=path.read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_oid'];snapshots.append({'source':str(path),'physical':got['physical']})
    restoration=R.restore(packet,a.loadstate_package,a.loadstate_objects,out/'restore',a.compare_originals)
    argv=[sys.executable,'-I','-S','-B',str(packet/'replay.py'),'--restored',str(out/'restore/restored'),'--manifest',str(out/'restore/manifest.json'),'--output',str(out/'replay')]
    write(out/'replay-request.json',{'argv':argv,'stdin_bytes':0,'timeout_seconds':180,'native_Torch_compiler_allowed':False});t=time.monotonic()
    r=subprocess.run(argv,cwd=out,input=b'',stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180,check=False)
    (out/'stdout.bin').write_bytes(r.stdout);(out/'stderr.bin').write_bytes(r.stderr)
    terminal={'exit_code':r.returncode,'seconds':time.monotonic()-t,'stdout':pin(r.stdout),'stderr':pin(r.stderr),'stdout_EOF':True,'stderr_EOF':True,'process_stopped':True,'timed_out':False}
    write(out/'terminal.json',terminal);assert r.returncode==0,(r.returncode,r.stderr.decode(errors='replace'));assert not r.stderr
    replay=json.loads((out/'replay/report.json').read_bytes());R.verify_snapshots(snapshots)
    report={'schema':'heptatorch.nn-mse-loss.public-entry.v1','status':'PASS_COMPLETE_PORTABLE_MSE_PACKET','restore':restoration,'replay':replay,'all_public_inputs_unchanged':True,'new_native_execution':False,'new_Torch_execution':False,'compiler_or_linker_executed':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'seconds':time.monotonic()-started}
    write(out/'report.json',report)
    print(json.dumps({'status':report['status'],'files':restoration['files'],'cases':replay['total_cases'],'sessions':replay['total_sessions'],'frames':replay['total_frames'],'seconds':report['seconds']},sort_keys=True))
if __name__=='__main__':main()
