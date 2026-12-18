"""Finite source-parser, guard, span, trace and retention comparisons only."""
import argparse,ast,gc,hashlib,json,re,statistics,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError("span cache finite controls: "+message)
def load(raw,path,name,cache=None):
    module=types.ModuleType(name);module.__file__=str(path)
    if cache is not None:module._explicit_span_match_cache=cache
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module
def outcome(function,raw):
    try:return dict(ok=True,value=function(raw))
    except BaseException as error:
        return dict(ok=False,error_type=type(error).__module__+"."+type(error).__qualname__,
                    message=str(error),traceback=traceback.format_exc())
def same_outcome(a,b,label):
    need(a["ok"]==b["ok"],label+" return/error")
    if a["ok"]:
        need(type(a["value"])is dict and type(b["value"])is dict
             and list(a["value"].items())==list(b["value"].items()),label+" complete ordered bytes")
    else:need(a==b,label+" entire exception including traceback")
def guarded(module,raw):
    events=[];old=module.need
    def observed(ok,message):
        events.append((bool(ok),message));return old(ok,message)
    module.need=observed
    try:return outcome(module.functions,raw),events
    finally:module.need=old
def scan_expression(original,logical_path,module):
    tree=ast.parse(original)
    function=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="functions")
    expression=next(n.iter for n in function.body if isinstance(n,ast.For))
    code=compile(ast.Expression(expression),str(logical_path),"eval",dont_inherit=True,optimize=0)
    def scan(raw):return eval(code,module.__dict__,{"raw":raw})
    return scan
def input_record(raw,S):
    if type(raw)is bytes:return dict(type="bytes",**S.pin(raw))
    if isinstance(raw,(bytes,bytearray,memoryview)):return dict(type=type(raw).__name__,**S.pin(bytes(raw)))
    return dict(type=type(raw).__name__)
def result_record(value,S):
    if not value["ok"]:return value
    digest=hashlib.sha256()
    for name,body in value["value"].items():
        a=name.encode();digest.update(len(a).to_bytes(8,"little"));digest.update(a)
        digest.update(len(body).to_bytes(8,"little"));digest.update(body)
    return dict(ok=True,complete_function_count=len(value["value"]),
                complete_ordered_length_prefixed_map_sha256=digest.hexdigest())
def reject(function,label):
    try:function()
    except BaseException as error:return dict(label=label,error_type=type(error).__name__,message=str(error))
    raise AssertionError("expected rejection: "+label)
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--expected-inputs-sha256",required=True);p.add_argument("--output",required=True,type=Path)
    args=p.parse_args()
    lockraw=(HERE/"inputs.json").read_bytes()
    need(hashlib.sha256(lockraw).hexdigest()==args.expected_inputs_sha256,"fixed lock before source load")
    expected=json.loads(lockraw)["files"]["source.py"];source_raw=(HERE/"source.py").read_bytes()
    need(len(source_raw)==expected["bytes"]and hashlib.sha256(source_raw).hexdigest()==expected["sha256"],
         "complete source bootstrap before execution")
    S=load(source_raw,HERE/"source.py","_span_controls_source")
    S.environment();payload,before=S.bootstrap(args.expected_inputs_sha256)
    D=S.load(payload["derive.py"],HERE/"derive.py","_span_controls_deriver")
    C=S.load(payload["cache.py"],HERE/"cache.py","_span_controls_cache")
    F=S.load(payload["fixtures.py"],HERE/"fixtures.py","_span_controls_fixtures")
    S.fresh(args.output)
    rows=[];proofs={};objects={};counts=dict(accepted=0,rejected=0,exact_traces=0)
    for kind in ("factory","entry"):
        raw=payload["basis-"+kind+"-source.py"];path=HERE/("basis-"+kind+"-source.py")
        original=load(raw,path,"_span_original_"+kind);cache=C.SpanMatchCache()
        derived,proof=D.load_derived(kind,raw,path,cache,"_span_derived_"+kind)
        candidate,proof2=D.derive(kind,raw)
        need(proof==proof2 and D.inverse(kind,candidate,raw)[0]==raw,"complete source inverse "+kind)
        objects[kind]=(original,derived,cache,raw,path,candidate)
        proofs[kind]=proof;S.save(args.output/(kind+"-source.py"),candidate)
        scanner=scan_expression(raw,path,original);tag=D.KINDS[kind]["tag"]
        for label,value in F.fixtures(kind):
            cache.clear();baseline=outcome(original.functions,value);first=outcome(derived.functions,value)
            same_outcome(baseline,first,kind+"/"+label+"/miss")
            cache.clear()
            if type(value)is bytes:list(cache.finditer(tag,value,lambda value=value:scanner(value)))
            previous=cache.statistics()["counts"][tag]["hits"]
            warm=outcome(derived.functions,value)
            same_outcome(baseline,warm,kind+"/"+label+"/preloaded")
            hit_delta=cache.statistics()["counts"][tag]["hits"]-previous
            ga,ea=guarded(original,value);gb,eb=guarded(derived,value)
            same_outcome(ga,gb,kind+"/"+label+"/guards")
            need(ea==eb,kind+"/"+label+"/all original guard decisions/order/messages")
            if baseline["ok"]:
                counts["accepted"]+=1;previous_items=list(warm["value"].items())
                warm["value"].clear();warm["value"]["caller_mutation"]=b"unrelated"
                again=outcome(derived.functions,value)
                need(again["ok"] and list(again["value"].items())==previous_items
                     and again["value"]is not warm["value"],"fresh returned dictionary")
            else:counts["rejected"]+=1;counts["exact_traces"]+=1
            events_raw=json.dumps(ea,separators=(",",":"),allow_nan=False).encode()
            rows.append(dict(kind=kind,label=label,input=input_record(value,S),result=result_record(baseline,S),
                miss_and_preloaded_full_outcome_equal=True,preloaded_call_hit_delta=hit_delta,
                complete_original_guard_events=ea,
                original_and_derived_guard_event_sha256=hashlib.sha256(events_raw).hexdigest(),
                complete_original_guard_count=len(ea),cache_after=cache.statistics()))
    extra=[];rejections=[]
    factory,derived,cache,original,path,candidate=objects["factory"]
    tag=D.KINDS["factory"]["tag"];scanner=scan_expression(original,path,factory);simple=F.program(2)
    cache.clear();first=list(cache.finditer(tag,simple,lambda:scanner(simple)))
    need(first and first[0].start()==len(F.HEADER),"absolute match span")
    expected=[(m.start(),m.end(),m[0],m[1])for m in first]
    first[0]._record=(0,0,b"corrupted",b"changed");first.clear()
    second=list(cache.finditer(tag,simple,lambda:scanner(simple)))
    need([(m.start(),m.end(),m[0],m[1])for m in second]==expected,"fresh wrappers and immutable cached records")
    extra.append("fresh match views and complete span/group values")
    seen=[]
    def partial():
        for match in scanner(simple):seen.append(match.start());yield match
        raise RuntimeError("must remain unseen after explicit close")
    lazy=C.SpanMatchCache();iterator=lazy.finditer(tag,simple,partial)
    next(iterator);iterator.close()
    need(len(seen)==1 and lazy.statistics()["entries"]==0
         and lazy.statistics()["counts"][tag]["incomplete_scans"]==1,"lazy early-stop scan remains uncached")
    extra.append("lazy single-match early stop without later scanner effects")
    def failing():
        yield next(scanner(simple))
        raise RuntimeError("original scanner failure")
    for _ in range(2):
        error=reject(lambda:list(lazy.finditer(tag,simple,failing)),"partial scanner")
        need(error["message"]=="original scanner failure"and lazy.statistics()["entries"]==0,
             "partial or failed scanner never cached")
    extra.append("partial scanner exception never retained")
    for limits in (dict(max_entries=0),dict(max_records=0),dict(max_payload=0),
                   dict(max_payload=len(simple)),dict(max_records=1)):
        small=C.SpanMatchCache(**limits)
        mod,_=D.load_derived("factory",original,path,small,"_span_small_"+str(len(extra)))
        for raw_value in (simple,F.HEADER+b"gap\n"+simple[len(F.HEADER):]):
            same_outcome(outcome(factory.functions,raw_value),outcome(mod.functions,raw_value),"retention capacity")
        stats=small.statistics()
        need(stats["charged_payload_bytes"]<=stats["limits"]["payload_bytes"]
             and stats["retained_records"]<=stats["limits"]["records"]
             and stats["entries"]<=stats["limits"]["entries"],"retention budgets never enlarged")
        extra.append("unchanged accept/refuse under "+json.dumps(limits,sort_keys=True))
    lru=C.SpanMatchCache(max_entries=1)
    for raw_value in (simple,F.program(3),simple):
        list(lru.finditer(tag,raw_value,lambda raw_value=raw_value:scanner(raw_value)))
    need(lru.statistics()["counts"][tag]["evictions"]==2,"real complete-key LRU eviction")
    extra.append("bounded LRU rescans after eviction")
    shared=C.SpanMatchCache()
    for kind in ("factory","entry"):
        om,_,_,basis,logical,_=objects[kind]
        scan=scan_expression(basis,logical,om);label=D.KINDS[kind]["tag"]
        list(shared.finditer(label,simple,lambda scan=scan:scan(simple)))
    need(shared.statistics()["entries"]==2,"full parser tags distinguish records")
    extra.append("complete parser tag separation")
    snapshot=shared.statistics();snapshot["counts"][tag]["hits"]=-99
    need(shared.statistics()["counts"][tag]["hits"]>=0,"fresh statistics")
    shared.clear();need(shared.statistics()["entries"]==shared.statistics()["retained_records"]==
                        shared.statistics()["charged_payload_bytes"]==0,"complete retained cache clear")
    extra.append("fresh statistics and clear")
    mutable=C.SpanMatchCache();buffer=bytearray(simple)
    def match_rows(matches):
        return [(m.start(),m.end(),m[0],m[1]) for m in matches]
    original_live=list(scanner(buffer))
    candidate_live=list(mutable.finditer(tag,buffer,lambda:scanner(buffer)))
    original_before=match_rows(original_live);candidate_before=match_rows(candidate_live)
    need(candidate_before==original_before,"complete mutable scanner snapshot before mutation")
    buffer[len(F.HEADER)+3]=ord("g")
    original_after=match_rows(scanner(buffer))
    candidate_after=match_rows(mutable.finditer(tag,buffer,lambda:scanner(buffer)))
    need(candidate_after==original_after and candidate_before[0][3]!=candidate_after[0][3],
         "complete changed mutable scanner snapshot after mutation")
    need(match_rows(candidate_live)==match_rows(original_live),
         "retained bypass Match observations agree with the original scanner")
    mutable_stats=mutable.statistics()
    need(mutable_stats["entries"]==mutable_stats["charged_payload_bytes"]==
         mutable_stats["retained_records"]==0 and mutable_stats["counts"][tag]==
         dict(calls=2,hits=0,misses=0,scans=2,bypass=2,stored=0,evictions=0,incomplete_scans=0),
         "mutable inputs retain no records and execute both original scans")
    extra.append("changed bytearray original/candidate snapshots and retained Match observations")
    for field in ("max_payload","max_entries","max_records"):
        for bad in (-1,True,1.5,"8"):
            rejections.append(reject(lambda field=field,bad=bad:C.SpanMatchCache(**{field:bad}),
                                     field+"-"+repr(bad)))
    rejections.append(reject(lambda:C.SpanMatchCache().finditer("unknown",simple,lambda:scanner(simple)),"unknown tag"))
    rejections.append(reject(lambda:C.SpanMatchCache().finditer(tag,simple,None),"noncallable scanner"))
    for kind,(_,_,_,basis,logical,current)in objects.items():
        rejections.append(reject(lambda kind=kind,basis=basis:D.derive(kind,basis+b"\n"),kind+" changed complete basis"))
        rejections.append(reject(lambda kind=kind,basis=basis:D.derive(kind,bytearray(basis)),kind+" mutable basis"))
        rejections.append(reject(lambda kind=kind,basis=basis,current=current:D.inverse(kind,current+b"\n",basis),kind+" candidate suffix"))
        rejections.append(reject(lambda kind=kind,basis=basis,logical=logical:D.load_derived(kind,basis,logical,C.SpanMatchCache(),"__main__"),kind+" main module"))
    rejections.append(reject(lambda:D.derive("other",original),"unknown parser"))
    rejections.append(reject(lambda:D.load_derived("factory",original,Path("relative.py"),cache,"_x"),"relative logical path"))
    trace_counterexamples=[]
    for kind,(om,dm,normal_cache,basis,logical,current)in objects.items():
        invalid=F.HEADER+b"gap\n"+F.function(0)
        expected=outcome(om.functions,invalid)
        config=D.KINDS[kind]
        multiline=current.replace(config["after"],b"\n"+config["after"],1)
        wrongline=load(multiline,logical,"_span_wrong_line_"+kind,C.SpanMatchCache())
        wrongfile=load(current,Path(str(logical)+".derived"),"_span_wrong_filename_"+kind,C.SpanMatchCache())
        for label,module in (("changed physical line",wrongline),("changed logical filename",wrongfile)):
            actual=outcome(module.functions,invalid)
            need(not expected["ok"] and not actual["ok"] and expected["message"]==actual["message"]
                 and expected["traceback"]!=actual["traceback"],"real full traceback counterexample")
            trace_counterexamples.append(dict(kind=kind,label=label,original=expected,mutant=actual))
    text=F.HEADER+b"".join(F.function(i,b";"+b"x"*3072+b"\n")for i in range(3485))
    timings=[]
    for kind,(om,dm,normal_cache,basis,logical,current)in objects.items():
        normal_cache.clear()
        t=time.perf_counter();cold=dm.functions(text);cold_time=time.perf_counter()-t
        original_times=[];hit_times=[]
        for index in range(3):
            run_order=("original","cached") if index%2==0 else ("cached","original")
            values={}
            for choice in run_order:
                function=om.functions if choice=="original" else dm.functions
                t=time.perf_counter();values[choice]=function(text);elapsed=time.perf_counter()-t
                (original_times if choice=="original" else hit_times).append(elapsed)
            need(list(values["original"].items())==list(values["cached"].items())==list(cold.items()),
                 "all complete synthetic timing return bytes/order")
        timings.append(dict(kind=kind,synthetic_source=S.pin(text),functions=3485,
            cold_candidate_seconds=cold_time,original_seconds=original_times,cached_hit_seconds=hit_times,
            original_median_seconds=statistics.median(original_times),
            cached_hit_median_seconds=statistics.median(hit_times),
            observed_median_ratio=statistics.median(original_times)/statistics.median(hit_times),
            real_reader_executed=False,performance_qualification=False))
    _,after=S.bootstrap(args.expected_inputs_sha256)
    need(before==after,"complete source inputs unchanged")
    report=dict(schema="heptatorch.noalias3485.span-match-cache-finite-controls.v1",
        status="PASS_FIXED_TWO_PARSER_FINITE_VALUE_GUARD_TRACE_CONTROLS_ONLY",
        inputs_before=before,inputs_after=after,whole_source_inverses=proofs,
        population=len(rows),counts=counts,cases=rows,extra_controls=extra,
        explicit_rejections=rejections,trace_counterexamples=trace_counterexamples,
        synthetic_parser_time_observations=timings,
        scope=dict(fixed_single_threaded_original_regex_globals=True,
            match_operations=["getitem(0)","getitem(1)","start()","end()"],
            original_guard_tracebacks_compared=True,scanner_helper_exception_frames_equated=False,
            match_or_bytes_object_identity_equated=False,charged_payload_is_RSS=False,
            arbitrary_python_memory_or_async_exceptions_equated=False),
        full_reader_executed=False,HIA_executed=False,native_executed=False,Torch_executed=False,
        performance_qualified=False,runtime_qualified=False)
    S.save(args.output/"report.json",report)
    print(json.dumps(dict(status=report["status"],population=len(rows),counts=counts,
                         extra=len(extra),rejections=len(rejections),
                         trace_counterexamples=len(trace_counterexamples)),sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
