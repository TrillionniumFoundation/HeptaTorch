"""Create immutable Git blobs, then compare every fetched byte with its original."""
import base64,hashlib,json,stat,subprocess
from pathlib import Path,PurePosixPath
REPO='TrillionniumFoundation/HeptaTorch'
def need(v,m):
    if not v:raise ValueError(m)
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def whole(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary original')
    b=p.read_bytes();z=p.lstat();f=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(f(a)==f(z) and len(b)==a.st_size,'stable complete original');return b
def call(args,body=None):
    r=subprocess.run(['gh','api']+args,input=body,capture_output=True,timeout=180)
    need(r.returncode==0,'GitHub request failed: '+r.stderr.decode(errors='replace'))
    return json.loads(r.stdout)
def upload(config):
    output=Path(config['output']);output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for record in config['files']:
        p=Path(record['local_path']);rel=PurePosixPath(record['path'])
        need(not rel.is_absolute() and '..' not in rel.parts,'bounded repository path')
        raw=whole(p);identity=ident(raw)
        if 'sha256' in record:need(identity=={k:record[k] for k in ('bytes','sha256')},'entire pinned input')
        need(len(raw)<100*1024**2,'ordinary Git blob size')
        git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        created=call(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(encoding='base64',content=base64.b64encode(raw).decode())).encode())
        need(created['sha']==git_sha,'exact created Git object')
        fetched=call(['repos/'+REPO+'/git/blobs/'+git_sha]);need(fetched['sha']==git_sha and fetched['encoding']=='base64','exact complete Git fetch')
        returned=base64.b64decode(fetched['content'].encode(),validate=False)
        need(returned==raw and fetched['size']==len(raw),'every complete Git byte equals original')
        need(whole(p)==raw,'entire original unchanged after Git readback')
        mode=stat.S_IMODE(p.lstat().st_mode)
        target=output/'verified-git'/rel;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(returned)
        target.chmod(mode)
        need(whole(target)==returned and stat.S_IMODE(target.lstat().st_mode)==mode,'entire fetched Git bytes persisted with original mode')
        rows.append(dict(path=record['path'],local_path=str(p),blob=git_sha,**identity,mode=mode,complete_git_readback_equal=True,complete_original_and_Git_equal=True,complete_restored_mode_equal=True))
        print(json.dumps(dict(completed=len(rows),total=len(config['files']),path=record['path'],bytes=len(raw))),flush=True)
    report=dict(schema='heptatorch.root.complete-original-immutable-git-publication.v1',status='PASS_ALL_COMPLETE_ORIGINAL_AND_GIT_BYTES_EQUAL',files=rows,git_ref_modified=False)
    data=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(output/'publication-map.json').write_bytes(data)
    created=call(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(encoding='base64',content=base64.b64encode(data).decode())).encode())
    sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();need(created['sha']==sha,'exact complete map Git object')
    fetched=call(['repos/'+REPO+'/git/blobs/'+sha]);need(base64.b64decode(fetched['content'])==data and fetched['size']==len(data),'entire map Git readback')
    print(json.dumps(dict(status=report['status'],files=len(rows),map_blob=sha,map=ident(data),map_path=str(output/'publication-map.json'))),flush=True)
    return report
