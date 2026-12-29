#!/usr/bin/env python3
"""Bounded client-only diagnostic controls with complete pinned input custody."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(60)
WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
    p=Path(e["path"]);a=p.lstat()
    assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb")as f:b=f.read();z=os.fstat(f.fileno())
    c=p.lstat()
    assert all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
    assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=dict(e);return b
def put(p,x):
    b=x if isinstance(x,bytes)else enc(x)
    assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
    return dict(path=str(p),**pin(b))
def audit(event,args):
    if event in("subprocess.Popen","os.system","os.posix_spawn","os.exec","socket.connect","socket.__new__"):
        raise RuntimeError("client-control execution denies process/network execution")
sys.addaudithook(audit)
q=json.loads(sys.stdin.buffer.read());start=time.monotonic();O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.json",q)
try:
    controller=read(q["controller"]);controls=read(q["controls"]);ast.parse(controller);ast.parse(controls)
    index=json.loads(read(q["source_index"]));spec=json.loads(read(q["patch_spec"]))
    assert spec["source_index"]==q["source_index"]and len(spec["changes"])==2
    functions=[]
    for change in spec["changes"]:
        before=read(change["before"]);after=read(change["after"]);inv=json.loads(read(change["whole_inverse"]))
        assert index[change["group"]][change["name"]]==change["before"]
        assert inv["before_utf8"].encode()==before and inv["after_utf8"].encode()==after
        assert inv["edits"]==change["edits"]and inv["before"]==change["before"]and inv["after"]==change["after"]
        cur=before
        for e in inv["edits"]:
            a=e["before_utf8"].encode();b=e["after_utf8"].encode();assert cur.count(a)==1;cur=cur.replace(a,b)
        assert cur==after
        for e in reversed(inv["edits"]):
            a=e["before_utf8"].encode();b=e["after_utf8"].encode();assert cur.count(b)==1;cur=cur.replace(b,a)
        assert cur==before
        cur=before
        for fn in inv["whole_functions"]:
            a=fn["before_utf8"].encode();b=fn["after_utf8"].encode()
            assert pin(a)==fn["before_pin"]and pin(b)==fn["after_pin"]and cur.count(a)==1;cur=cur.replace(a,b)
        assert cur==after
        for fn in reversed(inv["whole_functions"]):
            a=fn["before_utf8"].encode();b=fn["after_utf8"].encode();assert cur.count(b)==1;cur=cur.replace(b,a)
        assert cur==before
        ast.parse(before);ast.parse(after);compile(before,change["before"]["path"],"exec");compile(after,change["after"]["path"],"exec")
        functions.append(dict(group=change["group"],before=pin(before),after=pin(after),full_file_inverse=True,full_function_inverse=True))
    M=types.ModuleType("seed_diagnostic_controls");M.__file__=q["controls"]["path"]
    exec(compile(controls,M.__file__,"exec"),M.__dict__)
    result=M.run(q,read,index,spec["changes"])
    for e in list(WATCH.values()):read(e)
    result.update(source_index=q["source_index"],patch_spec=q["patch_spec"],controller=q["controller"],controls=q["controls"],
                  whole_functions=functions,all_inputs_unchanged=True,input_pins=WATCH,elapsed_seconds=time.monotonic()-start)
    rp=put(O/"REPORT.json",result)
    put(O/"CONTROLLER.py",controller);put(O/"CLIENT_CONTROLS.py",controls)
    print(json.dumps(dict(status=result["status"],report=rp,elapsed_seconds=result["elapsed_seconds"],
        original_four=len(result["original_four_recorded_input_controls"]),domain_controls=len(result["all_dtype_flag_domain_controls"]),
        negative_controls=len(result["negative_controls"]),fallback_controls=len(result["fallback_and_precedence_controls"])),sort_keys=True),flush=True)
except BaseException as e:
    put(O/"FAILURE.json",dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),inputs=WATCH))
    raise
