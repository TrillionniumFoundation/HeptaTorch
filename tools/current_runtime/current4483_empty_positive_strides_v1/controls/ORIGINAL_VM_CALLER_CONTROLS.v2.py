#!/usr/bin/env python3
"""Complete original-VM caller/invalid/first-trap comparisons for one HIA source edit."""
import ast,gc,gzip,hashlib,importlib.util,json,platform,re,resource,signal,struct,sys,time,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"actual-original-vm-negatives-v1"
START=time.monotonic();CPU=time.process_time()
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def check(b,n,h,label):
    need(pin(b)==dict(bytes=n,sha256=h),label);return b
def timeout(*_):raise TimeoutError("caller control complete batch 120-second wall bound")
signal.signal(signal.SIGALRM,timeout);signal.alarm(120);resource.setrlimit(resource.RLIMIT_CPU,(90,90))
try:resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));AS_APPLIED=True
except(ValueError,OSError):AS_APPLIED=False
OUT.mkdir(mode=0o700);(OUT/"pool").mkdir()
report={"schema":"current4483.empty-positive-strides.original-vm-caller-controls.v1","status":"RUNNING",
 "platform":platform.platform(),"python":sys.version,"cases":[],"construction":[],"files":[],
 "scope":"Complete finite source-VM diagnostics on Mac; no native or Linux cgroup qualification",
 "native_executed":False,"full_SOURCE_admission":False,"Core_gate_grant_issued":False,"full_pytorch_rewrite_complete":False,
 "resource_plan":{"CPU_seconds":90,"wall_seconds":120,"AS_bytes":2147483648,
  "AS_applied":AS_APPLIED,"cgroup_memory_enforced":False,"original_VM_steps_per_instance":20000000},
 "limitations":["Finite controls do not establish universal metadata safety",
  "Only original bounded positive signed-stride empty domain is extended",
  "No actual PyTorch execution","No original native compiler/linker executed"]}
POOL={}
def packed(raw):
    h=pin(raw)["sha256"]
    if h not in POOL:
        b=gzip.compress(raw,compresslevel=1,mtime=0)
        d=zlib.decompressobj(31);back=d.decompress(b)+d.flush()
        need(d.eof and not d.unused_data and not d.unconsumed_tail and back==raw,"full gzip CRC/EOF")
        p="pool/"+h+".gz";(OUT/p).write_bytes(b)
        POOL[h]=dict(path=p,**pin(b),decoded=pin(raw));report["files"].append(POOL[h])
    return POOL[h]
def complete_trace(m):
    return {"steps":m.steps,"calls":dict(m.calls),"blocks":[[a,b,n]for(a,b),n in sorted(m.blocks.items())],
      "returns":m.returns,"stores":m.stores}
def observed(texts,entry,initial,args):
    s=bytearray(initial);m=VM.VM(texts,maximum_steps=20000000);result=None;error=None
    try:result=m.run(entry,[s]+list(args))
    except Exception as e:error={"type":type(e).__name__,"message":str(e),"hia_stack":getattr(e,"hia_stack",None)}
    trace=complete_trace(m);trace.update(entry=entry,args=list(args),result=result,exception=error)
    row={"result":result,"exception":error,"steps":m.steps,"calls":dict(m.calls),
     "input":packed(bytes(initial)),"output":packed(bytes(s)),"trace":packed(enc(trace))}
    return row,bytes(s)
def paired(label,entry,initial,args,expected=(0,0),before_helper=False,readonly=False,trap=False,header=False):
    old,old_state=observed(original,entry,initial,args)
    new,new_state=observed(candidate,entry,initial,args)
    row={"label":label,"entry":entry,"args":list(args),"old":old,"candidate":new,
      "whole_output_state_equal":old_state==new_state,
      "whole_trace_equal":old["trace"]["decoded"]==new["trace"]["decoded"],
      "exception_first_trap_equal":old["exception"]==new["exception"]}
    report["cases"].append(row)
    need(old["exception"]==new["exception"],label+" exact first trap")
    if trap:need(old["exception"] is not None,label+" actual trap required")
    elif header:need(old["exception"] is not None or old["result"]!=0,label+" header rejects incomplete Owner")
    else:
        need(old["exception"] is None,label+" no unexpected exception")
        need((old["result"],new["result"])==expected,label+" expected returns")
    if expected[0]==expected[1] or header or trap:need(old_state==new_state,label+" entire output state equality")
    if readonly:need(old_state==bytes(initial) and new_state==bytes(initial),label+" full readonly state")
    if before_helper:
        need(old["calls"].get("te_empty_contiguous",0)==0 and new["calls"].get("te_empty_contiguous",0)==0,label+" rejects before modified helper")
        need(row["whole_trace_equal"],label+" complete instruction-observation trace equality")
    if len(report["cases"])%20==0:print(json.dumps({"cases":len(report["cases"]),"elapsed":time.monotonic()-START}),flush=True)
    return row
try:
    raw=(ROOT/"runtime.deflate").read_bytes()
    check(raw,2766718,"e4c5ca7a74f857dac71377a53f01ce522f38ac1dfc19b971a3ea164808ae8783","fixed runtime deflate")
    d=zlib.decompressobj(-15);runtime=d.decompress(raw,15674965)+d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail and zlib.crc32(runtime)&0xffffffff==0xf4500a2f,"original complete stream")
    check(runtime,15674964,"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2","runtime")
    vmraw=check((ROOT/"ORIGINAL_SOURCE_VM.py").read_bytes(),7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c","VM")
    before=check((ROOT/"te_empty_contiguous.before.hepta").read_bytes(),1989,"9d831f485d1e552469c59e6d59880aeabd5d3ecee317297374bf0f7081cc4b3a","before")
    after=check((ROOT/"te_empty_contiguous.after.hepta").read_bytes(),1989,"8a4b156422e2e04adeae15cf20bf212a7294cb326c7657dd80a98f60c7e7c372","after")
    oldline=b"  av31:bool = compare.eq(av26,av18)\n";newline=b"  av31:bool = compare.gt(av26,av27)\n"
    need(before.count(oldline)==1 and before.replace(oldline,newline)==after and after.replace(newline,oldline)==before,"exact complete inverse")
    original={m[1].decode():m[0].decode()for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",runtime,re.M)}
    need(len(original)==4483 and original["te_empty_contiguous"].encode()==before,"whole 4483 definitions")
    candidate=dict(original);candidate["te_empty_contiguous"]=after.decode()
    ast.parse(vmraw);sp=importlib.util.spec_from_file_location("fixed_original_negative_vm",ROOT/"ORIGINAL_SOURCE_VM.py")
    VM=importlib.util.module_from_spec(sp);sp.loader.exec_module(VM)
    repraw=check((ROOT/"actual-original-vm-v2/REPORT.json").read_bytes(),46286,"c6ce933fff835705a4790b5181d6d1818280ace376bb2bdf7e71cb4783de0e84","actual complete six-case report")
    upstream=json.loads(repraw);need(upstream["status"]=="PASS_SIX_ORIGINAL_VM_FUNCTIONAL_EMPTY_BACKWARDS" and len(upstream["cases"])==6,"entire cohort")
    def actual_owner(name):
        row=next(r for r in upstream["files"]if r["path"]==name)
        b=(ROOT/"actual-original-vm-v2"/name).read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"upstream packed body")
        de=zlib.decompressobj(31);raw=de.decompress(b)+de.flush()
        need(de.eof and not de.unused_data and not de.unconsumed_tail and pin(raw)==row["decoded"],"upstream complete CRC/SHA/EOF")
        report.setdefault("input_actual_owners",[]).append(row);return bytearray(raw)
    fixture=actual_owner("case-00/candidate-backward.input-owner.gz")
    gradient_fixture=actual_owner("case-00/candidate-backward.output-owner.gz")
    mut=VM.VM(original,maximum_steps=20000000)
    def address(s,kind,n):return mut.run(kind,[s,n])
    def write_word(s,a,v):mut.run("putw",[s,a,v])
    def changed(s,a,v):
        b=bytearray(s);write_word(b,a,v);return b
    canonical=bytearray(fixture)
    for n in(1,2,3):
        a=address(canonical,"rankn_stride_base",n)
        for i,v in enumerate((3,3,1,1,1)):write_word(canonical,a+8*i,v)
    for n in(1,2,3):need(mut.run("rankn_descriptor_valid",[canonical,n])==1,"complete canonical fixture")
    paired("canonical-empty-baseline","te220_empty_admit",canonical,[2,1,3],expected=(1,1),readonly=True)
    # Every axis of each public base/view/seed; mutation is one full u64 word.
    for n in(1,2,3):
        stride=address(canonical,"rankn_stride_base",n)
        for axis in range(5):
            for value in(1<<63,(1<<64)-1):
                paired("public-node-%d-axis-%d-high-%d"%(n,axis,value),"te220_empty_admit",
                  changed(canonical,stride+8*axis,value),[2,1,3],before_helper=True)
    # Produce real private gradient and momentum entities using unchanged HIA operations.
    momentum=bytearray(gradient_fixture);m=VM.VM(original,maximum_steps=20000000)
    mn=m.run("tosgd_new_momentum",[momentum,1,4]);need(mn==5,"original momentum allocation")
    need(m.run("tosgd_momentum_valid",[momentum,mn])==1,"valid constructed momentum")
    report["construction"].append({"role":"momentum","node":mn,"input":packed(bytes(gradient_fixture)),
      "output":packed(bytes(momentum)),"trace":packed(enc(complete_trace(m)))})
    low=bytearray(gradient_fixture);m=VM.VM(original,maximum_steps=20000000)
    shape=m.run("alloc",[low,32])
    for i,v in enumerate((2,0,3,1)):m.run("putw",[low,shape+8*i,v])
    ln=m.run("typed_descriptor",[low,4,shape,0,1,5]);need(ln==5,"original inline gradient allocation")
    dp=m.run("dptr",[low,ln]);inc=m.run("getw",[low,dp+320])
    need(m.run("gradient_reference_retain",[low,ln,inc])==1,"original gradient retain")
    m.run("putw",[low,dp+200,0])
    need(m.run("typedviewinline2776_bound_gradient",[low,ln])==1,"valid constructed inline gradient")
    report["construction"].append({"role":"inline-gradient","node":ln,"input":packed(bytes(gradient_fixture)),
      "output":packed(bytes(low)),"trace":packed(enc(complete_trace(m)))})
    roles=[("high-gradient","typedviewinline2776_previous_bound_gradient",gradient_fixture,4,5),
      ("inline-gradient","typedviewinline2776_bound_gradient",low,ln,4),
      ("momentum","tosgd_momentum_valid",momentum,mn,5)]
    for label,entry,s,n,rank in roles:
        paired(label+"-baseline",entry,s,[n],expected=(1,1),readonly=True)
        stride=address(s,"rankn_stride_base",n)
        for axis in range(rank):
            for value in(1<<63,(1<<64)-1):
                row=paired(label+"-axis-%d-high-%d"%(axis,value),entry,changed(s,stride+8*axis,value),[n],
                  before_helper=True,readonly=True)
                need(row["old"]["calls"].get("u1555_rankn_geometry_count",0)>0,"full original signed-bound geometry executed")
    paired("tb221-baseline","tb221_contiguous",canonical,[1],expected=(1,1),readonly=True)
    stride=address(canonical,"rankn_stride_base",1)
    for axis in range(5):
        for value in(1<<63,(1<<64)-1):
            paired("tb221-axis-%d-high-%d"%(axis,value),"tb221_contiguous",changed(canonical,stride+8*axis,value),[1],readonly=True)
    # Full metadata safety still dominates the newly admitted empty predicate.
    mutations=[("rank-over-64",0,65),("unsupported-dtype",576,3),
      ("geometry-magic",96,0),("geometry-byte-size",112,143),("geometry-wrong-node",120,63),
      ("geometry-wrong-incarnation",128,999),("geometry-wrong-rank",136,64),
      ("geometry-reserved-a",144,1),("geometry-reserved-b",152,1),
      ("dead-descriptor",304,0),("dead-object",240,0),("invalid-tensor",192,0),
      ("invalid-storage",216,0),("invalid-version",224,0),("nonzero-empty-offset",232,2)]
    for n in(1,2,3):
        dp=address(canonical,"dptr",n)
        for label,offset,value in mutations:
            paired("metadata-node-%d-%s"%(n,label),"te220_empty_admit",
              changed(canonical,dp+offset,value),[2,1,3],before_helper=True)
    # Public whole-state validation rejects truncation even if a private callee would not read the tail.
    paired("whole-owner-header-baseline","state_header",canonical,[],expected=(0,0),readonly=True,before_helper=True)
    for cut in(1,7,8,63,64,4095,4096,4103,139263,139264,139279,139280,len(canonical)-1):
        paired("truncated-owner-header-%d"%cut,"state_header",canonical[:cut],[],header=True,readonly=True,before_helper=True)
    # Private entry first traps are compared directly; no catch-to-success transformation.
    for cut in(0,1,7,8,15,16,23,24,63,64):
        paired("private-first-trap-%d"%cut,"te_empty_contiguous",canonical[:cut],[1],trap=True,readonly=True)
    # The ordinary nonempty route never visits the patched helper.
    for strides,answer in(((3,3,1,1,1),1),((1,6,2,1,1),0)):
        s=bytearray(canonical);m=VM.VM(original,maximum_steps=20000000)
        words=[5,5,0,6]+[2,1,3,1,1]+list(strides);geometry=struct.pack("<"+"Q"*len(words),*words)
        wire=geometry+bytes(12)
        n=m.run("rankn_create_from_wire",[wire,s,0,len(geometry),len(geometry),12,0])
        need(n==4 and m.run("rankn_descriptor_valid",[s,n])==1,"real nonempty original descriptor")
        report["construction"].append({"role":"nonempty","strides":strides,"node":n,
          "wire":packed(wire),"output":packed(bytes(s)),"trace":packed(enc(complete_trace(m)))})
        paired("nonempty-"+str(answer),"te_contiguous",s,[n],expected=(answer,answer),readonly=True,before_helper=True)
    # Domain edges retain original geometry limits; these are private predicate controls.
    for label,shape,strides,expected in[
      ("at-product-cap",[262144,0,1,1,1],[7,7,2,1,1],(0,1)),
      ("over-product-cap",[262145,0,1,1,1],[7,7,2,1,1],(0,0)),
      ("max-positive-signed-stride",[2,0,3,1,1],[(1<<63)-1,3,1,1,1],(0,1)),
      ("zero-nonsingleton-stride",[2,0,3,1,1],[0,3,1,1,1],(0,0)),
      ("preserved-singleton-zero-stride",[2,0,3,1,1],[3,3,1,0,1],(1,1))]:
        s=bytearray(canonical);sa=address(s,"rankn_shape_base",1);ta=address(s,"rankn_stride_base",1)
        for i,v in enumerate(shape):write_word(s,sa+8*i,v)
        for i,v in enumerate(strides):write_word(s,ta+8*i,v)
        need(mut.run("rankn_descriptor_valid",[s,1])==1,label+" original metadata valid")
        paired(label,"te_contiguous",s,[1],expected=expected,readonly=True)
    report["fixture_mutation_trace"]=packed(enc(complete_trace(mut)))
    report["covered_cases"]=len(report["cases"])
    need(report["covered_cases"]==149,"fixed complete finite population")
    report["all_five_direct_callers_tested"]=True
    report["status"]="PASS_ALL_FIVE_CALLERS_INVALID_METADATA_FIRST_TRAPS_AND_DOMAIN_EDGES"
except BaseException as exc:
    report["status"]="FAIL";report["exception"]={"type":type(exc).__name__,"message":str(exc),"hia_stack":getattr(exc,"hia_stack",None)}
    raise
finally:
    signal.alarm(0);report["elapsed_seconds"]=time.monotonic()-START;report["cpu_seconds"]=time.process_time()-CPU
    report["maximum_rss_native_units"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report["resource_observed"]={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS))}
    (OUT/"REPORT.json").write_bytes(enc(report))
    print(json.dumps({"status":report["status"],"cases":len(report["cases"]),"report":str(OUT/"REPORT.json"),
      "identity":pin(enc(report)),"elapsed":report["elapsed_seconds"]}),flush=True)
