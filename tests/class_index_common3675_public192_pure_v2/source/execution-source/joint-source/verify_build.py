#!/usr/bin/env python3
"""Validate every original cold input and both complete spatial arithmetic controller inverses."""
import ast,hashlib,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary single-link full source')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable source');return b
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(before,after,r):
    need(r['original']==pin(before) and r['derived']==pin(after),'complete original and derived files')
    s=before.decode()
    for e in r['changes']:
        need(e['count']==1 and s.count(e['before'])==1,'unique entire-file forward edit');s=s.replace(e['before'],e['after'],1)
    need(s.encode()==after,'all derived bytes')
    for e in reversed(r['changes']):
        need(s.count(e['after'])==1,'unique entire-file inverse edit');s=s.replace(e['after'],e['before'],1)
    need(s.encode()==before,'all original bytes recovered')
def assignment(raw,name):
    return [ast.dump(x.value,include_attributes=False) for x in ast.parse(raw).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in x.targets)]
def main():
    manifest=json.loads(read(HERE/'native-source-manifest.json'))
    actual={p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
    need(actual==set(manifest['files'])|{'native-source-manifest.json'},'entire frozen spatial cold membership')
    for n,w in manifest['files'].items():
        raw=read(HERE/n);need(pin(raw)==w,'whole current input '+n)
        if n.endswith('.py'):ast.parse(raw,filename=n)
    basis=HERE/'basis-nd3613'
    parent=load(basis/'verify_build.py','spatial_complete_original_cold_verifier')
    parent_report=parent.main()
    rules=json.loads(read(HERE/'logmath-build-inverses.json'))
    need([x['target'] for x in rules['files']]==['build.py','resource_build.py'],'two explicitly derived original controllers')
    rejected=[]
    for r in rules['files']:
        before=read(HERE/r['basis']);after=read(HERE/r['target']);inverse(before,after,r)
        for label,damaged in [('trailing-byte',after+b'\n'),('first-byte',b'!'+after[1:])]:
            try:inverse(before,damaged,r)
            except ValueError:rejected.append(r['target']+':'+label)
            else:raise ValueError('corrupt complete controller accepted')
        for name in ('BAD','SUPERVISOR'):
            need(assignment(before,name)==assignment(after,name),'whole original '+name)
    for name in ('LIMITS','RESOURCE'):
        need(assignment(read(basis/'resource_build.py'),name)==assignment(read(HERE/'resource_build.py'),name),'entire original resource profile '+name)
    need(assignment(read(basis/'build.py'),'PARENT')==assignment(read(HERE/'build.py'),'PARENT'),'actual original composition parent')
    for n in ('native-basis-resource.py','native-builder-lock.json'):
        need(read(HERE/n)==read(basis/n),'whole unchanged original resource or builder '+n)
    C=load(HERE/'compose.py','spatial_complete_current_source')
    need({n:pin(b) for n,b in C.source_inputs().items()}==manifest['source_producer_files'],'all twenty-two actual spatial arithmetic producer inputs')
    old=json.loads(read(basis/'native-source-manifest.json'))
    need(manifest['original_spatial_source_producer_files']==old['source_producer_files'] and
         manifest['nan_parent_source_producer_files']==old['nan_parent_source_producer_files'] and
         manifest['original_composer_files']==old['original_composer_files'] and
         manifest['complete_math_function_inverses']==old['complete_math_function_inverses'] and
         manifest['composition_parents']==old['composition_parents'] and
         manifest['previous_combined_source']==old['previous_combined_source'] and
         manifest['nan_parent_source_proof']==old['nan_parent_source_proof'] and
         manifest['original_spatial_source_proof']==pin(read(HERE/'parent3613-source-admission.json')) and
         manifest['original_spatial_source']==old['source'] and
         manifest['functions']==3618 and manifest['source']=={'bytes': 11678901, 'sha256': 'a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b'},
         'entire preceding source producers and independently frozen original spatial proof')
    own_inverse=json.loads(read(HERE/'verifier-inverse.json'))
    inverse(read(basis/'verify_build.py'),read(HERE/'verify_build.py'),own_inverse)
    report=dict(status='PASS_COMPLETE_SPATIAL_LOGMATH_COLD_SOURCE_AND_ALL_ORIGINAL_INVERSES',
        files=len(actual),parent_verifier=parent_report,complete_controller_inverses=2,
        corruptions_rejected=rejected,whole_original_resource_unchanged=True,
        all_original_limits_preserved=True,native_executed=False)
    print(json.dumps(report,sort_keys=True));return report
if __name__=='__main__':main()
