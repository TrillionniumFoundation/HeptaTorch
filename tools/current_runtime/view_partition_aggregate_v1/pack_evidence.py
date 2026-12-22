#!/usr/bin/env python3
"""Archive the complete standalone qualification and verify every member."""
import argparse, gzip, hashlib, json, tarfile
from pathlib import Path

def check(ok, text):
    if not ok: raise ValueError(text)

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for raw in iter(lambda:f.read(1048576),b''):h.update(raw)
    return h.hexdigest()

def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for n in ('run','bindings','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();home=Path(__file__).resolve().parent
    reports={n:json.loads((a.run/n/'report.json').read_bytes()) for n in ('matrix','protocol','stale')}
    native=json.loads((a.run/'native/build.json').read_bytes())
    wanted=json.loads((home/'expected-products.json').read_bytes())
    census=json.loads((a.run/'relocations/report.json').read_bytes())['builds']['partition_group']
    check(native['status']=='PASS_NATIVE_BUILD_ONLY' and not native['objects_reused'] and native['all_inputs_unchanged'],'incomplete cold build')
    check(native['functions']==3880 and len(native['units'])==31 and len(native['processes'])==32 and len(native['limits'])==14,'cold envelope')
    for k in ('source_sha256','manifest_sha256','compiler_sha256','linker_sha256','native_bytes','native_sha256','limits','stack'):
        check(native[k]==wanted[k],'frozen product differs: '+k)
    check(sha(a.run/'native/heptatorch')==native['native_sha256'],'native image changed')
    objects={u['name']:{k:u[k] for k in ('source_sha256','object_bytes','object_sha256')} for u in native['units']}
    check(objects==wanted['objects'],'object product differs')
    check(census['undefined_symbol_relocations']==wanted['actual_elf_external_calls']==32718,'actual relocations differ')
    for n,count in (('matrix',177),('protocol',30),('stale',14)):
        r=reports[n];check(r['status']=='PASS' and r['passed']==count and r['binary_sha256']==native['native_sha256'],'incomplete '+n)
    check(reports['matrix']['exact_bytes_required'] and reports['matrix']['exact_metadata_required'] and reports['matrix']['input_bindings_unchanged'] and reports['stale']['all_input_bindings_unchanged'] and reports['protocol']['clean_eof'],'boundary checks')
    for n in ('matrix','stale'):
        for path,digest in reports[n]['pins'].items():check(sha(Path(path))==digest,'input changed: '+path)
    check(sha(home/'test_protocol.py')==reports['protocol']['runner_sha256'],'protocol runner changed')
    records={}
    def add(name,path):
        check(path.is_file() and not path.is_symlink() and name not in records,'invalid record: '+name)
        records[name]=(path,{'bytes':path.stat().st_size,'sha256':sha(path)})
    for n in reports:
        for f in sorted((a.run/n).rglob('*')):
            if f.is_file():add(n+'/'+str(f.relative_to(a.run/n)),f)
    for n in ('native','candidate','relocations'):
        for f in sorted((a.run/n).glob('*')):
            if f.is_file() and f.suffix in ('.json','.stdout','.stderr'):add('build/'+n+'/'+f.name,f)
    add('build/source-manifest.json',a.run/'candidate/basis/tools/current_runtime/source/manifest.json')
    for f in sorted(a.bindings.rglob('*.py')):add('client/'+str(f.relative_to(a.bindings)),f)
    for f in sorted(home.glob('*.py')):add('capsule/'+f.name,f)
    for n in ('expected-products.json','qualified-functions.json','README.md'):add('capsule/'+n,home/n)
    for f in sorted((home/'functions').glob('*.hepta')):add('capsule/functions/'+f.name,f)
    for f in sorted((home/'client-proposal').glob('*')):
        if f.is_file():add('capsule/client-proposal/'+f.name,f)
    a.output.mkdir(parents=True,exist_ok=False);archive=a.output/'execution-records.tar.gz'
    with archive.open('wb') as out:
        with gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0) as gz:
            with tarfile.open(fileobj=gz,mode='w') as tar:
                for name,(f,record) in sorted(records.items()):
                    check(sha(f)==record['sha256'],'record changed: '+name)
                    info=tarfile.TarInfo(name);info.size=record['bytes'];info.mode=0o644;info.mtime=0
                    with f.open('rb') as stream:tar.addfile(info,stream)
    observed={}
    with tarfile.open(archive,'r:gz') as tar:
        for member in tar:
            check(member.isfile() and member.name not in observed,'invalid archive member')
            raw=tar.extractfile(member).read();observed[member.name]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
    index={n:r for n,(_,r) in records.items()};check(observed==index,'archive readback differs')
    manifest={'schema':'heptatorch.partition-aggregate-records.v1','archive_sha256':sha(archive),'archive_bytes':archive.stat().st_size,'files':len(index),'logical_bytes':sum(r['bytes'] for r in index.values()),'entries':index,'independent_readback_verified':True}
    save(a.output/'records.json',manifest)
    # Full reports remain inside the archive; do not duplicate their observations.
    save(a.output/'validation-summary.json',{n:{k:v for k,v in r.items() if k not in ('cases','observations')} for n,r in reports.items()})
    q={'schema':'heptatorch.partition-aggregate-qualification.v1','status':'PASS','source_sha256':native['source_sha256'],'native_sha256':native['native_sha256'],'source_functions':3880,'compilation_units':31,'independent_cold_builds':1,'native_processes':32,'objects_reused':False,'limits':native['limits'],'actual_elf_external_calls':32718,'external_call_headroom':50,'differential_cases':177,'protocol_controls':30,'stale_graph_controls':14,'complete_frames':sum(r['frames'] for r in reports.values()),'all_inputs_unchanged':True,'archive_readback_verified':True,'native_no_grad_integration_qualified':False,'canonical_wire_integration_qualified':False,'default_runtime_changed':False,'full_pytorch_rewrite_complete':False}
    save(a.output/'qualification.json',q)
    print(json.dumps({k:q[k] for k in ('status','native_sha256','complete_frames')}|{k:manifest[k] for k in ('archive_bytes','files','logical_bytes')}))

if __name__=='__main__':main()
