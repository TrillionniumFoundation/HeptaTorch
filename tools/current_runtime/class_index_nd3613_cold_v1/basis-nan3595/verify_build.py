#!/usr/bin/env python3
"""Replay both original builder inverses and this complete source-admission insertion."""
import ast,hashlib,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary single-link full source')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable source');return b
def main():
    manifest=json.loads(read(HERE/'native-source-manifest.json'))
    actual={p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
    need(actual==set(manifest['files'])|{'native-source-manifest.json'},'entire frozen cold source membership')
    for n,w in manifest['files'].items():need(pin(read(HERE/n))==w,'whole current cold input '+n)
    basis=HERE/'basis-native3595';oldmanifest=json.loads(read(basis/'native-source-manifest.json'))
    for n,w in oldmanifest['files'].items():need(pin(read(basis/n))==w,'whole original cold input '+n)
    spec=importlib.util.spec_from_file_location('nan3595_original_build_verifier',basis/'verify_build.py')
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old);old.main()
    r=json.loads(read(HERE/'nan-build-inverse.json'));before=read(HERE/r['basis']);after=read(HERE/r['target'])
    need(r['original']==pin(before) and r['derived']==pin(after) and len(r['changes'])==2,'two complete controller changes')
    s=before.decode()
    for e in r['changes']:
        need(e['count']==1 and s.count(e['before'])==1,'whole forward cardinality');s=s.replace(e['before'],e['after'],1)
    need(s.encode()==after,'complete derived cold controller')
    for e in reversed(r['changes']):
        need(s.count(e['after'])==1,'whole inverse cardinality');s=s.replace(e['after'],e['before'],1)
    need(s.encode()==before,'every original builder byte recovered')
    for n in ('resource_build.py','native-basis-resource.py','native-builder-lock.json'):
        need(read(HERE/n)==read(basis/n),'whole original resource/tool component '+n)
    def assignments(raw,n):
        return [ast.dump(x.value,include_attributes=False) for x in ast.parse(raw).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id==n for t in x.targets)]
    for n in ('BAD','SUPERVISOR','PARENT'):need(assignments(before,n)==assignments(after,n),'whole original '+n)
    spec=importlib.util.spec_from_file_location('nan3595_current_source_inputs',HERE/'compose.py')
    C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
    need({n:pin(b) for n,b in C.source_inputs().items()}==manifest['source_producer_files'],'all seventeen current source producer inputs')
    report=dict(status='PASS_COMPLETE_ORIGINAL_AND_NAN3595_BUILD_INVERSES',files=len(actual),whole_original_resource_unchanged=True,all_original_limits_preserved=True,complete_builder_inverse=True,native_executed=False)
    print(json.dumps(report,sort_keys=True));return report
if __name__=='__main__':main()
