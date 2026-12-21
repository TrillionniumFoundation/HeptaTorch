#!/usr/bin/env python3
"""Compile and check complete source and literal obligations; never run Torch, native, or old archives."""
import argparse
import ast
import hashlib
import inspect
import itertools
import json
import math
from pathlib import Path
import struct
import sys
import traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

def exact_activation(config,native,application):
    expected={"schema": "heptatorch.main3908.complete-half.exact-automatic-activation.v1", "native_contract": {"bytes": 200338, "sha256": "fa5ad4559dd2137ca37bf0c752903b180a2da9f1509f33866c7d8566920a3306"}, "application_contract": {"bytes": 141190, "sha256": "ad0dbfb9701a5bc997fd9784f18e597f46f908eda61cc6cd0a6f0a7c84cbd7f8"}, "actual_main_SOURCE_qualification": {"bytes": 22627, "sha256": "c92caeabddc78714046fef3042984e7a488a39999da8f4b6a2c3fe37f66af21a"}, "source_publication": "6305ec7f34cf8b64033b88d962d6fc36bd79fa2d", "source_receipt_publication": "2954cb36c7a73f192bfc34af39843391b008a55f", "original_Half_SOURCE_publication": "e71423fbfafc906ae0e9706adad90662ce0a7cba", "same_job_native_SOURCE_required": True, "same_job_prepared_input_SOURCE_required": True, "same_job_complete_Half_SOURCE_required": True, "complete_original_cold_ELF_stack_Owner_and_Torch_required": True, "original597_qualification_inherited": False}
    C.need(config["execution_enabled"] is True and native["native_execution_enabled"] is True
           and application["execution_enabled"] is True,"exact reviewed active contracts; a bool-shaped disabled contract is insufficient")
    C.need(config["native_contract"]==expected["native_contract"]
           and config["application_contract"]==expected["application_contract"]
           and C.canonical(config["native_gate_activation"])==C.canonical(expected),
           "complete exact activation manifest and current contract identities")
    q=native["source_preflight_actual_receipt"]
    C.need(q["schema"]=="heptatorch.main3908.exp.fixed-complete-actual-source-preflight-qualification.v1"
           and q["status"]=="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_REPORTS_ONLY"
           and q["publication"]==expected["source_receipt_publication"]
           and q["source_publication"]==expected["source_publication"]
           and q["source"]==native["candidate"]==application["source"]
           and q["actual_CPython_source_report_qualification"] is True
           and q["complete_reports_independently_received"] is True
           and q["current_native_image"] is None and q["numerical_qualification_transferred"] is False
           and C.canonical(q)==C.canonical(application["source_preflight_actual_receipt"])
           and C.identity(C.canonical(q).encode())==expected["actual_main_SOURCE_qualification"],
           "entire published actual SOURCE qualification; no numerical qualification transfer")
    return expected

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--producer-root",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True);args=parser.parse_args()
    C.environment();out=args.output.absolute()
    C.need(not out.exists(),"fresh independent SOURCE report");out.mkdir(parents=True)
    forbidden=[];checks=[];env=None
    result=dict(schema="heptatorch.main3908.complete-half-current-f64.source-check.v1",status="FAIL",
        native_executed=False,Torch_executed=False,archive_decoded=False,
        original_AD597_qualified=False,current_numerics_qualified=False)
    def audit(event,values):
        if event in {"subprocess.Popen","os.system","os.exec","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty"} \
           or event.startswith(("socket.","ctypes.")) \
           or (event=="import" and values and (values[0]=="torch" or values[0].startswith("torch."))):
            forbidden.append(event);raise RuntimeError("SOURCE-only forbidden operation: "+event)
    sys.addaudithook(audit)
    def check(value,label):
        C.need(value,label);checks.append(dict(label=label,status="PASS"))
    def reject(label,fn):
        try:fn()
        except (ValueError,AssertionError,TypeError,KeyError) as error:
            checks.append(dict(label=label,status="EXPECTED_REFUSAL",type=type(error).__name__,message=str(error)))
        else:raise ValueError("accepted invalid SOURCE control: "+label)
    def raw(path):return env["inputs"].bind(path)
    def derived(before,edits,after,label):
        forward=before
        for i,e in enumerate(edits):
            at=e["character_offset"]
            check(forward[at:at+len(e["before"])]==e["before"],label+" exact before "+str(i))
            if "input" in e:check(C.identity(forward.encode())==e["input"],label+" input whole "+str(i))
            if "input_identity" in e:check(C.identity(forward.encode())==e["input_identity"],label+" input whole "+str(i))
            forward=forward[:at]+e["after"]+forward[at+len(e["before"]):]
            if "output" in e:check(C.identity(forward.encode())==e["output"],label+" output whole "+str(i))
            if "output_identity" in e:check(C.identity(forward.encode())==e["output_identity"],label+" output whole "+str(i))
        check(forward==after,label+" complete forward")
        for i,e in reversed(list(enumerate(edits))):
            at=e["character_offset"]
            check(forward[at:at+len(e["after"])]==e["after"],label+" inverse before "+str(i))
            forward=forward[:at]+e["before"]+forward[at+len(e["after"]):]
        check(forward==before,label+" complete inverse")
    try:
        env=C.load(args.producer_root,args.contract_sha256,active=True)
        cfg=env["config"];compiled=[]
        activation=exact_activation(cfg,env["native"],env["app_config"])
        check(True,"exact active SOURCE contract and full actual source receipt")
        for path in sorted(env["inputs"].rows):
            if path.endswith(".py"):
                body=raw(Path(path));compile(body,path,"exec",dont_inherit=True,optimize=0)
                compiled.append(dict(path=path,**C.identity(body)))
        check(bool(compiled),"complete pinned Python sources compiled without executing observers")
        ledger=C.decode(raw(HERE/"observer-derivations.json"))
        check(len(ledger["complete_derivations"])==3,"all three complete original Half observers")
        for row in ledger["complete_derivations"]:
            before=raw(env["producer"]/row["original"]["path"]).decode()
            after=raw(HERE/(row["family"]+".py")).decode()
            check(before==row["complete_before"] and after==row["complete_after"],row["family"]+" entire source bodies")
            derived(before,row["edits"],after,row["family"])
            tree=ast.parse(after)
            fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="run")
            check([a.arg for a in fn.args.args]==["a","source_admission","current_build_admission"],
                  row["family"]+" explicit original observer adapters")
            calls=[n for n in ast.walk(fn) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
                   and n.func.id=="current_build_admission"]
            check(len(calls)==2 and all(len(n.args)==1 and not n.keywords for n in calls),
                  row["family"]+" actual one-directory admission callback")
        imports=C.decode(raw(HERE/"f64-import-derivations.json"))
        check(len(imports["files"])==3,"complete AD597 engine/session/comparator lineage")
        for row in imports["files"]:
            before=raw(env["producer"]/row["original"]["pin"]["path"]).decode()
            after=raw(env["producer"]/row["after"]["pin"]["path"]).decode()
            check(before==row["original"]["raw"] and after==row["after"]["raw"],"entire original F64 module")
            derived(before,row["edits"],after,row["after"]["pin"]["path"])
            functions=lambda value:[ast.dump(n,include_attributes=False) for n in ast.parse(value).body
                                    if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
            check(functions(before)==functions(after),"every original F64 function/class AST unchanged")
        acceptance=C.decode(raw(HERE/"acceptance-derivations.json"))
        check(acceptance["source"]==raw(HERE/"half_acceptance.py").decode(),"whole derived original CI acceptance")
        for row in acceptance["ledger"]:
            before=raw(env["producer"]/row["original"]["pin"]["path"]).decode()
            check(before==row["original"]["raw"],"whole original CI beforeimage "+row["family"])
            block=before[row["range"]["start"]:row["range"]["end"]]
            check(block==row["complete_original_acceptance"],"complete original CI acceptance block "+row["family"])
            e=row["edit"]
            check(block.count(e["before"])==1 and block.replace(e["before"],e["after"],1)==row["complete_derived_acceptance"]
                  and row["complete_derived_acceptance"].replace(e["after"],e["before"],1)==block,
                  "only explicit original7 plus separate historicalF64 session "+row["family"])
        empty_project=C.module(env,env["producer"]/"tools/current_runtime/opt_in_empty_f32_view/project.py",
                               "complete_half_source_actual_empty_predecessor")
        utility=empty_project.parent_project()
        check(Path(utility.__file__).resolve()==env["producer"]/"tools/current_runtime/opt_in_unary_strided/project.py",
              "actual indirect original predecessor body-parser dependency")
        literal=b"fn source_only_probe() -> ()\n    return\nend\n"
        check(utility.body(literal,"source_only_probe")==literal,
              "NON_NATIVE actual original parent body parser on an explicit source-only literal")
        counts={};populations=[]
        for family in ("tanh","sigmoid","exp"):
            fixtures=C.module(env,env["producer"]/("tools/current_runtime/half_"+family)/"cases.py",
                              "complete_half_source_original_"+family)
            counts[family]=fixtures.case_count()
            for dtype in (5,6):
                rows=list(fixtures.geometries(dtype,False))
                check(len(list(fixtures.legacy_geometries(dtype)))==36,"complete historical36 "+family+"/"+str(dtype))
                for name in ("all-encodings-vector","all-encodings-scalar","all-encodings-31-element-tails"):
                    selected=[r for r in rows if r["name"]==name];seen=bytearray(65536);elements=0
                    for row in selected:
                        words=fixtures.input_words(row,dtype)
                        logical=[words[row["offset"]+sum(i*s for i,s in zip(indexes,row["strides"]))]
                                 for indexes in itertools.product(*(range(n) for n in row["shape"]))]
                        elements+=len(logical)
                        if row.get("all_words_tail_rows"):logical=logical[:65536]
                        for word in logical:
                            checkword=type(word) is int and 0<=word<65536 and seen[word]==0
                            C.need(checkword,"original exhaustive literal duplicate or domain")
                            seen[word]=1
                    check(seen==bytes([1])*65536 and elements==(65565 if name.endswith("tails") else 65536),
                          "entire SOURCE literal census "+family+"/"+str(dtype)+"/"+name)
                    populations.append(dict(family=family,dtype=dtype,path=name,encodings=65536,
                        original_elements=elements,seen_sha256=hashlib.sha256(seen).hexdigest()))
        check(counts==dict(tanh=1120,sigmoid=916,exp=871),"all original complete case counts")
        cases=C.module(env,HERE/"f64_cases.py","complete_half_source_current_literal_cases")
        fixed,pin=cases.read(env)
        check(sum(len(r["operations"]) for r in fixed)==54
              and sum(3 for r in fixed if r["kind"]=="AD")==81,"separate current51 whole call populations")
        compare=C.module(env,HERE/"f64_compare.py","complete_half_source_original_f64_comparator")
        cases_cmp=[
          ("finite2",0x3ff0000000000002,0x3ff0000000000000,True),
          ("finite3",0x3ff0000000000003,0x3ff0000000000000,False),
          ("positive-zero",0,0,True),("signed-zero",1<<63,0,False),
          ("zero-subnormal",1,0,False),
          ("infinity",0x7ff0000000000000,0x7ff0000000000000,True),
          ("infinity-sign",0xfff0000000000000,0x7ff0000000000000,False),
          ("nan-finite",0x7ff8000000000001,0x3ff0000000000000,False),
          ("nan-sign-payload-quiet",0xfff0000000000001,0x7ff8000000000002,True)]
        comparator_controls=[]
        for label,a,b,accepted in cases_cmp:
            observed=compare.one(a,b)
            check(observed["accepted"] is accepted,"NON_NATIVE original comparator "+label)
            comparator_controls.append(dict(label=label,observation=observed))
        check(all(comparator_controls[-1]["observation"][k] is True for k in
              ("NaN_sign_different","NaN_payload_different","NaN_quiet_bit_different")),
              "NON_NATIVE every NaN bitwise difference remains recorded")
        reject("NON_NATIVE truncated binary64 word",lambda:compare.compare_bytes(b"\0",b"\0"))
        reject("NON_NATIVE unequal complete extents",lambda:compare.compare_bytes(b"",b"\0"*8))
        reject("NON_NATIVE out-of-domain unsigned word",lambda:compare.one(-1,0))
        reject("NON_NATIVE pending activation",lambda:C.enabled(dict(execution_enabled=False)))
        reject("NON_NATIVE missing activation",lambda:C.enabled({}))
        check(C.enabled(dict(execution_enabled=True)) is None,"NON_NATIVE actual activation interface true")
        reject("NON_NATIVE disabled Half exact activation",lambda:exact_activation(dict(cfg,execution_enabled=False),env["native"],env["app_config"]))
        reject("NON_NATIVE disabled native exact activation",lambda:exact_activation(cfg,dict(env["native"],native_execution_enabled=False),env["app_config"]))
        reject("NON_NATIVE disabled application exact activation",lambda:exact_activation(cfg,env["native"],dict(env["app_config"],execution_enabled=False)))
        changed_receipt=dict(env["native"]["source_preflight_actual_receipt"],publication="0"*40)
        reject("NON_NATIVE altered real SOURCE receipt",lambda:exact_activation(cfg,dict(env["native"],source_preflight_actual_receipt=changed_receipt),env["app_config"]))
        reject("NON_NATIVE duplicate JSON key",lambda:C.decode('{"x":1,"x":2}'))
        reject("NON_NATIVE nonfinite JSON number",lambda:C.decode('{"x":NaN}'))
        check(C.decode('{"x":9007199254740993}')["x"]==9007199254740993,
              "NON_NATIVE physical unsafe integer remains exact Python integer")
        local_common=ast.parse(raw(HERE/"common.py"))
        provider=next(n for n in local_common.body if isinstance(n,ast.FunctionDef) and n.name=="current_provider")
        admit=next(n for n in provider.body if isinstance(n,ast.FunctionDef) and n.name=="admit")
        check([a.arg for a in admit.args.args]==["directory"],"actual current provider one-directory signature")
        originalP=ast.parse(raw(env["producer"]/"tests/current_runtime_process.py"))
        Pexec=next(n for n in originalP.body if isinstance(n,ast.FunctionDef) and n.name=="execute")
        check([a.arg for a in Pexec.args.args]==["command","directory","timeout_seconds"]
              and [a.arg for a in Pexec.args.kwonlyargs]==["cwd","mirror_stderr"],
              "complete actual original positional and keyword-only supervised process interface")
        check(cfg["execution_enabled"] is True and cfg["source_preflight_actual_receipt"] is None
              and cfg["current_native_image"] is None and cfg["original_AD597_qualified"] is False,
              "SOURCE package carries no current numerical or original597 acceptance")
        env["inputs"].finish()
        check(not forbidden and "torch" not in sys.modules,"no native/Torch/FFI/network/process during SOURCE check")
        result.update(status="PASS_COMPLETE_HALF_CURRENT51_SOURCE_ONLY",complete_checks=checks,
            compiled_sources=compiled,complete_source_inputs=env["inputs"].rows,
            original_literal_encoding_censuses=populations,original_case_counts=counts,
            current51_fixture=pin,original_comparator_controls=comparator_controls,
            all_inputs_unchanged=True,CPython_source_executed=True,
            complete_exact_activation=activation,
            complete_original597_reference_source_still_required=True)
    except BaseException as error:
        result["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        result["complete_checks"]=checks
        if env is not None:result["complete_source_inputs"]=env["inputs"].rows
    result["forbidden_attempts"]=forbidden
    C.save(out/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","error","native_executed","Torch_executed")}),flush=True)
    return int(result["status"]!="PASS_COMPLETE_HALF_CURRENT51_SOURCE_ONLY")
if __name__=="__main__":raise SystemExit(main())
