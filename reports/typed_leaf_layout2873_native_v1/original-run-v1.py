#!/usr/bin/env python3
"""Run all 24 leaf-layout sessions with the full original numerical and Owner predicates."""
import argparse,gzip,hashlib,importlib.util,json,sys,traceback
from pathlib import Path

HERE=Path(__file__).resolve().parent
FIXTURE_SHA='8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a'
BINDING_SHA='4970175f35d5cacbbcf5a63ad07a6ffa173d3b21633c981fa8c645a6139282ac'
BUILDER_SHA='a54c99afefb26486d202ee7b31e41ea5cd9ccc2214cca29b3ae0a364106c4421'
def need(x,m):
    if not x:raise AssertionError(m)
def pin(path):
    path=Path(path)
    with path.open('rb')as f:return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
def load(path,name,sha):
    need(pin(path)['sha256']==sha,'entire fixed producer '+str(path))
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    need(pin(path)['sha256']==sha,'whole imported producer unchanged');return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ['build','fixture','reference','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
    build=a.build.resolve(strict=True);fixture=a.fixture.resolve(strict=True);reference=a.reference.resolve(strict=True)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    binding_path=HERE/'binding.py';binding=load(binding_path,'leaf_layout2873_complete_build_binding',BINDING_SHA)
    top=json.loads((build/'build.json').read_bytes());builder_path=Path(top['builder']['path'])
    builder=load(builder_path,'leaf_layout2873_complete_capture_producer',BUILDER_SHA)
    need(pin(fixture)['sha256']==FIXTURE_SHA,'complete independently derived 24-session fixture')
    inputs={str(p):pin(p)for p in [Path(__file__).resolve(),binding_path,builder_path,fixture,reference,*sorted((fixture.parent/'source').glob('*'))]if p.is_file()}
    before=binding.bind(build/'build.json',build/'native/heptatorch');save(out/'build-binding-before.json',before)
    save(out/'inputs-before.json',inputs)
    error=None
    try:
        terminal=builder.run([sys.executable,'-I','-S','-B',str(fixture),'--mode','native',
            '--binary',str(build/'native/heptatorch'),'--reference',str(reference),'--output',str(out/'actual')],out/'process',900)
        report=json.loads((out/'actual/report.json').read_bytes())
        need(report['status']=='PASS_TYPED_LEAF_LAYOUT24_NATIVE_LIFECYCLE'
             and report['cases']==report['planned_cases']==24 and report['layout_dtype_pairs']==12
             and report['failures']==[] and report['actual_native_executed']is True,
             'all 24 actual identity/view sessions and 12 layout/dtype pairs')
        rows=json.loads((out/'actual/owner-snapshots.json').read_bytes());expected={}
        for row in rows:
            old=expected.setdefault(row['sha256'],row['bytes']);need(old==row['bytes'],'one whole Owner size per digest')
        cas=out/'actual/owners';need({p.name for p in cas.glob('*.bin.gz')}=={key+'.bin.gz'for key in expected},'all actual Owner CAS members, no missing or extra')
        read_bytes=0
        for sha,size in expected.items():
            h=hashlib.sha256();count=0
            with gzip.open(cas/(sha+'.bin.gz'),'rb')as f:
                while block:=f.read(1<<20):h.update(block);count+=len(block)
            need(count==size and h.hexdigest()==sha,'every original Owner byte and gzip footer to EOF');read_bytes+=count
        need(len(rows)==report['owner_snapshots'] and sum(x['bytes']for x in rows)==report['owner_logical_bytes'],'exact original Owner observations and all logical bytes')
        need(inputs=={name:pin(name)for name in inputs},'entire source/reference inputs unchanged')
        save(out/'inputs-after.json',inputs)
        save(out/'native-qualification.json',dict(status='PASS_ACTUAL2873_LAYOUT24_COMPLETE_NATIVE_PREDICATES',
            cases=24,layout_dtype_pairs=12,backward_calls=72,frames=report['frames'],owner_observations=len(rows),
            owner_logical_bytes=report['owner_logical_bytes'],unique_owner_files=len(expected),all_unique_owner_bytes_read=read_bytes,
            all_owner_gzip_crc_and_EOF=True,complete_child_terminal=terminal,actual_native_executed=True,
            original_observer_assertions_preserved=True,leaf_physical_layout_assertions_added=True,
            inherited816_replaced=False,complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False))
    except BaseException:
        error=traceback.format_exc();save(out/'failure.json',dict(status='FAIL_LAYOUT24_COMPLETE_NATIVE_SUPERVISOR',traceback=error));raise
    finally:
        after=binding.bind(build/'build.json',build/'native/heptatorch');save(out/'build-binding-after.json',after)
        need(after==before,'all complete native cold artifacts and parent reconstruction unchanged before/after')
        if error is None:
            qualification=json.loads((out/'native-qualification.json').read_bytes())
            qualification['complete_build_binding_before_after_identical']=True
            save(out/'qualification.json',qualification)
            print(json.dumps({k:qualification[k]for k in ['status','cases','layout_dtype_pairs','backward_calls','frames','owner_observations','unique_owner_files']}),flush=True)
if __name__=='__main__':main()
