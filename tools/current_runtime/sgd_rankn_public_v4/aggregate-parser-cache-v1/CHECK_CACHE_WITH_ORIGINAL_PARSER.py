#!/usr/bin/env python3
"""Actual original-parser controls for the exact-byte aggregate cache."""
import argparse, copy, hashlib, json, os, resource, signal, stat, sys, time, traceback, types
from pathlib import Path
CACHE_PIN=(4020,"b7a9dd3e1e8e3aadbead36adb7f4ada3a34c73236c7af1d6214a23423c65f0e8")
RUNTIME_PIN=(15662283,"c9a069aa59f8e35ea53b35b52b5584ee9af95ad9125b4c5c5997bfc195c6ef2b")
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w=None):
    s=p.stat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),"regular")
    b=p.read_bytes();t=p.stat()
    keys=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    need(tuple(getattr(s,k)for k in keys)==tuple(getattr(t,k)for k in keys),"stable whole input")
    if w:need((len(b),hashlib.sha256(b).hexdigest())==w,"fixed whole input")
    return b
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"whole output");return pin(b)
def module(name,raw,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def mutable_ids(value):
    ids=set();todo=[value]
    while todo:
        x=todo.pop()
        if isinstance(x,(dict,list,set)):
            if id(x) in ids:continue
            ids.add(id(x))
        if isinstance(x,dict):todo.extend(x.keys());todo.extend(x.values())
        elif isinstance(x,(list,set,tuple)):todo.extend(x)
    return ids
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--cache",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(19-os.nice(0));signal.alarm(15)
    started=time.monotonic();cpu=time.process_time();report={"status":"FAIL","schema":"heptatorch.original-aggregate-parser-cache-controls.v1","native_executed":False,"VM_executed":False}
    try:
        package=Path(a.package);profile=json.loads(read(package/"PROFILE.json"))
        bp=package/profile["builder"]["path"];br=read(bp,(profile["builder"]["bytes"],profile["builder"]["sha256"]))
        raw=read(package/"source82/tools/current_runtime/source/runtime.hepta",RUNTIME_PIN)
        unit=read(package/"source82/tools/current_runtime/source/units/scan3920v1_24.hepta")
        cr=read(Path(a.cache),CACHE_PIN);C=module("cache_control",cr,a.cache)
        B0=module("original_uncached",br,bp);B1=module("original_parent",br,bp);B2=module("original_candidate",br,bp)
        reference=B0.parse_source(raw);K=C.AggregateParseCache(br,B0.LIMITS)
        K.install(B1,br,"parent-original");K.install(B2,br,"candidate-original")
        rows=[]
        first=B1.parse_source(raw)
        need(first==reference and not mutable_ids(first)&mutable_ids(K._values[raw]),"first complete result is independent deepcopy")
        n=next(iter(first["definitions"]))
        mutation={"function":n,"whole_original_body":first["definitions"][n].decode(),"original_call_targets":sorted(first["calls"][n])}
        first["definitions"][n]=b"caller mutation"
        first["calls"][n].add("caller_mutated_target")
        first["exports"].append("caller_mutated_export")
        first["imports"]["caller_mutated_import"]=((),(),())
        first["signatures"][n]=((),(),())
        first["functions"]=-1
        second=B2.parse_source(raw)
        need(second==reference,"nested caller mutations cannot return through cache")
        need(not mutable_ids(second)&mutable_ids(K._values[raw]) and not mutable_ids(second)&mutable_ids(first),"no shared mutable returns across two modules")
        need(K.snapshot()["original_aggregate_calls"]==1 and K.snapshot()["aggregate_cache_hits"]==1,"cross-module exact-byte hit")
        rows.append({"name":"full4483_cross_module_nested_pollution","pass":True,"mutation":mutation,"stats":K.snapshot()})
        third=B1.parse_source(raw);third["calls"][n].clear();third["definitions"].clear()
        need(B2.parse_source(raw)==reference,"every later aggregate return is independent")
        first_line,rest=raw.split(b"\n",1)
        replacement=b"Z" if first_line[-1:]!=b"Z" else b"Y"
        different=first_line[:-1]+replacement+b"\n"+rest
        need(len(different)==len(raw) and different!=raw,"equal-length distinct complete bytes")
        count=K.snapshot()["original_aggregate_calls"];other=B2.parse_source(different)
        need(K.snapshot()["original_aggregate_calls"]==count+1 and other==reference,"different bytes actually invoke original parser")
        rows.append({"name":"different_full_equal_length_bytes","pass":True,"before":pin(raw),"after":pin(different),"actual_original_calls_delta":1})
        bad=raw+b"\n";before_fail=K.snapshot()
        for i in range(2):
            try:B1.parse_source(bad)
            except Exception as e:rows.append({"name":"invalid_whole_aggregate_"+str(i),"rejected":True,"type":type(e).__name__,"message":str(e)})
            else:raise AssertionError("original malformed source refusal omitted")
        need(K.snapshot()["original_aggregate_calls"]==before_fail["original_aggregate_calls"]+2 and K.snapshot()["aggregate_failures"]==2,"failures never cached")
        unit_ref=B0.parse_source(unit,unit=True);unit_before=K.snapshot()["unit_original_calls"]
        for b in (B1,B2,B1):
            got=b.parse_source(unit,unit=True);need(got==unit_ref,"whole original unit parse equality")
        need(K.snapshot()["unit_original_calls"]==unit_before+3,"every unit uses corresponding original parser")
        rows.append({"name":"original_unit_unchanged_every_call","pass":True,"actual_original_unit_calls_delta":3,"whole_unit":pin(unit)})
        before_non=K.snapshot()["other_uncached_calls"];fallback=B1.parse_source(bytearray(raw))
        need(fallback==reference and isinstance(fallback["definitions"][n],bytearray),"nonbytes original behavior retained")
        need(K.snapshot()["other_uncached_calls"]==before_non+1,"nonbytes not cached");del fallback
        snapshot=K.snapshot();snapshot["installed_builders"][0]["source"]["bytes"]=0
        need(K.snapshot()["installed_builders"][0]["source"]["bytes"]==len(br),"stats snapshots are independent")
        rejects=[]
        def reject(label,fn):
            try:fn()
            except Exception as e:rejects.append({"name":label,"type":type(e).__name__,"message":str(e)})
            else:raise AssertionError("control was not rejected "+label)
        reject("same_module_double_install",lambda:K.install(B1,br,"twice"))
        reject("different_complete_builder_bytes",lambda:K.install(module("foreign",br,bp),br+b"\n","foreign"))
        old=B1.LIMITS["functions"];B1.LIMITS["functions"]=old+1
        reject("actual_limits_changed",lambda:B1.parse_source(raw));B1.LIMITS["functions"]=old
        oldsig=B1.signature;B1.signature=lambda _:None
        reject("original_signature_changed",lambda:B1.parse_source(raw));B1.signature=oldsig
        need(B1.parse_source(raw)==reference,"original dependencies restored after negative fixtures")
        # Small complete real source probe, with the original parser on both sides.
        probe=raw.split(b"\n",1)[0]+b"\n"+reference["definitions"][n]
        save(out/"ACTUAL_ORIGINAL_PROBE.hepta",probe)
        probe_reference=B0.parse_source(probe)
        edits=[
          ("shared_result","result=copy.deepcopy(self._values[raw])","result=self._values[raw]"),
          ("length_key","raw in self._values","len(raw) in self._values"),
          ("unit_cache","if unit is not False:","if False:"),
        ]
        mutants=[]
        for label,before,after in edits:
            text=cr.decode();need(text.count(before)==1,"one mutation source anchor")
            text=text.replace(before,after)
            if label=="length_key":
                text=text.replace("raw not in self._values","len(raw) not in self._values").replace("self._values[raw]","self._values[len(raw)]")
            module_mut=module("cache_mutant_"+label,text.encode(),out/(label+".py"))
            builder=module("builder_mutant_"+label,br,bp);m=module_mut.AggregateParseCache(br,builder.LIMITS);m.install(builder,br,label)
            detected=False;detail=None
            try:
                if label=="shared_result":
                    v=builder.parse_source(probe);v["calls"][n].add("mutant");need(builder.parse_source(probe)==probe_reference,"nested mutation survived")
                elif label=="length_key":
                    pfirst,prest=probe.split(b"\n",1);p2=pfirst[:-1]+(b"Z"if pfirst[-1:]!=b"Z"else b"Y")+b"\n"+prest
                    builder.parse_source(probe);builder.parse_source(p2);need(m.snapshot()["original_aggregate_calls"]==2,"different bytes skipped original parser")
                else:
                    builder.parse_source(unit,unit=True);builder.parse_source(unit,unit=True)
                    need(m.snapshot()["unit_original_calls"]==2,"unit parser was cached")
            except AssertionError as e:detected=True;detail=str(e)
            need(detected,"effective cache mutant "+label)
            mutants.append({"name":label,"rejected":True,"detail":detail,"complete_mutant_source":text,"pin":pin(text.encode())})
        stats=K.snapshot()
        need(time.process_time()-cpu<=10 and time.monotonic()-started<=15,"actual original source-control budget")
        report.update(status="PASS_EXACT_BYTE_CACHE_CONTROLS_ONLY",whole_builder=pin(br),whole_runtime=pin(raw),whole_unit=pin(unit),
            cache_source=pin(cr),original_profile=pin(read(package/"PROFILE.json")),controls=rows,refusals=rejects,
            effective_mutants=mutants,final_actual_stats=stats,all_original_units_uncached=True,all_returned_aggregate_graphs_fresh=True)
    except BaseException as e:report.update(exception_type=type(e).__name__,exception=str(e),traceback=traceback.format_exc())
    report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
                  observed_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),
                  maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,python=sys.version)
    result=enc(report);save(out/"REPORT.json",result);signal.alarm(0)
    print(json.dumps({"status":report["status"],"report":pin(result)},sort_keys=True),flush=True)
    return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":sys.exit(main())
