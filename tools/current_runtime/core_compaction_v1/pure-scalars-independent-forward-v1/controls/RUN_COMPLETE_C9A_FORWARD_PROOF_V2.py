"""Whole c9a source inverse and independent forward-consumer verification."""
import argparse, collections, importlib.util, json, os, resource, signal
import stat, sys, time, traceback, zlib
from pathlib import Path
import FORWARD_TOTAL_SCALAR_CHECK as C

ZPIN={"bytes":240273,"sha256":"ca56b850890bc324dc7bddab4f49b4c75c4c3f95bbaef7c5cbb1538fba20c7c6"}
JPIN={"bytes":2312390,"sha256":"dc43ae7ed24780b59ba04a0e6692bd811641397bec8e348e4ff1a10d46dc64a6"}
VMPIN={"bytes":7092,"sha256":"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"}
BPIN={"bytes":18797,"sha256":"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"}
CHECKPIN={"bytes":12145,"sha256":"ceee3c9bc0481a07e93754171b3f99074d706fe5474f0d6542c659ac908f1f5d"}
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
FIXED={"VM":Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/root-frozen/tools/current_runtime/core_compaction_v1/dead-parameters/ORIGINAL_SOURCE_VM.py"),
       "builder":ROOT/"source/recovered9d0b/package/tools/current_runtime/build.py",
       "build":ROOT/"owner/native9d0b-local-v1/cold/build.json",
       "runtime":ROOT/"owner/native9d0b-local-v1/cold/runtime.hepta"}
SOURCE=ROOT/"core-pure-scalars-v1"
READS={}

def dump(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def nine(s):
    return {n:int(getattr(s,"st_"+n)) for n in
            ("dev","ino","mode","uid","gid","size","mtime_ns","ctime_ns","nlink")}
def whole(path,want=None):
    path=Path(path);before=path.lstat()
    C.need(stat.S_ISREG(before.st_mode),"INPUT_ENTITY",str(path))
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);chunks=[]
        while True:
            b=os.read(fd,1024*1024)
            if not b:break
            chunks.append(b)
        raw=b"".join(chunks);end=os.fstat(fd)
    finally:os.close(fd)
    C.need(nine(before)==nine(a)==nine(end)==nine(path.lstat()),
           "INPUT_CHANGED","stable open/full read/EOF "+str(path))
    if want is not None:C.exact(raw,want,str(path))
    rec={"path":str(path),"pin":C.pin(raw),"physical":nine(a),"whole_read_EOF":True}
    if str(path) in READS:C.need(READS[str(path)]==rec,"INPUT_CHANGED","full reread "+str(path))
    else:READS[str(path)]=rec
    return raw
def module(name,path,pin):
    raw=whole(path,pin);s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def replace_one(raw,old,new,label):
    C.need(raw.count(old)==1,"BODY_LOCATION",label);return raw.replace(old,new,1)
def structural(parsed):
    return {k:parsed[k] for k in ("imports","signatures","exports","calls","functions","blocks")}
def mutate_once(raw,old,new):
    return replace_one(raw,old,new,"negative-control exact edit")
def controls(rows,VM,before_runtime,after_runtime,before_units,after_units):
    row=next(r for r in rows if r["function"]=="rankn_write_query")
    a=row["complete_before_utf8"].encode();b=row["complete_after_utf8"].encode()
    tests=[]
    tests.append(("checked-overflow",a.replace(b"v36:u64 = int.add.wrap",b"v36:u64 = int.add.checked",1),b,"TOTAL_OPCODE"))
    div=mutate_once(a,b'v35:u64 = const() {"value":664}',b'v35:u64 = const() {"value":0}')
    div=mutate_once(div,b"v36:u64 = int.add.wrap(v1,v35)",b"v36:u64 = int.div.wrap(v1,v35)")
    tests.append(("division-zero",div,b,"TOTAL_OPCODE"))
    load=mutate_once(a,b"v36:u64 = int.add.wrap(v1,v35)",b"v36:u8 = buffer.load(s,v35)")
    tests.append(("potential-bounds-read",load,b,"TOTAL_OPCODE"))
    call=mutate_once(a,b"v36:u64 = int.add.wrap(v1,v35)",
                     b'v36:u64 = call(s,v1,v35) {"function":"putw"}')
    tests.append(("observable-call",call,b,"TOTAL_ATTRIBUTES"))
    badliteral=mutate_once(a,b'v35:u64 = const() {"value":664}',
                          b'v35:u64 = const() {"value":18446744073709551616}')
    tests.append(("u64-literal-overflow",badliteral,b,"TOTAL_LITERAL"))
    wrongtype=mutate_once(a,b"v36:u64 = int.add.wrap(v1,v35)",b"v36:u8 = int.add.wrap(v1,v35)")
    tests.append(("non-total-narrow-result",wrongtype,b,"TOTAL_TYPES"))
    terminal_a=mutate_once(a,b"  ret(v94)\n",b"  ret(v36)\n")
    terminal_b=mutate_once(b,b"  ret(v94)\n",b"  ret(v36)\n")
    tests.append(("deleted-result-returned",terminal_a,terminal_b,"FORWARD_REACHES_TERMINAL"))
    use_a=mutate_once(a,b"call(o,at,v13)",b"call(o,at,v36)")
    use_b=mutate_once(b,b"call(o,at,v13)",b"call(o,at,v36)")
    tests.append(("deleted-result-stored-via-retained-call",use_a,use_b,"FORWARD_REACHES_RETAINED"))
    arithmetic_a=mutate_once(a,b"int.add.wrap(v43,v93)",b"int.add.wrap(v36,v93)")
    arithmetic_b=mutate_once(b,b"int.add.wrap(v43,v93)",b"int.add.wrap(v36,v93)")
    tests.append(("deleted-result-reaches-retained-arithmetic",arithmetic_a,arithmetic_b,"FORWARD_REACHES_RETAINED"))
    result=[]
    for name,mb,ma,want in tests:
        bp=C.pin(mb);ap=C.pin(ma)
        C.need(bp!=row["before"] or ap!=row["after"],"MUTANT","changed actual source")
        # Fresh complete file pins are recomputed too; refusal is semantic, not a stale pin.
        ur=C.pin(replace_one(before_units[row["unit"]],a,mb,name))
        ua=C.pin(replace_one(after_units[row["unit"]],b,ma,name))
        rr=C.pin(replace_one(before_runtime,a,mb,name));ra=C.pin(replace_one(after_runtime,b,ma,name))
        try:C.check_deletion(mb,ma,bp,ap,VM,row["removed_ordinals"])
        except C.SemanticRefusal as exc:
            C.need(exc.code==want and exc.code!="PIN","MUTANT_REASON",name+": "+str(exc))
            result.append({"name":name,"function":row["function"],"complete_before_utf8":mb.decode(),
                           "complete_after_utf8":ma.decode(),"updated_before_function_pin":bp,
                           "updated_after_function_pin":ap,"updated_before_unit_pin":ur,
                           "updated_after_unit_pin":ua,"updated_before_runtime_pin":rr,
                           "updated_after_runtime_pin":ra,"rejection_code":exc.code,
                           "rejection":str(exc),"whole_pin_gates_passed":True})
        else:raise AssertionError("semantic mutant accepted: "+name)
    # A different correct literal in a genuinely dead slice must still be accepted.
    pa=mutate_once(a,b'v35:u64 = const() {"value":664}',b'v35:u64 = const() {"value":665}')
    positive=C.check_deletion(pa,b,C.pin(pa),C.pin(b),VM,row["removed_ordinals"])
    positive.update(name="nonpinned-valid-dead-literal",complete_before_utf8=pa.decode(),
                    complete_after_utf8=b.decode(),before=C.pin(pa),after=C.pin(b))
    witnesses=[]
    def observe(name,texts,inputs):
        vm=VM.VM(texts);copied=[bytearray(x) if isinstance(x,bytearray) else x for x in inputs]
        try:
            value=vm.run(name,copied)
            out={"status":"returned","value":value}
        except (VM.SourceTrap,AssertionError) as exc:
            out={"status":"trapped","exception":type(exc).__name__,"message":str(exc)}
        out.update(buffers=[list(x) for x in copied if isinstance(x,bytearray)],
                   stores=vm.stores,steps=vm.steps)
        return out
    def pair(name,body,removed,params,values,expected):
        head="fn witness("+params+") -> (u64) effects(read,write,trap) entry(start)\nblock start("+params+")\n"
        old=head+body+'  z:u64 = const() {"value":0}\n  ret(z)\nend\n'
        new=head+removed+'  z:u64 = const() {"value":0}\n  ret(z)\nend\n'
        x=observe("witness",{"witness":old},values);y=observe("witness",{"witness":new},values)
        C.need((x["status"],y["status"])==expected,"WITNESS",name)
        witnesses.append({"name":name,"scope":"isolated exact original VM opcode witness; not a full production-call run",
                          "complete_before":old,"complete_after":new,
                          "input_scalars":[x for x in values if not isinstance(x,bytearray)],
                          "input_buffers":[list(x) for x in values if isinstance(x,bytearray)],
                          "before":x,"after":y})
    pair("checked overflow matters",'  x:u64 = int.add.checked(a,b)\n',"","a:u64,b:u64",[(1<<64)-1,664],("trapped","returned"))
    pair("zero divisor matters",'  x:u64 = int.div.wrap(a,b)\n',"","a:u64,b:u64",[7,0],("trapped","returned"))
    pair("read bounds matters",'  x:u8 = buffer.load(s,p)\n',"","s:mutbuf,p:u64",[bytearray(),664],("trapped","returned"))
    pair("invalid literal matters",'  x:u64 = const() {"value":18446744073709551616}\n',"","",[],("trapped","returned"))
    # An actual observable write remains even if its scalar return value is unused.
    callee="fn write(s:mutbuf) -> (u64) effects(write,trap) entry(start)\nblock start(s:mutbuf)\n  p:usize = const() {\"value\":0}\n  v:u8 = const() {\"value\":7}\n  _ = buffer.store(s,p,v)\n  z:u64 = const() {\"value\":0}\n  ret(z)\nend\n"
    h="fn witness(s:mutbuf) -> (u64) effects(write,trap) entry(start)\nblock start(s:mutbuf)\n"
    old=h+'  x:u64 = call(s) {"function":"write"}\n  z:u64 = const() {"value":0}\n  ret(z)\nend\n'
    new=h+'  z:u64 = const() {"value":0}\n  ret(z)\nend\n'
    x=observe("witness",{"witness":old,"write":callee},[bytearray([0])])
    y=observe("witness",{"witness":new,"write":callee},[bytearray([0])])
    C.need(x["buffers"]==[[7]] and y["buffers"]==[[0]],"WITNESS","unused call result can hide observable writes")
    witnesses.append({"name":"unused call return does not make the call pure","complete_before":old,
                      "complete_after":new,"complete_callee":callee,"before":x,"after":y})
    return {"updated_pin_negative_controls":result,"nonpinned_positive_control":positive,
            "original_VM_actual_semantic_witnesses":witnesses}

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);args=p.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic();cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
    signal.signal(signal.SIGALRM,lambda *_: (_ for _ in ()).throw(TimeoutError("90 second source-only wall bound")))
    signal.alarm(90)
    try:
        whole(Path(C.__file__),CHECKPIN)
        z=whole(SOURCE/"COMPLETE_SOURCE_RELATION.json.zlib",ZPIN)
        d=zlib.decompressobj();raw=d.decompress(z,JPIN["bytes"]+1)
        C.need(d.eof and not d.unused_data and not d.unconsumed_tail,"ZLIB","one exact complete stream EOF")
        C.exact(raw,JPIN,"original whole producer relation");j=json.loads(raw)
        C.need(j["schema"]=="heptatorch.dead-pure-scalar.complete-source-inverse.v1","SCHEMA","original relation")
        C.need(j["counts"]=={"changed_functions":85,"functions_examined":4428,"operations_examined":208569,"removed_operations":263},
               "CENSUS","fixed original population")
        VM=module("original7092vm",FIXED["VM"],VMPIN)
        B=module("original18797builder",FIXED["builder"],BPIN)
        build=json.loads(whole(FIXED["build"],j["fixed_inputs"]["build"]))
        before=whole(FIXED["runtime"],j["runtime_before"])
        after=whole(SOURCE/"runtime.hepta",j["runtime_after"])
        old=B.parse_source(before);new=B.parse_source(after)
        C.need(structural(old)==structural(new),"AGGREGATE_ABI","all declarations/ABI/calls/blocks remain")
        C.need(list(old["definitions"])==list(new["definitions"]),"FUNCTION_ORDER","complete aggregate function order")
        changed={f["function"]:f for f in j["functions"]}
        C.need(len(changed)==85 and set(changed)<old["definitions"].keys(),"CENSUS","85 unique original functions")
        C.need({n for n in old["definitions"] if old["definitions"][n]!=new["definitions"][n]}==set(changed),
               "COMPLETE_CHANGE_SET","every and only claimed function changes")
        forward=[]
        for name,row in changed.items():
            a=row["complete_before_utf8"].encode();b=row["complete_after_utf8"].encode()
            C.need(old["definitions"][name]==a and new["definitions"][name]==b,"ACTUAL_BODY","whole body equals actual runtime")
            r=C.check_deletion(a,b,row["before"],row["after"],VM,row["removed_ordinals"])
            C.need(r["removed_operations"]==row["removed_operations"],"REMOVAL_CENSUS",name)
            forward.append(r)
        C.need(sum(r["removed_operations"] for r in forward)==263 and
               old["instructions"]-new["instructions"]==263,"CENSUS","all 263 operations accounted")
        forward_all=before;reverse_all=after
        for name,row in changed.items():
            a=row["complete_before_utf8"].encode();b=row["complete_after_utf8"].encode()
            forward_all=replace_one(forward_all,a,b,name);reverse_all=replace_one(reverse_all,b,a,name)
        C.need(forward_all==after and reverse_all==before,"AGGREGATE_INVERSE","complete runtime both directions")
        units=[];bu={};au={};seen={};support_overlaps=[];unit_order=[x["name"] for x in j["units"]]
        C.need(len(set(unit_order))==len(unit_order)==64,"UNITS","complete64 units")
        C.need([x["name"] for x in build["processes"][:-1]]==unit_order or
               [x["name"] for x in build["processes"] if x["name"] in unit_order]==unit_order,
               "BUILD_ORDER","original actual64 process source order")
        C.need(set(B.SUPPORT)=={"rng03","owners"},"SUPPORT_POLICY","exact original builder support set")
        for u in j["units"]:
            name=u["name"];a=whole(FIXED["runtime"].parent/(name+".hepta"),u["before"])
            b=whole(SOURCE/"units"/(name+".hepta"),u["after"])
            pa=B.parse_source(a,unit=True);pb=B.parse_source(b,unit=True)
            C.need(structural(pa)==structural(pb),"UNIT_ABI","all imports/exports/ABI/call edges/blocks "+name)
            rows=[r for r in j["functions"] if r["unit"]==name]
            aa=a;bb=b
            for row in rows:
                f=row["function"];x=row["complete_before_utf8"].encode();y=row["complete_after_utf8"].encode()
                C.need(pa["definitions"][f]==x and pb["definitions"][f]==y,"UNIT_BODY",f)
                aa=replace_one(aa,x,y,f);bb=replace_one(bb,y,x,f)
            C.need(aa==b and bb==a,"UNIT_INVERSE","complete unit both directions "+name)
            C.need(len(rows)==u["changed_functions"] and sum(r["removed_operations"] for r in rows)==u["removed_operations"],
                   "UNIT_CENSUS",name)
            if name in ("rng03","owners","scan3920v1_24"):C.need(a==b,"EXCLUSION",name)
            for f,body in pa["definitions"].items():
                if name not in B.SUPPORT:
                    C.need(f in old["definitions"],"CORE_MEMBERSHIP",f)
                    C.need(body==old["definitions"][f] and pb["definitions"][f]==new["definitions"][f],
                           "CORE_UNIT_BODY",f);seen[f]=seen.get(f,0)+1
                elif f in old["definitions"]:
                    C.need(body==pb["definitions"][f],"SUPPORT_UNCHANGED",f)
                    support_overlaps.append({"support_unit":name,"function":f,"support_body":C.pin(body),
                                             "core_body":C.pin(old["definitions"][f]),"distinct_original_roles_kept":True})
            if name in B.SUPPORT:
                C.need(C.pin(a)["sha256"]==B.SUPPORT[name] and a==b,"SUPPORT_PIN",name)
            bu[name]=a;au[name]=b
            units.append({"name":name,"before":C.pin(a),"after":C.pin(b),"functions":pa["functions"],
                          "removed_operations":pa["instructions"]-pb["instructions"],"whole_forward_and_reverse_equal":True,
                          "imports_exports_ABI_calls_blocks_identical":True,"excluded_unchanged":name in ("rng03","owners","scan3920v1_24")})
        C.need(set(seen)==old["definitions"].keys() and all(n==1 for n in seen.values()),
               "WHOLE_CORE_UNION","every aggregate function has exactly one byte-equal unit body")
        checks=controls(j["functions"],VM,before,after,bu,au)
        for path,rec in list(READS.items()):whole(path,rec["pin"])
        report={"schema":"heptatorch.c9a.independent-forward-total-scalar-proof.v1","status":"PASS",
                "input_relation":JPIN,"input_compressed_relation":ZPIN,"original7092_VM":VMPIN,
                "algorithm":"independent definition-to-consumer BFS with per-block source-order binding; no backward liveness",
                "full_runtime_before":C.pin(before),"full_runtime_after":C.pin(after),
                "whole_runtime_forward_and_reverse_equal":True,"complete_functions":old["functions"],
                "complete_64_units":units,"original_builder_support_policy":B.SUPPORT,
                "same_named_support_bodies_kept_separate":support_overlaps,"forward_function_proofs":forward,"controls":checks,
                "counts":{"changed_functions":85,"removed_operations":263,"units":64,
                          "negative_semantic_controls":len(checks["updated_pin_negative_controls"]),
                          "original_VM_witnesses":len(checks["original_VM_actual_semantic_witnesses"])},
                "complete_actual_input_reads":list(READS.values()),
                "elapsed_seconds":time.monotonic()-start,"cpu_seconds":time.process_time()-cpu,
                "limits":{"CPU_seconds":60,"wall_alarm_seconds":90,"address_space_bytes":2<<30,
                          "RLIMIT_CPU_readback":list(resource.getrlimit(resource.RLIMIT_CPU)),
                          "RLIMIT_AS_readback":list(resource.getrlimit(resource.RLIMIT_AS))},
                "maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                "scope":{"conditional_on_original_typed_HIA_values":True,
                         "whole_c9a_deletion_semantics":True,"VM_steps_intentionally_not_inherited":True,
                         "native_executed":False,"production_Owner_models_executed":False,
                         "full_SOURCE_qualified":False,"aggregate_cgroup_qualification":None}}
        raw=dump(report);(out/"REPORT.json").write_bytes(raw)
        (out/"REPORT.json.zlib").write_bytes(zlib.compress(raw,9))
        print(json.dumps({"status":"PASS","report":C.pin(raw),"elapsed_seconds":report["elapsed_seconds"],
                          "counts":report["counts"]},sort_keys=True),flush=True)
    except BaseException as exc:
        failure={"status":"FAIL","type":type(exc).__name__,"message":str(exc),
                 "traceback":traceback.format_exc(),"elapsed_seconds":time.monotonic()-start,
                 "actual_input_reads":list(READS.values())}
        (out/"FAILURE.json").write_bytes(dump(failure));raise
    finally:signal.alarm(0)
if __name__=="__main__":main()
