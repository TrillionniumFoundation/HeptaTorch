#!/usr/bin/env python3
"""Freeze exact complete-report bindings into unchanged original AD48 pure/strict readers."""
import sys
AUDIT=dict(process_attempts=0,torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('reader derivation starts no processes')
    if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
        AUDIT['torch_import_attempts']+=1;raise RuntimeError('reader derivation imports no Torch')
sys.addaudithook(audit)
import argparse,hashlib,json,stat,ast
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary full binding input')
    b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input');return b
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
def dump(p,v):save(p,(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
def derive(raw,edits):
    original=raw
    for e in edits:
        need(raw.count(e['before'])==e['count'],'one exact original derivation context '+e['before'][:80]);raw=raw.replace(e['before'],e['after'])
    inverse=raw
    for e in reversed(edits):
        need(inverse.count(e['after'])==e['count'],'exact whole reverse context');inverse=inverse.replace(e['after'],e['before'])
    need(inverse==original,'complete reader inverse');compile(raw,'complete-derived-reader','exec',dont_inherit=True)
    return raw,dict(basis=pin(original.encode()),derived=pin(raw.encode()),edits=edits,whole_inverse=True,all_numeric_Owner_raw_provenance_predicates_unchanged=True)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--mode',choices=('pure48','strict48'),required=True)
    p.add_argument('--source-index-sha256',required=True);p.add_argument('--native-report',type=Path,required=True);p.add_argument('--pure-report',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    ix=read(HERE/'source-index.json');need(pin(ix)['sha256']==a.source_index_sha256,'full frozen source index');index=json.loads(ix)
    need({p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'whole source population')
    for name,w in index['files'].items():need(pin(read(HERE/name))==w,'every whole source input')
    identity=json.loads(read(HERE/'build-identity.json'))
    nr=read(a.native_report);n=json.loads(nr);np=pin(nr)
    need(n['status']=='PASS_FINITE_F64_MATMUL_LEAF_AD' and n['cases']==n['full_scope_cases']==len(n['rows'])==48 and n['diagnostic_prefix'] is False and n['failed']==[] and n['frames']==3224 and n['complete_Owner_endpoints']==6448,'entire actual completed AD48 scope')
    need(n['source']==dict(bytes=identity['source_bytes'],sha256=identity['source']) and n['native']['sha256']==identity['image'],'exact current image and source')
    ni=json.loads(read(HERE/'native-ad48-index.json'));need(set(n['sources'])=={str(HERE/'native-ad48'/name) for name in ni['files']},'actual same frozen source paths')
    for name,w in ni['files'].items():need(n['sources'][str(HERE/'native-ad48'/name)]==w and pin(read(HERE/'native-ad48'/name))==w,'same complete runtime source')
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    if a.mode=='pure48':
        original=read(HERE/'basis-readers/f64_matmul_ad2836_complete_pure48_v1/pure.py').decode()
        edits=[
            dict(before="heptatorch.f64-matmul-ad2836-complete-independent-physical-replay.v1",after="heptatorch.combined2851-complete-f64-ad48-independent-physical-replay.v1",count=1),
            dict(before="dict(bytes=11562655,sha256='ed25a69845194f974ee197af0bc2787e02553e96eebddd99eeb077f5172cfb84')",after="dict(bytes=%d,sha256='%s')"%(np['bytes'],np['sha256']),count=1),
            dict(before="build_report['functions']==2836",after="build_report['functions']==2851",count=1),
            dict(before="dict(bytes=9445743,sha256='348b899231295106284697e4c811a622ba96891332acaedd93ecd65dbad86f70')",after="dict(bytes=9495049,sha256='630c145e6e607ad4d41409c1b846369002246c1f203c01c7f610afa773484ecc')",count=1),
            dict(before="'855c136b29fa5eea186c27da2d44c4a042612a9803a3d82fbcd40493e8385a3f'",after="'cb5bbc49be70adceea81ad4e7c56c066b5d16d6384a18499e1f0b9446735ed91'",count=1),
            dict(before="'exact whole2836 source and image'",after="'exact whole2851 source and image'",count=1)]
        derived,inverse=derive(original,edits);save(out/'pure.py',derived.encode());save(out/'basis-original-pure48.py',original.encode())
        save(out/'basis-pure28.py',read(HERE/'basis-readers/f64_matmul_ad2836_complete_pure48_v1/basis-pure28.py'))
    else:
        need(a.pure_report is not None,'completed same-image pure report required')
        pr=read(a.pure_report);pure=json.loads(pr);pp=pin(pr)
        need(pure['status']=='PASS_ALL48_COMPLETE_F64_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY' and pure['cases']==48 and pure['frames']==3224 and pure['Owner_endpoints']==6448 and pure['source']==n['source'] and pure['native']==n['native'] and pure['original_report']==np and pure['audit']==dict(process_attempts=0,torch_import_attempts=0) and pure['error'] is None,'same-image whole original pure48 completion')
        original=read(HERE/'basis-readers/f64_matmul_ad2836_fixed48_strict_v1/compare.py').decode()
        tree=ast.parse(original);main=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='main')
        cfg=next(x for x in main.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cfg' for t in x.targets));old=ast.get_source_segment(original,cfg)
        need(old.startswith('cfg=json.loads(') and old.endswith('[a.variant]'),'complete original configuration assignment')
        config={'combined2851':dict(functions=2851,source=identity['source'],image=identity['image'],report=np,pure=pp)}
        new='cfg=json.loads('+repr(json.dumps(config,separators=(',',':')))+')[a.variant]'
        edits=[dict(before='choices=("f64ad2836",)',after='choices=("combined2851",)',count=1),dict(before=old,after=new,count=1),dict(before='heptatorch.f64ad2836-fixed-Torch48.complete-join.v1',after='heptatorch.combined2851-fixed-Torch48.complete-join.v1',count=1)]
        derived,inverse=derive(original,edits);save(out/'compare.py',derived.encode());save(out/'basis-original-compare48.py',original.encode())
        save(out/'native-observer-index.json',read(HERE/'native-ad48-index.json'))
        for name in ('tests/pytorch_oracle.py','compatibility/pytorch-oracle-lock.json','compatibility/upstream-lock.json'):save(out/'original-oracle'/name,read(HERE/'original-oracle'/name))
    dump(out/'whole-original-reader-inverse.json',inverse)
    records={p.relative_to(out).as_posix():pin(read(p)) for p in sorted(out.rglob('*')) if p.is_file()}
    dump(out/'source-index.json',dict(schema='heptatorch.combined2851.actual-report-bound-unchanged-reader-source.v1',mode=a.mode,files=records,actual_native=np,actual_pure=pp if a.mode=='strict48' else None,frozen_parent_source_index=pin(ix)))
    need(read(a.native_report)==nr and AUDIT==dict(process_attempts=0,torch_import_attempts=0),'whole observed input and zero-process derivation')
    print(json.dumps(dict(status='PASS_WHOLE_ORIGINAL_READER_INVERSE_AND_EXACT_ACTUAL_REPORT_BINDING',mode=a.mode,source_index=pin(read(out/'source-index.json')),native=np,pure=pp if a.mode=='strict48' else None,audit=AUDIT,native_or_Torch_reexecuted=False)),flush=True)
if __name__=='__main__':main()
