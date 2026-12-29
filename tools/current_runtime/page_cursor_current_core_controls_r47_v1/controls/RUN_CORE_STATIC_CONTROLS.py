"""Compile and exercise only current Core integration controls.
No HIA interpreter, population model, compiler, native image or SOURCE admission.
"""
import argparse, ast, concurrent.futures, copy, hashlib, json, os, resource, stat, sys, threading, time, traceback, zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))


SOURCE = {"bytes":46957,"sha256":"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2"}
CURRENT_UNIT = "heptatorch-r47-c188-page-cursor-current47-source-v1-followupv2.service"

def definitions(raw):
    tree=ast.parse(raw);lines=raw.splitlines(keepends=True);result={}
    for node in tree.body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            need(node.name not in result,"unique top-level definition")
            result[node.name]=b"".join(lines[node.lineno-1:node.end_lineno])
        elif isinstance(node,ast.ClassDef):
            for method in node.body:
                if isinstance(method,(ast.FunctionDef,ast.AsyncFunctionDef)):
                    name=node.name+"."+method.name
                    need(name not in result,"unique complete method")
                    result[name]=b"".join(lines[method.lineno-1:method.end_lineno])
    return tree,result

def literal_assignment(tree,name):
    nodes=[node for node in tree.body if isinstance(node,ast.Assign)
           and any(isinstance(t,ast.Name)and t.id==name for t in node.targets)]
    need(len(nodes)==1,"one actual constant assignment "+name)
    value=nodes[0].value
    if isinstance(value,ast.Call)and isinstance(value.func,ast.Name)and value.func.id=="tuple":
        need(len(value.args)==1 and not value.keywords,"plain constant tuple")
        return tuple(ast.literal_eval(value.args[0]))
    return ast.literal_eval(value)

def pure_namespace(raw,requested):
    tree=ast.parse(raw)
    allowed={node.name:node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
    need(set(requested)<=set(allowed),"all exact pure control definitions exist")
    body=[copy.deepcopy(allowed[name])for name in requested]
    ns=dict(__builtins__=__builtins__,Path=Path,copy=copy,hashlib=hashlib,json=json,zlib=zlib,
            concurrent=concurrent,time=time,GATE_FIELDS=("units","summary","unit_comparisons","ssa","declarations","cfg","counts"))
    exec(compile(ast.fix_missing_locations(ast.Module(body=body,type_ignores=[])),
                 "<exact-pure-core-control-definitions>","exec"),ns)
    return ns

def rejected(rows,name,work):
    try:work()
    except AssertionError as error:
        rows.append(dict(name=name,rejected=True,type=type(error).__name__,message=str(error)));return
    raise AssertionError("negative control was accepted: "+name)

def whole_inverse(row,before,after):
    need(row["before"]["whole_utf8"].encode()==before and pin(before)==ident(row["before"])
         and row["after"]["whole_utf8"].encode()==after and pin(after)==ident(row["after"]),
         "entire pinned control source endpoints")
    forward=before;stages=[]
    for index,edit in enumerate(row["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        count=edit.get("occurrences",1)
        need(type(count)is int and count>0 and forward.count(a)==count,"exact full forward preimage count")
        need(edit.get("replace_all",False)or count==1,"explicit multi-occurrence control replacement")
        before_stage=pin(forward)
        forward=forward.replace(a,b)if edit.get("replace_all",False)else forward.replace(a,b,1)
        need(forward.count(b)==count,"exact full inverse image count")
        stages.append(dict(index=index,occurrences=count,before=before_stage,after=pin(forward),removed=pin(a),inserted=pin(b)))
    need(forward==after,"entire derived control reconstructed")
    for index in reversed(range(len(row["edits"]))):
        edit=row["edits"][index];a,b=edit["before"].encode(),edit["after"].encode();count=edit.get("occurrences",1)
        need(pin(forward)==stages[index]["after"]and forward.count(b)==count,"whole reverse stage")
        forward=forward.replace(b,a)if edit.get("replace_all",False)else forward.replace(b,a,1)
        need(pin(forward)==stages[index]["before"],"whole reverse stage preimage")
    need(forward==before,"entire original control recovered")
    return dict(complete_forward=True,complete_inverse=True,stages=stages,before=pin(before),after=pin(after))

def positional_controls(ns):
    functions={};helpers={}
    for index in range(70):
        name="synthetic_function_"+str(index).zfill(2)
        a=("FUNCTION "+name+" BEFORE\n").encode();b=("FUNCTION "+name+" AFTER-LONG\n").encode()
        functions[name]=dict(before=dict(text=a.decode(),**pin(a)),after=dict(text=b.decode(),**pin(b)))
    for index in range(5):
        name="synthetic_helper_"+str(index)
        raw=("HELPER "+name+" BODY\n").encode();helpers[name]=dict(text=raw.decode(),**pin(raw))
    union=dict(functions=functions,new_helpers=helpers)
    baseline=b"HEADER\n"+b"".join(row["before"]["text"].encode()for row in functions.values())+b"TRAILER\n"
    semantic=baseline
    for row in functions.values():semantic=semantic.replace(row["before"]["text"].encode(),row["after"]["text"].encode(),1)
    placements=[0,7,25,49,69]
    for index,position in enumerate(placements):
        anchor=functions["synthetic_function_"+str(position).zfill(2)]["after"]["text"].encode()
        semantic=semantic.replace(anchor,helpers["synthetic_helper_"+str(index)]["text"].encode()+anchor,1)
    positive=ns["positioned_union_inverse"](semantic,union,baseline)
    need(positive["full_forward_inverse"]is True and positive["helper_positions_not_assumed_to_be_at_tail"]is True
         and len(positive["steps"])==75,"all70 changed bodies and all5 non-tail positions")
    need(all(step["offset"]<len(semantic)-len(b"TRAILER\n")for step in positive["steps"]if step["kind"]=="helper"),
         "all five helpers deliberately inserted before ordinary functions")
    negatives=[]
    rejected(negatives,"missing helper body",lambda:ns["positioned_union_inverse"](
        semantic.replace(helpers["synthetic_helper_2"]["text"].encode(),b"",1),union,baseline))
    rejected(negatives,"duplicate helper body",lambda:ns["positioned_union_inverse"](
        semantic+helpers["synthetic_helper_1"]["text"].encode(),union,baseline))
    changed=copy.deepcopy(union);changed["new_helpers"]["synthetic_helper_3"]["sha256"]="0"*64
    rejected(negatives,"incorrect helper whole-byte identity",lambda:ns["positioned_union_inverse"](semantic,changed,baseline))
    changed2=copy.deepcopy(union);del changed2["functions"]["synthetic_function_13"]
    rejected(negatives,"missing one of70 function rows",lambda:ns["positioned_union_inverse"](semantic,changed2,baseline))
    rejected(negatives,"unaccounted source byte",lambda:ns["positioned_union_inverse"](semantic+b"X",union,baseline))
    rejected(negatives,"different complete baseline",lambda:ns["positioned_union_inverse"](semantic,union,baseline+b"X"))
    return dict(synthetic_source_only=True,positive=positive,negative_controls=negatives)

def gate_controls(ns):
    counts=dict(functions=4461,unit_count=64,unit_function_instances=4489,blocks=44272,instructions=211637,external_calls=26487)
    limits={"synthetic_limit_"+str(i):i+1 for i in range(14)}
    context=dict(units=[{"synthetic_unit":i}for i in range(64)],summary=dict(synthetic=True),
                 unit_comparisons=[{"synthetic_comparison":i}for i in range(64)],
                 ssa=dict(status="PASS_ORIGINAL_NATIVE_SSA_CAPACITY",maximum_highest_slot=2047,aggregate_functions=4461,unit_function_instances=4489),
                 declarations=dict(status="PASS_COMPLETE_DECLARATION_UNIQUENESS"),
                 cfg=dict(status="PASS_ALL_NATIVE_CFG_REACHABILITY",aggregate_functions=4461,unit_function_instances=4489),
                 counts=copy.deepcopy(counts))
    shape=dict(counts=copy.deepcopy(counts),original_limits=copy.deepcopy(limits),all64_original14=True,
               original_native_ssa_limit=2047,all_declared_names_unique=True,all_CFGs_reachable=True,
               physical_source_not_projected=True,summary=copy.deepcopy(context["summary"]),
               unit_comparisons=copy.deepcopy(context["unit_comparisons"]))
    positive=ns["gate_values"](shape,context,counts,limits);negatives=[]
    for key in ns["GATE_FIELDS"]:
        altered=copy.deepcopy(context);del altered[key]
        rejected(negatives,"missing original gate output "+key,lambda altered=altered:ns["gate_values"](shape,altered,counts,limits))
    for section,key,value in (("ssa","aggregate_functions",4460),("ssa","unit_function_instances",4488),
                              ("ssa","maximum_highest_slot",2048),("cfg","aggregate_functions",4460),
                              ("cfg","unit_function_instances",4488),("declarations","status","FAIL")):
        altered=copy.deepcopy(context);altered[section][key]=value
        rejected(negatives,"stale or failing "+section+"/"+key,lambda altered=altered:ns["gate_values"](shape,altered,counts,limits))
    altered=copy.deepcopy(context);altered["units"].pop()
    rejected(negatives,"missing physical unit",lambda:ns["gate_values"](shape,altered,counts,limits))
    altered_limits=copy.deepcopy(limits);altered_limits["synthetic_limit_0"]+=1
    rejected(negatives,"different original limit contract",lambda:ns["gate_values"](shape,context,counts,altered_limits))
    projected=copy.deepcopy(shape);projected["physical_source_not_projected"]=False
    rejected(negatives,"model projection used as physical gate",lambda:ns["gate_values"](projected,context,counts,limits))
    return dict(synthetic_predicate_inputs_only=True,physical_gate_executed=False,
                positive_complete_field_set=sorted(positive),negative_controls=negatives)

def collection_controls(ns):
    members={};original=[]
    for i in range(77):
        path="/__synthetic_core_collection__/original-"+str(i).zfill(2)
        body=("original:"+str(i)).encode();members[path]=body
        original.append((path,)if i%2 else(path,pin(body)))
    extra=[]
    for i in range(8):
        path="/__synthetic_core_collection__/current-"+str(i)
        body=("current:"+str(i)).encode();members[path]=body;extra.append((path,pin(body)))
    jobs=extra[:3]+original[:35]+extra[3:]+original[35:]
    lock=threading.Lock();state=dict(active=0,completed=0)
    def reader(*args):
        with lock:state["active"]+=1
        try:
            body=members[str(args[0])]
            if len(args)==2:need(pin(body)==ident(args[1]),"entire synthetic expected result")
            return body
        finally:
            with lock:state["active"]-=1;state["completed"]+=1
    with ns["OrderedCollectionReads"](reader,jobs,original)as reads:
        actual=[reads.read(*args)for args in jobs]
    report=reads.report()
    need(actual==[members[str(args[0])]for args in jobs]and state==dict(active=0,completed=85)
         and report["logical_reads"]==85 and report["original_logical_roles"]==77
         and report["all_workers_joined"]is True,"every original and added result consumed with complete join")
    negatives=[]
    rejected(negatives,"one original collection role removed",lambda:ns["OrderedCollectionReads"](reader,jobs[:20]+jobs[21:],original))
    reordered=list(jobs);reordered[3],reordered[4]=reordered[4],reordered[3]
    rejected(negatives,"original collection order changed",lambda:ns["OrderedCollectionReads"](reader,reordered,original))
    rejected(negatives,"relative collection path",lambda:ns["collection_key"](("relative",)))
    rejected(negatives,"incomplete collection pin",lambda:ns["collection_key"](("/absolute",dict(bytes=1))))
    caught=None
    try:
        with ns["OrderedCollectionReads"](reader,jobs,original)as interrupted:
            interrupted.read("/__synthetic_core_collection__/wrong-order")
    except AssertionError as error:caught=error
    need(caught is not None and interrupted.closed and not interrupted.completed and state["active"]==0,
         "argument mismatch shuts down and joins every original reader")
    negatives.append(dict(name="wrong invocation arguments",rejected=True,message=str(caught),all_workers_joined=True))
    def raising_reader(*args):
        if str(args[0])==str(jobs[6][0]):raise AssertionError("injected complete-read failure")
        return reader(*args)
    caught=None
    try:
        with ns["OrderedCollectionReads"](raising_reader,jobs,original)as failed:
            for args in jobs:failed.read(*args)
    except AssertionError as error:caught=error
    need(caught is not None and str(caught)=="injected complete-read failure"and failed.closed
         and not failed.completed and state["active"]==0,"worker failure retains original exception and joins all workers")
    negatives.append(dict(name="reader worker failure",rejected=True,message=str(caught),all_workers_joined=True))
    return dict(no_filesystem_reads=True,no_child_processes=True,positive=report,negative_controls=negatives)

def input_controls(ns):
    raw=b"complete control evidence\x00\xff\n";packed=zlib.compress(raw,9);expected=pin(raw);negatives=[]
    need(ns["current_decode"](packed,expected)==raw,"whole bytes survive complete compressed input")
    rejected(negatives,"trailing second compressed stream",lambda:ns["current_decode"](packed+packed,expected))
    rejected(negatives,"incorrect complete decoded identity",lambda:ns["current_decode"](packed,dict(bytes=len(raw),sha256="0"*64)))
    rejected(negatives,"decoded size over explicit bound",lambda:ns["current_decode"](packed,dict(bytes=len(raw)-1,sha256=expected["sha256"])))
    row=dict(path="/__synthetic_asset__/whole",**expected)
    need(ns["current_asset_rows"](dict(first=row,second=[dict(row)]))=={row["path"]:row},
         "repeated identical input authority has one stable identity")
    conflicting=dict(row,sha256="0"*64)
    rejected(negatives,"conflicting whole identities for same asset path",
             lambda:ns["current_asset_rows"](dict(first=row,second=conflicting)))
    return dict(synthetic_raw_bytes_only=True,negative_controls=negatives)

def key_controls(ns):
    record=dict(lifecycles=[dict(events=[dict(descriptors84={str(n):list(range(84))for n in(3,4)})
                           for _ in range(2)])for _ in range(2)],other=dict(value="preserved"))
    raw=enc(record);restored,rows=ns["restore_original_owner_integer_keys"](record,raw)
    need(enc(restored)==raw and len(rows)==4 and record["lifecycles"][0]["events"][0]["descriptors84"].keys()=={"3","4"},
         "whole JSON and untouched input preserved")
    negatives=[];bad=copy.deepcopy(record);bad["lifecycles"][1]["events"][1]["descriptors84"]["4"].pop()
    rejected(negatives,"descriptor word missing",lambda:ns["restore_original_owner_integer_keys"](bad,enc(bad)))
    rejected(negatives,"unrelated full result changed",lambda:ns["restore_original_owner_integer_keys"](record,raw+b" "))
    return dict(synthetic_descriptor_keys_only=True,whole168_words_each=True,negative_controls=negatives)

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated strict Python flags")
    ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-bytes",type=int,required=True);ap.add_argument("--request-sha256",required=True)
    args=ap.parse_args();request_raw=read(args.request,dict(bytes=args.request_bytes,sha256=args.request_sha256));q=json.loads(request_raw)
    need(q["schema"]=="r47.current47.core-static-control-request.v1"and q["ready"]is True
         and q["full_SOURCE_admission"]is None and q["run_models"]is False and q["run_native"]is False,
         "explicit control-only request")
    need(q["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912,nice=19),
         "bounded short control preflight")
    resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
    started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns()
    files={name:read(row["path"],row)for name,row in q["files"].items()}
    own=read(Path(__file__).absolute(),q["controller"]);original=files["original_SOURCE"]
    need(pin(original)==SOURCE,"complete original I/O authority")
    own_defs=definitions(own)[1];source_defs=definitions(original)[1]
    for name in("need","pin","ident","enc","read","put"):need(own_defs[name]==source_defs[name],"whole original I/O helper "+name)
    manifest=json.loads(files["manifest"]);need(manifest["source_unit"]==CURRENT_UNIT and manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
       and manifest["full_SOURCE_admission"]is None,"no source qualification in the asset manifest")
    need(pin(files["client_relation"])==ident(manifest["client"]["result_relation"]),"entire current client relation control")
    compile(files["client_relation"],q["files"]["client_relation"]["path"],"exec")
    inverse=json.loads(files["whole_inverse"]);need(inverse["schema"]=="r47.current47.complete-core-control-inverses.v1","whole two-control inverse schema")
    results={};compiled={}
    for name in("core","task"):
        before,after=files["original_"+name],files[name]
        compile(after,q["files"][name]["path"],"exec");tree,after_defs=definitions(after);_,before_defs=definitions(before)
        need(set(before_defs)<=set(after_defs),"every original callable definition retained")
        additions=sorted(set(after_defs)-set(before_defs))
        expected_additions={"core":["bind_current","current_asset_rows","current_decode","legacy_client_inputs","positioned_union_inverse","restore_original_owner_integer_keys"],
                            "task":["current_asset_rows","ident"]}[name]
        need(additions==sorted(expected_additions),"only explicit integration helper definitions added")
        need(literal_assignment(tree,"CURRENT_MANIFEST")==pin(files["manifest"]),"exact actual manifest constant")
        results[name]=whole_inverse(inverse["controls"][name],before,after)
        results[name]["unchanged_definitions"]={n:pin(before_defs[n])for n in sorted(before_defs)if before_defs[n]==after_defs[n]}
        results[name]["modified_definitions"]={n:dict(before=pin(before_defs[n]),after=pin(after_defs[n]))for n in sorted(before_defs)if before_defs[n]!=after_defs[n]}
        results[name]["added_definitions"]={n:pin(after_defs[n])for n in additions}
        compiled[name]=tree
    need(literal_assignment(compiled["core"],"CURRENT_UNIT")==literal_assignment(compiled["task"],"UNIT")==CURRENT_UNIT,"whole exact current source unit")
    core_defs=definitions(files["core"])[1];task_defs=definitions(files["task"])[1]
    need(pin(core_defs["three_original_groups"])==literal_assignment(compiled["core"],"THREE_FUNCTION"),"whole actual three-group callable pin")
    core_verify=next(n for n in compiled["core"].body if isinstance(n,ast.FunctionDef)and n.name=="_verify")
    finals=[n.value for n in ast.walk(core_verify)if isinstance(n,ast.Assign)
            and any(isinstance(t,ast.Name)and t.id=="final"for t in n.targets)]
    need(len(finals)==1 and isinstance(finals[0],ast.Call)and isinstance(finals[0].func,ast.Name)and finals[0].func.id=="dict"
         and not finals[0].args and all(k.arg is not None for k in finals[0].keywords),"whole fixed Core result schema")
    final_keys=[k.arg for k in finals[0].keywords];expected_keys=literal_assignment(compiled["task"],"RESULT_KEYS")
    need(len(final_keys)==len(set(final_keys))==40 and set(final_keys)==set(expected_keys),"all40 result fields match the exact collector")
    barrier=[n.lineno for n in ast.walk(core_verify)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="before_models"]
    starts=[n.lineno for n in ast.walk(core_verify)if isinstance(n,ast.Call)
            and((isinstance(n.func,ast.Name)and n.func.id in("GraphTask","ThreeGroupTask"))
                or(isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id=="OM"and n.func.attr=="verify"))]
    need(len(barrier)==1 and len(starts)==3 and all(line>barrier[0]for line in starts),"every actual model branch remains after the original physical barrier")
    core_pure=pure_namespace(files["core"],["need","pin","ident","enc","current_asset_rows","current_decode","positioned_union_inverse","restore_original_owner_integer_keys"])
    task_pure=pure_namespace(files["task"],["need","pin","ident","enc","gate_values","collection_key","OrderedCollectionReads"])
    pure=dict(positional_union=positional_controls(core_pure),gate_boundary=gate_controls(task_pure),
              ordered_collection=collection_controls(task_pure),integer_json_keys=key_controls(core_pure),complete_input_identity=input_controls(core_pure))
    for name,row in q["files"].items():need(read(row["path"],row)==files[name],"every complete preflight input unchanged")
    need(read(Path(__file__).absolute(),q["controller"])==own and read(args.request,pin(request_raw))==request_raw,"whole preflight invocation unchanged")
    out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
    proof=put(out/"COMPLETE_CONTROL_PROOF.json",dict(whole_inverses=results,pure_controls=pure,
              exact_result_keys=final_keys,current_manifest=pin(files["manifest"]),all_inputs_unchanged=True))
    report=dict(schema="r47.current47.core-static-control-report.v1",status="PASS_STATIC_CORE_CONTROLS_ONLY",started_ns=started,
                elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                inputs=q["files"],controller=q["controller"],request=dict(path=args.request,**pin(request_raw)),resource=q["resource"],
                proof=proof,compiled_complete_controls=3,whole_original_inverses=True,all_original_definitions_retained=True,
                all40_result_fields_bound=True,physical_barrier_retained=True,all_pure_negatives_rejected=True,
                all_inputs_unchanged=True,Python_AST_compile_only=True,model_executed=False,HIA_executed=False,native_executed=False,HIA_compiler_executed=False,
                full_SOURCE_admission=None,synthetic_gate_controls_are_not_physical_gate_evidence=True)
    report_pin=put(out/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=report_pin,proof=proof),sort_keys=True),flush=True)
if __name__=="__main__":main()
