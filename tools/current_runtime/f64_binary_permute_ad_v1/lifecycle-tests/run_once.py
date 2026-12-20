"""Run one declared native suite and persist complete inputs, streams and exit."""
from pathlib import Path
import argparse,hashlib,json,os,signal,subprocess,sys,time
def pin(p):
    b=Path(p).read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,d):
    with p.open('x') as f:json.dump(d,f,sort_keys=True,indent=2);f.write('\n')
def main():
    assert __debug__
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ['binary','runner','bindings','output']:p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--sha256',required=True);p.add_argument('--cases',type=int,required=True);p.add_argument('--identity',required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);control=a.output/'control';control.mkdir();actual=a.output/'actual'
    binary=a.binary.resolve();runner=a.runner.resolve();bindings=a.bindings.resolve();native=pin(binary);assert native['sha256']==a.sha256
    paths=sorted(set((bindings/'heptatorch').rglob('*.py'))|set(runner.parent.glob('*.py'))|{Path(__file__).resolve()})
    before={str(x):pin(x) for x in paths};sources=control/'complete-sources';sources.mkdir()
    for i,path in enumerate(paths):(sources/(str(i).zfill(3)+'-'+path.name)).write_bytes(path.read_bytes())
    save(control/'sources-before.json',before);save(control/'native-before.json',native)
    argv=[sys.executable,'-B',str(runner),'--binary',str(binary),'--sha256',a.sha256,'--bindings',str(bindings),'--output',str(actual)]
    save(control/'command.json',dict(argv=argv,outer_timeout_seconds=1200,source_identity=a.identity,expected_cases=a.cases))
    start=time.monotonic();timeout=False
    with (control/'stdout.txt').open('xb') as out,(control/'stderr.txt').open('xb') as err:
        child=subprocess.Popen(argv,stdout=out,stderr=err,start_new_session=True);save(control/'child.json',dict(pid=child.pid,argv=argv))
        try:code=child.wait(timeout=1200)
        except subprocess.TimeoutExpired:timeout=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
    after={str(x):pin(x)for x in paths};save(control/'sources-after.json',after)
    terminal=dict(exit_code=code,timed_out=timeout,seconds=time.monotonic()-start,stdout=pin(control/'stdout.txt'),stderr=pin(control/'stderr.txt'),native_before=native,native_after=pin(binary),all_sources_unchanged=before==after)
    save(control/'terminal.json',terminal);result=dict(status='FAIL',source_identity=a.identity,terminal=terminal,old_missing_originals_restored=False,old_qualification_transferred=False)
    if (actual/'report.json').is_file():
        report=json.loads((actual/'report.json').read_bytes());result.update(report=pin(actual/'report.json'),passed=report['passed'],total=report['total'],failed_cases=[r['name']for r in report['cases']if r['status']!='PASS'])
        if code==0 and not timeout and report['status']=='PASS' and report['passed']==report['total']==a.cases and before==after and pin(binary)==native:result['status']='PASS'
    else:result['report_missing']=True
    save(a.output/'receipt.json',result);print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if result['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
