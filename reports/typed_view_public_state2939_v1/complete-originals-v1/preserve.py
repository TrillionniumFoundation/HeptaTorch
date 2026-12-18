#!/usr/bin/env python3
"""Freeze every byte of selected completed2939 artifacts; no numerical execution."""
import argparse,gzip,hashlib,io,json,os,stat,tarfile,time
from pathlib import Path

def need(v,m):
    if not v:raise AssertionError(m)
def pin(path):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink(),('regular',str(p)))
    with p.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    b=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns,b.st_mode),('stable',str(p)))
    return dict(bytes=a.st_size,sha256=h,mode=stat.S_IMODE(a.st_mode))
def save(path,value):
    with path.open('x')as f:json.dump(value,f,sort_keys=True,indent=2);f.write('\n')
def population(root):
    root=Path(root);need(root.is_dir()and not root.is_symlink(),('directory',str(root)))
    result={}
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),('no symlink',str(p)))
        if p.is_file():result[str(p.relative_to(root))]=pin(p)
        else:need(p.is_dir(),('regular population',str(p)))
    return result
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--mode',choices=('cold','regression'),required=True);a=p.parse_args()
    a.output.mkdir();v=os.statvfs(a.output);need(v.f_bavail*v.f_frsize>=20*(1<<30),'original20GiB floor')
    start=time.monotonic();root=Path('/tmp/heptatorch-typed-view-public2939-cold-c10d-v3')
    roots={'cold-v3':root}
    if a.mode=='cold':
        roots.update({'failed-partition-v1':Path('/tmp/heptatorch-typed-view-public2939-cold-c10d-v1'),'failed-transfer-v2':Path('/tmp/heptatorch-typed-view-public2939-cold-c10d-v2')})
        jobs=['1a286c14c02-774e-3d38','1a286c44c50-774e-3d61','1a286c51051-774e-3d6c']
    else:
        roots={'failed-precheck-debug24-v1':Path('/tmp/heptatorch-empty2939-native-debug24-c10d-v1'),'debug24-v2':Path('/tmp/heptatorch-empty2939-native-debug24-c10d-v2'),'full348-v1':Path('/tmp/heptatorch-empty2939-native-full348-c10d-v1')}
        jobs=['1a286c854c8-774e-3d95','1a286caae2f-774e-3dad','1a286cc4cfe-774e-3dbd']
        report=json.loads((roots['full348-v1']/'bound-native/report.json').read_bytes())
        need(report['status']=='PASS_BOUND_FULL348_NATIVE_REFERENCE_GATE'and report['cases']==348,'complete actual348 gate')
    state=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs')
    selected={}
    for label,path in roots.items():
        for rel,record in population(path).items():selected[label+'/'+rel]=(path/rel,record)
    for job in jobs:
        directory=state/job
        for rel in ['request.json','launch.json','started.json','child.json','exit.json','exit.witness.json','stdout.log','stderr.log']:
            q=directory/rel;selected['jobs/'+job+'/'+rel]=(q,pin(q))
    before={name:record for name,(_,record)in selected.items()}
    manifest=dict(schema='heptatorch.complete2939.originals.v1',mode=a.mode,roots={k:str(v)for k,v in roots.items()},files=before,file_count=len(before),total_bytes=sum(v['bytes']for v in before.values()),native_or_Torch_execution_performed_by_packager=False)
    save(a.output/'manifest.json',manifest)
    archive=a.output/('HeptaTorch_TypedPublic2939_'+a.mode+'_CompleteOriginals_v1.tar.xz')
    with tarfile.open(archive,'x:xz',preset=6,format=tarfile.PAX_FORMAT)as tar:
        for name,(path,record)in selected.items():
            need(pin(path)==record,('input unchanged before archive',name))
            info=tarfile.TarInfo(name);info.size=record['bytes'];info.mode=record['mode'];info.mtime=0
            with path.open('rb')as f:tar.addfile(info,f)
        raw=(a.output/'manifest.json').read_bytes();info=tarfile.TarInfo('archive-manifest.json');info.size=len(raw);info.mode=0o644;tar.addfile(info,io.BytesIO(raw))
    observed=set()
    with tarfile.open(archive,'r:xz')as tar:
        for item in tar:
            need(item.isfile()and item.name not in observed,'whole regular unique archive');observed.add(item.name)
            with tar.extractfile(item)as f:body=f.read()
            if item.name=='archive-manifest.json':need(body==(a.output/'manifest.json').read_bytes(),'manifest byte equality')
            else:need(dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),mode=item.mode)==before[item.name],('every complete archive member',item.name))
    need(observed==set(before)|{'archive-manifest.json'},'whole archive member population')
    need({name:pin(path)for name,(path,_)in selected.items()}==before,'every full original file unchanged')
    for label,path in roots.items():need(population(path)=={name[len(label)+1:]:v for name,v in before.items()if name.startswith(label+'/')},'original population unchanged')
    for label,path in roots.items():
        for rel in ('bound-native/report.json','bound-native/actual/report.json','bound-native/binding-before.json','bound-native/binding-after.json','cold-v1/build.json','deployment-report.json'):
            q=path/rel
            if q.is_file():
                output=a.output/(label+'-'+rel.replace('/','-')+'.gz')
                with output.open('xb')as f:f.write(gzip.compress(q.read_bytes(),mtime=0))
    result=dict(status='PASS_COMPLETE_ORIGINALS_ARCHIVE_FULL_MEMBER_READBACK',archive=dict(path=str(archive),**pin(archive)),files=len(before),total_bytes=manifest['total_bytes'],all_original_files_unchanged=True,elapsed_seconds=time.monotonic()-start)
    save(a.output/'report.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
