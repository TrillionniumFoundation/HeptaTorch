"""Produce an exact finite-record package without compiler/native/Torch execution."""
import ast,base64,hashlib,json,os,stat,sys,types,traceback
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):return {k:p[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
rawq=sys.stdin.buffer.read();q=json.loads(rawq);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
N=O/"repository"/q["namespace"];N.mkdir(parents=True,exist_ok=False)
entries={};receipts={};written={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def read(p):
    path=Path(p["path"]);need(path.is_absolute()and not any(x.is_symlink()for x in(path,*path.parents)),"regular absolute input")
    with path.open("rb")as f:
        a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input")
        physical={k:str(getattr(a,k))for k in F};b=f.read()
        need(physical=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"stable input")
    need(physical=={k:str(getattr(path.lstat(),k))for k in F}and pin(b)==ident(p),"whole input identity: "+str(path))
    row=dict(path=str(path),**pin(b));need(str(path)not in entries or entries[str(path)]==row,"same repeated identity")
    need(str(path)not in receipts or receipts[str(path)]==physical,"same repeated physical read")
    entries[str(path)]=row;receipts[str(path)]=physical;return b
def path_pin(path):
    path=str(path)
    if path in entries:return entries[path]
    b=Path(path).read_bytes();p=dict(path=path,**pin(b));read(p);return p
def put(name,v,public=False):
    b=v if isinstance(v,bytes)else enc(v);root=N if public else O;p=root/name
    need(not p.exists(),"new output");p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"whole new output")
    if public:written[name]=pin(b)
    return dict(path=str(p),**pin(b))
def module(p,name):
    b=read(p);m=types.ModuleType(name);m.__file__=p["path"];exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def links(x):
    if isinstance(x,dict):
        if isinstance(x.get("path"),str)and x["path"].startswith("/")and type(x.get("bytes"))is int and isinstance(x.get("sha256"),str):yield x
        else:
            for v in x.values():yield from links(v)
    elif isinstance(x,list):
        for v in x:yield from links(v)
def inverse(b,a):
    i=0
    while i<min(len(b),len(a))and b[i]==a[i]:i+=1
    t=0
    while t<min(len(b)-i,len(a)-i)and b[-1-t]==a[-1-t]:t+=1
    x=b[i:len(b)-t if t else len(b)];y=a[i:len(a)-t if t else len(a)]
    need(b[:i]+y+b[i+len(x):]==a and a[:i]+x+a[i+len(y):]==b,"whole inverse")
    return dict(before=pin(b),after=pin(a),offset=i,whole_before_base64=base64.b64encode(b).decode(),whole_after_base64=base64.b64encode(a).decode(),removed_base64=base64.b64encode(x).decode(),inserted_base64=base64.b64encode(y).decode())
def audit(e,a):
    if e=="subprocess.Popen"or e in("os.system","os.fork","os.forkpty")or e.startswith(("socket.connect","os.exec","os.spawn")):raise ValueError("no execution in package producer")
sys.addaudithook(audit)
controller=put("PRODUCER.py",read(q["controller"]));request=put("REQUEST.raw.json",rawq)
try:
    A=module(q["code"]["archive.py"],"record_archive");K=module(q["code"]["checks.py"],"record_checks");D=module(q["code"]["delta.py"],"record_delta")
    H=json.loads(read(q["preparation_handoff"]));R=json.loads(read(H["report"]));Q=json.loads(read(H["request"]))
    need(R["status"]=="PASS_PORTABLE_RECORD_PREPARATION_ONLY"and R["actual_SOURCE"]is None and R["actual3918"]is None,"finite preparation")
    inventory=json.loads(read(H["inputs"]))
    for path,row in inventory.items():
        need(path==row["path"],"original input map")
        need(path not in entries or entries[path]==row,"duplicate identity")
        entries[path]=row
    root=Path(H["report"]["path"]).parent
    original_files=sorted(p.name for p in root.iterdir())
    need(all((root/n).is_file()and not(root/n).is_symlink()for n in original_files),"complete preparation outputs")
    for name in original_files:read(path_pin(root/name))
    jobrows={}
    for label,item in q["preparation_jobs"].items():
        jobrows[label]=K.authority(read,path_pin,item["directory"],item["exit_code"])
    need(jobrows["preparation_v1"]["exit_code"]!=0 and jobrows["preparation_v2"]["exit_code"]==0,"preserved first adapter failure and actual success")
    repairs={}
    for label,pair in q["preparation_repairs"].items():repairs[label]=inverse(read(pair["before"]),read(pair["after"]))
    repairs["actual_runtime_request"]=inverse(jobrows["preparation_v1"]["whole_six_utf8"]["request.json"].encode(),jobrows["preparation_v2"]["whole_six_utf8"]["request.json"].encode())
    for path in q["explicit_original_extra_paths"]:read(path_pin(path))
    authorities=put("PREPARATION_ACTUAL_AUTHORITIES_AND_REPAIRS.json",dict(jobs=jobrows,whole_repairs=repairs))
    read(authorities)
    read(q["adapter_check"])
    for extra in q["extra_records"]:read(extra)
    for name,e in q["code"].items():
        b=read(e)
        if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec")
        put(name,b,True)
    counts=json.loads(read(H["source_delta"]))["after_counts"]
    need(counts==dict(functions=4415,blocks=44880,instructions=210595,external_calls=24280),"exact current counts")
    patch=dict(schema="heptatorch.current96.complex32-float8.patch.v1",parent_commit=q["parent_commit"],parent_package_tree=q["parent_package_tree"],
        prepared_report=H["report"],preparation_request=H["request"],preparation_authorities=authorities,
        source_delta=H["source_delta"],client_delta=H["client_delta"],final_source_index=H["final_source_index"],
        base_assembled_files=Q["base_assembled_files"],native=ident(H["native"]),native_record=H["native"],
        counts=counts,limits=D.LIMITS,recorded3918=q["recorded3918"],actual_SOURCE=None,full_PyTorch_qualification=False)
    if q["recorded3918"]is not None:
        adapter=module(q["code"]["recorded3918.py"],"additional3918")
        source={r:read(e)for r,e in json.loads(read(H["final_source_index"]))["source82"].items()}
        ix=json.loads(read(H["final_source_index"]));clients={k:{r:read(e)for r,e in ix[f].items()}for k,f in(("canonical","canonical_client14"),("matching","client14"))}
        result3918=adapter.verify(read,path_pin,q["recorded3918"],source,clients,ident(H["native"]))
        need(result3918["cases"]==result3918["passed"]==3918,"actual original3918")
        for e in links(json.loads(read(q["recorded3918"]))):read(e)
        if q.get("recorded3918_inputs")is not None:
            extra=json.loads(read(q["recorded3918_inputs"]))
            for path,e in extra.items():
                need(path==e["path"],"additional3918 full input identity")
                read(e)
        put("RECORDED3918_REVIEW.json",result3918)
    for e in links(patch):read(e)
    patch_pin=put("PATCH.json",patch,True)
    record_pins=put("INPUT_RECORDS_BEFORE_ARCHIVE.json",entries)
    metric=dict(source_paths=len(entries),source_bytes=sum(e["bytes"]for e in entries.values()),
        unique_records=len({(e["bytes"],e["sha256"])for e in entries.values()}),
        unique_record_bytes=sum(s for s,h in{(e["bytes"],e["sha256"])for e in entries.values()}))
    print(json.dumps(dict(stage="exact_record_inputs",**metric)),flush=True)
    original_entry_count=len(entries)
    envelope,table=A.pack(dict(entries),read,O/"chunk-scratch",lambda n,b:put(n,b,True))
    need(len(entries)==original_entry_count,"no hidden archive reads")
    envelope_pin=put("ARCHIVE.json",envelope,True)
    archived=A.Archive(envelope,lambda n:(N/n).read_bytes())
    need(archived.table==table,"complete archive index inverse")
    for key,row in table["records"].items():need(pin(archived.record(key))==ident(row),"complete lossless logical record")
    put("COMPLETE_LOGICAL_RECORD_INDEX.json",table)
    readme="""# Complex32 and float8 finite increment

This package applies seven whole HIA function changes in five existing owners
and the two complete client14 deltas to the exact published Mish assembly.
The original 64-module DAG, 4415 function ABIs, and all fourteen limits remain.

Run from a checkout containing this namespace, with an existing exact Mish
assembly and a new output directory:

    python3 -I -S -B tools/current_runtime/ordinary_current96_complex32_float8_r46_v1/apply.py --base-assembly MISH_ASSEMBLY --output NEW_ASSEMBLY

The command performs finite offline checks. It executes no compiler, linker,
native image, or Torch process. It reconstructs all source82 and both client14
trees; replays the original static, scalar6714, final-six and pure-FP8 checks;
checks all original 64 ELF objects, stack graph, full linker input and native
image; and restores every exact archived record under its content identity.
ORIGINAL_RECORD_PATH_INDEX.json preserves each original path and full identity.

Original runtime jobs and physical receipts remain historical records. They
are not represented as new runs or new inode observations. Original failures
and exact control repairs remain included. The native endpoint is
0387ac47ad90dc1be9f43351cd18f0540fe954d4ba69a130010170a40e7ac508.

The final item clients have two actual 6714/6714 scalar comparisons, and the
six final-client groups contain 5176/5176 exact cases: two680, two444 and
two1464. Their full wire streams and Owner records remain original. The
32190 conversion observations are fixed-reference records only; no public
Tensor.to implementation or later .to image is part of this package.
Original3918 status is explicit in PATCH.json and REPORT.json and is never
inferred from another native image. SOURCE admission and full PyTorch
qualification remain null/false.

PACKAGING_PRODUCER.py and PACKAGING_REQUEST.raw.json preserve the actual
producer and its original private input bindings. The portable entry is
apply.py. ARCHIVE.json binds strict zlib/base64 parts of at most48000 bytes;
all decoded records retain their original complete byte identities.
"""
    put("README.md",readme.encode(),True)
    put("PACKAGING_PRODUCER.py",read(q["controller"]),True)
    put("PACKAGING_REQUEST.raw.json",rawq,True)
    manifest=dict(schema="heptatorch.current96.complex32-float8.package-manifest.v1",files=dict(sorted(written.items())))
    mf=put("PACKAGE_MANIFEST.json",manifest,True)
    lock=dict(schema="heptatorch.current96.complex32-float8.lock.v1",parent_commit=q["parent_commit"],parent_package_tree=q["parent_package_tree"],
        manifest=ident(mf),entry=written["apply.py"],patch=ident(patch_pin),archive=ident(envelope_pin),
        source_delta=ident(H["source_delta"]),client_delta=ident(H["client_delta"]),native=ident(H["native"]),
        declared_resources=q["declared_cli_resources"],actual_SOURCE=None,full_PyTorch_qualification=False)
    lp=put("LOCK.json",lock,True)
    need(set(p.relative_to(N).as_posix()for p in N.rglob("*")if p.is_file())==set(written),"complete physical package membership")
    for rel,h in written.items():need(pin((N/rel).read_bytes())==h,"physical final content")
    file_rows={rel:dict(path=str(N/rel),**h,git_blob_sha1=hashlib.sha1(b"blob "+str(h["bytes"]).encode()+b"\0"+(N/rel).read_bytes()).hexdigest())for rel,h in sorted(written.items())}
    physical_index=put("PHYSICAL_FILES_INDEX.json",file_rows)
    cli=dict(host=q["host"],executable=q["python"],args=["-I","-S","-B",str(N/"apply.py"),"--base-assembly",q["base_assembly"],"--output",q["declared_cli_output"]],
        env={},nice=0,timeout_seconds=q["declared_cli_resources"]["timeout_seconds"],memory_max_bytes=q["declared_cli_resources"]["memory_max_bytes"],
        idempotency_key=q["declared_cli_key"])
    cli_pin=put("DECLARED_CLI_LAUNCH_UNEXECUTED.json",cli)
    record_index=put("COMPLETE_ORIGINAL_INPUTS.json",entries)
    physical_receipts=put("CURRENT_PRODUCER_READ_RECEIPTS.json",receipts)
    # Compact exact public-file transport; original package members remain unchanged.
    transport={rel:dict(**h,whole_utf8=(N/rel).read_bytes().decode())for rel,h in sorted(written.items())}
    allraw=enc(transport);segments=[]
    for offset in range(0,len(allraw),524288):
        raw=allraw[offset:offset+524288]
        d=A.payload(raw,"package-segment-%05d"%len(segments),lambda n,b:put("transport/"+n,b))
        segments.append(dict(offset=offset,**d))
    tindex=put("TRANSPORT_INDEX.json",dict(schema="heptatorch.exact-public-files.segmented.v1",decoded=pin(allraw),files=len(written),segments=segments))
    tenv=A.payload((O/"TRANSPORT_INDEX.json").read_bytes(),"transport-index",lambda n,b:put("transport/"+n,b))
    tenvpin=put("TRANSPORT_ENVELOPE.json",dict(index=tenv,index_path=tindex,part_root=str(O/"transport"),package_files=len(written)))
    report=put("REPORT.json",dict(status="PASS_PORTABLE_PACKAGE_PREPARED_ONLY",namespace=q["namespace"],physical_files=len(written),
        physical_bytes=sum(x["bytes"]for x in written.values()),archive_metrics=metric,envelope=envelope,
        source_paths=envelope["source_paths"],unique_records=envelope["records"],full_archive_inverse=True,
        preparation=H["report"],preparation_authorities=authorities,original_input_count=len(entries),
        source_counts=counts,native=ident(H["native"]),actual3918=q["recorded3918"],actual_SOURCE=None,
        declared_cli_actual=None,compiler_executed=False,native_executed=False,Torch_executed=False))
    h=put("HANDOFF.json",dict(status="PASS_PORTABLE_PACKAGE_PREPARED_ONLY",namespace=q["namespace"],namespace_root=str(N),
        controller=controller,request=request,report=report,manifest=mf,lock=lp,physical_index=physical_index,
        complete_original_inputs=record_index,current_read_receipts=physical_receipts,transport=tenvpin,
        prepared_input=H["report"],original_authorities=authorities,declared_cli=cli_pin,declared_cli_actual=None,
        native=ident(H["native"]),final_source_index=H["final_source_index"],actual3918=q["recorded3918"],actual_SOURCE=None))
    print(json.dumps(dict(status="PASS_PORTABLE_PACKAGE_PREPARED_ONLY",handoff=h,physical_files=len(written),physical_bytes=sum(v["bytes"]for v in written.values()),source_paths=envelope["source_paths"]),sort_keys=True),flush=True)
except BaseException as e:
    put("FAILURE.json",dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),inputs=entries))
    raise
