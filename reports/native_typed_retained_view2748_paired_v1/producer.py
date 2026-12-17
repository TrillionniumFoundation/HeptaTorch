import hashlib,json,os,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
def need(v,m):
    if not v: raise ValueError(m)
def stable(a):return(a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns,a.st_nlink)
def pin(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link file: "+str(p))
    sha=hashlib.sha256();git=hashlib.sha1();git.update(b"blob "+str(a.st_size).encode()+b"\0");count=0
    with p.open("rb") as stream:
        while True:
            block=stream.read(1048576)
            if not block:break
            count+=len(block);sha.update(block);git.update(block)
    need(stable(a)==stable(p.lstat()) and count==a.st_size,"stable whole file")
    return dict(bytes=count,sha256=sha.hexdigest(),blob=git.hexdigest(),mode=stat.S_IMODE(a.st_mode))
def dump(path,value):Path(path).write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
raw=sys.stdin.buffer.read();cfg=json.loads(raw)
root=Path("/data/heptatorch-native-retainedview2748-paired-v1");root.mkdir(exist_ok=False)
(root/"input.json").write_bytes(raw);(root/"producer.py").write_text(cfg["producer"])
source=root/"source";source.mkdir()
report=dict(schema="heptatorch.typed-retained-view2748.actual-paired-producer.v1",status="STARTED",application_numerics_executed=False,Torch_executed=False,runtime_qualified=False)
try:
    sources={}
    for row in cfg["files"]:
        name=row["name"];need(name and "/" not in name and name not in (".",".."),"source name")
        p=source/name;p.write_text(row["content"]);p.chmod(0o644)
        actual=pin(p);need(all(actual[k]==row[k] for k in ("bytes","sha256","blob")),"whole staged source "+name)
        if name.endswith(".py"):compile(row["content"],str(p),"exec")
        sources[name]=actual
    need(len(sources)==21,"all frozen build sources")
    parent=Path(cfg["parent"]);parent_pin=pin(parent)
    need(parent_pin["bytes"]==9070666 and parent_pin["sha256"]=="f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6","whole exact predecessor")
    argv=["/usr/bin/python3","-I","-S","-B",str(source/"build.py"),"--project",cfg["project"],"--parent",str(parent),"--compiler",cfg["compiler"],"--linker-image16",cfg["linker_image16"],"--output",str(root/"paired"),"--timeout","900"]
    started=time.monotonic();p=subprocess.Popen(argv,cwd=str(root),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed_out=False
    try:stdout,stderr=p.communicate(timeout=2100)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
    (root/"build.stdout.bin").write_bytes(stdout);(root/"build.stderr.bin").write_bytes(stderr)
    terminal=dict(argv=argv,pid=p.pid,returncode=p.returncode,timed_out=timed_out,elapsed_seconds=time.monotonic()-started,stdout=pin(root/"build.stdout.bin"),stderr=pin(root/"build.stderr.bin"),stdout_eof=True,stderr_eof=True)
    dump(root/"build.terminal.json",terminal);report["actual_builder"]=terminal
    need(p.returncode==0 and not timed_out and not stderr,"actual paired builder success")
    paired=json.loads((root/"paired/report.json").read_text())
    need(paired["status"]=="PASS_TYPED_RETAINED_VIEW2748_PAIRED_COLD_BUILD_ONLY" and paired["functions"]==2748 and paired["complete_products_identical"] and paired["complete_parent_inverse"] and paired["all_inputs_unchanged"],"all complete original paired predicates")
    aggregate=pin(root/"paired/composed/aggregate.hepta")
    need(aggregate["bytes"]==9091888 and aggregate["sha256"]=="012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27","exact independently admitted2748 HIA")
    modes={}
    for label in ("native-first","native-second"):
        modes[label]={name:pin(root/"paired"/label/name) for name in paired["builds"][label]["artifacts"]}
    need(modes["native-first"]==modes["native-second"],"all complete cold product bytes and modes identical")
    for name,expected in sources.items():need(pin(source/name)==expected,"all staged complete sources unchanged")
    need(pin(parent)==parent_pin,"whole immutable parent unchanged")
    report.update(status="PASS_ACTUAL_TYPED_RETAINED_VIEW2748_PAIRED_COLD_ONLY",source_files=sources,parent=parent_pin,source=aggregate,native=pin(root/"paired/native-first/heptatorch"),paired_report=pin(root/"paired/report.json"),units=paired["builds"]["native-first"]["units"],paired_products=len(modes["native-first"]),cold_product_byte_mode_identity=True,complete_products=modes,source_inverse=True)
    dump(root/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","source","native","units","paired_products","cold_product_byte_mode_identity","application_numerics_executed","runtime_qualified")},sort_keys=True))
except BaseException as error:
    report.update(status="FAIL_ACTUAL_TYPED_RETAINED_VIEW2748_PAIRED_COLD",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
    dump(root/"report.json",report);raise
