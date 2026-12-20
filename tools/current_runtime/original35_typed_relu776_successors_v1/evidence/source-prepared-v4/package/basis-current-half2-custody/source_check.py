#!/usr/bin/env python3
"""Pure full-source and full-reader inverse gate for explicit Half2 physical restoration."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def replay(old,new,proof):
    need(pin(old)==proof['original']and pin(new)==proof['derived'],'whole original/current reader identities')
    a,b=old,new
    for e in proof['edits']:
        x,y=e['before'].encode(),e['after'].encode();need(a.count(x)==e['count']==1,'exact complete forward anchor');a=a.replace(x,y,1)
    for e in reversed(proof['edits']):
        x,y=e['before'].encode(),e['after'].encode();need(b.count(y)==e['count']==1,'exact complete reverse anchor');b=b.replace(y,x,1)
    need(a==new and b==old,'both entire reader directions')
    lines=lambda x:x.splitlines(keepends=True)
    def defs(raw):
        text=lines(raw)
        return {n.name:b''.join(text[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
    a,b=defs(old),defs(new);need(a.keys()==b.keys()and[k for k in a if a[k]!=b[k]]==['read_reference'],'only explicit path-binding function changes')
    start=b'    def blob(item):';end=b'    return dict(report=report'
    need(old[old.index(start):old.index(end)]==new[new.index(start):new.index(end)],'every original mathematical/case/owner predicate untouched')
    need(a['read_locator']==b['read_locator'],'entire original locator and original supervisor checks untouched')
    return dict(whole_forward_and_reverse=True,original=pin(old),derived=pin(new),edits=len(proof['edits']))
def verify():
    lock=json.loads((HERE/'source-lock.json').read_bytes());files={}
    wanted={r['path']for r in lock['files']}|{'source-lock.json'}
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}
    need(actual==wanted and not any(p.is_symlink()for p in HERE.rglob('*')),'whole closed source population')
    for r in lock['files']:
        p=HERE/r['path'];b=p.read_bytes()
        need(pin(b)=={k:r[k]for k in('bytes','sha256')}and stat.S_IMODE(p.stat().st_mode)==r['mode']==0o644,'all frozen source bytes/modes')
        files[r['path']]=b
        if p.suffix=='.py':ast.parse(b,filename=r['path'])
    proof=json.loads(files['reader-inverse.json']);inverse=replay(files['basis-reader.py'],files['reader.py'],proof)
    need(pin(files['basis-reader.py'])==dict(bytes=7998,sha256='7cc88bde51670e704c364fd08910471fc1dc4de96fb39380d97310b53dd2d0cb'),'fixed original Half2 reader')
    need(pin(files['basis-custody.py'])==dict(bytes=52536,sha256='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'),'entire unmodified original custody')
    need(pin(files['basis-process.py'])==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire unmodified original supervisor')
    refusals=[]
    for label,old,new,p in [
        ('old-byte',files['basis-reader.py']+b' ',files['reader.py'],proof),
        ('new-byte',files['basis-reader.py'],files['reader.py']+b' ',proof),
        ('case-denominator',files['basis-reader.py'],files['reader.py'].replace(b"len(CASES) == 2",b"len(CASES) == 1",1),proof),
        ('eleven',files['basis-reader.py'],files['reader.py'].replace(b"proof['original_eleven_checks_recomputed_from_raw_inputs'] is True",b"True",1),proof),
        ('source-mode',files['basis-reader.py'],files['reader.py'].replace(b"stat.S_IMODE(path.stat().st_mode)",b"0o644",1),proof),
    ]:
        try:replay(old,new,p)
        except ValueError:refusals.append(label)
        else:raise ValueError('negative control accepted '+label)
    return dict(schema='heptatorch.typedrelu776.half2.custody-source-gate.v1',status='PASS_COMPLETE_READER_INVERSE_AND_ORIGINAL_CUSTODY_SOURCE_ONLY',
        files=len(files)+1,whole_reader_inverse=inverse,negative_controls=refusals,original_cases=2,
        original_immutable_wheel_members=12567,original_eleven_predicates=11,all_original_math_and_lifetime_predicates_unchanged=True,
        native_executed=False,Torch_executed=False,mathematical_qualification_granted=False)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    audit=dict(process_attempts=0,Torch_import_attempts=0)
    def hook(event,args):
        if event in('subprocess.Popen','os.system','os.posix_spawn','os.exec','os.spawn'):
            audit['process_attempts']+=1;raise ValueError('source-only process rejection')
        if event=='import'and str(args[0]).split('.')[0]=='torch':
            audit['Torch_import_attempts']+=1;raise ValueError('source-only Torch rejection')
    sys.addaudithook(hook);r=verify();need(audit==dict(process_attempts=0,Torch_import_attempts=0),'pure source audit')
    r['audit']=audit;a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('xb')as f:f.write(enc(r))
    print(json.dumps({k:r[k]for k in('status','files','original_cases','negative_controls','audit')},sort_keys=True),flush=True)
if __name__=='__main__':main()
