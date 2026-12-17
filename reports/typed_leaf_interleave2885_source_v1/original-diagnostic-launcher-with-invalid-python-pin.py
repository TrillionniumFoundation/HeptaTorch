#!/usr/bin/env python3
"""Fresh fixed Torch and complete baseline-native capture for interleaved leaf4."""
import ast,base64,gzip,hashlib,importlib.util,json,os,signal,subprocess,sys,time,traceback,zipfile
from pathlib import Path
ROOT=Path('/tmp/heptatorch-interleaved-leaf2876-diagnostic-c10d-v1')
CURRENT=Path('/tmp/heptatorch-leafversion2876-inherited816-c10d-v1')
PYTHON=Path('/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/complete-environment/environment/private/bin/python3.12')
FIXTURE='92563f9d21ab9594afff2b35a1ae0c6a37a72b111fc5862512bd6b7361094ac1'
HELPERS={'protocol.py':'7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9',
 'owner_client.py':'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b',
 'owner_memory.py':'59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547',
 'reference_identity.py':'cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4'}
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path)
    with path.open('rb')as f:return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(path,value):
    with path.open('x')as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def load(path,name,sha):
    need(pin(path)['sha256']==sha,'whole fixed producer')
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    need(pin(path)['sha256']==sha,'whole imported producer unchanged');return m
def run(argv,output,env=None):
    output.mkdir(parents=True,exist_ok=False);request=dict(argv=list(map(str,argv)),cwd=str(ROOT),timeout_seconds=900,environment_overrides=env or {})
    save(output/'request.json',request);start=time.monotonic()
    p=subprocess.Popen(request['argv'],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       start_new_session=True,env=dict(os.environ,**request['environment_overrides']))
    timeout=False
    try:stdout,stderr=p.communicate(timeout=900)
    except subprocess.TimeoutExpired:
        timeout=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=20)
    (output/'stdout').write_bytes(stdout);(output/'stderr').write_bytes(stderr)
    terminal=dict(request=request,pid=p.pid,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=timeout,
                  elapsed_seconds=time.monotonic()-start,stdout=pin(output/'stdout'),stderr=pin(output/'stderr'))
    save(output/'terminal.json',terminal);return terminal
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run -I -S -B')
    delivery=json.load(sys.stdin);ROOT.mkdir(parents=True,exist_ok=False)
    for row in delivery['files']:
        name=Path(row['path']);need(not name.is_absolute()and'..'not in name.parts,'relative source only')
        raw=base64.b64decode(row['base64'],validate=True)
        need(len(raw)==row['bytes']and hashlib.sha256(raw).hexdigest()==row['sha256'],'whole exact delivered bytes')
        p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb')as f:f.write(raw)
        os.chmod(p,0o644)
        if p.suffix=='.py':ast.parse(raw,filename=str(p))
    fixture=ROOT/'interleaved4.py';need(pin(fixture)['sha256']==FIXTURE,'exact new bounded fixture')
    proof=json.loads((ROOT/'source-admission.json').read_bytes());inverse=fixture.read_text()
    for edit in reversed(proof['substitutions']):
        need(inverse.count(edit['after'])==edit['count'],'exact complete source inverse selector')
        inverse=inverse.replace(edit['after'],edit['before'])
    need(inverse.encode()==(ROOT/'basis/leaf-layout24.py').read_bytes()
         and hashlib.sha256(inverse.encode()).hexdigest()=='8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a',
         'whole original layout24 observer byte inverse')
    for name,sha in HELPERS.items():need(pin(ROOT/'source'/name)['sha256']==sha,'whole original support: '+name)
    need(pin(PYTHON)==dict(bytes=8020928,sha256='e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aef661f80f145ab08'),'whole fixed reference Python')
    allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[-1]});save(ROOT/'cpu-limit.json',dict(original=allowed,selected=sorted(os.sched_getaffinity(0))))
    before={str(p):pin(p)for p in sorted(ROOT.rglob('*'))if p.is_file()};before[str(PYTHON)]=pin(PYTHON)
    save(ROOT/'source-inputs-before.json',before)
    reference=run([PYTHON,'-I','-B',fixture,'--mode','reference','--output',ROOT/'reference-v1/actual'],ROOT/'reference-v1/process',
                  dict(ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
    need(reference['exit_code']==0 and not reference['timed_out']and reference['stderr']['bytes']==0,'fresh fixed Torch actual reference terminal')
    ref=ROOT/'reference-v1/actual/report.json';ref_data=json.loads(ref.read_bytes())
    need(ref_data['cases']==4 and ref_data['backward_calls']==12 and ref_data['actual_Torch_executed'],'all four fresh references')
    binder=load(CURRENT/'repo/tests/typed_leaf_version2873_v1/binding.py','actual2876_entire_build_binding',
                '5fb45af4e58eae7fd4ac89b1d07f3a3b24ebaea751f186b043ea2cecf266f699')
    build=CURRENT/'cold-desktop-v1';bound=binder.bind(build/'build.json',build/'native/heptatorch');save(ROOT/'build-binding-before.json',bound)
    terminal=run([sys.executable,'-I','-S','-B',fixture,'--mode','native','--binary',build/'native/heptatorch',
                  '--reference',ref,'--output',ROOT/'native2876-v1/actual'],ROOT/'native2876-v1/process')
    after_bound=binder.bind(build/'build.json',build/'native/heptatorch');save(ROOT/'build-binding-after.json',after_bound)
    need(bound==after_bound,'complete55 object/current source inverse before-after')
    actual=json.loads((ROOT/'native2876-v1/actual/report.json').read_bytes())
    need(actual['planned_cases']==4 and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['timed_out'],
         'one complete actual baseline native process, no timeout')
    need(terminal['exit_code']==(1 if actual['failures']else 0),'original native verdict and actual exit agree')
    snapshots=json.loads((ROOT/'native2876-v1/actual/owner-snapshots.json').read_bytes());wanted={}
    for row in snapshots:need(wanted.setdefault(row['sha256'],row['bytes'])==row['bytes'],'one whole Owner size per SHA')
    cas=ROOT/'native2876-v1/actual/owners';need({p.name for p in cas.glob('*.bin.gz')}=={sha+'.bin.gz'for sha in wanted},'complete exact Owner CAS')
    total=0
    for sha,size in wanted.items():
        h=hashlib.sha256();count=0
        with gzip.open(cas/(sha+'.bin.gz'),'rb')as f:
            while chunk:=f.read(1<<20):h.update(chunk);count+=len(chunk)
        need(count==size and h.hexdigest()==sha,'whole original Owner SHA/gzip CRC/EOF');total+=count
    need(len(snapshots)==actual['owner_snapshots']and sum(r['bytes']for r in snapshots)==actual['owner_logical_bytes'],'entire raw observation census')
    need(before=={p:pin(p)for p in before},'all source/reference-Python bytes unchanged')
    save(ROOT/'source-inputs-after.json',before)
    report=dict(status='OBSERVED_ACTUAL2876_INTERLEAVED_LEAF_REJECTION'if actual['failures']else'PASS_ACTUAL2876_INTERLEAVED_LEAF4',
        cases=actual['cases'],planned_cases=4,failures=actual['failures'],frames=actual['frames'],owner_snapshots=len(snapshots),
        unique_owner_files=len(wanted),all_unique_owner_bytes_read=total,owner_logical_bytes=actual['owner_logical_bytes'],
        reference=pin(ref),reference_terminal=reference,native_terminal=terminal,actual_native_executed=True,
        actual_Torch_executed=True,complete_build_binding_before_after=True,complete_original_observer_inverse=True,
        full_owner_sha_crc_eof=True,inherited816_replaced=False,full_pytorch_rewrite_complete=False)
    save(ROOT/'diagnostic-report.json',report)
    members=[p for p in sorted(ROOT.rglob('*'))if p.is_file()];manifest=[]
    for p in members:manifest.append(dict(path=str(p.relative_to(ROOT)),mode=p.stat().st_mode&0o7777,**pin(p)))
    save(ROOT/'archive-manifest.json',dict(files=manifest));members.append(ROOT/'archive-manifest.json')
    archive=ROOT/'interleaved4-baseline-originals.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for p in members:z.write(p,str(p.relative_to(ROOT)))
    with zipfile.ZipFile(archive)as z:
        need(z.testzip()is None,'whole ZIP CRC readback')
        need(set(z.namelist())=={str(p.relative_to(ROOT))for p in members},'exact entire archive member population')
        for row in manifest:
            raw=z.read(row['path']);need(len(raw)==row['bytes']and hashlib.sha256(raw).hexdigest()==row['sha256'],'every archived original byte')
            need((z.getinfo(row['path']).external_attr>>16)&0o7777==row['mode'],'every original POSIX file mode')
    save(ROOT/'archive-readback.json',dict(archive=pin(archive),members=len(members),full_zip_crc=True,all_members_sha_and_modes=True))
    print(json.dumps(dict(status=report['status'],cases=report['cases'],failures=report['failures'],archive=pin(archive))),flush=True)
if __name__=='__main__':main()
