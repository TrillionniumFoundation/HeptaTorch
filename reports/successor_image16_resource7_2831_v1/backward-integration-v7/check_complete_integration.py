#!/usr/bin/env python3
"""Actual whole-source checks; separately labelled synthetic outer-join controls."""
import ast
import copy
import difflib
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

ROOT=Path(__file__).resolve().parent
REPO=ROOT/'repository'
HERE=REPO/'tools/current_runtime/successor_image16_v1'
OUTPUT=ROOT/'final-source-controls-v2'
INPUTS={}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(path):
    path=Path(path);s=path.stat();raw=path.read_bytes();t=path.stat()
    assert path.resolve(strict=True)==path and not path.is_symlink() and stat.S_ISREG(s.st_mode)
    assert all(getattr(s,k)==getattr(t,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
    row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode))
    assert str(path) not in INPUTS or INPUTS[str(path)]==row
    INPUTS[str(path)]=row
    return raw
def load(path,name):
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(pin(path),str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
def reject(name,fn,rows):
    try:fn()
    except (ValueError,AssertionError,KeyError,FileNotFoundError,NotADirectoryError) as exc:
        rows.append(dict(name=name,rejected=True,error_type=type(exc).__name__,message=str(exc)))
    else:raise AssertionError('accepted negative: '+name)
def inverse(old,new):
    a,b=old.decode().splitlines(True),new.decode().splitlines(True);edits=[]
    for tag,i,j,k,l in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():
        if tag!='equal':edits.append(dict(before=''.join(a[i:j]),after=''.join(b[k:l]),before_lines=[i,j],after_lines=[k,l]))
    restored=list(b)
    for e in reversed(edits):restored[e['after_lines'][0]:e['after_lines'][1]]=e['before'].splitlines(True)
    assert ''.join(restored).encode()==old
    return dict(original_bytes=len(old),original_sha256=sha(old),actual_bytes=len(new),actual_sha256=sha(new),whole_inverse_exact=True,edits=edits)

def main():
    OUTPUT.mkdir(exist_ok=False);pin(Path(__file__).resolve())
    integration=load(HERE/'resource_backward_integration.py','actual_complete_backward_integration')
    core=load(HERE/'resource_audit_domain.py','complete_fixed_backward_functions')
    adapter=types.SimpleNamespace(repo=REPO,build=ROOT/'actual',bind=pin,
        hia=core.functions(pin(ROOT/'actual/runtime.hepta')))
    actual=integration.Integration(adapter)
    proof=actual.source['complete_source_proof']['complete_24_obligations']
    assert (proof['function_count'],proof['byte_identical_functions'],len(proof['changed_functions']))==(24,21,3)
    for name,row in proof['all_original_bodies'].items():actual.obligation(adapter.hia,name,row['original_pin'])
    assert len(actual.seen)==24
    source_record_raw=integration.encoded(actual.source)
    assert integration.same(actual.source,json.loads(source_record_raw))
    packed=gzip.compress(source_record_raw,compresslevel=6,mtime=0)
    assert gzip.decompress(packed)==source_record_raw
    save(OUTPUT/'complete-actual24-source-record.json.gz',packed)
    source_neg=[]
    reject('all24 source success cannot substitute absent native geometry',actual.finish,source_neg)
    name=actual.seen[0];row=proof['all_original_bodies'][name]
    reject('duplicate original obligation',lambda:actual.obligation(adapter.hia,name,row['original_pin']),source_neg)
    saved=actual.seen;actual.seen=[]
    reject('wrong original body pin',lambda:actual.obligation(adapter.hia,name,'0'*64),source_neg)
    modified=dict(adapter.hia);modified[name]+=b'\n'
    reject('changed whole actual function',lambda:actual.obligation(modified,name,row['original_pin']),source_neg)
    actual.seen=saved
    linked=ROOT/'actual-source-link.hepta';linked.symlink_to(ROOT/'actual/runtime.hepta')
    reject('source symlink cannot erase physical path',lambda:integration.source_record(REPO,linked,pin),source_neg)
    linked.unlink()

    rewrite=load(ROOT/'frozen-rewrite.py','complete_frozen_original_rewrite')
    sources=load(HERE/'resource_backward_sources.py','complete_actual_backward_source_deriver')
    mappings={sources.ADAPTER:'adapter.py',sources.QUALIFIER:'qualify.py',sources.COORDINATOR:'qualify_current_runtime.py'}
    derived={rel:pin(ROOT/'source-v6'/name) for rel,name in mappings.items()}
    original=dict(derived);records=dict(files={rel:dict(derived_sha256=sha(raw),stages=[]) for rel,raw in derived.items()})
    source_inverses=sources.apply(derived,records,rewrite)
    for rel,raw in derived.items():
        stage=records['files'][rel]['stages'][-1];restored=raw
        for change in reversed(stage['replacements']):
            after,before=change['after'].encode(),change['before'].encode();assert restored.count(after)==1
            restored=restored.replace(after,before,1)
        assert restored==original[rel];compile(raw,rel,'exec',dont_inherit=True)
        save(OUTPUT/'derived'/rel,raw)
    save(OUTPUT/'complete-three-consumer-source-inverses.json',enc(source_inverses))
    fixture=pin(REPO/integration.BACKWARD/'driver.py')
    before=b"            guard(sha(functions[name])==pin,'exact-HIA-allocation-function',name=name)\n"
    after=b'            resource7_backward_obligation(functions,name,pin)\n'
    assert fixture.count(before)==1 and after not in fixture
    changed=fixture.replace(before,after,1);assert changed.replace(after,before,1)==fixture
    defs0,defs1=rewrite.definitions(fixture),rewrite.definitions(changed)
    assert defs0.keys()==defs1.keys() and {n for n in defs0 if defs0[n]!=defs1[n]}=={'main'}
    assert defs0['geometry']==defs1['geometry'] and defs0['run_case']==defs1['run_case']
    save(OUTPUT/'original-driver-single-source-loop-inverse.json',enc(dict(
        whole_inverse_exact=True,original_bytes=len(fixture),original_sha256=sha(fixture),
        derived_bytes=len(changed),derived_sha256=sha(changed),before_hex=before.hex(),after_hex=after.hex(),
        original_geometry_sha256=sha(defs0['geometry']),original_run_case_sha256=sha(defs0['run_case']),
        changed_definitions=['main'],native_executed=False)))
    for name in ('prepare_resource7.py','run_resource7.py'):
        old=pin(ROOT/('before-'+name));new=pin(ROOT/name);compile(new,name,'exec',dont_inherit=True)
        save(OUTPUT/(name+'.inverse.json'),enc(inverse(old,new)))
    runner=ast.parse(pin(ROOT/'run_resource7.py'))
    fixed_preparer=[n.value.value for n in runner.body if isinstance(n,ast.Assign)
        and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='PREPARER']
    assert fixed_preparer==[sha(pin(ROOT/'prepare_resource7.py'))]

    # A separate module instance delegates only its inner source/Owner readers.
    # These synthetic rows exercise the new outer joins, not native qualification.
    outer=load(HERE/'resource_backward_integration.py','explicit_synthetic_outer_join_controls')
    case=OUTPUT/outer.CASE;case.mkdir();root=case/outer.TARGET
    (root/'captures').mkdir(parents=True);(root/'results').mkdir()
    arguments=dict(x=1,y=3,seed=4,count=65536);geometry=dict(synthetic_marker=1,synthetic_list=[1,False])
    complete=dict(full_raw_Owner_bytes=16,full_raw_Owner_sha256='d'*64,complete_recomputed_result=dict(
        complete_original_geometry_arguments=arguments,complete_original_returned_geometry_proof=geometry,
        complete_static_marker_proof=dict(complete_24_obligations=proof)))
    outer.source_record=lambda *args:(actual.source,{})
    outer.readers=lambda *args:(None,types.SimpleNamespace(readback=lambda *args:copy.deepcopy(complete)))
    rows=[]
    for i in range(3):
        (root/'captures'/('%06d'%i)).mkdir()
        metadata=outer.write_result(root/'results'/('%06d.json.gz'%i),complete)
        rows.append(dict(index=i,original_arguments=copy.deepcopy(arguments),raw_owner=dict(bytes=16,sha256='d'*64),
            original_geometry_proof_sha256=sha(outer.encoded(geometry)),complete_saved_result=metadata))
    case_row=dict(name=outer.CASE,status='PASS',EOF_exit_code=0,actual_backward_geometry=rows,
        allocation_setup=dict(geometry,filler_count=0),exact_backward_command=[58,3,4,1])
    def replay(row=case_row):return outer.readback_case(REPO,case,row,actual.source,lambda p:Path(p).read_bytes())
    baseline=replay();assert baseline['complete_geometry_invocations']==3
    synthetic_neg=[]
    def bad(name,change):
        candidate=copy.deepcopy(case_row);change(candidate);reject(name,lambda:replay(candidate),synthetic_neg)
    bad('bool observation index',lambda r:r['actual_backward_geometry'][1].update(index=True))
    bad('bool original EOF code',lambda r:r.update(EOF_exit_code=False))
    bad('bool original filler count',lambda r:r['allocation_setup'].update(filler_count=False))
    bad('bool original backward command',lambda r:r['exact_backward_command'].__setitem__(3,True))
    bad('bool raw Owner byte count',lambda r:r['actual_backward_geometry'][0]['raw_owner'].update(bytes=True))
    bad('extra observation field',lambda r:r['actual_backward_geometry'][0].update(extra=True))
    bad('extra complete-result identity field',lambda r:r['actual_backward_geometry'][0]['complete_saved_result'].update(extra=True))
    bad('missing complete geometry invocation',lambda r:r['actual_backward_geometry'].pop())
    bad('additional complete geometry invocation',lambda r:r['actual_backward_geometry'].append(copy.deepcopy(rows[0])))
    bad('bool replaces final geometry integer',lambda r:r['allocation_setup'].update(synthetic_marker=True))
    bad('different original geometry argument',lambda r:r['actual_backward_geometry'][1]['original_arguments'].update(x=2))
    for name,relative in [('capture symlink','captures/000000'),('result symlink','results/000000.json.gz')]:
        target=root/relative;saved=OUTPUT/(name.replace(' ','-')+'-preserved');target.rename(saved);target.symlink_to(saved)
        try:reject(name,replay,synthetic_neg)
        finally:target.unlink();saved.rename(target)
    assert outer.same(baseline,replay())
    save(OUTPUT/'explicitly-synthetic-outer-join-positive.json',enc(baseline))
    for path,row in list(INPUTS.items()):assert pin(Path(path)) and INPUTS[path]==row
    report=dict(schema='heptatorch.original-backward-integration-source-controls.v1',status='PASS_SOURCE_AND_EXPLICIT_SYNTHETIC_CONTROLS_ONLY',
        source_record=dict(bytes=len(source_record_raw),sha256=sha(source_record_raw),gzip_bytes=len(packed),gzip_sha256=sha(packed)),
        actual_original_source_obligations=24,actual_unchanged_bodies=21,actual_complete_relations=3,
        complete_original_source_obligation_loop_consumed=True,source_boundary_negatives=source_neg,
        all_three_consumer_whole_inverses=True,entire_original_geometry_and_run_case_unchanged=True,
        synthetic_outer_join_positive=True,synthetic_outer_join_negatives=synthetic_neg,
        synthetic_inner_Owner_and_source_readers_explicitly_delegated=True,
        complete_actual_backward_capture_positive=False,original7_executed=False,native_executed=False,Torch_executed=False,
        full_inputs=INPUTS,whole_inputs_rechecked_after_all_controls=True)
    save(OUTPUT/'report.json',enc(report));print(json.dumps(dict(status=report['status'],original24=24,source_negative=len(source_neg),synthetic_negative=len(synthetic_neg),inputs=len(INPUTS)),sort_keys=True))

if __name__=='__main__':main()
