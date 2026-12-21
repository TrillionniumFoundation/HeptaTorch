#!/usr/bin/env python3
"""Run the complete frozen replay and restore its fully referenced prior receipt."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write(p,v):
    with p.open('xb')as f:b=(json.dumps(v,sort_keys=True,indent=2)+'\n').encode();assert f.write(b)==len(b)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--loadstate-package',type=Path,required=True);p.add_argument('--loadstate-objects',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--compare-originals',action='store_true');a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);started=time.monotonic();results=[]
    commands=[('core',[str(packet/'verify.py'),'--loadstate-package',str(a.loadstate_package),'--loadstate-objects',str(a.loadstate_objects),'--output',str(out/'core')]),('records',[str(packet/'records.py'),'restore','--package',str(packet),'--core',str(out/'core/restore'),'--output',str(out/'records')])]
    for name,args in commands:
        if a.compare_originals:args.append('--compare-originals')
        argv=[sys.executable,'-I','-S','-B',*args];control=out/(name+'-control');control.mkdir();write(control/'request.json',{'argv':argv,'stdin_bytes':0,'timeout_seconds':240,'new_native_Torch_compiler_allowed':False});t=time.monotonic()
        r=subprocess.run(argv,cwd=out,input=b'',stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=240,check=False)
        (control/'stdout.bin').write_bytes(r.stdout);(control/'stderr.bin').write_bytes(r.stderr)
        terminal={'exit_code':r.returncode,'stdout':pin(r.stdout),'stderr':pin(r.stderr),'stdout_EOF':True,'stderr_EOF':True,'process_stopped':True,'timed_out':False,'seconds':time.monotonic()-t};write(control/'terminal.json',terminal);results.append(terminal)
        assert r.returncode==0 and not r.stderr,(name,r.returncode,r.stderr.decode(errors='replace'))
    core=json.loads((out/'core/report.json').read_bytes());records=json.loads((out/'records/report.json').read_bytes());replay=core['replay']
    report={'status':'PASS_COMPLETE_MSE_PUBLIC_CAPSULE','core_files':core['restore']['files'],'prior_execution_files':records['files'],'cases':replay['total_cases'],'sessions':replay['total_sessions'],'frames':replay['total_frames'],'historical_failures_preserved':True,'old_missing_raw_gap_repaired':False,'new_native_Torch_compiler_execution':False,'original35_source33_default_qualified':False,'controls':results,'seconds':time.monotonic()-started}
    write(out/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
