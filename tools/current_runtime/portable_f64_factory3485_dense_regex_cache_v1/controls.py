"""Finite normal-domain, rejection and whole-trace controls; no complete reader."""
import argparse
import base64
import hashlib
import json
import re
import sys
import traceback
import types
from pathlib import Path
HERE=Path(__file__).resolve().parent

def need(ok,message):
    if not ok:raise AssertionError("dense regex controls: "+message)

def freeze(value):
    t=type(value)
    if t in (bytes,bytearray):return dict(type=t.__name__,base64=base64.b64encode(value).decode())
    if t is dict:return dict(type="dict",items=[[freeze(k),freeze(v)] for k,v in value.items()])
    if t in (list,tuple):return dict(type=t.__name__,items=[freeze(v) for v in value])
    if t is set:return dict(type="set",items=[freeze(v) for v in sorted(value)])
    need(t in (str,int,bool,float,type(None)),"ordinary original parser result type")
    return dict(type=t.__name__,value=value)

def outcome(module,raw,unit):
    events=[];prior=module.require
    def observed(value,message):
        events.append(dict(ok=bool(value),message=message))
        return prior(value,message)
    module.require=observed
    try:result=dict(returned=True,value=freeze(module.parse_source(raw,unit)))
    except Exception as error:result=dict(returned=False,exception_type=type(error).__name__,message=str(error))
    finally:module.require=prior
    return dict(outcome=result,original_require_events=events)

def trace(module,raw,unit):
    try:
        module.parse_source(raw,unit)
        return dict(returned=True)
    except Exception as error:
        return dict(returned=False,exception_type=type(error).__name__,message=str(error),
                    complete_traceback=traceback.format_exc())

def bounds(cache):
    state=cache.statistics();kept=state["retained"];limits=state["limits"]
    need(kept["entries"]<=limits["max_entries"] and kept["payload_bytes"]<=limits["max_payload_bytes"]
         and kept["records"]<=limits["max_records"],"all retained-data bounds")
    return state

def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,16),
         "exact isolated CPython 3.12.16")
    lock_raw=(HERE/"inputs.json").read_bytes()
    need(hashlib.sha256(lock_raw).hexdigest()==args.expected_inputs_sha256,"whole caller-fixed package lock")
    lock=json.loads(lock_raw);source_raw=(HERE/"source.py").read_bytes()
    need(dict(bytes=len(source_raw),sha256=hashlib.sha256(source_raw).hexdigest())==
         {k:lock["files"]["source.py"][k] for k in ("bytes","sha256")},"whole source bootstrap")
    S=types.ModuleType("_dense_controls_source");S.__file__=str(HERE/"source.py")
    exec(compile(source_raw,S.__file__,"exec",dont_inherit=True,optimize=0),S.__dict__)
    payload,before=S.bootstrap(args.expected_inputs_sha256)
    C=S.load(payload["cache.py"],HERE/"cache.py","_dense_fixed_regex_cache")
    D=S.load(payload["derive.py"],HERE/"derive.py","_dense_fixed_regex_deriver")
    F=S.load(payload["fixtures.py"],HERE/"fixtures.py","_dense_finite_fixtures")
    logical=HERE/"basis-dense-parser.py";original_bytes=payload["basis-dense-parser.py"]
    original=S.load(original_bytes,logical,"_original_dense_parser")
    cache=C.FindallCache();derived,proof=D.load_derived(original_bytes,logical,cache,"_derived_dense_parser")
    candidate=D.derive(original_bytes)[0]
    need(D.inverse(candidate,original_bytes)[0]==original_bytes,"complete fixed source inverse")
    need(original.LIMITS==derived.LIMITS and original.NAME==derived.NAME
         and (original.CALL.pattern,original.CALL.flags)==(derived.CALL.pattern,derived.CALL.flags)
         and original.parse_source.__code__.co_filename==derived.parse_source.__code__.co_filename
         and original.parse_source.__code__.co_firstlineno==derived.parse_source.__code__.co_firstlineno,
         "all original limits, regex globals, logical filename and first line")
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True)==args.output.parent
         and not args.output.exists() and not args.output.is_symlink()
         and not args.output.is_relative_to(HERE),"fresh independent controls output")
    args.output.mkdir(mode=0o755)
    rows=[];traces=[];first_bad=None
    cases=F.fixtures()
    need(len(cases)==563 and len({row[0] for row in cases})==563,"complete finite envelope population")
    for label,raw,unit in cases:
        cache.clear();start=cache.statistics()
        old=outcome(original,raw,unit);first=outcome(derived,raw,unit);middle=cache.statistics()
        second=outcome(derived,bytes(bytearray(raw)),unit);ending=bounds(cache)
        need(old==first==second,"complete original values, order and require sequence: "+label)
        for tag in C.TAGS:
            scans=middle["expressions"][tag]["scans"]-start["expressions"][tag]["scans"]
            need(ending["expressions"][tag]["scans"]==middle["expressions"][tag]["scans"]
                 and ending["expressions"][tag]["hits"]-middle["expressions"][tag]["hits"]==middle["expressions"][tag]["calls"]-start["expressions"][tag]["calls"],
                 "every second regex call is a real hit; original gates still execute")
        rows.append(dict(case=label,unit=unit,raw_base64=base64.b64encode(raw).decode(),
                         original=old,derived_first_whole_outcome_equal=True,derived_hit_whole_outcome_equal=True,
                         expression_calls_first={tag:middle["expressions"][tag]["calls"]-start["expressions"][tag]["calls"] for tag in C.TAGS}))
        if not old["outcome"]["returned"]:
            cache.clear()
            a=trace(original,raw,unit);b=trace(derived,raw,unit);c=trace(derived,bytes(bytearray(raw)),unit)
            need(a==b==c and not a["returned"],"complete uninstrumented original traceback: "+label)
            traces.append(dict(case=label,original=a,derived_miss=b,derived_hit=c))
            if label=="invalid-block-name":first_bad=(raw,unit)
    extras=[]
    valid=F.program(F.external()+F.function(body=b' v0 = call() {"function":"g"}\n'),b"f")
    expected=freeze(original.parse_source(valid,True))
    a=derived.parse_source(valid,True);b=derived.parse_source(valid,True)
    need(a is not b and all(a[k] is not b[k] for k in ("definitions","imports","signatures","exports","calls"))
         and a["calls"]["f"] is not b["calls"]["f"],"fresh complete original returned containers")
    a["definitions"].clear();a["imports"].clear();a["signatures"].clear()
    a["exports"].append("changed");a["calls"]["f"].add("changed");a["functions"]=-1
    need(freeze(derived.parse_source(valid,True))==expected,"no complete parse graph cached or aliased")
    extras.append(dict(case="fresh-complete-result-graph-after-mutation",passed=True))
    for kind in ("bytearray","memoryview"):
        buffer=bytearray(F.program(F.function()))
        value=buffer if kind=="bytearray" else memoryview(buffer)
        start=cache.statistics()
        old=outcome(original,value,False);need(old==outcome(derived,value,False),"original nonexact-bytes behavior")
        buffer[buffer.index(b"fn f")+3]=ord("z")
        now=outcome(original,value,False);need(now==outcome(derived,value,False),"mutable input is rescanned")
        finish=bounds(cache)
        need(all(finish["expressions"][tag]["hits"]==start["expressions"][tag]["hits"] for tag in C.TAGS),
             "nonexact bytes never hit retained records")
        if kind=="bytearray":need(old!=now,"mutated accepted bytearray actually changes parsed names")
        extras.append(dict(case=kind+"-original-behavior-and-bypass",passed=True,before=old,after=now))
    for value in (None,"not bytes",42,[]):
        need(outcome(original,value,False)==outcome(derived,value,False),"original nonbuffer error type/message")
        extras.append(dict(case="nonbuffer-"+type(value).__name__,passed=True))
    small=F.program(F.function())
    for options in (dict(max_entries=0),dict(max_records=0),dict(max_payload_bytes=1),
                    dict(max_entries=1),dict(max_records=1),dict(max_payload_bytes=128)):
        own=C.FindallCache(**options)
        model,_=D.load_derived(original_bytes,logical,own,"_dense_capacity_"+str(len(extras)))
        for raw,unit in ((small,False),(valid,True),(small,True),(small,False)):
            need(outcome(original,raw,unit)==outcome(model,raw,unit),"capacity affects retention only")
            bounds(own)
        extras.append(dict(case="capacity-"+repr(options),passed=True,statistics=bounds(own)))
    isolated=C.FindallCache()
    body=b'block b0(p:u64)\n v0 = call() {"function":"g"}\n'
    scanners={C.HEADERS:lambda:re.findall(rb"^block "+original.NAME+rb"\(([^\n]*)\)$",body,re.M),
              C.TARGETS:lambda:original.CALL.findall(body),
              C.CENSUS:lambda:re.findall(rb"^block ",body,re.M)}
    expected_lists={C.HEADERS:[b"p:u64"],C.TARGETS:[b"g"],C.CENSUS:[b"block "]}
    for tag,scanner in scanners.items():
        a=isolated.findall(tag,body,scanner)
        need(a==expected_lists[tag],"fixed regex meaning under separate identity")
        a.clear();a.append(b"changed")
        b=isolated.findall(tag,bytes(bytearray(body)),scanner)
        need(b==expected_lists[tag] and a is not b,"fresh immutable-match list")
    state=bounds(isolated)
    need(state["retained"]["entries"]==3,"same whole bytes retained under three identities")
    state["retained"]["entries"]=-1;state["expressions"][C.HEADERS]["hits"]=-1
    need(bounds(isolated)["retained"]["entries"]==3 and
         isolated.statistics()["expressions"][C.HEADERS]["hits"]==1,"fresh statistics graph")
    isolated.clear()
    need(bounds(isolated)["retained"]==dict(entries=0,payload_bytes=0,records=0),"explicit complete retention clear")
    extras.append(dict(case="three-regex-identities-fresh-list-statistics-and-clear",passed=True))
    lru=C.FindallCache(max_entries=1)
    for raw in (b"block x()\n",b"block y()\n",b"block x()\n"):
        need(lru.findall(C.CENSUS,raw,lambda raw=raw:re.findall(rb"^block ",raw,re.M))==[b"block "],
             "eviction retains complete scanner semantics")
        bounds(lru)
    ls=lru.statistics()
    need(ls["expressions"][C.CENSUS]["scans"]==3 and ls["expressions"][C.CENSUS]["evictions"]==2,
         "actual bounded LRU eviction and rescan")
    extras.append(dict(case="LRU-one-entry-exact-results",passed=True,statistics=ls))
    errors=[];failing=C.FindallCache()
    def partial_failure():
        yield b"partial"
        raise RuntimeError("original finite scanner failure")
    for attempt in range(2):
        try:failing.findall(C.CENSUS,b"fixed failure bytes",partial_failure)
        except RuntimeError as error:errors.append(dict(attempt=attempt,type=type(error).__name__,message=str(error)))
        else:raise AssertionError("scanner exception must propagate")
    need(len(errors)==2 and bounds(failing)["retained"]["entries"]==0 and
         failing.statistics()["expressions"][C.CENSUS]["scan_exceptions"]==2,"failed partial scans never retained")
    extras.append(dict(case="partial-scanner-failure-twice-not-cached",passed=True,errors=errors))
    rejects=[]
    def rejected(label,operation):
        try:operation()
        except (AssertionError,ValueError) as error:
            rejects.append(dict(case=label,exception_type=type(error).__name__,message=str(error)))
        else:raise AssertionError("accepted required rejection: "+label)
    rejected("complete-original-byte-mutation",lambda:D.derive(original_bytes+b"\n"))
    rejected("complete-candidate-byte-mutation",lambda:D.inverse(candidate+b"\n",original_bytes))
    rejected("relative-logical-path",lambda:D.load_derived(original_bytes,Path("relative.py"),C.FindallCache(),"_rejected"))
    rejected("native-main-module-name",lambda:D.load_derived(original_bytes,logical,C.FindallCache(),"__main__"))
    for key in ("max_payload_bytes","max_entries","max_records"):
        for value in (-1,True,1.0):
            rejected(key+"-"+repr(value),lambda key=key,value=value:C.FindallCache(**{key:value}))
    rejected("unrecognized-regex-identity",lambda:C.FindallCache().findall("unknown",b"",lambda:[]))
    rejected("noncallable-scanner",lambda:C.FindallCache().findall(C.CENSUS,b"",None))
    rejected("mutable-scanner-value",lambda:C.FindallCache().findall(C.CENSUS,b"x",lambda:[bytearray(b"x")]))
    need(len(rejects)==16,"complete source and cache API rejection population")
    need(first_bad is not None,"actual post-collection original rejection fixture")
    def mutant(raw,filename,label):
        model=types.ModuleType(label);model.__file__=str(filename)
        model.__dict__["_explicit_dense_regex_cache"]=C.FindallCache()
        exec(compile(raw,str(filename),"exec",dont_inherit=True,optimize=0),model.__dict__)
        return model
    baseline_trace=trace(original,*first_bad)
    filename_mutant=mutant(candidate,Path(str(logical)+".derived-cache"),"_wrong_dense_filename")
    filename_trace=trace(filename_mutant,*first_bad)
    need(not baseline_trace["returned"] and not filename_trace["returned"] and
         baseline_trace!=filename_trace,"real changed-filename full-trace counterexample")
    before_line,after_line=D.EDITS[0]
    left,right=after_line.split(b" = ",1)
    multiline=candidate.replace(after_line,left+b" = (\n            "+right.rstrip(b"\n")+b"\n        )\n",1)
    need(multiline.count(b"\n")==candidate.count(b"\n")+2,"real physical line shift")
    multiline_model=mutant(multiline,logical,"_wrong_dense_lines")
    multiline_trace=trace(multiline_model,*first_bad)
    need(not multiline_trace["returned"] and baseline_trace!=multiline_trace,
         "real changed-line-count full-trace counterexample")
    try:D.inverse(multiline,original_bytes)
    except AssertionError:multiline_rejected=True
    else:multiline_rejected=False
    need(multiline_rejected,"whole source inverse rejects line-shift mutant")
    counterexamples=[
        dict(case="filename-marker-breaks-original-full-trace",original=baseline_trace,mutant=filename_trace,
             candidate=D.pin(candidate),compile_filename=str(logical)+".derived-cache"),
        dict(case="multiline-substitution-breaks-original-full-trace",original=baseline_trace,mutant=multiline_trace,
             candidate=D.pin(multiline),compile_filename=str(logical),whole_inverse_rejected=True)]
    need(len(extras)==16,"complete additional positive/bypass/error population")
    _,after=S.bootstrap(args.expected_inputs_sha256)
    need(before==after,"all complete fixed input bytes/modes/physical identities unchanged")
    candidate_record=S.save(args.output/"dense-parser.py",candidate)
    inverse_record=S.save(args.output/"source-inverse.json",proof)
    passed=sum(row["original"]["outcome"]["returned"] for row in rows)
    report=dict(schema="heptatorch.noalias3485.dense-regex-cache-controls.v1",
        status="PASS_FINITE_FIXED_DENSE_REGEX_VALUES_GUARDS_AND_WHOLE_TRACES_ONLY",
        source_inverse=proof,inputs_before=before,inputs_after=after,
        candidate=candidate_record,inverse=inverse_record,original_limits=original.LIMITS,
        original_name_pattern_base64=base64.b64encode(original.NAME).decode(),
        original_call_pattern_base64=base64.b64encode(original.CALL.pattern).decode(),
        original_call_flags=original.CALL.flags,finite_population=len(rows),
        original_accepted=passed,original_rejected=len(rows)-passed,
        full_original_results_and_guard_sequences=rows,complete_original_rejection_traces=traces,
        additional_controls=extras,source_and_API_rejections=rejects,
        original_trace_boundary_counterexamples=counterexamples,cache_statistics=bounds(cache),
        entire_original_parse_source_body_executed_with_only_three_explicit_substitutions=True,
        all_original_require_predicates_and_order_preserved=True,
        all_original_limits_preserved=True,whole_parse_graph_cached=False,
        fresh_original_container_graph_each_call=True,
        whole_trace_scope="ordinary original parser rejection paths after successful fixed regex evaluation",
        equality_scope="fixed single-threaded unchanged regex globals; bytes values, container order and original guard decisions",
        excluded_claims=["arbitrary regex-global replacement or scanner substitution",
                         "concurrent calls","bytes object identity observations",
                         "resource-exhaustion or helper exception traceback/timing"],
        physical_reads_skipped=False,full_reader_executed=False,compiler_executed=False,
        native_executed=False,Torch_executed=False,performance_qualified=False,runtime_qualified=False)
    S.save(args.output/"report.json",report)
    print(json.dumps(dict(status=report["status"],finite_population=len(rows),
        accepted=passed,rejected=len(rows)-passed,complete_trace_equalities=len(traces),
        additional_controls=len(extras),source_and_API_rejections=len(rejects),
        trace_counterexamples=len(counterexamples),candidate=D.pin(candidate)),sort_keys=True))
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    return run(parser.parse_args())

if __name__=="__main__":
    raise SystemExit(main())
