"""Read every declared optimization record without reexecuting the full reader.

This independent layer retains all original physical reads in the executed
reader. It is a sidecar verifier, not a replacement numerical oracle.
"""
import argparse,collections,hashlib,json,math,os,stat,sys,types
from pathlib import Path
SINGLE_PROGRAM={"bytes":18748,"sha256":"e26dd38a3a45cccc4f9c389d04a39460561a812829ec7e666cbb8590e89b2ef0"}
SINGLE_LOCK="a2349691e542b6743d6a1c096a09557eba1483e19fd8f046101ef6d82fe4eafc"
OLD_LOCK="2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")

def need(ok,message):
    if not ok:raise AssertionError("complete optimized binding readback: "+message)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def physical(s):return {name:getattr(s,name) for name in FIELDS}

def source(path,expected):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644,"fixed ordinary executable source")
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),"same opened executable")
        raw=stream.read()
        need(physical(os.fstat(stream.fileno()))==physical(before),"whole opened executable unchanged")
    need(physical(path.lstat())==physical(before) and pin(raw)==expected,"whole fixed executable")
    return raw,dict(path=str(path),**pin(raw),mode=0o644,physical_identity=physical(before))

def subject(package,expected):
    need(expected==SINGLE_LOCK,"the explicit fixed optimization source lock")
    path=Path(package)/"optimized_bind.py";raw,row=source(path,SINGLE_PROGRAM)
    module=types.ModuleType("complete_optimization_sidecar_fixed_subject");module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(source(path,SINGLE_PROGRAM)==(raw,row),"fixed readback subject unchanged")
    sources,records=module.bootstrap(expected)
    return module,sources,records

def closed_population(root,names):
    root=Path(root);names=set(names)
    need(root.is_absolute() and root.resolve(strict=True)==root and root.is_dir(),"canonical closed population root")
    wanted_dirs={str(p) for name in names for p in Path(name).parents if p!=Path(".")}
    population=list(root.rglob("*"));files=set();directories=set()
    for path in population:
        mode=path.lstat().st_mode
        need(not path.is_symlink() and (stat.S_ISREG(mode) or stat.S_ISDIR(mode)),
             "every population entry is an ordinary file or directory")
        relative=path.relative_to(root).as_posix()
        (files if stat.S_ISREG(mode) else directories).add(relative)
    need(files==names and directories==wanted_dirs,"entire fixed file and directory population")
    return dict(files=sorted(files),directories=sorted(directories),special_files_rejected=True)

def stream_record(O,path):
    path=Path(path);before=O.identity(path)
    need(stat.S_IMODE(before["st_mode"])==0o644,"whole output mode")
    digest=hashlib.sha256();size=0
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno()))==before,"same complete output descriptor")
        while True:
            chunk=stream.read(1<<20)
            if not chunk:break
            digest.update(chunk);size+=len(chunk)
        need(physical(os.fstat(stream.fileno()))==before,"whole output descriptor through EOF")
    need(O.identity(path)==before and size==before["st_size"],"whole streamed output unchanged")
    return dict(path=str(path),bytes=size,sha256=digest.hexdigest(),mode=0o644,physical_identity=before)

def same(O,left,right):return O.canonical(left)==O.canonical(right)

def checked_cache(O,current,empty):
    need(type(current) is dict and set(current)==set(empty),"complete fixed cache statistic fields")
    for name in ("schema","limits","entire_input_bytes_in_key","whole_process_memory_bound_claimed",
                 "physical_reads_skipped","filesystem_or_network_cache"):
        need(same(O,current[name],empty[name]),"unchanged cache scope: "+name)
    retained=current["retained"];limits=current["limits"]
    need(type(retained) is dict and set(retained)=={"entries","payload_bytes","records"},"all retained cache populations")
    for field,cap in (("entries","max_entries"),("payload_bytes","max_payload_bytes"),("records","max_records")):
        need(type(retained[field]) is int and 0<=retained[field]<=limits[cap],"bounded retained cache: "+field)
    need(set(current["parsers"])==set(empty["parsers"]),"all original fixed parser identities")
    for tag,row in current["parsers"].items():
        need(type(row) is dict and set(row)==set(empty["parsers"][tag]),"all fixed per-parser counters")
        need(all(type(v) is int and v>=0 for v in row.values()),"exact nonnegative parser counts")
        need(row["hits"]+row["misses"]<=row["calls"] and row["scans"]==row["calls"]-row["hits"]
             and row["scan_exceptions"]<=row["scans"] and row["bypasses"]<=row["calls"]
             and row["evictions"]<=row["misses"],"fixed scanner accounting")
    return current

def checked_nested(O,current,context,sources,package,nested):
    expected=context.report();counts=current["execution_counts"];events=current["events"]
    need(type(counts) is dict and set(counts)==set(context.paths),"every declared execution-count role")
    need(all(type(v) is int and v>0 for v in counts.values()) and counts["join3470"]>=3,
         "all original entry execution-count predicates")
    need(type(events) is list,"complete ordered source event sequence")
    observed=collections.Counter()
    common=O.load(sources["basis-nested/parent-common.py"],
                  context.paths["parent-common"],"readonly_original_common_event_record")
    _,common_record=common.read(context.paths["parent-common"])
    for event in events:
        need(type(event) is dict and type(event.get("role")) is str,"ordinary complete source event")
        role=event["role"]
        if role=="parent-common-read":
            wanted=dict(role=role,path=str(context.paths["parent-common"]),physical_input=common_record)
            need(same(O,event,wanted),"complete original common physical read event")
            continue
        need(role in context.paths and set(event)=={"role","path","compile_filename","original_compile_defaults"},
             "every declared source execution event field")
        need(event["path"]==event["compile_filename"]==str(context.paths[role])
             and type(event["original_compile_defaults"]) is bool,"original logical filename and compile mode")
        permitted=(False,True) if role=="join3470" else (True,) if role in ("compose3476","compose3478") else (False,)
        need(event["original_compile_defaults"] in permitted,"actual declared loader compile policy")
        observed[role]+=1
    need(dict(observed)==counts,"all recorded execution events and role counts agree")
    need(sum(e["role"]=="parent-common-read" for e in events)==counts["parent-common"],
         "each private original common module has its complete physical read record")
    expected["execution_counts"]=counts;expected["events"]=events
    expected["cache"]=checked_cache(O,current["cache"],expected["cache"])
    D=O.load(sources["dense_readback.py"],package/"dense_readback.py","complete_dense_execution_evidence")
    expected["complete_dense_source_execution"]=D.checked(O,current["complete_dense_source_execution"],context,nested,sources)
    events,extra_inputs=D.checked_passthrough(O,current["complete_cold_original_passthrough"],context)
    expected["complete_cold_original_passthrough"]=events
    need(same(O,current,expected),"every complete nested-source derivation and execution field")
    return current,extra_inputs

def complete_inputs(O,rows):
    for path,row in rows.items():
        raw,actual=O.read(Path(row["path"]),row)
        need(same(O,actual,row),"all complete bound source identities remain unchanged")
    return rows

def verify(output,package,expected_optimization_lock_sha256,expected_arguments=None,bind=None):
    output,package=Path(output),Path(package);directory=output.with_name(output.name+".optimization")
    O,sources,own=subject(package,expected_optimization_lock_sha256)
    own_population=closed_population(package,set(sources)|{"inputs.json"})
    raw,report_row=O.read(directory/"report.json");report=O.parse(raw)
    request_raw,request_row=O.read(directory/"request.json");request=O.parse(request_raw)
    need(set(request)=={"arguments","original_argv"},"complete original optimization request")
    values=request["arguments"]
    need(type(values) is dict and set(values)=={"original_package","build","source_package","output",
         "expected_optimization_lock_sha256","expected_lock_sha256","expected_source_report_sha256",
         "expected_successor_report_sha256","original_result_reference","expected_original_result_sha256"},
         "all exact original isolated-entry arguments")
    if expected_arguments is not None:need(same(O,values,expected_arguments),"all caller-fixed actual arguments")
    args=types.SimpleNamespace(**{k:Path(v) if v is not None and k in
        ("original_package","build","source_package","output","original_result_reference") else v for k,v in values.items()})
    need(args.output==output and args.expected_optimization_lock_sha256==SINGLE_LOCK
         and args.expected_lock_sha256==OLD_LOCK,"actual original output and complete source locks")
    for path in (args.original_package,args.build,args.source_package):
        need(path.is_absolute() and path.resolve(strict=True)==path and path.is_dir(),"canonical original input role")
    for key,value in values.items():
        if key.startswith("expected_") and value is not None:
            need(type(value) is str and O.re.fullmatch("[0-9a-f]{64}",value) is not None,"whole expected digest")
    need((args.original_result_reference is None)==(args.expected_original_result_sha256 is None),
         "both existing-reference roles or neither")
    binding_raw,binding_record=O.read(args.original_package/"binding.py",O.BINDING)
    custody_raw,custody_record=O.read(args.original_package/"custody.py",O.CUSTODY)
    need(binding_raw==sources["basis-binding.py"] and custody_raw==sources["basis-custody.py"],
         "complete original readers equal all retained bases")
    K=O.load(custody_raw,args.original_package/"custody.py","sidecar_unchanged_original_custody")
    _,original=K.bootstrap(args.original_package,OLD_LOCK)
    P=O.load(sources["custody_read_once.py"],package/"custody_read_once.py","sidecar_pin_source_deriver")
    G=O.load(sources["retained_graphs.py"],package/"retained_graphs.py","sidecar_graph_source_deriver")
    A=O.load(sources["adapter.py"],package/"adapter.py","sidecar_complete_adapter_source")
    I=O.load(sources["complete_integration.py"],package/"complete_integration.py","sidecar_complete_source_integration")
    adapter,context,nested=I.prepare(sources,package,args,A,P,G,O.read,O.parse,O.load,O.need,O.pin)
    executed,binding_proof=adapter.derive_binding(binding_raw)
    custody_derived=context.dense.candidates['cold-custody']
    custody_proof=context.dense.proofs['cold-custody']

    original_argv=[str(args.original_package/"binding.py"),"--build",str(args.build),
        "--source-package",str(args.source_package),"--expected-source-report-sha256",args.expected_source_report_sha256,
        "--expected-successor-report-sha256",args.expected_successor_report_sha256,
        "--expected-lock-sha256",OLD_LOCK,"--output",str(output)]
    need(request["original_argv"]==original_argv,"whole original underlying main arguments")
    reference_before=None
    if args.original_result_reference is not None:
        reference_before=O.stream_reference(args.original_result_reference,args.expected_original_result_sha256)
        need(args.original_result_reference!=output and
             (reference_before["physical_identity"]["st_dev"],reference_before["physical_identity"]["st_ino"])!=
             (O.identity(output)["st_dev"],O.identity(output)["st_ino"]),"independent existing original result")
    initial=dict(schema="heptatorch.noalias3485.complete-cache-single-bind.v1",
        status="SOURCE_ADMISSION_ONLY_FULL_BIND_NOT_COMPLETED",consumer_inputs_before=own,
        original_consumer_inputs_before=original,original_binding_input=binding_record,
        original_custody_input=custody_record,original_argv=original_argv,
        whole_binding_derivation=binding_proof,whole_source_verify_derivation=context.proofs["final-source"],
        whole_custody_derivation=custody_proof,original_nested_inputs_before=nested,
        initial_nested_derivations=context.report(),original_package_modified=False,
        complete_original_bind_body_executed=False,derived_reader_main_attempted=False,
        derived_reader_main_returned_normally=False,original_result_reference_before=reference_before,
        audit_hooks_removed=False,physical_reads_skipped=False,original_result_fields_changed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,pair_executed=False,runtime_qualified=False)
    initial_raw,initial_row=O.read(directory/"source-admission.json")
    need(same(O,O.parse(initial_raw),initial),"every complete initial source admission field recomputed")
    expected_executed={"executed-binding.py":executed,"executed-source.py":context.candidates["final-source"],
                       "executed-custody.py":custody_derived}
    expected_executed.update({("executed-nested-"+role+".py"):value for role,value in context.candidates.items()})
    expected_executed.update({("executed-dense-"+role+".py"):value for role,value in context.dense.candidates.items()})
    records={str(package/"inputs.json"):own["inputs.json"],str(directory/"request.json"):request_row,
             str(directory/"source-admission.json"):initial_row,str(directory/"report.json"):report_row}
    for row in own.values():records[row["path"]]=row
    for name,value in expected_executed.items():
        actual,row=O.read(directory/name,O.pin(value))
        need(actual==value,"every complete actually executed derivative source")
        records[str(directory/name)]=row
    execution_population=closed_population(directory,set(expected_executed)|{"request.json","source-admission.json","report.json"})
    current,passthrough_inputs=checked_nested(O,report["actual_nested_source_execution"],context,sources,package,nested)
    source_record=K.read(context.paths["final-source"])[1]
    expected_source_proof=dict(original_input=source_record,derivation=context.proofs["final-source"],
        executed_source=O.pin(context.candidates["final-source"]),
        logical_module_path_preserved_for_original_input_resolution=str(context.paths["final-source"]),
        compile_filename=str(context.paths["final-source"]))
    need(type(report["actual_custody_derivations"]) is list and report["actual_custody_derivations"]
         and all(same(O,row,custody_proof) for row in report["actual_custody_derivations"]),
         "every observed whole custody derivative equals its recomputed source")
    comparison=None
    if reference_before is not None:
        comparison=O.compare_reference(output,args.original_result_reference,reference_before)
    result=stream_record(O,output)
    elapsed=report["elapsed_seconds"]
    need(type(elapsed) in (int,float) and math.isfinite(elapsed) and 0<=elapsed<=1200,
         "recorded inner elapsed under the original unchanged ceiling")
    expected=dict(initial)
    expected.update(status="PASS_EXPLICIT_COMPLETE_CACHE_FULL_SINGLE_BIND_ONLY",
        derived_reader_main_attempted=True,derived_reader_main_returned_normally=True,
        consumer_inputs_after=own,original_nested_inputs_after=nested,actual_nested_source_execution=current,
        original_consumer_inputs_after=original,actual_source_derivations=[expected_source_proof],
        actual_custody_derivations=[custody_proof for _ in report["actual_custody_derivations"]],
        elapsed_seconds=elapsed,complete_output=result,whole_original_result_comparison=comparison)
    need(same(O,report,expected),"every complete final optimization report field")
    for row in original.values():records[row["path"]]=row
    records[nested["original_top"]["path"]]=nested["original_top"]
    for row in nested["original_source_roles"].values():records[row["path"]]=row
    for row in list(nested["dense_source_roles"].values())+list(passthrough_inputs.values()):
        need(row["path"] not in records or same(O,records[row["path"]],row),"same complete repeated input identity")
        records[row["path"]]=row
    if bind is not None:
        need(callable(bind),"explicit complete small-input binding callback")
        for path,row in records.items():
            before_raw,_=O.read(Path(path),row)
            need(bind(Path(path),row["sha256"])==before_raw,"all complete small sidecar and source bytes bound")
    _,own_after=O.bootstrap(expected_optimization_lock_sha256)
    _,original_after=K.bootstrap(args.original_package,OLD_LOCK)
    nested_after=I.recheck(nested,O.read,O.canonical,O.need)
    need(same(O,own,own_after) and same(O,original,original_after) and same(O,nested,nested_after),
         "all original and explicit source populations unchanged after pure readback")
    complete_inputs(O,records)
    need(closed_population(package,set(sources)|{"inputs.json"})==own_population
         and closed_population(directory,set(expected_executed)|{"request.json","source-admission.json","report.json"})==execution_population,
         "complete source and execution populations unchanged")
    need(same(O,stream_record(O,output),result),"every complete result byte and physical identity stable through readback")
    return dict(schema="heptatorch.noalias3485.complete-cache-optimization-readback.v1",
        status="PASS_COMPLETE_CACHE_OPTIMIZATION_SIDECAR_READBACK_ONLY",
        complete_output=result,complete_optimization_report=report_row,
        complete_initial_source_admission=initial_row,complete_request=request_row,
        complete_bound_inputs=records,complete_own_population=own_population,
        complete_execution_population=execution_population,whole_original_result_comparison=comparison,
        complete_source_derivations_recomputed=True,all_complete_executed_derivative_bytes_compared=True,
        all_final_report_fields_compared=True,full_binding_reexecuted=False,
        new_child_launched=False,permanent_audit_hook_installed=False,compiler_executed=False,
        native_executed=False,Torch_executed=False,pair_executed=False,runtime_qualified=False)

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--binding-output",type=Path,required=True)
    p.add_argument("--optimization-package",type=Path,required=True)
    p.add_argument("--expected-optimization-lock-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "the active original isolated source interpreter")
    result=verify(args.binding_output,args.optimization_package,args.expected_optimization_lock_sha256)
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True)==args.output.parent
         and not args.output.exists() and not args.output.is_symlink()
         and not args.output.is_relative_to(args.optimization_package)
         and not args.output.is_relative_to(args.binding_output.with_name(args.binding_output.name+".optimization")),
         "new independent pure readback record")
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with args.output.open("xb") as stream:stream.write(raw)
    args.output.chmod(0o644)
    need(args.output.read_bytes()==raw,"whole independent readback result")
    print(json.dumps(dict(status=result["status"],report=dict(path=str(args.output),**pin(raw))),sort_keys=True),flush=True)
    return 0

if __name__=="__main__":raise SystemExit(main())
