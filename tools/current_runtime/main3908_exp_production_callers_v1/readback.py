"""Independent complete saved scalar97 replay on both cold images; no native entry."""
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
    module=importlib.util.module_from_spec(importlib.util.spec_from_file_location("exp_scalar_reader_common",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    if path.read_bytes()!=raw:raise ValueError("scalar common changed during import")
    return module

C=common()

def execute(args):
    attempts={"process_attempts":0,"Torch_import_attempts":0}
    def audit(event,values):
        if event=="subprocess.Popen" or event in ("os.system","os.posix_spawn","os.spawn"):
            attempts["process_attempts"]+=1
            raise RuntimeError("saved scalar reader cannot create a process")
        if event=="import" and values and (values[0]=="torch" or str(values[0]).startswith("torch.")):
            attempts["Torch_import_attempts"]+=1
            raise RuntimeError("saved scalar reader cannot import Torch")
    sys.addaudithook(audit)
    env=C.load(args.producer_root,args.contract_sha256,active=True)
    G=env["G"];S=env["S"];W=env["W"]
    root=args.root.absolute();out=args.output.absolute()
    C.need(root.resolve(strict=True)==root,"canonical complete scalar observations")
    out.mkdir(parents=True,exist_ok=False)
    report={"schema":"heptatorch.exp.public-scalar97-both-cold-saved-review.v1",
        "status":"FAIL_OR_INCOMPLETE","source":C.SOURCE,"cases_per_image":97,"sides":{},
        "current_process_executed_here":False,"Torch_executed_here":False,
        "private_helper_invoked":False,"branch_instrumentation_performed":False,
        "all17site_qualification":False,"full_binary32_domain_qualification":False,
        "overall_qualification":"HOLD","audit":attempts}
    code=1
    try:
        bound_raw=env["inputs"].read(root/"complete-image-admission.json")
        bound=G.decode(bound_raw)
        ctx=G.decode(env["inputs"].read(root/"outer-context.json"))
        C.need(ctx["schema"]=="heptatorch.step3884.application-outer-context.v1",
               "whole original public regression context")
        actual=C.binding(env,args.base.absolute(),args.upstream.absolute(),args.gate_root.absolute(),ctx["context"])
        C.need(actual==bound,"entire actual64-object/source/Owner/ELF/stack binding unchanged")
        report["complete_binding"]=C.identity(bound_raw)
        report["contract"]=C.identity(env["config_raw"])
        report["fixture"]=C.identity(env["fixture_raw"])
        for side in ("a","b"):
            folder=root/side/"observed"
            row,raw_image,physical_image=C.image(env,bound,side)
            observed_raw=env["inputs"].read(folder/"report.json");observed=G.decode(observed_raw)
            C.need(observed["schema"]=="heptatorch.exp.public-scalar97-observation.v1"
                and observed["status"]=="PASS_PUBLIC_SCALAR97_ON_ONE_CURRENT_IMAGE"
                and observed["side"]==side and observed["source"]==C.SOURCE
                and observed["contract"]==report["contract"] and observed["fixture"]==report["fixture"]
                and observed["native"]==row["identity"] and observed["binding"]==report["complete_binding"]
                and observed["normal_public_completion"] is True
                and observed["production_process_entry_executed"] is True
                and observed["private_helper_invoked"] is False and observed["process_memory_accessed"] is False
                and observed["branch_instrumentation_performed"] is False and observed["Torch_executed"] is False
                and observed["new_HIA_image_created"] is False and observed["all17site_qualification"] is False
                and observed["full_binary32_domain_qualification"] is False
                and observed["overall_qualification"]=="HOLD","all actual observer boundaries and exact current source")
            def read(name):return env["inputs"].read(folder/"native"/name)
            requests=read("requests.frames.bin");responses=read("responses.frames.bin")
            ledger=G.decode(read("frames.json"));terminal=G.decode(read("transport.json"))
            stderr=read("stderr.bin");extra=read("stdout-after-eof.bin")
            replay=S.replay(W,env["fixture"],requests,responses,ledger,terminal,stderr,extra,row["identity"])
            C.need(replay["cases"]==observed["cases"] and replay["actual_pid"]==observed["actual_pid"]
                   and terminal==observed["complete_transport"]
                   and observed["case_count"]==97 and observed["exp_cases"]==70 and observed["sigmoid_cases"]==27
                   and observed["source_branch_counts"]==env["fixture"]["sigmoid_source_branches"]
                   and observed["saved_frames_independently_replayed"] is True,
                   "entire independently reconstructed97 original observations")
            C.need(len(observed["attempts"])==97,"all original native request attempts retained")
            for index,case in enumerate(env["fixture"]["cases"]):
                expected={"index":index,"name":case["name"],"status":"RETURNED_EXACT_WORD",
                          "actual_pid":terminal["pid"],"command":list(S.command(case))}
                C.need(observed["attempts"][index]==expected,"all complete returned attempt fields")
                start=dict(expected);start["status"]="STARTED"
                C.need(G.decode(env["inputs"].read(folder/"attempts"/("%03d-start.json"%index)))==start,
                       "every case has its exact durable pre-request START")
                C.need(G.decode(env["inputs"].read(folder/"cases"/("%03d.json"%index)))==replay["cases"][index],
                       "every complete original saved per-case result")
            prior=G.decode(env["inputs"].read(folder/"complete-saved-frame-replay.json"))
            C.need(prior==replay,"observer and independent pure readers agree on the full saved replay")
            image_after,image_fact=G.read(Path(row["path"]),row["identity"])
            C.need(image_after==raw_image and image_fact==physical_image
                   and observed["complete_image_before"]==observed["complete_image_after"]==physical_image,
                   "entire executed image and all7 physical fields unchanged")
            report["sides"][side]={"native":row["identity"],"complete_observation":C.identity(observed_raw),
                "complete_saved_replay":replay,"complete_image":physical_image}
        a=report["sides"]["a"];b=report["sides"]["b"]
        C.need(a["native"]==b["native"] and a["complete_saved_replay"]["cases"]==b["complete_saved_replay"]["cases"],
               "all194 actual words and their complete fixture fields agree across both cold images")
        C.need((a["complete_image"]["physical"]["st_dev"],a["complete_image"]["physical"]["st_ino"])!=
               (b["complete_image"]["physical"]["st_dev"],b["complete_image"]["physical"]["st_ino"]),
               "two independently produced physical images retained")
        C.need(attempts=={"process_attempts":0,"Torch_import_attempts":0},"pure saved-byte reader has no process or Torch attempt")
        report["complete_fixed_inputs"]=env["inputs"].finish()
        report.update(status="PASS_PUBLIC_SCALAR97_ON_BOTH_CURRENT_COLD_IMAGES",case_count=194,
            exp_cases=140,sigmoid_cases=54,request_bytes=21728,response_bytes=15520,
            component_qualification="EXACT_PUBLIC_SCALAR97_WORDS_AND_ORIGINAL_TRANSPORT_ONLY")
        code=0
    except BaseException:
        report["complete_failure"]=traceback.format_exc()
    finally:
        C.save(G,out/"report.json",report)
        print(json.dumps({key:report.get(key) for key in
            ("schema","status","source","case_count","audit","complete_failure",
             "all17site_qualification","overall_qualification")},sort_keys=True,allow_nan=False),flush=True)
    return code

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","root","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    return execute(parser.parse_args())

if __name__=="__main__":raise SystemExit(main())
