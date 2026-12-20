#!/usr/bin/env python3
"""Whole-file inverses and exact input-only scope checks for original typed-ReLU776."""
import argparse,ast,hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError("typed-ReLU source-only gate: "+message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return{n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body
           if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def replay(old,new,recipe):
    need(pin(old)==recipe["original"]and pin(new)==recipe["derived"],"both complete inverse identities")
    after=old;before=new
    for e in recipe["edits"]:
        a,b=e["before"].encode(),e["after"].encode()
        need(e["count"]>0 and after.count(a)==e["count"],"whole forward exact anchors")
        after=after.replace(a,b,e["count"])
    for e in reversed(recipe["edits"]):
        a,b=e["before"].encode(),e["after"].encode()
        need(before.count(b)==e["count"],"whole reverse exact anchors")
        before=before.replace(b,a,e["count"])
    need(after==new and before==old,"both entire file directions")
    a,b=definitions(old),definitions(new)
    need([k for k in a if a[k]!=b.get(k)]==recipe["changed_functions"]and
         sorted(set(a)-set(b))==recipe["removed_functions"]and sorted(set(b)-set(a))==recipe["new_functions"],
         "all whole function changes exactly declared")
    return dict(original=pin(old),derived=pin(new),edits=len(recipe["edits"]),
                changed_functions=recipe["changed_functions"],whole_forward_and_reverse=True)
def literal_module(name,raw):
    m=types.ModuleType(name);m.__file__="<frozen-input-only-"+name+">"
    exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source checker with all predicates enabled")
    audit=dict(process_attempts=0,Torch_import_attempts=0)
    def hook(event,args):
        if event in("subprocess.Popen","os.system","os.posix_spawn","os.exec","os.spawn"):
            audit["process_attempts"]+=1;raise ValueError("source-only gate cannot start native")
        if event=="import"and str(args[0]).split(".")[0]=="torch":
            audit["Torch_import_attempts"]+=1;raise ValueError("source-only gate cannot import Torch")
    sys.addaudithook(hook)
    lock=json.loads((HERE/"source-lock.json").read_bytes());files={}
    wanted={r["path"]for r in lock["files"]}|{"source-lock.json"}
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==wanted and not any(p.is_symlink()for p in HERE.rglob("*")),"complete closed source population")
    for row in lock["files"]:
        p=HERE/row["path"];b=p.read_bytes()
        need(pin(b)=={k:row[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==row["mode"]==0o644,
             "whole source bytes and mode "+row["path"]);files[row["path"]]=b
        if p.suffix==".py":ast.parse(b,filename=row["path"])
    recipes={}
    for key,old,new,recipe in (
        ("driver","basis-selected-typed-relu.py","derived-typed-relu.py","run-inverse.json"),
        ("factory","basis-factory-native.py","factory.py","factory-inverse.json"),
        ("helper","basis/basis-wide405/successors.py","successors.py","helper-inverse.json"),
        ("coordinator","basis-wide405-coordinator.py","run.py","coordinator-inverse.json")):
        recipes[key]=replay(files[old],files[new],json.loads(files[recipe]))
    recipes["failed_helper_original"]=replay(files["basis/basis-wide405/successors.py"],
        files["basis-failed-source-v2/successors.py"],json.loads(files["basis-failed-source-v2/helper-inverse.json"]))
    recipes["actual_existing_reference_root"]=replay(files["basis-failed-source-v2/successors.py"],
        files["successors.py"],json.loads(files["reference-root-inverse.json"]))
    recipes["previous_complete_source_checker"]=replay(files["basis-failed-source-v2/check_source.py"],
        files["check_source.py"],json.loads(files["source-check-inverse.json"]))
    unary=[n.value for n in ast.parse(files["successors.py"]).body if isinstance(n,ast.Assign)and
           any(isinstance(t,ast.Name)and t.id=="UNARY"for t in n.targets)]
    need(len(unary)==1 and isinstance(unary[0],ast.Call)and
         isinstance(unary[0].func,ast.Name)and unary[0].func.id=="Path"and not unary[0].keywords and
         len(unary[0].args)==1 and ast.literal_eval(unary[0].args[0])==
         "/var/tmp/HeptaTorch-original-wide405-unary4-reference-preparation-v2/actual-v1/candidate",
         "one actual unchanged original Wide4 namespace")
    need(pin(files["basis/basis-reference4/source-contract.json"])==dict(bytes=15824,
         sha256="51da81e4e73dcd7de031503f0cbdd9d9e7bfee3721b55ee0c5c5e19e57025540"),
         "complete fixed original source contract")
    recipes["current_half2_binding"]=replay(files["basis-previous-source-v3/successors.py"],
        files["successors.py"],json.loads(files["current-custody-binding-inverse.json"]))
    recipes["previous_current_source_checker"]=replay(files["basis-previous-source-v3/check_source.py"],
        files["check_source.py"],json.loads(files["current-custody-source-check-inverse.json"]))
    recipes["current_half2_reader"]=replay(files["basis-current-half2-custody/basis-reader.py"],
        files["basis-current-half2-custody/reader.py"],json.loads(files["basis-current-half2-custody/reader-inverse.json"]))
    custody_lock=json.loads(files["basis-current-half2-custody/source-lock.json"])
    need(len(custody_lock["files"])==10,"whole current binding11 closure")
    for row in custody_lock["files"]:
        need(pin(files["basis-current-half2-custody/"+row["path"]])=={k:row[k]for k in("bytes","sha256")},
             "every frozen current binding source")
    need(pin(files["half2-actual-restoration-report.json"])==dict(bytes=4167,
        sha256="03a168d288bc95234dd47c692a06a555e840c6214de939d4f1eb5ca8752dab5a"),
        "complete actual restored population record")
    lineage=literal_module("actual_typedrelu_lineage",files["lineage.py"])
    lineage_proof=lineage.replay(files["basis/basis-historical-typed-relu.py"],files["basis-selected-typed-relu.py"],
                                 json.loads(files["lineage-record.json"]))
    need(recipes["driver"]["changed_functions"]==["read_reference","compare","qualify","main"],"only finite control/reference integration functions")
    old,new=definitions(files["basis-selected-typed-relu.py"]),definitions(files["derived-typed-relu.py"])
    need(old["Observer"]==new["Observer"]and old["factory_packet"]==new["factory_packet"]and
         old["module"]==new["module"]and old["require"]==new["require"],"entire original physical observer, request constructor and assertions")
    for exact in (
        b"allocation_refusals==4 and protocol_controls==90",
        b"report['cases']==report['expected_cases']==len(CASES)==776",
        b"row==json.loads(inputs.bind(directory/('case-%03d.json'%index)))",
        b"len(provenance['checks'])==11",
        b"len(report['results'])==len(CASES)",
        b"observed==saved['result'] and n.checks==saved['checks'] and finish==saved['finish']",
        b"for opcode in ((108,109) if spec['input']['dtype'] in (4,5,6) else ())",
        b"==[(index,operation) for index in (774,775) for operation in (11,12,13,14,15)]",
        b"for item in f64_sqrt_successors]==[('typed_relu',404,11)]",
        b"registered-conv125 successor: successful ReLU then invalid suffix rolls back allocation',refused,7",
        b"registered-conv125 successor: same-frame allocated factory-ReLU prefix rolls back',refused,7",
        b"from typed_relu_controls.reader import read_locator as read_unary_successors",
        b"from public_f64_sqrt_controls.reader import read_locator as read_sqrt_successors"):
        need(exact in files["derived-typed-relu.py"],"complete unchanged original predicate "+repr(exact))
    comparator=json.loads(files["comparator-inverse.json"])
    original=definitions(files["basis-semantic-half-neg.py"])["compare"].rstrip()
    current=definitions(files["successors.py"])["compare_unary"].rstrip()
    need(pin(files["basis-semantic-half-neg.py"])["sha256"]==comparator["basis_file_sha256"]and
         pin(original)["sha256"]==comparator["basis_function_sha256"]and
         pin(current)["sha256"]==comparator["derived_function_sha256"],"three complete owner comparator identities")
    restored=current
    for e in reversed(comparator["edits"]):
        x,y=e["before"].encode(),e["after"].encode()
        need(restored.count(y)==e["count"],"complete unary owner comparator inverse")
        restored=restored.replace(y,x,e["count"])
    need(restored==original,"every original Tensor Storage Version owner and Generator predicate restored")
    need(pin(files["basis-process.py"])==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),
         "whole unchanged original supervisor")
    syntax=ast.parse(files["basis-original35-qualifier.py"])
    budgets=[n for n in syntax.body if isinstance(n,ast.Assign)and
             any(isinstance(x,ast.Name)and x.id=="SUITE_TIMEOUT_SECONDS"for x in n.targets)]
    need(len(budgets)==1 and ast.literal_eval(budgets[0].value)["typed_relu"]==1200,
         "original complete qualifier fixes original1200 group budget")
    need(b"process.execute(argv,execution,1200,cwd=C3,mirror_stderr=False)"in files["run.py"],"actual inherited supervisor argv and budget")
    half=literal_module("frozen_half_cases",files["basis/basis-reference4/basis-half2/basis/half_neg/cases.py"])
    wide=literal_module("frozen_wide_cases",files["basis/basis-reference4/basis-half2/basis/wide_neg/cases.py"])
    old_modules={name:sys.modules.get(name)for name in("half_neg","wide_neg")}
    for name,mod in (("half_neg",half),("wide_neg",wide)):
        p=types.ModuleType(name);p.cases=mod;sys.modules[name]=p
    try:typed=literal_module("frozen_typed_cases",files["basis-typed-relu-cases.py"])
    finally:
        for name,value in old_modules.items():
            if value is None:sys.modules.pop(name,None)
            else:sys.modules[name]=value
    need(len(typed.CASES)==776 and typed.CASE_SHA256==
         "117a548388a0ca08715e5922abb2ea0bf4b1d3b346ee3212238316400378367f","all unchanged original776 recipes")
    need([i for i,row in enumerate(typed.CASES)if row.get("controls")]==[403,404,774,775],"all original four control cases")
    unary=literal_module("frozen_unary4",files["basis/basis-reference4/cases.py"])
    half2=literal_module("frozen_half2",files["basis/basis-reference4/basis-half2/cases.py"])
    f64=literal_module("frozen_f64_factory1",files["basis/basis-reference4/basis-half2/basis/f64-factory-cases.py"])
    mappings=[]
    for r in unary.CASES:
        original=typed.CASES[404];b=typed.raw_input(original["input"])
        need(r["original_case_index"]==404 and r["group"]=="wide_neg"and original["name"]=="relu-"+r["original_case_name"]
             and original["operation"]=="relu"and original["input"]["dtype"]==r["native_dtype"]==4
             and b==bytes.fromhex(r["input"]["raw_hex"])and r["original_request"]["operation"]in(12,13,14,15),
             "identical complete typed-ReLU/Wide4 unary input")
        mappings.append(dict(original_index=404,reference_group="wide_neg",reference_name=r["name"],
            request=r["original_request"],input=original["input"],input_pin=pin(b)))
    for at,r in ((404,f64.CASES[0]),(774,half2.CASES[0]),(775,half2.CASES[1])):
        original=typed.CASES[at];b=typed.raw_input(original["input"]);factory=r["factory"]
        need(original["operation"]=="relu"and original["controls"]is True and
             original["input"]["dtype"]==factory["native_dtype"]and original["input"]["shape"]==factory["shape"]==[2]
             and original["input"]["strides"]is None and original["input"]["offset"]==0 and
             original["input"]["storage_count"]==2 and b==bytes.fromhex(factory["raw_hex"])and factory["requires_grad"]is True,
             "complete identical public factory bytes and metadata")
        mappings.append(dict(original_index=at,reference_name=r["name"],request=r["original_request"],
            input=original["input"],input_pin=pin(b)))
    need(len(mappings)==7,"exact finite seven mapped original request slots")
    refusals=[]
    recipe=json.loads(files["run-inverse.json"]);old=files["basis-selected-typed-relu.py"];new=files["derived-typed-relu.py"]
    probes=[
        ("original-byte",old+b" ",new,recipe),
        ("derived-byte",old,new+b" ",recipe),
        ("case-boundary",old,new.replace(b"cases=776",b"cases=775",1),recipe),
        ("control-boundary",old,new.replace(b"protocol_controls==90",b"protocol_controls==89",1),recipe),
        ("allocation-boundary",old,new.replace(b"allocation_refusals==4",b"allocation_refusals==3",1),recipe),
        ("supervisor",old,new,dict(recipe,original=dict(bytes=len(old),sha256="0"*64))),
    ]
    for label,before,after,proof in probes:
        try:replay(before,after,proof)
        except ValueError:refusals.append(label)
        else:raise ValueError("negative control accepted: "+label)
    need(audit==dict(process_attempts=0,Torch_import_attempts=0),"source-only zero process/Torch audit")
    report=dict(schema="heptatorch.typed-relu776.explicit-control-source-gate.v1",
        status="PASS_WHOLE_SOURCE_INVERSES_AND_IDENTICAL_INPUT_SCOPE_ONLY",files=len(files)+1,
        original_cases=776,original_control_slots=90,original_allocation_refusals=4,group_timeout_seconds=1200,
        explicit_unary_slots=4,explicit_factory_slots=3,whole_inverses=recipes,
        actual_selected_driver_lineage=lineage_proof,existing_half_unary_controls=10,existing_f64_sqrt_controls=1,
        complete_original_owner_comparator_inverse=True,all_original_recipes_sha256=typed.CASE_SHA256,
        input_crosswalk=mappings,negative_controls=refusals,audit=audit,
        actual_H_reference_admission_executed=False,native_executed=False,Torch_executed=False,
        numerical_qualification_granted=False,full_original35_qualified=False)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("xb")as f:f.write(enc(report))
    print(json.dumps({k:report[k]for k in("status","files","original_cases","explicit_unary_slots","explicit_factory_slots","audit")},sort_keys=True))
if __name__=="__main__":main()
