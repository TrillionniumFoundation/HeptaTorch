"""Controls for the separate expression evaluator and actual dtype prefixes."""
import argparse,hashlib,itertools,json,os,stat,sys,types
from pathlib import Path

def need(ok,message):
    if not ok:raise ValueError("predicate prefix controls: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--basis",type=Path,required=True)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--expected",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args();out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    here=Path(__file__).resolve().parent;raws={};identities={}
    def physical(path):
        s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular complete input")
        return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
    def bind(path,pin=None):
        path=Path(path).absolute();before=physical(path);raw=path.read_bytes()
        need(before==physical(path) and (pin is None or sha(raw)==pin),"whole stable pinned input")
        name=str(path)
        if name in raws:need(raw==raws[name] and identities[name]["physical"]==before,"unchanged full input")
        else:raws[name]=raw;identities[name]=dict(bytes=len(raw),sha256=sha(raw),physical=before)
        return raw
    def save(name,value):
        with (out/name).open("x") as f:json.dump(value,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
    def module(name,path,raw=None):
        value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
        exec(compile(bind(path) if raw is None else raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
        return value
    bind(Path(__file__).resolve())
    api=module("prefix_controls_frozen_api",args.basis/"api.py")
    M,C,FROZEN,contents=api.load(bind);frozen_class=FROZEN.GuardVM
    engine_raw=bind(here/"predicate_vm.py")
    ledger=json.loads(bind(here/"expression-domain-derivation.json"))
    need(sha(engine_raw)==ledger["derived"]["sha256"],"exact independent engine")
    inverse=engine_raw
    for row in reversed(ledger["edits"]):
        at=row["offset"];before=row["before"].encode();after=row["after"].encode()
        need(inverse[at:at+len(after)]==after,"whole engine inverse")
        inverse=inverse[:at]+before+inverse[at+len(after):]
    need(sha(inverse)==FROZEN.complete_source_inverse["derived_sha256"],"whole frozen evaluator recovered")
    E=module("prefix_controls_expression_engine",here/"predicate_vm.py",engine_raw)
    P=module("prefix_controls_current_prefixes",here/"typed_scan_prefixes_v2.py")
    complete_derivations=[]
    for filename in ("typed-prefixes-v2-complete-inverse.json",
                     "typed-prefix-runner-complete-inverse.json",
                     "supervisor-prefix-complete-inverse.json"):
        derivation=json.loads(bind(here/filename))
        before=bind(here/derivation["before"]["file"],derivation["before"]["sha256"])
        after=bind(here/derivation["after"]["file"],derivation["after"]["sha256"])
        need(len(before)==derivation["before"]["bytes"] and len(after)==derivation["after"]["bytes"],
             "complete derived source byte counts")
        value=before
        for row in derivation["edits"]:
            at=row["offset"];b=row["before"].encode();v=row["after"].encode()
            need(value[at:at+len(b)]==b,"whole forward source anchor")
            value=value[:at]+v+value[at+len(b):]
        need(value==after,"whole forward source equality")
        for row in reversed(derivation["edits"]):
            at=row["offset"];b=row["before"].encode();v=row["after"].encode()
            need(value[at:at+len(v)]==v,"whole inverse source anchor")
            value=value[:at]+b+value[at+len(v):]
        need(value==before,"whole inverse source equality")
        complete_derivations.append(dict(file=filename,whole_forward_and_inverse=True,
            before=derivation["before"],after=derivation["after"],edit_count=len(derivation["edits"])))
    source=bind(args.source,"f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903")
    a=C.functions(source);need(len(a)==3752,"complete f65 source")
    expected=json.loads(bind(args.expected))["result"]
    baseline=P.prove(a,E,M["lemmas"]);need(baseline==expected,"whole positive prefix proof reproduced")
    results=[];positive=[]
    def evaluate(value,environment):
        if type(value) in (int,bool):return value
        if isinstance(value,E.Symbol):return (environment[value.name]+value.offset)&E.U64_MAX
        if isinstance(value,E.PredicateBoolean):
            op=value.operation
            if op=="input":return environment[value.arguments[0]]
            v=[evaluate(x,environment) for x in value.arguments]
            if op=="bool.and":return v[0] and v[1]
            if op=="bool.or":return v[0] or v[1]
            if op=="bool.not":return not v[0]
            if op.startswith("compare."):
                x,y=v
                return {"eq":x==y,"ne":x!=y,"lt":x<y,"le":x<=y,"gt":x>y,"ge":x>=y}[op[8:]]
        if isinstance(value,E.PredicateWord):
            op=value.operation
            if op=="select":
                condition=evaluate(value.arguments[0],environment)
                return evaluate(value.arguments[1 if condition else 2],environment)
            v=[evaluate(x,environment) for x in value.arguments];x,y=v
            return {"int.add.wrap":lambda:(x+y)&E.U64_MAX,"int.sub.wrap":lambda:(x-y)&E.U64_MAX,
                    "int.mul.wrap":lambda:(x*y)&E.U64_MAX,"bit.and":lambda:x&y,
                    "bit.or":lambda:x|y,"int.shl.checked":lambda:x<<y,
                    "int.shr.checked":lambda:x>>y}[op]()
        raise ValueError("unknown exact expression in control")
    def semantic_contracts(engine):
        flag=engine.PredicateBoolean("input",("flag",))
        choice=engine.predicate_select("u64",flag,1,0)
        need(isinstance(choice,engine.PredicateWord) and choice.operation=="select",
             "unknown select retains both branches instead of guessing a literal")
        need(choice.arguments==(flag,1,0) and (choice.minimum,choice.maximum)==(0,1),
             "complete exact select expression and sound bounds")
        need(engine.predicate_select("u64",flag,7,7)==7,"equal arms may collapse exactly")
        need(engine.abstract_boolean("bool.and",(flag,False)) is False,"false conjunction is exact")
        need(engine.abstract_boolean("bool.or",(flag,True)) is True,"true disjunction is exact")
        word=engine.Symbol("word")
        compare=engine.compare("eq",word,0)
        need(isinstance(compare,engine.PredicateBoolean),"undecided word comparison is not guessed")
        fixture=b'fn branch_probe(x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(x:u64)\n  z:u64 = const() {"value":0}\n  c:bool = compare.eq(x,z)\n  branch c yes() no()\nblock yes()\n  a:u64 = const() {"value":1}\n  ret(a)\nblock no()\n  b:u64 = const() {"value":0}\n  ret(b)\nend\n'
        try:engine.PredicateVM({"branch_probe":fixture},inline={"branch_probe"}).run("branch_probe",(word,))
        except ValueError as error:need("explicit boolean branch" in str(error),"original exact branch refusal")
        else:raise ValueError("unknown branch was silently selected")
        return dict(unknown_select_preserved=True,concrete_branch_rule_preserved=True,
                    unknown_comparison_preserved=True,equal_arms_exact=True)
    algebra=semantic_contracts(E)
    flag=E.PredicateBoolean("input",("flag",))
    for yes,no in ((0,1),(10,20),(0,E.U64_MAX),(2**32,2**63)):
        expression=E.predicate_select("u64",flag,yes,no)
        for condition in (False,True):
            actual=evaluate(expression,{"flag":condition})
            need(actual==(yes if condition else no),"both actual select arms evaluated exactly")
            positive.append(dict(kind="select",condition=condition,yes=yes,no=no,result=actual))
    for operation in ("bool.and","bool.or"):
        for left,right in itertools.product((False,True,flag),repeat=2):
            expression=E.abstract_boolean(operation,(left,right))
            for condition in (False,True):
                x=condition if left is flag else left;y=condition if right is flag else right
                result=evaluate(expression,{"flag":condition})
                need(result==((x and y) if operation=="bool.and" else (x or y)),"all Boolean simplification cells")
                positive.append(dict(kind=operation,left="flag" if left is flag else left,
                                     right="flag" if right is flag else right,flag=condition,result=result))

    artifacts=out/"control-sources";artifacts.mkdir()
    def rejection(label,run,expected_text=None,details=None):
        try:run()
        except ValueError as error:
            message=str(error)
            row=dict(label=label,rejected=True,exception="ValueError",message=message,
                     expected_reason_matched=expected_text is None or expected_text in message,
                     details=details)
        except Exception as error:
            row=dict(label=label,rejected=False,exception=type(error).__name__,message=str(error),
                     expected_reason_matched=False,details=details)
        else:row=dict(label=label,rejected=False,expected_reason_matched=False,details=details)
        row["passed"]=row["rejected"] and row["expected_reason_matched"]
        results.append(row)
        return row
    def change_body(label,name,before,after):
        old=a[name];before=before.encode();after=after.encode()
        need(old.count(before)==1,"one complete source mutation anchor: "+label)
        new=old.replace(before,after)
        directory=artifacts/label;directory.mkdir()
        (directory/"before.hepta").write_bytes(old);(directory/"after.hepta").write_bytes(new)
        changed=dict(a);changed[name]=new
        return rejection(label,lambda:P.prove(changed,E,M["lemmas"]),
            details=dict(function=name,before=dict(bytes=len(old),sha256=sha(old)),
                         after=dict(bytes=len(new),sha256=sha(new)),source_instruction_change=True))
    change_body("dtype_one_wrongly_admitted","ranknmmad3128_dtype",
                '  v3:u64 = const() {"value":4}\n','  v3:u64 = const() {"value":1}\n')
    change_body("view_dtype_one_wrongly_admitted","scanad3845_view_state",
                '  a248:u64 = const() {"value":4}\n','  a248:u64 = const() {"value":1}\n')
    change_body("view_false_guard_enters_history","scanad3845_view_state",
                '  branch a276 root(fields_s,fields_node,a230,a279) no()\n',
                '  branch a276 no() root(fields_s,fields_node,a230,a279)\n')
    change_body("basic_false_result_changed","scanad3845_basic",
                '  v271:u64 = const() {"value":0}\n','  v271:u64 = const() {"value":1}\n')
    change_body("view_false_result_changed","scanad3845_view_state",
                '  a363:u64 = const() {"value":0}\n','  a363:u64 = const() {"value":1}\n')
    change_body("structural_result_outside_zero_one","u1542_rankn_adview_geometry_valid",
                '  v446:u64 = const() {"value":0}\n','  v446:u64 = const() {"value":2}\n')
    change_body("read_helper_writes","getw",
                '  v20:u8 = buffer.load(v10,v19)\n',
                '  v20:u8 = buffer.load(v10,v19)\n  _ = buffer.store(v10,v19,v20)\n')
    for name in ("scanad3845_view_state","scanad3845_previous_descriptor_valid"):
        rejection("whole_readonly_claim_refused_"+name,
            lambda name=name:M["lemmas"].readonly_closure(a,name,FROZEN),
            "every SSA instruction parsed",dict(complete_actual_root=name,
            scope="unvisited error-writing closure is deliberately not qualified"))
    rejection("mutation_primitive_cannot_be_a_reader",
        lambda:E.PredicateVM(a,readers={"putw":lambda args:0}),
        "known mutation primitives cannot be declared as read-only inputs")
    rejection("unknown_left_shift_overflow_refused",
        lambda:E.predicate_arithmetic("int.shl.checked",(E.Symbol("fullword"),1),"u64",{}),
        "proved nonoverflowing checked left shift")
    rejection("lossy_symbolic_cast_refused",
        lambda:E.predicate_cast("u32",(E.Symbol("fullword"),),{"mode":"wrap"}),
        "symbolic cast remains a proved no-loss identity")
    fixtures={}
    fixtures["loop_probe"]=b'fn loop_probe() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n  jump start()\nend\n'
    fixtures["recursive_probe"]=b'fn recursive_probe() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n  v:u64 = call() {"function":"recursive_probe"}\n  ret(v)\nend\n'
    fixtures["select_probe"]=b'fn select_probe(x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(x:u64)\n  z:u64 = const() {"value":0}\n  c:bool = compare.eq(x,z)\n  y:u64 = const() {"value":1}\n  n:u64 = const() {"value":0}\n  r:u64 = select(c,y,n)\n  ret(r)\nend\n'
    for name,raw in fixtures.items():(artifacts/(name+".hepta")).write_bytes(raw)
    loop=E.PredicateVM(fixtures,inline={"loop_probe"})
    rejection("original_4096_step_limit_preserved",lambda:loop.run("loop_probe",()),
              "finite complete path budget")
    need(loop.max_steps==4096 and loop.steps==4097,"original step boundary exactly reached")
    recurse=E.PredicateVM(fixtures,inline={"recursive_probe"})
    rejection("original_128_call_depth_preserved",lambda:recurse.run("recursive_probe",()),
              "finite acyclic admitted call depth")
    rejection("unchanged_frozen_unknown_select_still_refused",
        lambda:FROZEN.GuardVM(fixtures,inline={"select_probe"}).run("select_probe",(FROZEN.Symbol("word"),)),
        "pure select",dict(original_frozen_module_unmodified=True))
    exact_vm=E.PredicateVM(fixtures,inline={"select_probe"})
    exact=exact_vm.run("select_probe",(E.Symbol("word"),))
    need(isinstance(exact,E.PredicateWord) and exact.operation=="select",
         "independent expression engine retains actual HIA select")
    for word in (0,1,E.U64_MAX):
        value=evaluate(exact,{"word":word})
        need(value==int(word==0),"actual HIA select denotation")
        positive.append(dict(kind="actual_HIA_select",word=word,result=value))
    def engine_mutant(label,before,after):
        need(engine_raw.count(before.encode())==1,"one exact engine mutation anchor")
        mutant=engine_raw.replace(before.encode(),after.encode())
        path=artifacts/(label+".py");path.write_bytes(mutant)
        changed=module("predicate_engine_control_"+label,path,mutant)
        return rejection(label,lambda:semantic_contracts(changed),
            details=dict(before_sha256=sha(engine_raw),after_sha256=sha(mutant),
                         bytes=len(mutant),isolated_engine_mutation=True))
    engine_mutant("unknown_select_guessed_as_no",
        '    return PredicateWord("select",(condition,yes,no),min(yl,nl),max(yh,nh))\n',
        '    return no\n')
    engine_mutant("unknown_branch_guessed_as_false",
        '                            need(type(condition) is bool, "explicit boolean branch")\n',
        '                            if isinstance(condition,PredicateBoolean):condition=False\n                            need(type(condition) is bool, "explicit boolean branch")\n')
    engine_mutant("false_conjunction_guessed_true",
        '        if any(x is False for x in args):return False\n',
        '        if any(x is False for x in args):return True\n')
    need(FROZEN.GuardVM is frozen_class,"unchanged original frozen GuardVM class identity")
    for path in list(raws):bind(Path(path))
    save("complete-input-identities.json",dict(files=identities,input_count=len(identities),
        full_bytes_modes_and_physical_identities_rechecked=True))
    report=dict(schema="heptatorch.predicate-prefix-controls.v1",
        status="PASS" if all(row["passed"] for row in results) else "FAIL",
        source_sha256=sha(source),source_functions=len(a),complete_baseline_proof_sha256=
        sha(json.dumps(baseline,indent=2,sort_keys=True).encode()+b"\n"),
        baseline_case_count=baseline["base_case_count"],complete_source_derivations=complete_derivations,positive_semantic_cells=positive,
        positive_semantic_cell_count=len(positive),semantic_contracts=algebra,
        controls=results,control_count=len(results),passed_controls=sum(row["passed"] for row in results),
        original_guard_unchanged=True,complete_engine_inverse_checked=True,
        original_4096_steps_128_call_depth_preserved=True,word_size_bits=64,
        dtype_domain=[1,2,3],prefix_only=True,normal_return_valid_reads_no_concurrent_mutation=True,
        full_view_history_or_validator_readonly_qualified=False,
        source33_qualified=False,default_promoted=False,native_executed=False,Torch_executed=False)
    save("report.json",report)
    print(json.dumps({k:report[k] for k in ("status","baseline_case_count","positive_semantic_cell_count",
        "control_count","passed_controls","source33_qualified")},sort_keys=True),flush=True)
    return 0 if report["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
