#!/usr/bin/env python3
"""Read exact4dcf complete HIA bytes and extract full callers; no HIA execution."""
import hashlib,json,os,re,resource,signal,stat,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path("/home/qq/HeptaTorch-work/owner-lowp-clone-memory-format-r74-v1")
SOURCE=Path("/home/qq/HeptaTorch-work/source-f32-rankn-mean-on5af9-r72-v1/result-v1/package/source82/tools/current_runtime/source/runtime.hepta")
SOURCE_PIN={"bytes":16481275,"sha256":"4dcfd0d79523bca6759272e183e1549c72e8260e35f8f8714bbd5696e27b729a"}
OUT=ROOT/"source-caller-closure-v1"
TARGETS=["native_half_contiguous_view_graph_r70_v1","native_half_clone_owned_graph_admit_r70_v1","normalization_cast_layout_valid_r46_v1","normalization_cast_dense_header_r46_v1","normalization_cast_local_r46_v1","normalization_cast_graph_r46_v1","normalization_cast_maybe_direct_r46_v1","normalization_cast_step_r46_v1"]
def need(x,m):
    if not x:raise ValueError(m)
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(s):
    return {k:str(getattr(s,k)) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,expected=None):
    need(all(not q.is_symlink() for q in (p,*p.parents)),"symlink")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"regular")
        with os.fdopen(fd,"rb",closefd=False) as f:b=f.read()
        z=os.fstat(fd);need(physical(a)==physical(z)==physical(p.lstat()),"input changed")
    finally:os.close(fd)
    h=pin(b)
    if expected:need(all(h[k]==v for k,v in expected.items()),"source pin")
    return b,physical(z)
def write(p,b):
    with p.open("xb") as f:f.write(b)
    need(read(p,pin(b))[0]==b,"readback")
def dump(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
    if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
    started=time.monotonic();own,ownphysical=read(Path(__file__))
    b,physical_before=read(SOURCE,SOURCE_PIN)
    rx=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\nblock [\s\S]*?^end\n",re.M)
    bodies={m[1].decode():m[0].decode() for m in rx.finditer(b)}
    need(len(bodies)==4740,"full4740 census")
    calls={n:re.findall(r'"function":"([^"]+)"',v) for n,v in bodies.items()}
    need(all(n in bodies for n in TARGETS),"all target bodies")
    direct={n:[p for p,cs in calls.items() if n in cs] for n in TARGETS}
    chosen=set(TARGETS)
    for xs in direct.values():chosen.update(xs)
    chosen.update(n for n in bodies if re.fullmatch(r"normalization_cast_(?:backward|step|maybe_direct|preflight|direct|seed|contribution|accumulate|copy|leaf|root|selected|admit|finish|retain|incoming)[A-Za-z_0-9]*",n))
    chosen.update(n for n in ("backward_command","normalization_cast_backward_r46_v1","normalization_cast_step_r46_v1","halfclone2806_step","halfclone2806_seed","halfclone2806_chain_check","halfclone2806_node_valid","halfclone2806_backward","halfclone2806_accumulate","typed_autograd217_gradient_structure","native_memory_format_clone","native_memory_format_copy","native_memory_format_copy_values","native_memory_format_record","unifiedhalf2876_previous_command_argument") if n in bodies)
    roots=sorted(chosen);missing=set()
    for n in roots:
        for q in calls[n]:
            if q in bodies:chosen.add(q)
            else:missing.add(q)
    context={"schema":"heptatorch.clone-preserve.full-runtime-caller-context.r74.v1","runtime":pin(b),"all_runtime_functions":4740,"all_runtime_call_sites":sum(map(len,calls.values())),"targets":TARGETS,"all_direct_callers":direct,"selected_roots":roots,"bodies":{n:bodies[n] for n in sorted(chosen)},"calls":{n:calls[n] for n in sorted(chosen)},"missing_declared_callees":sorted(missing)}
    need(not missing,"closed original callees")
    raw=dump(context);need(not OUT.exists(),"fresh output");OUT.mkdir()
    write(OUT/"COMPLETE_CALLERS_CONTEXT.json",raw)
    after,physical_after=read(SOURCE,SOURCE_PIN);need(after==b and physical_before==physical_after,"complete input after")
    report={"schema":"heptatorch.clone-preserve.source-caller-report.r74.v1","status":"PASS_COMPLETE_ORIGINAL_SOURCE_CALLER_EXTRACTION","source":pin(b),"source_physical_before":physical_before,"source_physical_after":physical_after,"controller":pin(own),"controller_physical":ownphysical,"limits":{"CPU_seconds":10,"alarm_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19},"all_runtime_functions":4740,"all_runtime_call_sites":sum(map(len,calls.values())),"all_direct_callers":direct,"selected_full_bodies":len(chosen),"context":pin(raw),"native_executed":False,"HIA_VM_executed":False,"Torch_executed":False,"elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()}
    write(OUT/"REPORT.json",dump(report));print(json.dumps({"status":report["status"],"context":pin(raw),"report":pin(dump(report)),"selected_full_bodies":len(chosen),"all_direct_callers":direct}),flush=True)
if __name__=="__main__":main()
