"""Finite composition controls; never invoke bind, source.verify, native or a compiler."""
import argparse,ast,copy,hashlib,importlib.util,json,os,stat,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent

def need(ok,message):
    if not ok:raise AssertionError("complete cache finite composition: "+message)

def module(raw,path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def positive(report,name,**details):
    report["positive"].append(dict(name=name,**details))

def rejected(report,name,call):
    try:call()
    except Exception as error:
        row=dict(name=name,rejected=True,exception_type=type(error).__name__,
                 message=str(error),complete_traceback=traceback.format_exc())
        report["rejections"].append(row);return row
    raise AssertionError("required rejection accepted: "+name)

def fixture(O,N,DC,DD,sources,out):
    root=out/"original-source-fixtures";root.mkdir(mode=0o755)
    keys=("consumer_package","successor_consumer_package","original_factory_consumer_package",
          "e891_consumer_package","parent_consumer_package","source_package","prepared_source_root",
          "e891_source_root","successor_source_root")
    top={name:str(root/name) for name in keys}
    paths=N.role_paths(top);dense=DC.role_paths(top)
    rules=O.parse(sources["nested-loader-rules.json"]);contents={}
    for role,path in paths.items():
        key="parser/basis/join3470.py" if role=="join3470" else "basis-nested/"+rules[role]["filename"]
        contents[path]=sources[key]
    for role,path in dense.items():
        key="dense/basis/dense-parser.py" if role=="dense-parser" else "dense/"+DD.RULES[role]["basis_file"]
        need(path not in contents or contents[path]==sources[key],"same whole shared original role")
        contents[path]=sources[key]
    original_package=Path(top["consumer_package"])
    contents[original_package/"binding.py"]=sources["basis-binding.py"]
    records={}
    for path,raw in contents.items():
        path.parent.mkdir(parents=True,exist_ok=True);records[str(path)]=O.save(path,raw)
    cold=root/"cold";cold.mkdir(mode=0o755);O.save(cold/"build.json",top)
    return top,paths,dense,records,types.SimpleNamespace(build=cold,original_package=original_package,
                                                        source_package=Path(top["source_package"]))

def original_reads(old,new,target,method,report,label):
    left=[];right=[];a=old.read;b=new.read
    def one(path,*args,**kwargs):
        left.append(str(path));return a(path,*args,**kwargs)
    def two(path,*args,**kwargs):
        right.append(str(path));return b(path,*args,**kwargs)
    old.read=one;new.read=two
    try:
        previous=getattr(old,method)(target,"complete_original_read_"+label.replace("-","_"))
        current=getattr(new,method)(target,"complete_derived_read_"+label.replace("-","_"))
    finally:old.read=a;new.read=b
    expected=[str(target)]*(1 if method=="module" else 2)
    need(left==right==expected,"all original whole reads remain in order: "+label)
    positive(report,label,original_reads=left,derived_reads=right)
    return previous,current

def run(args):
    started=time.monotonic()
    need(__debug__ and sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,16)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated unoptimized CPython3.12.16")
    lock_raw=(HERE/"inputs.json").read_bytes()
    need(hashlib.sha256(lock_raw).hexdigest()==args.expected_inputs_sha256,"whole fixed candidate input lock")
    lock=json.loads(lock_raw);raw=(HERE/"optimized_bind.py").read_bytes();row=lock["files"]["optimized_bind.py"]
    need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())=={n:row[n] for n in ("bytes","sha256")},
         "complete fixed source entry")
    O=module(raw,HERE/"optimized_bind.py","finite_complete_cache_source_only_entry")
    sources,before=O.bootstrap(args.expected_inputs_sha256)
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True)==args.output.parent
         and not args.output.exists() and not args.output.is_symlink()
         and not args.output.is_relative_to(HERE),"fresh separate finite evidence")
    args.output.mkdir(mode=0o755)
    report=dict(schema="heptatorch.noalias3485.complete-cache-finite-composition.v1",
        status="IN_PROGRESS_SOURCE_ONLY",positive=[],rejections=[],source_inputs_before=before,
        complete_binding_executed=False,source_verify_executed=False,pair_executed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        runtime_qualified=False,performance_qualified=False)
    watched=[]
    def audit(event,values):
        if event in ("subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","socket.__new__"):
            raise AssertionError("finite controls forbid "+event)
        if event=="import" and str(values[0]).split(".")[0] in ("torch","numpy"):
            raise AssertionError("finite controls forbid numerical imports")
        if event in ("object.__getattr__","object.__setattr__") and len(values)>1 and values[1]=="__code__":
            watched.append(event)
    sys.addaudithook(audit)
    try:
        syntax={}
        for name,value in sources.items():
            if name.endswith(".py"):
                ast.parse(value,filename=str(HERE/name))
                compile(value,str(HERE/name),"exec",dont_inherit=True,optimize=0)
                syntax[name]=O.pin(value)
        report["all_complete_python_sources_parsed_and_compiled"]=syntax
        report["whole_entry_and_integration_inverses"]=O.retained_sources(sources)
        P=O.load(sources["custody_read_once.py"],HERE/"custody_read_once.py","finite_complete_pin")
        G=O.load(sources["retained_graphs.py"],HERE/"retained_graphs.py","finite_complete_graphs")
        A=O.load(sources["adapter.py"],HERE/"adapter.py","finite_complete_adapter")
        I=O.load(sources["complete_integration.py"],HERE/"complete_integration.py","finite_complete_integration")
        N=O.load(sources["nested_context.py"],HERE/"nested_context.py","finite_original_nested_context")
        DC=O.load(sources["dense/capability.py"],HERE/"dense/capability.py","finite_fixed_dense_context")
        DD=O.load(sources["dense/derive.py"],HERE/"dense/derive.py","finite_fixed_dense_deriver")
        R=O.load(sources["dense_readback.py"],HERE/"dense_readback.py","finite_complete_dense_readback")
        top,paths,dense,original_records,actual=fixture(O,N,DC,DD,sources,args.output)
        adapter,context,inputs=I.prepare(sources,HERE,actual,A,P,G,O.read,O.parse,O.load,O.need,O.pin)
        subject,executed,proof=adapter.binding_module(sources["basis-binding.py"],actual.original_package/"binding.py")
        report["complete_binding_source_derivation"]=proof
        for role in context.paths:
            O.save(args.output/("executed-nested-"+role+".py"),context.candidates[role])
        for role in context.dense.paths:
            O.save(args.output/("executed-dense-"+role+".py"),context.dense.candidates[role])
        O.save(args.output/"executed-binding.py",executed)
        positive(report,"complete-source-composition-and-unchanged-original-inputs",
                 nested_roles=len(context.paths),dense_roles=len(context.dense.paths))
        old=module(sources["basis-custody.py"],actual.original_package/"custody.py","finite_original_cold_custody")
        K=subject.custody()
        need(K.__file__==old.__file__ and K.read.__code__.co_filename==
             old.__file__+":explicit-immutable-pin-reuse-v1","original custody logical path and explicit prior filename")
        sentinel=args.output/"original-passthrough.py"
        O.save(sentinel,b"value=1701\n\ndef filename():return filename.__code__.co_filename\n")
        baseline,current=original_reads(old,K,sentinel,"load",report,"cold-original-passthrough-two-reads")
        need(current.value==baseline.value==1701 and current.filename()==baseline.filename()==str(sentinel)
             and "_explicit_nested_reader" not in current.__dict__
             and "_explicit_dense_loader" not in current.__dict__,"unchanged original unknown-module executable")
        baseline,parser=original_reads(old,K,dense["dense-parser"],"load",report,"cold-dense-parser-two-reads")
        oracle=O.load(sources["dense/dense-cache/controls.py"],HERE/"dense/dense-cache/controls.py","finite_original_parser_outcome")
        fixtures=O.load(sources["dense/dense-cache/fixtures.py"],HERE/"dense/dense-cache/fixtures.py","finite_parser_envelopes")
        parser_cases=[]
        for label,value,unit in (fixtures.fixtures()[0],fixtures.fixtures()[4],fixtures.fixtures()[16]):
            first=oracle.outcome(baseline,value,unit);next_=oracle.outcome(parser,value,unit);hit=oracle.outcome(parser,value,unit)
            need(O.canonical(first)==O.canonical(next_)==O.canonical(hit),"whole parser result and original require sequence")
            parser_cases.append(dict(name=label,original=first,derived_miss=next_,derived_hit=hit))
        positive(report,"cold-parser-return-and-rejection-through-real-loader",cases=parser_cases)
        _,partition=original_reads(old,K,dense["dense-partition"],"load",report,"cold-partition-original-import-two-reads")
        need(partition.build.__file__==str(dense["dense-parser"]) and
             partition.build.parse_source.__code__.co_filename==str(dense["dense-parser"]),
             "unchanged original SourceFileLoader module identity and code filename")
        for role in ("support-original","support-e891","support-factory","support-noalias"):
            original_support,current_support=original_reads(old,K,dense[role],"load",report,"cold-"+role+"-two-reads")
            expected={name:body for name,body in DD.functions(context.dense.bases[role]).items() if name!="load"}
            observed={name:body for name,body in DD.functions(context.dense.candidates[role]).items() if name!="load"}
            need(expected==observed,"all other complete support definitions unchanged")
            original_reads(original_support,current_support,dense["dense-parser"],"load",report,role+"-nested-two-reads")
        parent_path=paths["parent-custody"]
        parent_old=module(context.bases["parent-custody"],parent_path,"finite_original_parent_custody")
        parent_spec=importlib.util.spec_from_file_location("finite_derived_parent_custody",parent_path)
        parent=importlib.util.module_from_spec(parent_spec)
        context.execute(context.bases["parent-custody"],parent_path,parent.__dict__,"parent-custody")
        original_reads(parent_old,parent,dense["dense-partition"],"load",report,"parent-custody-original-two-reads")
        source_module=adapter.source_reader(K,paths["final-source"],"finite_final_source_module_only")
        need(source_module.__file__==str(paths["final-source"]) and callable(source_module.verify)
             and len(adapter.source_proofs)==1,"original final module loader without verify execution")
        positive(report,"final-source-module-only-original-two-reads",
                 original_input=adapter.source_proofs[0]["original_input"],source_verify_executed=False)
        common=module(context.bases["parent-common"],paths["parent-common"],"finite_original_output_common")
        saved={};reports={};forwarded=[];saved_calls=[]
        class OriginalOutputs:
            def __init__(self):
                self.common=common;self.saved=saved;self.reports=reports
            def module(self,path,name):
                forwarded.append(str(path));return common.module(path,name)
            def save(self,*values):
                saved_calls.append(values);return "same-original-save-result"
        original_outputs=OriginalOutputs();proxy=context.wrap_outputs(original_outputs)
        need(proxy.saved is saved and proxy.reports is reports
             and proxy.save("unchanged")== "same-original-save-result"
             and saved_calls==[("unchanged",)],"all original non-module outputs forwarded by identity")
        value=proxy.module(sentinel,"finite_unknown_original_output")
        need(value.value==1701 and forwarded==[str(sentinel)],"undeclared output path executes original module method")
        ordinary_join=module(context.bases["join3470"],paths["join3470"],"finite_original_join_parser")
        joining=proxy.module(paths["join3470"],"finite_explicit_join_parser")
        sample=fixtures.fixtures()[0][1]
        expected=ordinary_join.functions(sample)
        observed=joining.functions(sample);again=joining.functions(sample)
        need(oracle.freeze(expected)==oracle.freeze(observed)==oracle.freeze(again)
             and observed is not again,"original join values and fresh outer mapping through both proxies")
        for role in ("compose3476","compose3478"):
            value=proxy.module(paths[role],"finite_explicit_"+role)
            need(value.__file__==str(paths[role]) and value.__dict__["_explicit_nested_reader"] is context,
                 "the retained composer loader receives its declared capability")
        for role in ("support-original","dense-partition"):
            value=proxy.module(dense[role],"finite_explicit_outputs_"+role.replace("-","_"))
            need(value.__file__==str(dense[role]) and value.__dict__["_explicit_dense_loader"] is context.dense,
                 "only the two additional output module paths use the dense loader")
        need(forwarded==[str(sentinel)],"declared routes do not fall through to undeclared original method")
        positive(report,"original-output-proxy-composition",
            unchanged_original_fallbacks=forwarded,retained_join_and_composer_paths=[str(paths[r]) for r in ("join3470","compose3476","compose3478")],
            additional_dense_paths=[str(dense[r]) for r in ("support-original","dense-partition")],
            original_saved_and_reports_objects_retained=True,complete_source_replay_executed=False)
        current=context.report()
        R.checked(O,current["complete_dense_source_execution"],context,inputs,sources)
        _,passthrough=R.checked_passthrough(O,current["complete_cold_original_passthrough"],context)
        positive(report,"complete-dense-evidence-readback",
            dense_event_count=len(current["complete_dense_source_execution"]["events"]),
            installation_count=len(current["complete_dense_source_execution"]["installations"]),
            complete_passthrough_inputs=passthrough)
        for name,change in (
            ("dense-count",lambda x:x["execution_counts"].__setitem__("cold-custody",0)),
            ("dense-bool-count",lambda x:x["execution_counts"].__setitem__("cold-custody",True)),
            ("dense-code-pin",lambda x:x["complete_derived_parse_source_code"].__setitem__("co_name","other")),
            ("dense-extra-field",lambda x:x.__setitem__("unexpected",True)),
            ("dense-event-path",lambda x:x["events"][0].__setitem__("path",str(sentinel))),
            ("dense-incomplete-execution",lambda x:x["events"][0].__setitem__("execution_returned_normally",False)),
            ("dense-installation-code",lambda x:x["installations"][0]["derived_parse_code"].__setitem__("sha256","0"*64)),
            ("dense-installation-physical",lambda x:x["installations"][0]["post_import_input_after_install"]["physical_identity"].__setitem__("st_ino",0)),
            ("dense-cache-retained",lambda x:x["regex_cache"]["retained"].__setitem__("payload_bytes",1<<40)),
            ("dense-cache-bool",lambda x:next(iter(x["regex_cache"]["expressions"].values())).__setitem__("calls",True)),
            ("dense-source-proof",lambda x:x["source_derivations"]["cold-custody"]["basis"].__setitem__("sha256","0"*64))):
            changed=copy.deepcopy(current["complete_dense_source_execution"]);change(changed)
            rejected(report,name,lambda changed=changed:R.checked(O,changed,context,inputs,sources))
        altered=copy.deepcopy(current["complete_cold_original_passthrough"])
        altered[0]["compile_filename"]+=":wrong"
        rejected(report,"original-passthrough-filename",lambda:R.checked_passthrough(O,altered,context))
        altered2=copy.deepcopy(current["complete_cold_original_passthrough"])
        altered2[0]["execution_returned_normally"]=False
        rejected(report,"original-passthrough-incomplete",lambda:R.checked_passthrough(O,altered2,context))
        rejected(report,"original-passthrough-empty",lambda:R.checked_passthrough(O,[],context))
        wrong=importlib.util.module_from_spec(importlib.util.spec_from_file_location("finite_wrong_source",dense["dense-parser"]))
        rejected(report,"whole-original-dense-source-rejection",
                 lambda:context.dense.execute(context.dense.bases["dense-parser"]+b"\n",dense["dense-parser"],wrong.__dict__))
        bad=importlib.util.module_from_spec(importlib.util.spec_from_file_location("finite_wrong_path",sentinel))
        rejected(report,"declared-role-path-rejection",
                 lambda:context.dense.execute(context.dense.bases["dense-parser"],sentinel,bad.__dict__,"dense-parser"))
        rejected(report,"exact-entry-inverse-candidate",
                 lambda:O.whole_inverse(sources["optimized_bind.py"]+b"\n",sources["basis-nested-reader/optimized_bind.py"],
                     O.parse(sources["complete-consumer-inverse.json"])["entry"],"finite corrupt entry"))
        shape=args.output/"population-controls";shape.mkdir(mode=0o755)
        O.save(shape/"only.py",b"x=1\n")
        tester=O.load(sources["optimized_bind.py"],shape/"unused.py","finite_closed_population_only")
        tester.closed_population({"only.py"})
        (shape/"extra-empty").mkdir()
        rejected(report,"closed-population-extra-directory",lambda:tester.closed_population({"only.py"}))
        (shape/"extra-empty").rmdir()
        os.mkfifo(shape/"extra-fifo")
        rejected(report,"closed-population-special-fifo",lambda:tester.closed_population({"only.py"}))
        (shape/"extra-fifo").unlink()
        (shape/"extra-link").symlink_to("only.py")
        rejected(report,"closed-population-symlink",lambda:tester.closed_population({"only.py"}))
        (shape/"extra-link").unlink()
        tester.closed_population({"only.py"})
        positive(report,"strict-file-and-directory-population",finite_special_file_controls=True)
        report["original_role_inputs_before"]=inputs
        report["original_role_inputs_after"]=I.recheck(inputs,O.read,O.canonical,O.need)
        report["complete_finite_loader_observations"]=context.report()
        report["explicit_function_code_audit_observations"]=watched
        report["whole_binding_and_source_proofs"]=dict(binding=proof,custody=adapter.custody_proofs,
                                                       source=adapter.source_proofs)
        for path,row in original_records.items():
            need(O.canonical(O.read(Path(path),row)[1])==O.canonical(row),"all physical fixture originals unchanged")
        report["all_complete_original_fixture_inputs"]=original_records
        _,after=O.bootstrap(args.expected_inputs_sha256)
        need(O.canonical(before)==O.canonical(after),"whole candidate package unchanged after controls")
        report.update(status="PASS_FINITE_COMPLETE_CACHE_COMPOSITION_SOURCE_ONLY",
            source_inputs_after=after,positive_count=len(report["positive"]),rejection_count=len(report["rejections"]),
            elapsed_seconds=time.monotonic()-started,
            original_bind_or_source_verify_invoked=False,permanent_original_reader_hooks_executed=False,
            finite_controls_audit_observer_installed=True,
            full_four_bind_timing_or_memory_qualification=False)
        O.save(args.output/"report.json",report)
    except BaseException:
        report.update(status="FAIL_FINITE_COMPLETE_CACHE_COMPOSITION_SOURCE_ONLY",
                      elapsed_seconds=time.monotonic()-started,complete_traceback=traceback.format_exc())
        if not (args.output/"report.json").exists():O.save(args.output/"report.json",report)
        raise
    print(json.dumps(dict(status=report["status"],positive=report["positive_count"],
                          rejected=report["rejection_count"],output=str(args.output/"report.json")),
                     sort_keys=True,separators=(",",":")))
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    return run(parser.parse_args())

if __name__=="__main__":raise SystemExit(main())
