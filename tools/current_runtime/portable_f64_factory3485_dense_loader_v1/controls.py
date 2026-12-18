"""Finite loader/code-install controls only; no full source gate, bind or native work."""
import argparse
import base64
import gzip
import hashlib
import importlib.util
import json
import sys
import traceback
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent

def need(ok,message):
    if not ok:raise AssertionError("dense loader finite controls: "+message)

def bootstrap(expected):
    lock_raw=(HERE/"inputs.json").read_bytes()
    need(hashlib.sha256(lock_raw).hexdigest()==expected,"whole caller-pinned lock")
    lock=json.loads(lock_raw);raw=(HERE/"source.py").read_bytes();want=lock["files"]["source.py"]
    need(len(raw)==want["bytes"] and hashlib.sha256(raw).hexdigest()==want["sha256"],
         "complete source-only bootstrap")
    module=types.ModuleType("_dense_loader_finite_bootstrap");module.__file__=str(HERE/"source.py")
    exec(compile(raw,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    root,lock,sources,records=module.bootstrap(expected)
    return module,root,lock,sources,records

def shell(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    return importlib.util.module_from_spec(spec)

def original(S,raw,path,name):
    return S.load(raw,path,name)

def derived(cap,raw,path,name):
    module=shell(path,name);cap.execute(raw,path,module.__dict__)
    return module

def rejection(report,name,call):
    try:call()
    except Exception as error:
        row=dict(name=name,rejected=True,exception_type=type(error).__name__,
                 message=str(error),complete_traceback=traceback.format_exc())
        report["rejections"].append(row)
        return row
    raise AssertionError("required finite rejection accepted: "+name)

def fixture_tree(S,C,bases,out):
    root=out/"physical-fixtures";root.mkdir()
    top={name:str(root/name) for name in ("consumer_package","parent_consumer_package",
         "source_package","prepared_source_root","e891_source_root","successor_source_root")}
    paths=C.role_paths(top)
    for role,path in paths.items():S.save(path,bases[role])
    records={role:S.read(path)[1] for role,path in paths.items()}
    return paths,records

def watch_audit():
    events=[];target=[None]
    def hook(event,args):
        forbidden=event in ("subprocess.Popen","os.system","os.exec","os.fork","os.forkpty",
                            "os.posix_spawn","ctypes.dlopen","socket.__new__")
        forbidden=forbidden or (event=="import" and str(args[0]).split(".")[0] in ("torch","numpy","ctypes"))
        if forbidden:raise AssertionError("finite source-only controls forbid "+event)
        if event=="open" and target[0] is not None and isinstance(args[0],str):
            path=Path(args[0])
            if path==target[0] or (path.parent==target[0].parent/"__pycache__"
                                   and path.name.startswith("build_portable.")):
                events.append(dict(event="open",path=str(path),mode=args[1],flags=args[2]))
    sys.addaudithook(hook)
    return events,target

def control_load_reads(S,cap,bases,paths,report):
    for role in ("parent-custody","cold-custody","parent-common","support-original",
                 "support-e891","support-factory","support-noalias"):
        old=original(S,bases[role],paths[role],"original_read_controls_"+role.replace("-","_"))
        new=derived(cap,bases[role],paths[role],"derived_read_controls_"+role.replace("-","_"))
        target=paths["dense-parser"] if role.endswith("custody") else paths["dense-partition"]
        old_reads=[];new_reads=[];old_read=old.read;new_read=new.read
        def before(path,*args,**kwargs):
            old_reads.append(str(path));return old_read(path,*args,**kwargs)
        def after(path,*args,**kwargs):
            new_reads.append(str(path));return new_read(path,*args,**kwargs)
        old.read=before;new.read=after
        try:
            old_value=(old.module(target,"original_one_read_module") if role=="parent-common"
                       else old.load(target,"original_two_read_module"))
            new_value=(new.module(target,"derived_one_read_module") if role=="parent-common"
                       else new.load(target,"derived_two_read_module"))
        finally:old.read=old_read;new.read=new_read
        expected=[str(target)]*(1 if role=="parent-common" else 2)
        need(old_reads==new_reads==expected,"every original loader read retained in order "+role)
        old_parser=old_value if role.endswith("custody") else old_value.build
        new_parser=new_value if role.endswith("custody") else new_value.build
        need(old_parser.LIMITS==new_parser.LIMITS and old_parser.SUPPORT==new_parser.SUPPORT,
             "complete original parser limits and support globals")
        report["positive"].append(dict(name=role+"-original-read-order",
            original_reads=old_reads,derived_reads=new_reads,original_read_count=len(expected),
            original_parser_limits=old_parser.LIMITS,whole_source_inverse=cap.proofs[role]))

def parser_controls(S,mods,cap,bases,paths,report,audit,target):
    C,F=mods["C"],mods["F"]
    O=S.load(report.pop("_oracle_raw"),HERE/"dense-cache/controls.py","fixed_dense_parser_control_oracles")
    target[0]=paths["dense-parser"];mark=len(audit)
    baseline=original(S,bases["dense-partition"],paths["dense-partition"],"baseline_fixed_partition")
    original_opens=audit[mark:]
    mark=len(audit)
    first=derived(cap,bases["dense-partition"],paths["dense-partition"],"first_explicit_partition")
    derived_opens=audit[mark:]
    need(derived_opens[:len(original_opens)]==original_opens and len(derived_opens)==len(original_opens)+2,
         "unchanged SourceFileLoader IO prefix followed by two explicit complete install reads")
    second=derived(cap,bases["dense-partition"],paths["dense-partition"],"second_explicit_partition")
    target[0]=None
    need(first is not second and first.build is not second.build
         and first.build.parse_source is not second.build.parse_source,
         "new private partition, parser module and function for each import")
    need(first.build.parse_source.__globals__ is first.build.__dict__
         and second.build.parse_source.__globals__ is second.build.__dict__,
         "separate original module globals")
    report["positive"].append(dict(name="actual-original-SourceFileLoader-prefix",
        original_open_events=original_opens,derived_open_events=derived_opens,
        new_module_and_function_objects_each_import=True))
    rows=[];accepts=rejects=0
    for name,raw,unit in F.fixtures():
        cap.cache.clear()
        original_result=O.outcome(baseline.build,raw,unit)
        miss=O.outcome(first.build,raw,unit)
        hit=O.outcome(first.build,raw,unit)
        need(original_result==miss==hit,"full typed result, order and all original require decisions: "+name)
        row=dict(name=name,input=S.pin(raw),unit=unit,complete_original_observation=original_result,
                 complete_miss_equal=True,complete_hit_equal=True)
        if original_result["outcome"]["returned"]:accepts+=1
        else:
            rejects+=1;cap.cache.clear()
            old_trace=O.trace(baseline.build,raw,unit);miss_trace=O.trace(first.build,raw,unit)
            hit_trace=O.trace(first.build,raw,unit)
            need(old_trace==miss_trace==hit_trace,"complete uninstrumented original traceback: "+name)
            row["complete_original_trace"]=old_trace
            row["complete_miss_trace_equal"]=row["complete_hit_trace_equal"]=True
        O.bounds(cap.cache)
        rows.append(row)
    need(len(rows)==563 and accepts==531 and rejects==32,"entire fixed finite fixture population")
    sample=F.program(F.function())
    left=first.build.parse_source(sample);right=second.build.parse_source(sample)
    need(left==right and left is not right and left["definitions"] is not right["definitions"],
         "independent entire result graphs across distinct private modules")
    left["definitions"].clear()
    need(second.build.parse_source(sample)==right,"mutating a result does not affect later results")
    report["parser_cases"]=rows
    report["parser_population"]=dict(total=len(rows),original_accepts=accepts,original_rejects=rejects,
        whole_tracebacks_compared=rejects,all_fifteen_original_require_expressions_retained=True)
    report["positive"].append(dict(name="fresh-result-graphs-and-private-modules",passed=True))

def forwarding_controls(S,sources,cap,bases,paths,report):
    common=original(S,bases["parent-common"],paths["parent-common"],"original_outputs_common")
    class Outputs:
        def __init__(self):
            self.common=common;self.calls=[];self.saved=[];self.counts={"kept":1}
        def module(self,path,name):
            self.calls.append((path,name));return ("original-module",path,name)
        def save(self,*args,**kwargs):
            self.saved.append((args,kwargs));return self.saved[-1]
    original_outputs=Outputs();old_paths={"join3470":paths["parent-common"].parent/"basis-join3470.py",
        "compose3476":paths["parent-common"].parent/"compose3476.py",
        "compose3478":paths["parent-common"].parent/"compose3478.py"}
    class OldCommon:
        def __init__(self):self.calls=[]
        def module(self,path,name):
            self.calls.append((path,name));return ("old-three-role-module",path,name)
    old_common=OldCommon()
    old_context=types.SimpleNamespace(role=lambda path:next((r for r,p in old_paths.items() if p==path),None))
    N=S.load(sources["provenance/nested-context-95f6053.py"],
             HERE/"provenance/nested-context-95f6053.py","fixed_existing_48_output_forwarder")
    existing=N.OutputForwarder(original_outputs,old_common,old_context)
    proxy=cap.wrap_outputs(existing)
    need(proxy.counts is original_outputs.counts,"original saved-output count dictionary forwarded")
    value=object();need(proxy.save(value,key=value)==((value,),{"key":value}),"save values and call untouched")
    for role,path in old_paths.items():
        need(proxy.module(path,role)==("old-three-role-module",path,role),"each existing old three-role route retained")
    other=paths["parent-common"].parent/"unrelated.py"
    need(proxy.module(other,"unrelated")==("original-module",other,"unrelated"),"unrelated route forwarded")
    support=proxy.module(paths["support-original"],"additional_original_support")
    partition=proxy.module(paths["dense-partition"],"additional_original_partition")
    need(callable(support.bind) and callable(partition.partition),"both additional real modules loaded")
    need(old_common.calls==[(p,r) for r,p in old_paths.items()]
         and original_outputs.calls==[(other,"unrelated")],"exact old and unrelated routing populations")
    report["positive"].append(dict(name="compose-with-unchanged-48-output-forwarder",
        original_three_roles_preserved=list(old_paths),additional_roles=["support-original","dense-partition"],
        save_and_counts_forwarded_unchanged=True,unrelated_route_unchanged=True))

def guard_after_read_controls(S,sources,cap,bases,paths,out,report):
    path=out/"ordinary-independent-module.py";S.save(path,b"value=17\n")
    for role in ("parent-custody","cold-custody","support-original","support-e891","support-factory","support-noalias"):
        raw=(sources["prior/"+role+"-read-once.py"] if role.endswith("custody") else bases[role])
        old=original(S,raw,paths[role],"original_guard_"+role.replace("-","_"))
        new=derived(cap,bases[role],paths[role],"derived_guard_"+role.replace("-","_"))
        def exercise(module):
            calls=[];reader=module.read
            def controlled(p,*args,**kwargs):
                calls.append(str(p));result=reader(p,*args,**kwargs)
                if len(calls)==2:
                    if role.endswith("custody"):
                        data,row=result;row=dict(row,sha256="0"*64);return data,row
                    return result+b"\n"
                return result
            module.read=controlled
            try:
                module.load(path,"actual_finite_read_guard_target")
            except Exception as error:
                result=dict(exception_type=type(error).__name__,message=str(error),
                            complete_traceback=traceback.format_exc(),calls=calls)
            else:raise AssertionError("original second read guard did not reject")
            finally:module.read=reader
            return result
        expected=exercise(old);actual=exercise(new)
        need(expected==actual and len(actual["calls"])==2,"original second read rejection and whole trace "+role)
        report["positive"].append(dict(name=role+"-second-read-original-rejection",
                                      complete_original_observation=expected,derived_whole_trace_equal=True))

def source_and_install_rejections(S,mods,cap,bases,paths,candidates,report):
    D,P,C=mods["D"],mods["P"],mods["C"]
    for role,raw in bases.items():
        derive=(lambda value:P.derive(value)) if role=="dense-parser" else (lambda value,r=role:D.derive(value,r))
        rejection(report,role+"-whole-source-change",lambda d=derive,b=raw:d(b+b"\n"))
        rejection(report,role+"-mutable-source",lambda d=derive,b=raw:d(bytearray(b)))
        if role=="dense-parser":
            call=lambda:P.inverse(candidates[role]+b"\n",raw)
        else:
            call=lambda r=role,b=raw:D.inverse(candidates[r]+b"\n",b,r)
        rejection(report,role+"-whole-candidate-change",call)
    rejection(report,"unknown-complete-role",lambda:D.derive(bases["parent-common"],"unknown"))
    rejection(report,"wrong-fixed-role-path",lambda:cap.execute(bases["parent-common"],
        paths["parent-common"],shell(paths["parent-common"],"wrong_role").__dict__,role="dense-parser"))
    def fresh():
        spec=importlib.util.spec_from_file_location("current_runtime_build",paths["dense-parser"])
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return spec,module
    edits=[
        ("co_filename",lambda f:setattr(f,"__code__",f.__code__.replace(co_filename="/different/fixed-source.py"))),
        ("co_firstlineno",lambda f:setattr(f,"__code__",f.__code__.replace(co_firstlineno=f.__code__.co_firstlineno+1))),
        ("co_consts",lambda f:setattr(f,"__code__",f.__code__.replace(co_consts=("altered-first-constant",)+f.__code__.co_consts[1:]))),
        ("co_stacksize",lambda f:setattr(f,"__code__",f.__code__.replace(co_stacksize=f.__code__.co_stacksize+1))),
        ("co_linetable",lambda f:setattr(f,"__code__",f.__code__.replace(co_linetable=f.__code__.co_linetable+b"\x00"))),
        ("unit_default",lambda f:setattr(f,"__defaults__",(True,))),
    ]
    for name,edit in edits:
        spec,module=fresh();edit(module.parse_source)
        rejection(report,"install-rejects-full-"+name,lambda s=spec,m=module:cap.install_after_original_import(s,m))
    spec,module=fresh()
    module.sha.__code__=module.sha.__code__.replace(co_filename="/different/other-function.py")
    rejection(report,"install-rejects-other-function-code",lambda:cap.install_after_original_import(spec,module))
    spec,module=fresh();f=module.parse_source
    module.parse_source=types.FunctionType(f.__code__,dict(module.__dict__),f.__name__,f.__defaults__)
    rejection(report,"install-rejects-foreign-function-globals",lambda:cap.install_after_original_import(spec,module))
    spec,module=fresh();module._explicit_dense_regex_cache=object()
    rejection(report,"install-rejects-existing-cache-binding",lambda:cap.install_after_original_import(spec,module))
    spec,module=fresh();spec.origin="/different/physical-parser.py"
    rejection(report,"install-rejects-origin",lambda:cap.install_after_original_import(spec,module))
    spec,module=fresh();spec.loader=object()
    rejection(report,"install-rejects-loader-type",lambda:cap.install_after_original_import(spec,module))
    spec,module=fresh();module.__file__="/different/logical-parser.py"
    rejection(report,"install-rejects-module-filename",lambda:cap.install_after_original_import(spec,module))
    spec,module=fresh();cap.install_after_original_import(spec,module)
    rejection(report,"install-rejects-module-reuse",lambda:cap.install_after_original_import(spec,module))
    spec,module=fresh();reader=C.read_fixed;calls=[]
    def changed_record(path,expected):
        raw,row=reader(path,expected);calls.append(str(path))
        return raw,(dict(row,sha256="0"*64) if len(calls)==2 else row)
    C.read_fixed=changed_record
    try:
        rejection(report,"install-rejects-after-read-record-mismatch",
                  lambda:cap.install_after_original_import(spec,module))
    finally:C.read_fixed=reader
    need(len(calls)==2 and cap.installations[-1]["install_returned_normally"] is False,
         "failed post-install read is preserved as attempted and not successful")
    report["positive"].append(dict(name="post-install-failure-evidence",
        two_real_complete_reads=calls,fault="finite returned-record mismatch",
        attempted=True,returned_normally=False))
    delegated=[]
    def fallback(raw,path,namespace,**kwargs):
        delegated.append(dict(raw=raw,path=path,namespace=namespace,kwargs=kwargs))
        exec(compile(raw,str(path),"exec"),namespace)
    old=cap.fallback_execute;cap.fallback_execute=fallback
    try:
        path=paths["parent-common"].parent/"unknown-exact-route.py"
        namespace={"__file__":str(path),"__name__":"unrelated_private_module"}
        cap.execute(b"answer=17\n",path,namespace,compile_defaults=True)
    finally:cap.fallback_execute=old
    need(len(delegated)==1 and delegated[0]["raw"]==b"answer=17\n"
         and delegated[0]["path"]==path and delegated[0]["namespace"] is namespace
         and delegated[0]["kwargs"]=={"compile_defaults":True} and namespace["answer"]==17,
         "unknown original loader bytes and default flags reach the explicit outer capability")
    report["positive"].append(dict(name="explicit-unknown-route-fallback",passed=True))

def run(args):
    S,root,lock,sources,before=bootstrap(args.expected_inputs_sha256)
    out=S.fresh(args.output,root)
    report=dict(schema="heptatorch.noalias3485.dense-loader-finite-controls.v1",status="RUNNING",
        inputs_before=before,positive=[],rejections=[],full_reader_executed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        performance_qualified=False,runtime_qualified=False)
    failure=None
    try:
        report["actual_basis_producers"]=S.verify_bases(root,sources)
        mods,bases,candidates,proofs=S.derive_all(root,sources)
        report["complete_source_inverses"]=proofs
        C=mods["C"];paths,physical=fixture_tree(S,C,bases,out)
        cap=C.Capability(paths,bases,mods["D"],mods["P"],mods["M"].FindallCache())
        audit,target=watch_audit()
        report["_oracle_raw"]=sources["dense-cache/controls.py"]
        parser_controls(S,mods,cap,bases,paths,report,audit,target)
        control_load_reads(S,cap,bases,paths,report)
        forwarding_controls(S,sources,cap,bases,paths,report)
        guard_after_read_controls(S,sources,cap,bases,paths,out,report)
        source_and_install_rejections(S,mods,cap,bases,paths,candidates,report)
        after={role:S.read(path,physical[role])[1] for role,path in paths.items()}
        need(after==physical,"all nine real original fixture files unchanged in bytes, mode and physical identity")
        report["fixture_originals_before"]=physical;report["fixture_originals_after"]=after
        report["capability"]=cap.report(required_roles=tuple(paths))
        report["inputs_after"]=S.recheck(root,before)
        report["status"]="PASS_FINITE_DENSE_LOADER_SOURCE_AND_TRACE_CONTROLS_ONLY"
        report["positive_count"]=len(report["positive"]);report["rejection_count"]=len(report["rejections"])
    except BaseException as error:
        failure=error
        report.pop("_oracle_raw",None)
        report.update(status="FAIL_FINITE_DENSE_LOADER_CONTROLS",
                      failure=dict(type=type(error).__name__,message=str(error),complete_traceback=traceback.format_exc()))
    raw=S.canonical(report);packed=gzip.compress(raw,mtime=0)
    need(gzip.decompress(packed)==raw,"complete report gzip CRC/EOF readback")
    S.save(out/"report.json.gz",packed)
    summary=dict(status=report["status"],complete_uncompressed_report=S.pin(raw),
                 complete_gzip=S.pin(packed),positive_count=len(report["positive"]),
                 rejection_count=len(report["rejections"]),full_reader_executed=False)
    S.save(out/"summary.json",S.canonical(summary))
    print(json.dumps(summary,sort_keys=True),flush=True)
    if failure is not None:raise failure
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256",required=True)
    parser.add_argument("--output",required=True,type=Path)
    return run(parser.parse_args())

if __name__=="__main__":
    raise SystemExit(main())
