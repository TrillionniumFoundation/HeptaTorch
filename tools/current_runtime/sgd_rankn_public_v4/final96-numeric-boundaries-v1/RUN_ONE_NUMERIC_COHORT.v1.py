#!/usr/bin/env python3
"""One predeclared cohort on the original, unchanged 7092-byte HIA VM."""
import argparse, collections, gzip, hashlib, json, os, resource, signal, stat, sys, time, traceback, types
from pathlib import Path
PINS = {
 "COMPLETE_HIA_CLOSURE.json":(445311,"cca5174a612166ea671d9f73d7b8d69d340bb53d4c49c0ba54823faf5e38332b"),
 "PREDECLARED_PLAN.v2.json":(18271,"b70166982f0b87255fa0ead771f8e867302e13fe77ab1d3c9c51efc545e1df19"),
 "INTEGER_IEEE_EXPECTED.v1.py":(10200,"acea83a1081553f85a0f71d0b29a73ded6a81ef83575ea5a2d483aeabcb457b1"),
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "REPORT.json":(44296,"8b089b0406239170a0fc017d04704d11cc6b21eff488080d749ffc7d4ef975e1"),
}
MASK=(1<<64)-1
def need(v,m):
    if not v:raise AssertionError(m)
def identity(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(s):
    return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(path,pin=None):
    need(not path.is_symlink(),"no symlink input")
    with path.open("rb") as f:
        a=physical(os.fstat(f.fileno()));need(stat.S_ISREG(a["st_mode"]),"regular input")
        raw=f.read();b=physical(os.fstat(f.fileno()))
    need(a==b and len(raw)==a["st_size"],"stable complete input")
    h=identity(raw)
    if pin:need((h["bytes"],h["sha256"])==tuple(pin),"fixed bytes "+str(path))
    return raw,{"path":str(path),"content":h,"physical_before":a,"physical_after":b}
def enc(x):return (json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\n").encode()
def save(path,b):
    with path.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    after,ph=read(path);need(after==b,"whole output inverse");return ph
def mod(name,raw,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def main():
    p=argparse.ArgumentParser();p.add_argument("--inputs",required=True);p.add_argument("--cohort",required=True);p.add_argument("--output",required=True);a=p.parse_args()
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(19-os.nice(0))
    def alarm(*_):raise TimeoutError("original 120 second cohort wall boundary")
    signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
    start=time.monotonic();cpu=time.process_time();vm=None;proof=None;fh=None
    record={"schema":"heptatorch.final96.actual-pure-numeric-cohort.v1","status":"FAIL",
            "cohort":a.cohort,"source_VM_only":True,"native_executed":False,"Torch_executed":False,
            "host_numeric_HIA_substitution":False,"runtime_qualification":False,"Owner_qualification":False,
            "public_entry_execution":False,"counter_scope":"one original VM, cumulative original 20M steps for complete cohort"}
    rows=0;mismatches=0;examples=[];raw_hash=hashlib.sha256();raw_bytes=0;proof_lines=0;current=None
    def emit(x):
        nonlocal raw_bytes,proof_lines
        b=enc(x);proof.write(b);raw_hash.update(b);raw_bytes+=len(b);proof_lines+=1
    try:
        root=Path(a.inputs).resolve(strict=True);inputs={};binding={}
        for name,pin in PINS.items():
            inputs[name],binding[name]=read(root/name,pin)
        C=json.loads(inputs["COMPLETE_HIA_CLOSURE.json"]);plan=json.loads(inputs["PREDECLARED_PLAN.v2.json"])
        prior=json.loads(inputs["REPORT.json"])
        need(prior["status"]=="PASS_COMPLETE113_NUMERIC_SOURCE_CLOSURE_ONLY","actual source preparation passed")
        need(C["whole_source"]==prior["source"] and C["whole_source"]["sha256"]==plan["source"]["sha256"],"whole af72 source")
        cohort=[x for x in plan["cohorts"] if x["id"]==a.cohort];need(len(cohort)==1,"one predeclared cohort");cohort=cohort[0]
        need(plan["boundaries"]=={"CPU_seconds":90,"alarm_seconds":120,"outer_seconds":150,"AS_bytes":2147483648,"nice":19,"VM_steps_per_cohort":20000000,"simultaneous_cohorts_max":2},"unchanged original cohort limits")
        V=mod("whole_original_VM",inputs["ORIGINAL_SOURCE_VM.py"],root/"ORIGINAL_SOURCE_VM.py")
        O=mod("independent_integer_expected",inputs["INTEGER_IEEE_EXPECTED.v1.py"],root/"INTEGER_IEEE_EXPECTED.v1.py")
        oracle_known=O.selfcheck();texts={}
        for name,r in C["functions"].items():
            b=r["source"].encode("ascii");need(identity(b)==r["content"],"whole source body "+name)
            parsed=V.parse(r["source"]);need(parsed["name"]==name,"fixed original parse")
            callees={i[4]["function"] for block in parsed["blocks"].values() for i in block["code"] if i[0]=="op" and i[2]=="call"}
            need(callees==set(r["callees"]) and callees<=C["functions"].keys(),"whole all-branch source closure")
            texts[name]=r["source"]
        need(len(texts)==44 and C["functions"]["round_f16"]["unit"]=="rng03","whole actual provider closure")
        vm=V.VM(texts,maximum_steps=20_000_000)
        fh=(out/"COMPLETE_PROOF.jsonl.gz").open("xb");proof=gzip.GzipFile(filename="",mode="wb",fileobj=fh,mtime=0)
        emit({"kind":"header","plan":binding["PREDECLARED_PLAN.v2.json"]["content"],"cohort":cohort,
              "source":C["whole_source"],"closure":binding["COMPLETE_HIA_CLOSURE.json"]["content"],
              "expected_values":binding["INTEGER_IEEE_EXPECTED.v1.py"]["content"],"VM":binding["ORIGINAL_SOURCE_VM.py"]["content"],
              "preparation":binding["REPORT.json"]["content"],"known_integer_checks":oracle_known,
              "numerical_rows_are_finite_matrix_not_universal_f32_f64":True})
        def observe(label,invocations,extra=None):
            nonlocal rows,mismatches,current
            current={"index":rows,"label":label,"invocations":[{"function":n,"arguments_hex":[hex(v) for v in args],"expected_hex":hex(want)} for n,args,want in invocations]}
            before_steps=vm.steps;before_calls=vm.calls.copy();before_blocks=vm.blocks.copy()
            need(not vm.returns and not vm.stores and not vm.stack,"clean trace boundary")
            actual=[]
            for name,args,wanted in invocations:
                got=vm.run(name,args);need(type(got) is int and 0<=got<=MASK,"u64 result")
                actual.append(got)
            unequal=[i for i,((_,_,want),got) in enumerate(zip(invocations,actual)) if want!=got]
            calls=vm.calls-before_calls;blocks=vm.blocks-before_blocks
            result={"kind":"case",**current,"actual_hex":[hex(v) for v in actual],"matches":not unequal,
                    "unequal_invocation_indices":unequal,"source_steps":vm.steps-before_steps,
                    "calls":dict(sorted(calls.items())),"blocks":[[fn,bl,n] for (fn,bl),n in sorted(blocks.items())],
                    "complete_return_trace":[{"function":r["function"],"result_hex":[hex(v) for v in r["result"]]} for r in vm.returns],
                    "stores":vm.stores}
            if extra is not None:result["context"]=extra
            need(not vm.stores and not vm.stack,"pure original HIA never wrote memory")
            emit(result)
            if unequal:
                mismatches+=1
                if len(examples)<32:examples.append({k:result[k] for k in ("index","label","invocations","actual_hex","unequal_invocation_indices")})
            rows+=1
            # Only the observation log is drained after lossless serialization; execution state and counters are unchanged.
            vm.returns.clear()
        fmt=cohort.get("format");catalogue={k:[(x["name"],int(x["hex"],16)) for x in xs] for k,xs in plan["catalogue"].items()}
        kind=cohort["kind"]
        if kind=="roundtrip_all16":
            dtype=plan["formats"][fmt]["dtype"]
            for word in range(65536):
                wide=O.to_f32(word,fmt);back=O.from_f32(wide,fmt,32704)
                observe([fmt,hex(word)],[
                    ("half_mul_to_f32",[word,dtype],wide),
                    ("half_mul_cast",[wide,0,dtype,32704],back),
                    ("tsgd_ieee_readable_word",[word,dtype],1),
                    ("tb220_finite_word",[word,dtype],int(O.decode(word,fmt)[0]=="finite"))])
        elif kind=="mul":
            dtype=plan["formats"][fmt]["dtype"]
            for an,av in catalogue[fmt]:
                for bn,bv in catalogue[fmt]:
                    observe([fmt,an,bn],[("r43_sgd_mul_value_v2",[dtype,av,bv],O.mul(av,bv,fmt))])
        elif kind=="fma":
            dtype=plan["formats"][fmt]["dtype"]
            for bn,bv in catalogue[fmt][cohort["base_start"]:cohort["base_end"]]:
                for gn,gv in catalogue[fmt]:
                    for an,av in catalogue[fmt]:
                        observe([fmt,bn,gn,an],[("r43_sgd_axpy_value_v2",[dtype,bv,gv,av],O.fma(gv,av,bv,fmt))])
        elif kind=="gradient":
            dtype=plan["formats"][fmt]["dtype"];decay=dict(catalogue[fmt])[plan["gradient_alpha_category"]]
            for gn,gv in catalogue[fmt]:
                for pn,pv in catalogue[fmt]:
                    for maximize in plan["gradient_flags"]["maximize"]:
                        for has_decay in plan["gradient_flags"]["has_decay"]:
                            observe([fmt,gn,pn,maximize,has_decay],[("r43_sgd_gradient_value_v2",
                                [dtype,gv,pv,decay,maximize,has_decay],O.gradient_value(gv,pv,decay,maximize,has_decay,fmt))])
        elif kind=="legacy229_value":
            dtype=plan["formats"][fmt]["dtype"];cs=dict(catalogue[fmt])
            names=plan["half_alpha_category_names"][cohort["alpha_start"]:cohort["alpha_end"]]
            for an in names:
                alpha=O.to_f32(cs[an],fmt);need(O.checked_alpha(alpha,dtype)==1,"predeclared finite original229 alpha")
                for pn,pv in catalogue[fmt]:
                    for gn,gv in catalogue[fmt]:
                        for vector in (False,True):
                            observe([fmt,an,pn,gn,"vector" if vector else "scalar"],[
                                ("tsgd229_value",[pv,gv,alpha,dtype,0,1 if vector else 0],O.legacy229(pv,gv,alpha,fmt,vector))])
        elif kind=="nan_tail":
            for tf in ("f32","f64"):
                dtype=plan["formats"][tf]["dtype"];cs=dict(catalogue[tf])
                for ch in plan["tail_counts_hex"]:
                    count=int(ch,16);computed=cs["negative_zero" if count&1 else "positive_one"]
                    selectors={"zero":0,"one":1,"count_minus_one_wrap":(count-1)&MASK,"count":count,"count_plus_one_wrap":(count+1)&MASK}
                    for selector in plan["tail_index_selectors"]:
                        index=selectors[selector]
                        for an,alpha in catalogue[tf]:
                            for eh in plan["tail_enabled_hex"]:
                                enabled=int(eh,16);args=[dtype,alpha,count,index,computed,enabled]
                                observe([tf,ch,selector,an,eh],[("r56_sgd_nan_tail_value_v1",args,O.nan_tail(*args))])
        elif kind=="guards":
            for dh in plan["guard_dtype_hex"]:
                dtype=int(dh,16)
                for wh in plan["word_guard_hex"]:
                    word=int(wh,16);observe(["readable",dh,wh],[("tsgd_ieee_readable_word",[word,dtype],O.readable(word,dtype))])
                for wh in plan["alpha_guard_hex"]:
                    word=int(wh,16);observe(["alpha",dh,wh],[("tosgd_checked_alpha",[word,dtype],O.checked_alpha(word,dtype))])
        else:raise AssertionError("unknown predeclared cohort")
        need(rows==cohort["population"],"complete frozen population")
        need(not vm.stores and not vm.returns and not vm.stack,"all trace rows completely serialized")
        final={"kind":"complete_population","rows":rows,"expected_population":cohort["population"],"mismatch_rows":mismatches,
               "all_numeric_rows_equal":mismatches==0,"steps":vm.steps,"calls":dict(sorted(vm.calls.items())),
               "blocks":[[fn,bl,n] for (fn,bl),n in sorted(vm.blocks.items())],"buffer_stores":0}
        emit(final);proof.close();proof=None;fh.flush();os.fsync(fh.fileno());fh.close();fh=None
        gzraw,gzph=read(out/"COMPLETE_PROOF.jsonl.gz")
        check=hashlib.sha256();decoded=0;lines=0
        with gzip.open(out/"COMPLETE_PROOF.jsonl.gz","rb") as f:
            while True:
                chunk=f.read(65536)
                if not chunk:break
                check.update(chunk);decoded+=len(chunk);lines+=chunk.count(b"\n")
        need((check.hexdigest(),decoded,lines)==(raw_hash.hexdigest(),raw_bytes,proof_lines),"whole gzip CRC/EOF and every decoded proof byte")
        after={}
        for name,pin in PINS.items():
            raw,ph=read(root/name,pin);need(raw==inputs[name] and ph["physical_before"]==binding[name]["physical_after"],"input inverse after full cohort")
            after[name]=ph
        elapsed=time.monotonic()-start;usedcpu=time.process_time()-cpu
        need(elapsed<=120 and usedcpu<=90,"actual original CPU and wall admission")
        record.update(status="PASS_FINITE_NUMERIC_COHORT_ONLY" if not mismatches else "FAIL_COMPLETE_NUMERIC_COMPARISON",
            frozen_cohort=cohort,rows=rows,expected_population=cohort["population"],mismatch_rows=mismatches,examples=examples,
            full_hia_calls=dict(sorted(vm.calls.items())),full_hia_blocks=final["blocks"],source_steps=vm.steps,
            complete_proof=gzph,decoded_proof={"bytes":raw_bytes,"sha256":raw_hash.hexdigest(),"lines":proof_lines},
            bindings_before=binding,bindings_after=after,full_static_source_closure_functions=44,
            actual_computed_tail_rule="negative_zero for odd count, positive_one for even count, at the tested dtype width")
    except BaseException as e:
        record.update(exception_type=type(e).__name__,exception=str(e),traceback=traceback.format_exc(),
                      hia_stack=getattr(e,"hia_stack",None),current_case=current,rows_completed=rows,mismatch_rows=mismatches,examples=examples,
                      source_steps=vm.steps if vm else 0)
        if proof:
            try:emit({"kind":"failed_prefix","rows_completed":rows,"exception_type":type(e).__name__,"exception":str(e),
                      "current_case":current,"partial_complete_returns":vm.returns if vm else [],"hia_stack":getattr(e,"hia_stack",None)})
            except BaseException:pass
    finally:
        if proof:
            try:proof.close()
            except BaseException:pass
        if fh:
            try:fh.flush();os.fsync(fh.fileno());fh.close()
            except BaseException:pass
    record.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,
        observed_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
        nice=os.nice(0),maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,python=sys.version,
        aggregate_cgroup_memory_observed=False,original_all14_limits_changed=False)
    r=enc(record);save(out/"REPORT.json",r);signal.alarm(0)
    print(json.dumps({"status":record["status"],"cohort":a.cohort,"report":identity(r),"rows":rows,"mismatches":mismatches},sort_keys=True),flush=True)
    return 0 if record["status"].startswith("PASS_") else 1
if __name__=="__main__":sys.exit(main())
