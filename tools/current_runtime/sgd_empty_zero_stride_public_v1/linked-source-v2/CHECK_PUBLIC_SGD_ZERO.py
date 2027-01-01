#!/usr/bin/env python3
"""Actual current4483 public entry diagnostic; unchanged original integer/byte VM.

This process does not execute Owner allocation/drop, native code, Torch or CI.
A recorded, source-constructed Owner is used as the mutable trial state passed
to the actual runtime entry.  The real Owner step_impl -> entry relationship is
frozen separately; this diagnostic does not grant Owner rollback qualification.
"""
import argparse, ast, collections, gc, gzip, hashlib, importlib.util, json, os
from pathlib import Path
import platform, re, resource, signal, struct, sys, time

RUNTIME0 = (15674964,"c24a42acfaa059d30073dfe17d9342a3bf34867f5bbfd8e7c2c43bbe798211c8")
RUNTIME1 = (15674964,"ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2")
TE_BEFORE = (1989,"8a4b156422e2e04adeae15cf20bf212a7294cb326c7657dd80a98f60c7e7c372")
TE_AFTER = (1989,"c9830bff971f9e16354ec01abd9cb3141e6fd1aa026003903f72179b99f02d62")
VM_PIN = (7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
REPORT_PIN = (46301,"56c5e106be8e538c2628d710deb43161996ea46e4701bc7c17cb9ea2f5be1ef5")
TB_BEFORE = (1910,"e525afebac519dea2ed5be95e78a39e96476c3d4642daf4d9297c2d7aa7aa69c")
FAMILY_GUARD_PIN = (3096,"de2543ec20e0469024000d352ed2cee2cf390d512dead9fdf996fe21372948dc")
OLD = b"  b43:bool = compare.gt(b41,b42)\n"
NEW = b"  b43:bool = compare.ge(b41,b42)\n"
TE_OLD = b"  av31:bool = compare.gt(av26,av27)\n"
TE_NEW = b"  av31:bool = compare.ge(av26,av27)\n"
MAGIC = 3978420459511174216
LEARNING_RATE_F32 = 1056964608
MAX_STEPS = 20000000
RNG_UNIT_PIN = (23515,"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
RNG_PROFILE_PIN = (22314,"f358a398f3c3dfb6b0deb2b6b55e21b6013fd1fc0f9485dd54c413c6bddcda72")
RNG_MANIFEST_PIN = (12252,"99f6c51b1c6cc609e537bb86e869dbfd478def4b7dd6ea09a2a57dd1ff8cc7bb")
RNG_BUILDER_PIN = (18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c")
OWNER_PIN = (47552,"fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb")

def need(ok, message):
    if not ok: raise AssertionError(message)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def pair(raw): return (len(raw),hashlib.sha256(raw).hexdigest())
def enc(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def checked(raw, wanted, label):
    need(pair(raw)==tuple(wanted),"fixed complete identity: "+label)
    return raw

def physical(path):
    s=path.stat()
    return {"dev":s.st_dev,"ino":s.st_ino,"mode":s.st_mode,"nlink":s.st_nlink,
            "uid":s.st_uid,"gid":s.st_gid,"size":s.st_size,
            "mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}

def source_graph(text):
    fs={m[1].decode():m[0].decode() for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",text,re.M)}
    need(len(fs)==4483,"exact current4483 complete function population")
    return fs

def forbid(event,args):
    if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn") or event.startswith("socket."):
        raise PermissionError("source-only diagnostic forbids process/network: "+event)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--case",type=int,choices=range(6),required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--source-profile",choices=("original4483-only","linked-rng03"),default="original4483-only")
    p.add_argument("--rng-package",type=Path)
    a=p.parse_args()
    need((a.source_profile=="linked-rng03")==bool(a.rng_package),"explicit linked-source package role")
    resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    try: os.nice(max(0,19-os.nice(0)))
    except OSError: raise
    signal.signal(signal.SIGALRM,lambda *_: (_ for _ in ()).throw(TimeoutError("original 120-second worker wall")))
    signal.alarm(120)
    sys.addaudithook(forbid)
    began=time.monotonic(); cpu=time.process_time()
    a.output.mkdir(parents=True,exist_ok=False,mode=0o700)
    report={"schema":"heptatorch.current4483.public220-to229.zero-stride.source-diagnostic.v2",
            "source_profile":a.source_profile,
            "status":"RUNNING","case":a.case,"native_executed":False,"Torch_executed":False,
            "Owner_allocation_or_rollback_executed":False,"aggregate_memory_qualification":False,
            "SOURCE_admission":False,"Core_gate_grant_issued":False,"new_declaration_qualification":False,
            "global_default_qualifications":0,"explicit_R53_current110_same_nonadditive_qualifications":2,
            "resource_plan":{"cpu_seconds":90,"wall_seconds":120,"address_space_bytes":2147483648,
                             "nice":19,"original_VM_steps_per_instance":MAX_STEPS},
            "platform":platform.platform(),"python":sys.version,"files":[],"observations":[],
            "limits":["Original integer/byte VM only; no host intrinsic cut.",
                      "Entry receives valid recorded mutable trial state; outer Owner allocation/drop/rollback not interpreted.",
                      "Finite six recorded layouts; no general SGD or PyTorch contract qualification."]}
    inputs={}
    executed=set()
    def emit(name, raw, packed=False):
        q=a.output/name; q.parent.mkdir(parents=True,exist_ok=True)
        body=gzip.compress(raw,compresslevel=6,mtime=0) if packed else raw
        if packed: need(gzip.decompress(body)==raw,"complete gzip readback")
        with q.open("xb") as f: f.write(body); f.flush(); os.fsync(f.fileno())
        need(q.read_bytes()==body,"whole output file readback")
        row={"path":name,**identity(body)}
        if packed: row["decoded"]=identity(raw)
        report["files"].append(row)
        return row
    def frozen(path,wanted=None):
        before=physical(path); raw=path.read_bytes(); after=physical(path)
        need(before==after,"input physical version stable")
        if wanted: checked(raw,wanted,str(path))
        inputs[str(path)]={"before":before,"after":after,**identity(raw)}
        return raw
    def trace_of(m,name,values,result,error):
        executed.update(m.calls)
        return {"entry":name,"argument_roles":values,"result":result,"exception":error,
                "steps":m.steps,"calls":dict(m.calls),
                "blocks":[[n,b,c] for (n,b),c in sorted(m.blocks.items())],
                "returns":m.returns,"stores":m.stores,
                "store_trace_buffer_identity_limit":"Original VM records byte offset/before/after without buffer identity; complete per-buffer before/after images are separately preserved."}
    def snapshot(texts,owner,label):
        before=bytes(owner); m=VM.VM(texts,maximum_steps=MAX_STEPS)
        values={"status":m.run("getw",[owner,0]),"family":m.run("ua_family",[owner])}
        for n,node in (("base",1),("view",2),("seed",3)):
            d=m.run("dptr",[owner,node])
            values[n]={"node":node,"descriptor":d,"handle":m.run("getw",[owner,d+192]),
                       "numel":m.run("getw",[owner,d+8]),"dtype":m.run("getw",[owner,d+576]),
                       "version":m.run("tversion",[owner,node])}
        g=m.run("gradient_binding",[owner,1]); values["gradient"]=g
        if g:
            d=m.run("dptr",[owner,g])
            values["gradient_details"]={"descriptor":d,"numel":m.run("getw",[owner,d+8]),
                                        "version":m.run("tversion",[owner,g]),
                                        "valid":m.run("rankn_descriptor_valid",[owner,g])}
        need(before==bytes(owner) and not m.stores,"all actual snapshot source calls read-only")
        emit(label+".complete-trace.json.gz",enc(trace_of(m,"snapshot",{"owner":identity(before)},values,None)),True)
        return values
    def frame(words):
        need(len(words)==8,"exact eight-word record")
        return struct.pack("<12Q",MAGIC,1,96,1,*words)
    def invoke(texts,owner,request,label):
        m=VM.VM(texts,maximum_steps=MAX_STEPS)
        output=bytearray(256)
        # step's tensor scratch is actually 5056 bytes; the tested 220/229 path
        # must leave the complete distinct scratch buffer unchanged.
        scratch=bytearray(5056)
        originals=(bytes(owner),bytes(output),bytes(scratch),bytes(request))
        result=None;error=None
        try: result=m.run("entry",[request,output,owner,scratch])
        except Exception as e:
            error={"type":type(e).__name__,"message":str(e),"hia_stack":getattr(e,"hia_stack",None)}
        after=(bytes(owner),bytes(output),bytes(scratch),bytes(request))
        for role,before,end in zip(("trial-owner","response-buffer","scratch","request"),originals,after):
            emit(label+"."+role+".before.gz",before,True)
            emit(label+"."+role+".after.gz",end,True)
        need(after[2]==originals[2] and after[3]==originals[3],"request immutable and unused scratch unchanged")
        tr=trace_of(m,"entry",{"request":identity(request),"response_capacity":256,"scratch_capacity":5056,
                   "four_buffer_roles_disjoint":True},result,error)
        tr["all_before"]=[identity(x) for x in originals];tr["all_after"]=[identity(x) for x in after]
        row={"label":label,"result":result,"exception":error,"steps":m.steps,
             "reply_words":list(struct.unpack_from("<8Q",output)),
             "state_status":struct.unpack_from("<Q",owner)[0],
             "state_family_word":struct.unpack_from("<Q",owner,4088)[0],
             "calls":dict(m.calls),"blocks":[[n,b,c] for (n,b),c in sorted(m.blocks.items())],
             "trial_before":identity(originals[0]),"trial_after":identity(after[0])}
        row["complete_trace"]=emit(label+".complete-trace.json.gz",enc(tr),True)
        report["observations"].append(row)
        print(json.dumps({"label":label,"result":result,"exception":error,
                          "response_status":row["reply_words"][3],"steps":m.steps,
                          "elapsed":time.monotonic()-began}),flush=True)
        return row
    def predicate(texts,owner,label):
        before=bytes(owner);m=VM.VM(texts,maximum_steps=MAX_STEPS)
        result=None;error=None
        try:result=m.run("tb221_contiguous",[owner,1])
        except Exception as e:error={"type":type(e).__name__,"message":str(e),"hia_stack":getattr(e,"hia_stack",None)}
        need(before==bytes(owner) and not m.stores,"contiguous predicate read-only")
        row={"label":label,"result":result,"exception":error,"owner":identity(before),"steps":m.steps}
        row["trace"]=emit(label+".complete-trace.json.gz",enc(trace_of(m,"tb221_contiguous",{"node":1},result,error)),True)
        report.setdefault("predicate_controls",[]).append(row)
        return row
    try:
        r0=frozen(a.root/"runtime.before.hepta",RUNTIME0)
        te0=frozen(a.root/"te_empty_contiguous.before.hepta",TE_BEFORE)
        te1=frozen(a.root/"te_empty_contiguous.after.hepta",TE_AFTER)
        need(te0.count(TE_OLD)==1 and te0.replace(TE_OLD,TE_NEW)==te1 and te1.replace(TE_NEW,TE_OLD)==te0,"CP151 one whole-function inverse")
        need(r0.count(te0)==1,"exact CP151 old function occurrence")
        r1=r0.replace(te0,te1)
        checked(r1,RUNTIME1,"exact CP151 runtime")
        need(r1.count(te1)==1 and r1.replace(te1,te0)==r0,"CP151 complete runtime inverse")
        original=source_graph(r1)
        tb0=checked(original["tb221_contiguous"].encode(),TB_BEFORE,"original selected body")
        checked(original["tsgd229_step"].encode(),FAMILY_GUARD_PIN,"unchanged complete family guard")
        need(tb0.count(OLD)==1,"one exact stride compare")
        tb1=tb0.replace(OLD,NEW)
        need(tb1.count(NEW)==1 and tb1.replace(NEW,OLD)==tb0,"entire candidate inverse")
        r2=r1.replace(tb0,tb1)
        need(r1.count(tb0)==1 and r2.count(tb1)==1 and r2.replace(tb1,tb0)==r1,"entire runtime stride inverse")
        candidate=source_graph(r2)
        changed=[n for n in original if original[n]!=candidate[n]]
        need(changed==["tb221_contiguous"] and len(original)==len(candidate),"4482 complete bodies unchanged")
        graph={n:sorted(set(re.findall(r'"function":"([^"]+)"',body))) for n,body in original.items()}
        externals=sorted(set(sum(graph.values(),[]))-set(original))
        report["source"]={"runtime0":identity(r0),"CP151_runtime":identity(r1),"candidate_runtime":identity(r2),
                          "before":identity(tb0),"after":identity(tb1),"changed":changed,
                          "function_count":4483,"unchanged_complete_bodies":4482,
                          "whole_runtime_forward_reverse":True,"family_guard_unchanged":True,
                          "external_callees":externals}
        if a.source_profile=="linked-rng03":
            package=a.rng_package
            profile_raw=frozen(package/"PROFILE.json",RNG_PROFILE_PIN)
            manifest_raw=frozen(package/"source82/tools/current_runtime/source/manifest.json",RNG_MANIFEST_PIN)
            builder_raw=frozen(package/"tools/current_runtime/build.py",RNG_BUILDER_PIN)
            rng_raw=frozen(package/"source82/tools/current_runtime/source/units/rng03.hepta",RNG_UNIT_PIN)
            owners_raw=frozen(package/"source82/tools/current_runtime/source/units/owners.hepta",OWNER_PIN)
            profile=json.loads(profile_raw);manifest=json.loads(manifest_raw)
            rng_relative="source82/tools/current_runtime/source/units/rng03.hepta"
            need(profile["files"][rng_relative]=={"bytes":RNG_UNIT_PIN[0],"sha256":RNG_UNIT_PIN[1]},"whole profile fixed original RNG source role")
            need([x for x in manifest["units"] if x["name"]=="rng03"]==[{"name":"rng03","path":"units/rng03.hepta","sha256":RNG_UNIT_PIN[1]}],"exact planned original RNG unit")
            need(profile["builder"]=={"path":"tools/current_runtime/build.py","bytes":RNG_BUILDER_PIN[0],"sha256":RNG_BUILDER_PIN[1]},"actual builder role")
            rng_bodies={m[1].decode():m[0].decode() for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",rng_raw,re.M)}
            exports=re.findall(rb"^exports\(([^)]*)\)$",rng_raw,re.M)
            need(len(exports)==1,"one full module export declaration")
            exported=exports[0].decode().split(",")
            added={}
            for name in ("round_f16","round_bf16"):
                need(name in exported and name in rng_bodies and name not in original and name not in candidate,"actual exported source definition without shadowing")
                body=rng_bodies[name]
                need(not re.findall(r'"function":"([^"]+)"',body),"complete two-root support closure has no callees")
                need(body.startswith("fn "+name+"(") and " -> (u64) effects(read,write,trap) entry(" in body.splitlines()[0],"original external HIA signature")
                added[name]=body
                original[name]=body;candidate[name]=body;graph[name]=[]
            need(len(original)==4485 and len(candidate)==4485,"4483 runtime bodies plus exact two original source definitions")
            report["source"]["linked_semantic_function_count"]=4485
            report["source"]["runtime_function_count_remains"]=4483
            report["source"]["linked_definitions"]={n:identity(b.encode()) for n,b in added.items()}
            report["source"]["external_callees"]=sorted(set(sum(graph.values(),[]))-set(original))
            report["source"]["fixed_original_RNG_module"]=identity(rng_raw)
            report["source"]["RNG_profile_role"]="Only fixed support-file/manifest/builder role is admitted here; this does not transfer the package's runtime or native qualification."
            emit("linked-source/ORIGINAL_rng03.hepta",rng_raw)
            emit("linked-source/ORIGINAL_PROFILE.json",profile_raw)
            emit("linked-source/ORIGINAL_manifest.json",manifest_raw)
            emit("linked-source/ORIGINAL_build.py",builder_raw)
            emit("linked-source/ORIGINAL_owners.hepta",owners_raw)
            emit("linked-source/COMPLETE_TWO_ROOT_CLOSURE.json",enc(added))
        else:
            report["source"]["linked_semantic_function_count"]=4483
            report["source"]["runtime_function_count_remains"]=4483
        emit("SOURCE_RELATION.json",enc({"old":tb0.decode(),"new":tb1.decode(),"forward":{"old":OLD.decode(),"new":NEW.decode()},
             "source":report["source"],"family_guard":original["tsgd229_step"],
             "active_entry":original["entry"],"family_selector":original["ua_frame_family"],
             "modern_dtype_rank":original["r43_sgd_node_valid_v2"]}))
        vmraw=frozen(a.root/"ORIGINAL_SOURCE_VM.py",VM_PIN)
        ast.parse(vmraw)
        spec=importlib.util.spec_from_file_location("unchanged_original_source_vm",a.root/"ORIGINAL_SOURCE_VM.py")
        VM=importlib.util.module_from_spec(spec);spec.loader.exec_module(VM)
        rp=frozen(a.root/"actual-zero-strides-v1/REPORT.json",REPORT_PIN)
        parent=json.loads(rp);case=parent["cases"][a.case]
        need(case["name"]=="case-%02d"%a.case and case["base"]==1 and case["view"]==2 and case["seed"]==3,"fixed six-case identity")
        report["fixture_spec"]=case["spec"]
        file_index={x["path"]:x for x in parent["files"]}
        recorded=[]
        for suffix in ("input-owner","output-owner"):
            rel=case["name"]+"/candidate-backward."+suffix+".gz"
            wanted=file_index[rel];compressed=frozen(a.root/"actual-zero-strides-v1"/rel,(wanted["bytes"],wanted["sha256"]))
            raw=gzip.decompress(compressed)
            checked(raw,(wanted["decoded"]["bytes"],wanted["decoded"]["sha256"]),"full original decoded fixture "+rel)
            emit("fixed-"+suffix+".gz",raw,True);recorded.append(raw)
        before=bytearray(recorded[0])
        initial=snapshot(original,before,"initial-snapshot");report["initial_snapshot"]=initial
        need(initial["family"]==0 and initial["gradient"]==0 and initial["base"]["numel"]==0,"source-created pre-backward fixture")
        backward=frame([220,1,1,initial["view"]["handle"],initial["seed"]["handle"],1,0,0])
        report["frame220"]=list(struct.unpack("<12Q",backward))
        owner=bytearray(before)
        back=invoke(original,owner,backward,"public220-CP151")
        need(back["exception"] is None and back["reply_words"][3]==0 and back["calls"].get("tb220_backward",0)==1,"complete public220 actually succeeds")
        public=snapshot(original,owner,"public220-snapshot");report["public220_snapshot"]=public
        need(public["family"]==220 and public["gradient"]!=0 and public["gradient_details"]["version"]==1 and public["gradient_details"]["numel"]==0 and public["gradient_details"]["valid"]==1,"real public family220 and defined empty gradient")
        sgd=frame([229,1,1,public["base"]["handle"],LEARNING_RATE_F32,0,0,0])
        report["frame229"]=list(struct.unpack("<12Q",sgd))
        old_owner=bytearray(owner)
        old=invoke(original,old_owner,sgd,"public229-original")
        need(old["exception"] is None and old["reply_words"][3]==7 and old["calls"].get("tb221_contiguous",0)>=1 and not old["calls"].get("tsgd229_update",0),"original public refusal at contiguous dependency")
        new_owner=bytearray(owner)
        new=invoke(candidate,new_owner,sgd,"public229-zero-stride-candidate")
        need(new["calls"].get("tsgd229_update",0)==1,"candidate reaches unchanged real updater")
        if a.source_profile=="original4483-only" and case["spec"]["dtype"]==5:
            need(new["exception"] is not None and new["exception"]["type"]=="KeyError" and new["exception"]["message"]=="'round_f16'" and new["calls"].get("round_f16",0)==1,"actual original Half external boundary preserved")
            report["candidate_outcome"]="HALF_REAL_EXTERNAL_ROUND_F16_UNAVAILABLE_IN_UNCHANGED_VM"
        else:
            need(new["exception"] is None and new["reply_words"][3]==0,"selected dtype complete linked original-HIA public SGD succeeds")
            final=snapshot(candidate,new_owner,"candidate-public229-snapshot");report["candidate_snapshot"]=final
            need(final["family"]==220 and final["base"]["version"]==public["base"]["version"]+1 and final["gradient"]==public["gradient"] and final["gradient_details"]==public["gradient_details"],"one base version bump, complete gradient identity retained")
            need(new["calls"].get("tsgd229_value",0)==0 and new["calls"].get("typed_store",0)==0,"zero elements never load/store SGD value payload")
            report["candidate_outcome"]=("HALF" if case["spec"]["dtype"]==5 else "BFLOAT16")+"_PUBLIC220_TO229_COMPLETE_SOURCE_SUCCESS"
        internal=bytearray(recorded[1])
        inside=snapshot(candidate,internal,"internal-family0-snapshot")
        need(inside["family"]==0 and inside["gradient"]!=0,"historical internal-only gradient stays distinguished")
        ir=invoke(candidate,internal,sgd,"public229-internal-family0-negative")
        need(ir["exception"] is None and ir["reply_words"][3]==7 and not ir["calls"].get("tsgd229_update",0),"unchanged bound-family220 guard rejects internal family0 defined-gradient state")
        no_grad=bytearray(before)
        ng=invoke(candidate,no_grad,sgd,"public229-no-gradient-family0")
        need(ng["exception"] is None and ng["reply_words"][3]==0 and not ng["calls"].get("tsgd229_update",0),"legitimate family0 no-gradient skip preserved")
        for number in (1,9223372036854775807,9223372036854775808):
            mutated=bytearray(owner);mut=VM.VM(original,maximum_steps=MAX_STEPS)
            at=mut.run("rankn_stride_base",[mutated,1])
            for axis in range(case["spec"]["rank"]): mut.run("putw",[mutated,at+axis*8,number])
            lab="stride-control-%d"%number
            emit(lab+".mutated-owner.gz",bytes(mutated),True)
            emit(lab+".mutation-complete-trace.json.gz",enc(trace_of(mut,"original-HIA-putw",{"stride":number,"rank":case["spec"]["rank"]},None,None)),True)
            for profile,texts in (("original",original),("candidate",candidate)):
                got=predicate(texts,bytearray(mutated),lab+"-"+profile)
                need(got["exception"] is None and got["result"]==(1 if number<=9223372036854775807 else 0),"positive / signed upper-bound control preserved")
        closure={n:original[n] for n in sorted(executed) if n in original}
        emit("COMPLETE_EXECUTED_ORIGINAL_CLOSURE.json.gz",enc(closure),True)
        emit("COMPLETE_CALL_GRAPH.json.gz",enc(graph),True)
        report["executed_source_functions"]=len(closure)
        report["executed_external_callees"]=sorted(executed-set(original))
        report["status"]="PASS_DIAGNOSTIC_WITH_EXPLICIT_SCOPE_AND_EXTERNAL_BOUNDARY"
    except BaseException as e:
        report["status"]="FAIL"
        report["exception"]={"type":type(e).__name__,"message":str(e),"hia_stack":getattr(e,"hia_stack",None)}
    finally:
        signal.alarm(0)
        for path,row in inputs.items():
            row["final"]=physical(Path(path))
            if row["final"]!=row["before"]:
                report["status"]="FAIL";report.setdefault("input_version_changes",[]).append(path)
        report["input_bindings"]=inputs
        report["elapsed_seconds"]=time.monotonic()-began
        report["cpu_seconds"]=time.process_time()-cpu
        report["maximum_rss_native_units"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        report["resource_observed"]={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),
            "AS":list(resource.getrlimit(resource.RLIMIT_AS)),"nice":os.nice(0),
            "aggregate_cgroup_enforced":False}
        raw=enc(report)
        with (a.output/"REPORT.json").open("xb") as f: f.write(raw);f.flush();os.fsync(f.fileno())
        print(json.dumps({"status":report["status"],"report":str(a.output/"REPORT.json"),"identity":identity(raw),"elapsed":report["elapsed_seconds"]}),flush=True)
    return 0 if report["status"].startswith("PASS_DIAGNOSTIC_") else 1

if __name__=="__main__":raise SystemExit(main())
