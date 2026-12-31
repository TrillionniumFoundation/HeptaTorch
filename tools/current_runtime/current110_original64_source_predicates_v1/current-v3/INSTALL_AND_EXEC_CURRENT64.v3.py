#!/usr/bin/env python3
"""Create-only frozen current64 controls and exec one source-only component."""
import base64,hashlib,json,os,pathlib,resource,signal,stat,sys,time
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
resource.setrlimit(resource.RLIMIT_CPU,(180,180))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.signal(signal.SIGALRM,lambda *args:(_ for _ in ()).throw(TimeoutError("component outer420 bootstrap")))
signal.alarm(420)
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def entity(s):
    return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=s.st_mode,uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(p,want):
    parents=[];fd=None
    try:
        root=os.open(p.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);parents.append(root)
        for part in p.parts[1:-1]:
            root=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=root);parents.append(root)
        fd=os.open(p.name,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW,dir_fd=root);before=os.fstat(fd)
        need(stat.S_ISREG(before.st_mode),"regular complete original prerequisite")
        chunks=[]
        while True:
            x=os.read(fd,262144)
            if not x:break
            chunks.append(x)
        b=b"".join(chunks);after=os.fstat(fd);at=os.stat(p.name,dir_fd=root,follow_symlinks=False)
        need(entity(before)==entity(after)==entity(at) and len(b)==before.st_size,"entire original prerequisite EOF/entity")
        need(pin(b)==want,"exact entire original prerequisite")
        return b,dict(path=str(p),**pin(b),entity=entity(after))
    finally:
        if fd is not None:os.close(fd)
        for f in reversed(parents):os.close(f)
def save(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"entire create-only control readback")
request_raw=sys.stdin.buffer.read(1048577)
need(len(request_raw)<=1048576,"complete bounded stdin")
def unique(rows):
    d={}
    for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
    return d
request=json.loads(request_raw,object_pairs_hook=unique)
need(request["schema"]=="heptatorch.current64.source-component.single-launch.v1","one fixed launch")
root=pathlib.Path(request["owned_root"])
need(root.is_absolute() and str(root)==os.path.normpath(str(root)) and ".." not in root.parts,"new absolute root")
need(all(not x.is_symlink() for x in root.parents),"ordinary bootstrap parents")
root.mkdir(exist_ok=False)
os.chmod(root,0o700)
(root/"controls").mkdir()
(root/"prerequisites").mkdir()
save(root/"COMPLETE_LAUNCH_INPUT.json",request_raw)
rows=[]
for r in request["prerequisites"]:
    p=pathlib.Path(r["path"]);b,row=read(p,{k:r[k] for k in ("bytes","sha256")})
    save(root/"prerequisites"/r["copy_name"],b);rows.append(row)
frozen=[]
for r in request["files"]:
    n=r["name"];p=pathlib.PurePosixPath(n)
    need(not p.is_absolute() and p.as_posix()==n and all(x not in ("",".","..") for x in p.parts),"ordinary owned control")
    dst=root.joinpath(*p.parts);need(dst.parent==root or dst.parent==root/"controls","one closed control layer")
    b=base64.b64decode(r["base64"],validate=True)
    need(pin(b)=={k:r[k] for k in ("bytes","sha256")},"entire frozen controller")
    need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==r["git_blob_sha"],"fixed Git source object")
    save(dst,b);frozen.append(dict(path=str(dst),**pin(b),git_blob_sha=r["git_blob_sha"]))
need(len(frozen)==14 and len({r["path"] for r in frozen})==14,"complete one controller and13 controls")
need(request["budgets"]==dict(CPU_seconds=180,wall_seconds=420,memory_max_bytes=2147483648),"unchanged source component budgets")
need(request["SOURCE_executed"] is False and request["Core_gate_grant_issued"] is False and request["native_executed"] is False,"source-only launcher")
argv=request["argv"]
need(argv[0]==sys.executable and argv[1:4]==["-I","-S","-B"]
     and argv[4]==str(root/"CHECK_CURRENT64_ORIGINAL_SOURCE_GATES.v3.py"),"fixed exact source argv")
row=dict(schema="heptatorch.current64.source-component.bootstrap-observation.v1",pid=os.getpid(),
         controller_files=frozen,whole_prerequisite_reports=rows,argv=argv,
         source_head=request["source_head"],bootstrap_complete_monotonic_ns=time.monotonic_ns(),
         SOURCE_executed=False,Core_gate_grant_issued=False,native_executed=False)
save(root/"BOOTSTRAP_COMPLETE.json",(json.dumps(row,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
os.execv(sys.executable,argv)
