#!/usr/bin/env python3
"""Current CI custody for unchanged named-SGD observations and lifecycle cases."""
import ast,hashlib,json,os,stat,sys,types
from pathlib import Path,PurePosixPath
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(rows):
    result={}
    for k,v in rows:
        need(k not in result,'duplicate JSON field');result[k]=v
    return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def clean(path):
    p=Path(path)
    need(p.is_absolute()and '..'not in p.parts and not any(x.is_symlink()for x in (p,*p.parents)),'ordinary absolute path')
    return p
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

WATCH={}
def observe(path):
    path=clean(path)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        first=os.fstat(fd);need(stat.S_ISREG(first.st_mode)and first.st_nlink==1,'regular single-link input')
        pieces=[]
        while True:
            block=os.read(fd,65536)
            if not block:break
            pieces.append(block)
        raw=b''.join(pieces);last=os.fstat(fd)
        need(version(first)==version(last)==version(path.lstat())and len(raw)==first.st_size,'stable complete physical input')
    finally:os.close(fd)
    row=dict(path=str(path),**pin(raw));fact=dict(input=row,version=list(version(first)))
    need(str(path)not in WATCH or WATCH[str(path)]==fact,'same input identity and version')
    WATCH[str(path)]=fact
    return row,raw
def read(row):
    current,raw=observe(Path(row['path']))
    need(current==row,'whole pinned input')
    return raw
def module(name,raw,path):
    scope=types.ModuleType(name);scope.__file__=str(path)
    scope.__dict__.update(need=need,pin=pin,enc=enc,parse=parse,Path=Path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),scope.__dict__)
    return scope
def put(root,name,raw):
    path=clean(root/name);need(path.is_relative_to(root),'create-only output under fresh root')
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with path.open('xb')as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,'complete output readback')
    return dict(path=str(path),**pin(raw))

ADMISSION_PIN = {'bytes': 34546, 'sha256': 'ce3747b6b5ab62b7ab5ea8819ad3da92179992632a4eb38c57ec550aa174b675'}
REQUEST_SCHEMA='heptatorch.current110.sgd-lifecycle.actual-endpoint.v1'
def request(q):
    need(type(q)is dict and set(q)=={'schema','source_lock','actual_lock','candidate','bridge','admission'},'closed actual SGD/lifecycle endpoint')
    need(q['schema']==REQUEST_SCHEMA,'actual CI SGD/lifecycle request schema')
    need(set(q['bridge'])==set(q['admission'])=={'path','bytes','sha256'},'whole controller rows')
    package=clean(q['source_lock']['package']);candidate=clean(q['candidate'])
    need(package==Path(q['actual_lock']['cold']['outer_report']['path']).parent.parent/'prepare/result/package'and candidate.name=='candidate110'and candidate!=package and package not in candidate.parents and candidate not in package.parents,'distinct complete current source copy')
    need(q['admission']==dict(path=str(Path(q['actual_lock']['cold']['controller']['path']).parents[2]/'tools/current_runtime/current110_owner_capacity/CI_ADMISSION.py'),**ADMISSION_PIN),'fixed current complete65/machine64 admission')
    need(q['actual_lock']['source_index']==q['source_lock']['source_index']and q['actual_lock']['source_report']==q['source_lock']['source_report'],'same actual source authority')
    return package,candidate

def tree(candidate,files):
    need(len(files)==110,'all110 copied source members')
    expected=set(files);actual=set()
    for p in candidate.rglob('*'):
        need(not p.is_symlink(),'ordinary complete source copy')
        if p.is_file():actual.add(p.relative_to(candidate).as_posix())
    need(actual==expected,'complete110 copied source closure')
    for role,count in [('source82',82),('client14',14),('canonical-client14',14)]:
        need(sum(n.startswith(role+'/')for n in files)==count,'original full source/client population')
    for name,identity in files.items():
        p=PurePosixPath(name);need(not p.is_absolute()and '..'not in p.parts,'closed relative source member')
        read(dict(path=str(candidate/name),**identity))
    return files

def custody(q):
    package,candidate=request(q)
    need(read(q['bridge'])==Path(__file__).read_bytes(),'whole actual custody bridge')
    admission=module('_sgd_lifecycle_shared_current_admission',read(q['admission']),q['admission']['path'])
    fact=admission.api_verify_ci_endpoint(read,q['source_lock'],q['actual_lock'])
    profile=parse(read(q['source_lock']['canonical_profile']))
    files=tree(candidate,profile['files'])
    index=parse(read(q['actual_lock']['source_index']))
    for role,prefix in [('source82','source82'),('client14','client14'),('canonical_client14','canonical-client14')]:
        need({prefix+'/'+n:{k:r[k]for k in('bytes','sha256')}for n,r in index[role].items()}=={n:v for n,v in files.items()if n.startswith(prefix+'/')},'entire copied population equals actual current65 source')
    build=parse(read(q['actual_lock']['build']))
    artifacts={}
    for u in build['units']:
        for name,identity in [(u['name']+'.o',dict(bytes=u['object_bytes'],sha256=u['object_sha256'])),(u['name']+'.stderr',pin(b''))]:
            path=str(Path(q['actual_lock']['build']['path']).parent/name)
            read(dict(path=path,**identity));artifacts[path]=identity
    need(len(artifacts)==128 and len(build['units'])==64 and len(build['processes'])==65,'complete existing original65 actual products')
    for f in list(WATCH.values()):read(f['input'])
    bound={p:{k:f['input'][k]for k in('bytes','sha256')}for p,f in WATCH.items()}
    return dict(native={k:q['actual_lock']['native'][k]for k in('bytes','sha256')},
        files=files,bound_inputs=bound,build_artifacts=artifacts,
        build_report={k:q['actual_lock']['build'][k]for k in('bytes','sha256')},
        source_index={k:q['actual_lock']['source_index'][k]for k in('bytes','sha256')},
        limits=q['source_lock']['limits'],compiler_and_linker_processes=build['processes'],
        complete_cold_build_bound=True,machine_graph_reaudit_performed=True,
        source65_machine_admission=fact,canonical_package=str(package),copied_candidate=str(candidate),
        original_candidate_path_changed=True,all110_copy_bytes_equal_actual_build_sources=True,
        historical_H_job_completion_claimed=False,full_SOURCE_admission=None,original32_qualification=None)

def bind_native(path,expected,candidate,index,index_sha,binary,image_sha,build,frozen):
    row,raw=observe(clean(path));need(row['sha256']==expected,'exact complete current CI worker request')
    q=parse(raw);package,copy=request(q);actual=q['actual_lock']
    need(Path(candidate)==copy and str(index)==actual['source_index']['path']and index_sha==actual['source_index']['sha256']
         and str(binary)==actual['native']['path']and image_sha==actual['native']['sha256']
         and str(build)==actual['build']['path'],'actual whole CI image and source arguments')
    need(frozen['limits']==q['source_lock']['limits']and frozen['roles']==['client14','canonical-client14'],'unchanged original14 and both client roles')
    return custody(q)
