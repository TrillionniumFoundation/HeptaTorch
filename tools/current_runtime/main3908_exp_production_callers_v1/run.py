"""Four supervised phases for exact public scalar97 on both current cold images."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
COMMON={"bytes":5800,"sha256":"4062f17feea1defaae7cd4a060c51ec1037b33aef8c4fef96da757166b7cc290"}

def common():
    path=HERE/"common.py";raw=path.read_bytes()
    if {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}!=COMMON:
        raise ValueError("whole scalar common before import")
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location("exp_scalar_controller_common",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    if path.read_bytes()!=raw:raise ValueError("scalar common changed during import")
    return value

C=common()

def execute(args):
    env=C.load(args.producer_root,args.contract_sha256,active=True)
    G=env["G"];config=env["config"];producer=env["producer"]
    C.need(args.execute_public_scalar97,"explicit separate public97 execution required")
    gate=args.gate_root.absolute();base=args.base.absolute();upstream=args.upstream.absolute()
    C.need(all(path.resolve(strict=True)==path for path in (gate,base,upstream))
           and base==producer/".toolchain/object-stream-baseline"
           and upstream==producer/".toolchain/hepta"
           and not gate.is_relative_to(producer) and not producer.is_relative_to(gate),
           "original separate native gate and two fixed compiler workspaces")
    out=args.output.absolute()
    C.need(out==gate/"applications/exp-public-scalar97" and not out.exists(),
           "one new public scalar output inside the original complete native archive")
    out.mkdir(parents=True,exist_ok=False)
    result={"schema":"heptatorch.exp.public-scalar97-supervised-run.v1","status":"STARTED",
        "source":C.SOURCE,"contract":C.identity(env["config_raw"]),"phases":[],
        "images":None,"complete_binding":None,"complete_readback":None,"actual_case_count":None,
        "new_HIA_image_created":False,"Torch_executed":False,"private_helper_invoked":False,
        "all17site_qualification":False,"full_binary32_domain_qualification":False,
        "overall_qualification":"HOLD"}
    C.save(G,out/"attempt-start.json",result)
    serial=0;code=1;fixed=None
    def checkpoint():
        nonlocal serial
        C.save(G,out/"progress"/("%03d.json"%serial),result);serial+=1
    try:
        native=env["native"];where=env["native_root"]
        N=G.module(where/"common.py","exp_scalar_original_native_common",native["local_inputs"]["common.py"])
        fixed=N.bind_inputs(base,native)
        S=fixed.module(where/"source.py","exp_scalar_original_native_source",native["local_inputs"]["source.py"])
        original,P=S.originals(fixed,base,native)
        context=G.context()
        C.need(set(context)==set(env["app_config"]["context_keys"])
               and context["GITHUB_REPOSITORY"]=="TrillionniumFoundation/HeptaTorch",
               "complete original same-job outer context")
        C.save(G,out/"outer-context.json",
               {"schema":"heptatorch.step3884.application-outer-context.v1","context":context})
        bound=C.binding(env,base,upstream,gate,context)
        binding_pin=C.save(G,out/"complete-image-admission.json",bound)
        result["images"]=bound["images"];result["complete_binding"]=binding_pin
        result["complete_outer_context"]=context;checkpoint()
        def command(label,argv):
            directory=out/"processes"/label;directory.mkdir(parents=True,exist_ok=False)
            row={"phase":label,"status":"STARTED","argv":argv,"cwd":str(producer),
                 "timeout_seconds":1800,"process_receipt":None,"complete_failure":None}
            result["phases"].append(row);checkpoint()
            try:
                receipt=P.execute(argv,directory,1800,cwd=producer)
                row["process_receipt"]=receipt
                C.need(receipt["argv"]==argv and receipt["timeout_seconds"]==1800,
                       "original supervised invocation and timeout")
                original.check_receipt(receipt,directory)
                row["status"]="PASS"
            except BaseException:
                row["status"]="FAIL";row["complete_failure"]=traceback.format_exc()
                if (directory/"runner.json").is_file():
                    row["process_receipt"]=G.decode(G.read(directory/"runner.json")[0])
                C.save(G,directory/"scalar-controller-failure.json",
                       {"complete_traceback":row["complete_failure"]})
            finally:
                if row["process_receipt"] is not None:
                    receipt=row["process_receipt"]
                    for stream in ("stdout","stderr"):
                        path=directory/("runner."+stream)
                        if path.is_file():
                            data,_=G.read(path)
                            C.need(C.identity(data)=={"bytes":receipt[stream+"_bytes"],
                                "sha256":receipt[stream+"_sha256"]},"complete original child stream and EOF")
                checkpoint()
            return row["status"]=="PASS"
        prefix=[sys.executable,"-I","-S","-B"]
        C.need(command("source",prefix+[str(HERE/"check_source.py"),"--producer-root",str(producer),
            "--contract-sha256",args.contract_sha256,"--output",str(out/"source-controls")]),
            "complete source and discriminating non-native saved-byte controls")
        for side in ("a","b"):
            target=out/side/"observed"
            C.need(command("observe-"+side,prefix+[str(HERE/"observe.py"),
                "--producer-root",str(producer),"--gate-root",str(gate),"--base",str(base),
                "--upstream",str(upstream),"--context",str(out/"outer-context.json"),
                "--binding",str(out/"complete-image-admission.json"),
                "--binding-sha256",binding_pin["sha256"],"--contract-sha256",args.contract_sha256,
                "--side",side,"--output",str(target),"--execute-public-scalar97"]),
                "all97 public scalar cases on current cold image "+side)
        C.need(command("readback",prefix+[str(HERE/"readback.py"),
            "--producer-root",str(producer),"--gate-root",str(gate),"--base",str(base),
            "--upstream",str(upstream),"--root",str(out),"--output",str(out/"qualification"),
            "--contract-sha256",args.contract_sha256]),"independent complete saved97x2 word and lifecycle replay")
        qraw=env["inputs"].read(out/"qualification/report.json");q=G.decode(qraw)
        C.need(q["schema"]=="heptatorch.exp.public-scalar97-both-cold-saved-review.v1"
            and q["status"]=="PASS_PUBLIC_SCALAR97_ON_BOTH_CURRENT_COLD_IMAGES"
            and q["source"]==C.SOURCE and q["complete_binding"]==binding_pin
            and q["contract"]==C.identity(env["config_raw"]) and q["fixture"]==C.identity(env["fixture_raw"])
            and q["case_count"]==194 and q["exp_cases"]==140 and q["sigmoid_cases"]==54
            and q["request_bytes"]==21728 and q["response_bytes"]==15520
            and q["audit"]=={"process_attempts":0,"Torch_import_attempts":0}
            and q["all17site_qualification"] is False and q["full_binary32_domain_qualification"] is False
            and q["overall_qualification"]=="HOLD","complete separate scalar-only qualification")
        C.need([r["phase"] for r in result["phases"]]==["source","observe-a","observe-b","readback"]
            and all(r["status"]=="PASS" for r in result["phases"]),"all four required independently supervised phases")
        C.need(C.binding(env,base,upstream,gate,context)==bound,"entire original cold/source/ELF/Owner proof unchanged")
        result["complete_native_inputs"]=fixed.finish()
        result["complete_scalar_inputs"]=env["inputs"].finish()
        result.update(status="PASS_EXACT_PUBLIC_SCALAR97_ON_BOTH_CURRENT_COLD_IMAGES",
            complete_readback=C.identity(qraw),actual_case_count=194,actual_native_processes=2,
            actual_exp_cases=140,actual_sigmoid_cases=54,
            source_branch_counts_per_image=env["fixture"]["sigmoid_source_branches"],
            component_qualification="EXACT_PUBLIC_SCALAR97_WORDS_AND_ORIGINAL_TRANSPORT_ONLY")
        code=0
    except BaseException:
        result["status"]="FAIL_OR_INCOMPLETE_PUBLIC_SCALAR97"
        result["complete_failure"]=traceback.format_exc()
    finally:
        C.save(G,out/"report.json",result)
        print(json.dumps({key:result.get(key) for key in
            ("schema","status","source","actual_case_count","complete_failure",
             "all17site_qualification","overall_qualification")},sort_keys=True,allow_nan=False),flush=True)
    return code

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    parser.add_argument("--execute-public-scalar97",action="store_true")
    return execute(parser.parse_args())

if __name__=="__main__":raise SystemExit(main())
