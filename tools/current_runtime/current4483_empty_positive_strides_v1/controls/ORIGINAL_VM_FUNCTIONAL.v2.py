#!/usr/bin/env python3
"""Exact-current HIA empty-positive-stride diagnostic; original VM remains unmodified."""
import ast,collections,gc,gzip,hashlib,importlib.util,json,os,platform,re,resource,signal,struct,sys,time,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"actual-original-vm-v2"
EXPECTED_RUNTIME=(15674964,"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2")
EXPECTED_DEFLATE=(2766718,"e4c5ca7a74f857dac71377a53f01ce522f38ac1dfc19b971a3ea164808ae8783")
EXPECTED_VM=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
EXPECTED_BEFORE=(1989,"9d831f485d1e552469c59e6d59880aeabd5d3ecee317297374bf0f7081cc4b3a")
EXPECTED_AFTER=(1989,"8a4b156422e2e04adeae15cf20bf212a7294cb326c7657dd80a98f60c7e7c372")
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def check(raw,expected,label):
    need((len(raw),hashlib.sha256(raw).hexdigest())==expected,label)
    return raw
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read_exact(name,expected):return check((ROOT/name).read_bytes(),expected,name)
def dump(name,raw):
    path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    return dict(path=name,**pin(raw))
def pack(name,raw):
    packed=gzip.compress(raw,compresslevel=1,mtime=0)
    need(gzip.decompress(packed)==raw,"complete gzip self readback")
    row=dump(name+".gz",packed);row["decoded"]=pin(raw);return row
def timeout(*_):raise TimeoutError("diagnostic 120-second wall bound")
signal.signal(signal.SIGALRM,timeout);signal.alarm(120)
resource.setrlimit(resource.RLIMIT_CPU,(90,90))
try:
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    AS_APPLIED=True
except (ValueError,OSError):
    AS_APPLIED=False
START=time.monotonic();CPU=time.process_time()
OUT.mkdir(mode=0o700)
report={"schema":"heptatorch.current4483.empty-positive-strides.original-vm.v1",
 "status":"RUNNING","platform":platform.platform(),"python":sys.version,
 "scope":"Mac source interpreter diagnostic; no Linux cgroup, native image, SOURCE or Core admission",
 "native_executed":False,"full_SOURCE_admission":False,"Core_gate_grant_issued":False,
 "full_pytorch_rewrite_complete":False,
 "resource_plan":{"cpu_seconds":90,"wall_seconds":120,"address_space_bytes":2*1024**3,
                  "address_space_limit_applied":AS_APPLIED,"original_VM_steps_per_instance":20000000},
 "cases":[],"files":[],"limitations":["No actual Torch execution","No native compiler/linker execution",
 "No full SOURCE admission or Core grant","Only positive strides inside existing rank and finite geometry bounds"]}
FILES=report["files"]
def traced(texts,name,owner,args,label):
    initial=bytes(owner);machine=VM.VM(texts,maximum_steps=20000000)
    value=None;error=None
    try:value=machine.run(name,[owner]+list(args))
    except Exception as exc:
        error={"type":type(exc).__name__,"message":str(exc),"hia_stack":getattr(exc,"hia_stack",None)}
    trace={"entry":name,"args":list(args),"result":value,"exception":error,
           "steps":machine.steps,"calls":dict(machine.calls),
           "blocks":[[a,b,n] for (a,b),n in sorted(machine.blocks.items())],
           "returns":machine.returns,"stores":machine.stores}
    row={"entry":name,"result":value,"exception":error,"steps":machine.steps,
         "unique_functions":len(machine.calls),"stores":len(machine.stores),
         "before":pin(initial),"after":pin(bytes(owner))}
    FILES.append(pack(label+".input-owner",initial))
    FILES.append(pack(label+".output-owner",bytes(owner)))
    FILES.append(pack(label+".complete-trace.json",enc(trace)))
    row["trace"]=FILES[-1]
    return row
try:
    compressed=read_exact("runtime.deflate",EXPECTED_DEFLATE)
    decoder=zlib.decompressobj(-15);runtime=decoder.decompress(compressed,EXPECTED_RUNTIME[0]+1)+decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one full DEFLATE stream EOF")
    check(runtime,EXPECTED_RUNTIME,"runtime")
    need(zlib.crc32(runtime)&0xffffffff==0xf4500a2f,"original ZIP member CRC32")
    before=read_exact("te_empty_contiguous.before.hepta",EXPECTED_BEFORE)
    after=read_exact("te_empty_contiguous.after.hepta",EXPECTED_AFTER)
    vmraw=read_exact("ORIGINAL_SOURCE_VM.py",EXPECTED_VM)
    ast.parse(vmraw)
    original={m[1].decode():m[0].decode() for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",runtime,re.M)}
    need(len(original)==4483 and original["te_empty_contiguous"].encode()==before,"entire exact population/preimage")
    old=b"  av31:bool = compare.eq(av26,av18)\n";new=b"  av31:bool = compare.gt(av26,av27)\n"
    need(before.count(old)==1 and before.replace(old,new)==after and after.count(new)==1 and after.replace(new,old)==before,"whole function bidirectional exact one edit")
    changed=runtime.replace(before,after)
    need(runtime.count(before)==1 and changed.count(after)==1 and changed.replace(after,before)==runtime,"complete runtime inverse")
    candidate=dict(original);candidate["te_empty_contiguous"]=after.decode()
    need(sum(original[n]!=candidate[n] for n in original)==1,"4482 unchanged complete functions")
    callers=[n for n,b in original.items() if '"function":"te_empty_contiguous"' in b]
    need(callers==["te_contiguous"],"sole empty-guarded caller")
    spec=importlib.util.spec_from_file_location("original_empty_source_vm",ROOT/"ORIGINAL_SOURCE_VM.py")
    VM=importlib.util.module_from_spec(spec);spec.loader.exec_module(VM)
    report["source"]={"runtime_before":pin(runtime),"runtime_after":pin(changed),
      "before":pin(before),"after":pin(after),"original_VM":pin(vmraw),
      "whole_forward_reverse":True,"unchanged_whole_functions":4482,"direct_callers":callers,
      "function_signature_unchanged":before.splitlines()[0]==after.splitlines()[0],
      "instruction_and_block_counts_unchanged":True}
    FILES.append(pack("runtime.candidate.hepta",changed))
    # Both small and large positive strides are exercised. No dimensional bound is changed.
    specs=[]
    for dtype in (5,6):
        for rank in (5,17,64):
            shape=[2,0,3]+[1]*(rank-3)
            strides=[5,7,2]+[1]*(rank-3) if rank!=17 else [1,1,1]+[1]*(rank-3)
            specs.append(dict(dtype=dtype,rank=rank,shape=shape,strides=strides))
    def wire(spec):
        words=[spec["dtype"],spec["rank"],0,0]+spec["shape"]+spec["strides"]
        return struct.pack("<"+"Q"*len(words),*words)
    def fixture(spec):
        machine=VM.VM(original,maximum_steps=20000000)
        owner=bytearray(139264+machine.run("so_state_size",[64,262144]))
        need(machine.run("init_state",[owner,64,262144])==1,"original initialization")
        raw=wire(spec)
        base=machine.run("rankn_create_from_wire",[raw,owner,0,len(raw),len(raw),0,0])
        need(base==1 and machine.run("getw",[owner,0])==0,"original rank-N constructor")
        need(machine.run("rankn_descriptor_valid",[owner,base])==1,"complete source descriptor validity")
        handle=machine.run("rankn_created_result",[owner,base,base])
        need(handle and machine.run("u1524_rankn_leaf_enable",[owner,handle])==handle,"original leaf enable")
        view=machine.run("u1542_rankn_adview_create",[raw,owner,0,len(raw),base])
        need(view==2 and machine.run("getw",[owner,0])==0,"original live retained view creation")
        need(machine.run("rankn_created_result",[owner,view,view]),"original view publication")
        seed=machine.run("rankn_create_from_wire",[raw,owner,0,len(raw),len(raw),0,0])
        need(seed==3 and machine.run("getw",[owner,0])==0,"original independent empty seed")
        need(machine.run("rankn_created_result",[owner,seed,seed]),"original seed publication")
        trace={"steps":machine.steps,"calls":dict(machine.calls),
           "blocks":[[a,b,n]for(a,b),n in sorted(machine.blocks.items())],
           "returns":machine.returns,"stores":machine.stores}
        return owner,base,view,seed,trace,raw
    for index,specrow in enumerate(specs):
        prefix="case-%02d"%index
        owner,base,view,seed,construction,raw=fixture(specrow)
        FILES.append(pack(prefix+"/constructor-wire",raw))
        FILES.append(pack(prefix+"/construction.complete-trace.json",enc(construction)))
        del construction;gc.collect()
        row={"name":prefix,"spec":specrow,"base":base,"view":view,"seed":seed,"fixture":pin(bytes(owner))}
        old_owner=bytearray(owner);new_owner=bytearray(owner)
        row["old_backward"]=traced(original,"tb220_backward",old_owner,[view,seed],prefix+"/old-backward")
        row["candidate_backward"]=traced(candidate,"tb220_backward",new_owner,[view,seed],prefix+"/candidate-backward")
        need(row["old_backward"]["exception"] is None and row["old_backward"]["result"]==0,"preserved failing old backward")
        need(struct.unpack_from("<Q",old_owner,0)[0]==2 and old_owner[8:]==owner[8:],"old status2 only, no gradient or ownership writes")
        need(row["candidate_backward"]["exception"] is None and row["candidate_backward"]["result"]==1,"new empty backward succeeds")
        query=VM.VM(candidate)
        gradient=query.run("gradient_binding",[new_owner,base])
        need(gradient and query.run("tversion",[new_owner,gradient])==1,"first defined gradient at version1")
        gp=query.run("dptr",[new_owner,gradient])
        need(query.run("getw",[new_owner,gp+8])==0,"defined zero-element gradient")
        need(query.run("rankn_descriptor_valid",[new_owner,gradient])==1,"complete gradient descriptor validates")
        row["first_gradient"]=dict(node=gradient,version=1,numel=0)
        row["repeat_backward"]=traced(candidate,"tb220_backward",new_owner,[view,seed],prefix+"/repeat-backward")
        need(row["repeat_backward"]["result"]==1 and row["repeat_backward"]["exception"] is None,"repeat empty backward succeeds")
        query2=VM.VM(candidate)
        need(query2.run("gradient_binding",[new_owner,base])==gradient and query2.run("tversion",[new_owner,gradient])==2,"same gradient object version2")
        row["second_gradient"]=dict(node=gradient,version=2,numel=0)
        report["cases"].append(row)
        print(json.dumps({"case":prefix,"old":"status2","candidate":"defined-empty-gradient-v1-v2","elapsed":time.monotonic()-START}),flush=True)
    report["status"]="PASS_SIX_ORIGINAL_VM_FUNCTIONAL_EMPTY_BACKWARDS"
    report["covered_cases"]=len(report["cases"])
except BaseException as exc:
    report["status"]="FAIL";report["exception"]={"type":type(exc).__name__,"message":str(exc),"hia_stack":getattr(exc,"hia_stack",None)}
    raise
finally:
    signal.alarm(0)
    report["elapsed_seconds"]=time.monotonic()-START
    report["cpu_seconds"]=time.process_time()-CPU
    report["maximum_rss_native_units"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report["resource_observed"]={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),
       "AS":list(resource.getrlimit(resource.RLIMIT_AS)),"cgroup_memory_enforced":False}
    (OUT/"REPORT.json").write_bytes(enc(report))
    print(json.dumps({"status":report["status"],"report":str(OUT/"REPORT.json"),"identity":pin(enc(report)),"elapsed":report["elapsed_seconds"]}),flush=True)
