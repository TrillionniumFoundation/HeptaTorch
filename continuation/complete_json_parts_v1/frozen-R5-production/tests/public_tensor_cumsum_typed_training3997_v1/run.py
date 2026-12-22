#!/usr/bin/env python3
# SOURCE-recovery-v2: explicit successor; old interrupted freeze remains UNKNOWN.
"""Execute only a new explicit image scope; preserve all old30 and new92 complete comparisons."""
import argparse
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("contract-sha256","image-binding-sha256"):
        p.add_argument("--"+name,required=True)
    for name in ("image-binding","installation","build","dtype-runtime","repository","reference-python","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();env=C.sources(a.contract_sha256);inputs=env["inputs"];M=C.dependencies(env)
    # This pure admission occurs before creation of a process intent or any child execution.
    image=M["image"].load(C,env,a.image_binding,a.image_binding_sha256,a.installation)
    C.need(a.repository.absolute().resolve(strict=True)==a.repository.absolute()
        ==image["native_source_repository"],"canonical exact installed active native repository")
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh typed cumsum actual scope; no resume")
    for name in ("installation","build","dtype_runtime","repository","reference_python","image_binding"):
        path=getattr(a,name).absolute()
        C.need(path.resolve(strict=True)==path,"complete canonical CLI prerequisite "+name)
        if name not in ("repository",):
            C.need(not out.is_relative_to(path) and not path.is_relative_to(out),"separate original prerequisite")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.cumsum-typed.actual-attempt.v1",status="FAIL",
        contract=env["contract"],image_binding=image["binding_identity"],source=image["candidate_source"],
        native=image["proof"]["native"],processes=[],families=[],actual_comparisons=0,
        actual_native_qualified=False,actual_Torch_qualified=False,
        original224_qualification_transferred=False,old_image_qualification_transferred=False,
        full_cumsum_qualified=False,full_PyTorch_qualified=False)
    primary=None
    try:
        report["resource_before"]=M["resources"].resources(out,initial=True)
        report["complete_new_image_admission_before"]=C.write_complete_json_parts(
            out/"new-image-before.json",image["proof"],
            report.setdefault("complete_new_image_admission_before_storage",{}))
        def invoke(name,argv,timeout):
            directory=out/"processes"/name;directory.mkdir(parents=True,exist_ok=False)
            intent=C.process_intent(env,directory,argv,timeout)
            row=dict(name=name,argv=argv,timeout_seconds=timeout,intent=intent,
                     status="ENTERED_OUTCOME_PENDING",receipt=None)
            report["processes"].append(row)
            try:
                receipt=M["supervisor"].execute(argv,directory,timeout,cwd=C.ROOT)
                row["receipt"]=receipt
                row["complete_return"]=C.write(directory/"complete-return.json",receipt)
                C.check_process(env,directory,receipt,argv,timeout,C.ROOT)
                row["status"]="COMPLETE_ORIGINAL_SUPERVISOR_RETURNED"
                return receipt,directory
            except BaseException as error:
                row["failure"]=C.error(error)
                if (directory/"runner.json").is_file():
                    row["complete_saved_runner"]=C.decode(inputs.read(directory/"runner.json"))
                C.write(directory/"complete-failure.json",row)
                raise
        common=["--contract-sha256",a.contract_sha256,"--image-binding",str(a.image_binding),
            "--image-binding-sha256",a.image_binding_sha256,"--installation",str(a.installation)]
        source_argv=[sys.executable,"-I","-S","-B",str(HERE/"check_source.py"),*common,
                     "--output",str(out/"source")]
        invoke("SOURCE",source_argv,env["config"]["timeouts"]["source"])
        source_raw=inputs.read(out/"source/report.json");source=C.decode(source_raw)
        C.need(source["status"]=="PASS_FINITE_CUMSUM_TYPED_CPYTHON_SOURCE_ONLY"
            and source["contract"]==env["contract"] and source["forbidden_attempts"]==[]
            and source["actual_native_executed"] is False and source["actual_Torch_executed"] is False
            and source["image_binding"]["identity"]==image["binding_identity"]
            and source["complete_original30_census"]["cases"]==30
            and source["complete_new92_census"]["cases"]==92
            and source["complete_new_binary4_census"]["cases"]==4
            and source["complete_NON_NATIVE_controls"]["status"]=="PASS_FINITE_NON_NATIVE_CONTROLS"
            and source["complete_json_parts_controls"]==18,
            "fresh exact isolated SOURCE report precedes every actual numeric worker")
        C.recorded_inputs(env,source["complete_inputs_after"])
        report["complete_actual_SOURCE"]=C.identity(source_raw)
        worker_args=[*common,"--build",str(a.build),"--dtype-runtime",str(a.dtype_runtime),
                     "--repository",str(a.repository)]
        for family in ("legacy30","typed92","binary4"):
            group=dict(family=family,status="PENDING_ACTUAL_WORKERS",workers={},
                       complete_comparisons=[],complete_worker_readbacks={})
            report["families"].append(group);observed={}
            for label in ("reference","a","b"):
                reference=label=="reference";side="a" if reference else label
                child=out/family/label
                argv=([str(a.reference_python),"-I","-B"] if reference
                      else [sys.executable,"-I","-S","-B"])
                argv += [str(HERE/"worker.py"),*worker_args,"--family",family,
                         "--backend","reference" if reference else "native","--side",side,
                         "--output",str(child)]
                timeout=env["config"]["timeouts"]["reference" if reference else "native"]
                receipt,directory=invoke(family+"-"+label,argv,timeout)
                raw=inputs.read(child/"report.json")
                value,readback=M["readback"].read(C,env,M,image,child,family,
                    "reference" if reference else "native",side)
                # Complete saved results remain in the original per-case files and whole worker report.
                group["workers"][label]=dict(report=C.identity(raw),
                    whole_report_path=str(child/"report.json"),process=directory.as_posix())
                if reference:
                    readback["complete_original_reference_custody"]=M["private_reference"].read(
                        env,child,directory,receipt,argv,timeout)
                    C.need(value["complete_private_binding"]==
                           C.decode(inputs.read(child/"private-reference-custody/binding.json")),
                           "worker names the same original isolated private reference binding")
                group["complete_worker_readbacks"][label]=C.write(
                    out/"readback"/(family+"-"+label+".json"),readback)
                observed[label]=value
            C.need(set(observed)=={"reference","a","b"},"each family has both images and one fresh fixed oracle")
            for side in ("a","b"):
                def capture(ordinal,name,value):
                    return C.write(out/"comparisons"/family/side/("%03d.json"%ordinal),value)
                compared=M["readback"].compare(C,M,family,observed[side],observed["reference"],capture)
                expected={"legacy30":30,"typed92":92,"binary4":4}[family]
                C.need(len(compared)==expected,"complete exact case comparison count")
                fact=C.write(out/"comparisons"/family/(side+"-index.json"),dict(
                    family=family,side=side,complete_results=compared,comparisons=len(compared)))
                group["complete_comparisons"].append(fact);report["actual_comparisons"]+=len(compared)
            group["status"]="PASS_COMPLETE_FINITE_FAMILY_REQUIRES_FINAL_JOIN"
            group["complete_terminal"]=C.write(out/"families"/(family+".json"),
                {key:value for key,value in group.items() if key!="complete_terminal"})
        C.need(report["actual_comparisons"]==252
            and [p["name"] for p in report["processes"]]==[
                "SOURCE","legacy30-reference","legacy30-a","legacy30-b",
                "typed92-reference","typed92-a","typed92-b",
                "binary4-reference","binary4-a","binary4-b"]
            and all(p["status"]=="COMPLETE_ORIGINAL_SUPERVISOR_RETURNED" for p in report["processes"])
            and all(f["status"]=="PASS_COMPLETE_FINITE_FAMILY_REQUIRES_FINAL_JOIN" for f in report["families"]),
            "all ten supervised processes and all252 exact original/new comparisons")
        after=M["image"].recheck(C,env,image)
        report["complete_new_image_admission_after"]=C.write_complete_json_parts(
            out/"new-image-after.json",after,
            report.setdefault("complete_new_image_admission_after_storage",{}))
        C.verify_complete_json_parts(out/"new-image-before.json",
            report["complete_new_image_admission_before"],C.encode(image["proof"]))
        report["resource_after"]=M["resources"].resources(out,initial=False)
        report.update(status="PASS_FINITE_CUMSUM_OLD30_PLUS_TYPED92_PLUS_BINARY4_SAME_NEW_IMAGE",
            actual_native_qualified=True,actual_Torch_qualified=True,
            qualification_scope="Only the unchanged fixed122 plus four binary-parent cases and explicit Owner/refusal controls",
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error;report["failure"]=C.error(error)
        raise
    finally:
        report["complete_inputs"]=inputs.rows
        try:
            C.write(out/"report.json",report)
            files={}
            for path in sorted(out.rglob("*")):
                C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
                       "complete output population contains only regular paths")
                if path.is_file():
                    files[path.relative_to(out).as_posix()]=C.whole(path)[1]
            C.write(out/"custody.json",dict(schema="heptatorch.cumsum-typed.complete-custody.v1",
                complete_files=files,files=len(files),bytes=sum(
                    row["identity"]["bytes"] for row in files.values()),self_exclusions=["custody.json"]))
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete original attempt/custody persistence also failed: "+repr(error))
            else:
                raise
    print(report["status"],flush=True)

if __name__=="__main__":
    main()
