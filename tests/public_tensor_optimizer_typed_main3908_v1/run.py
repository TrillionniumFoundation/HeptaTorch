#!/usr/bin/env python3
"""Supervise two own3924 public training/state executions and the exact fixed Torch join."""
import argparse
import hashlib
import sys
import traceback
import types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
raw=(HERE/"native_common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="2694ab69fabf02763ac6f127923a98ecf63bb6ffd08a69e91a057b1732f44ed6":
    raise ValueError("complete Module gate common")
C=types.ModuleType("module_actual_gate_common");C.__file__=str(HERE/"native_common.py")
exec(compile(raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    for name in ("installation","build","dtype-runtime","repository","reference-python","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    spec,inputs=C.sources(a.contract_sha256)
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh complete Module gate root")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.public.optimizer3924.typed-state.actual-join.v1",status="FAIL",
        processes=[],complete_comparisons=[],old_image_qualification_transferred=False,
        full_Module_qualified=False,full_Optimizer_qualified=False,
        full_copy_qualified=False,rank5_Module_case_qualified=False)
    primary=None
    def bound(path,expected=None):
        if type(expected) is str:
            raw=inputs.read(path)
            C.need(C.identity(raw)["sha256"]==expected,"whole original helper digest binding")
            return raw
        return inputs.read(path,expected)
    def module(name,label):
        pin=spec["production_files"]["tests/public_tensor_optimizer_typed_main3908_v1/"+name]
        return inputs.module(HERE/name,pin,label)
    try:
        S=inputs.module(C.relative(ROOT,spec["reference_dependencies"]["supervisor"]["path"]),
            spec["reference_dependencies"]["supervisor"],"module_original_supervisor")
        H=inputs.module(C.relative(ROOT,spec["reference_dependencies"]["custody"]["path"]),
            spec["reference_dependencies"]["custody"],"module_original_reference_custody")
        R=module("readback.py","module_saved_actual_reader")
        Q=module("scenarios.py","module_shared_actual_cases")
        installed=C.decode(inputs.read(a.installation))
        C.need(installed["status"]=="PASS_OPTIMIZER_TYPED3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
            and installed["source_contract"]==C.identity(inputs.read(
                ROOT/"tools/public_tensor_optimizer_typed_main3908_v1/native-interface-contract.json")),
            "exact new composed-image installation receipt")
        package=Path(installed["package_root"]).resolve(strict=True)
        for name,fact in installed["installed_files"].items():
            C.need(C.whole(package/name,fact["identity"])[1]==fact,"whole installed native/public source")
        J=inputs.module(package/"heptatorch/_module_journal.py",
            spec["installed_package"]["heptatorch/_module_journal.py"],"module_original_event_reader")
        W=inputs.module(package/"heptatorch/_module_sources/tensor_objects/protocol.py",
            spec["installed_package"]["heptatorch/_module_sources/tensor_objects/protocol.py"],
            "module_original_wire_reader")
        A=inputs.module(package/"heptatorch/_optimizer_admit.py",
            spec["installed_package"]["heptatorch/_optimizer_admit.py"],"module_complete_image_readback")
        native_contract=inputs.read(a.repository/"tools/current_runtime/main3908_optimizer_typed_native_v1/contract.json")
        template=inputs.read(package/"heptatorch/profiles/optimizer-native-source-contract.json",
            spec["installed_package"]["heptatorch/profiles/optimizer-native-source-contract.json"])
        proof=A.admit(Path(installed["native_gate"]),a.repository,C.identity(native_contract),
                      spec["candidate_source"],template_contract=template)
        C.need(proof==installed["complete_native_admission_report"]
            and proof["native"]==installed["native"],"entire fresh image admission reapplied without execution")
        common=["--contract-sha256",a.contract_sha256,"--installation",str(a.installation),
            "--build",str(a.build),"--dtype-runtime",str(a.dtype_runtime),"--repository",str(a.repository)]
        native=[]
        for label in ("a","b","reference"):
            process_root=out/"processes"/label
            process_root.mkdir(parents=True)
            child=out/label
            reference=label=="reference"
            argv=([str(a.reference_python.resolve(strict=True)),"-B"] if reference else
                  [sys.executable,"-I","-S","-B"])
            argv += [str(HERE/"worker.py"),*common,"--backend","reference" if reference else "native",
                     "--side","a" if reference else label,"--output",str(child)]
            receipt=None
            try:
                receipt=(H.supervise(S,argv,process_root,600,ROOT,bound) if reference else
                         S.execute(argv,process_root,600,cwd=ROOT))
                C.write(process_root/"process.json",receipt)
            finally:
                runner=process_root/"runner.json"
                if runner.is_file():
                    report["processes"].append(dict(label=label,argv=argv,
                        complete_original_runner=C.decode(inputs.read(runner))))
            C.need(receipt["started"] is True and receipt["exit_code"]==0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and not receipt["forced_cleanup"] and not receipt.get("timed_out")
                and not receipt.get("execution_error") and not receipt["cleanup_errors"]
                and not receipt["running_descendants_after_cleanup"]
                and not receipt["terminated_process_groups"],"original strict complete process tree "+label)
            for channel in ("stdout","stderr"):
                raw=bound(process_root/("runner."+channel),receipt[channel+"_sha256"])
                C.need(len(raw)==receipt[channel+"_bytes"],"complete process stream length")
                if channel=="stderr":
                    C.need(raw==b"","original strict empty stderr remains unchanged")
            if reference:
                reference_report=C.decode(inputs.read(child/"report.json"))
                C.need(reference_report["status"]=="PASS_COMPLETE_OPTIMIZER_TYPED3924_PUBLIC30_FIXED_REFERENCE"
                    and type(reference_report["cases"]) is list
                    and type(reference_report["case_outputs"]) is list
                    and len(reference_report["case_outputs"])==len(reference_report["cases"])==30
                    and len(spec["shared_scenarios"])==len(set(spec["shared_scenarios"]))==30
                    and [r["id"] for r in reference_report["cases"]]==spec["shared_scenarios"],
                    "all30 exact-reference training/state cases actually completed")
                report["complete_reference_custody"]=H.read(ROOT,child,process_root,
                    reference_report,bound,"tests/public_tensor_optimizer_typed_main3908_v1/worker.py",False)
                for ordinal,(fact,row) in enumerate(zip(reference_report["case_outputs"],reference_report["cases"])):
                    expected_path=child/"cases"/(str(ordinal).zfill(2)+"-"+spec["shared_scenarios"][ordinal]+".json")
                    C.need(type(fact) is dict and fact["path"]==str(expected_path)
                        and C.whole(expected_path,fact["identity"])[1]==fact,
                        "ordered whole reference case path and original physical receipt")
                    C.need(C.decode(inputs.read(expected_path,fact["identity"]))==row,
                           "entire fixed-reference per-case result")
                original_sources=reference_report["complete_original_Torch_optimizer_sources"]
                C.need(len(original_sources)==4 and len(spec["pinned_Torch_source_files"])==4,
                       "all four actual optimizer source files are present")
                for actual_source,wanted in zip(original_sources,spec["pinned_Torch_source_files"]):
                    C.need(actual_source["source_tag"]==spec["pinned_Torch_source_tag"]
                        and actual_source["original_repository"]=="pytorch/pytorch"
                        and actual_source["original_path"]==wanted["path"]
                        and actual_source["whole_identity"]==C.identity(
                            actual_source["complete_source_utf8"].encode("utf-8"))
                        ==dict(bytes=wanted["bytes"],sha256=wanted["sha256"]),
                        "complete actual Torch2.15 optimizer source matches the fixed original")
                report["complete_fixed_reference"]=reference_report
            else:
                observed,readback=R.read_worker(C,inputs,spec,child,J,W,Q,
                    proof["native"],spec["candidate_source"])
                native.append(observed)
                report["native_"+label]=dict(complete_observations=observed,complete_wire_readback=readback)
        C.need(len(native)==2 and len(reference_report["cases"])==30,
               "two new-image native executions and one complete pinned-reference execution")
        for side,observed in zip(("a","b"),native):
            for actual,expected in zip(observed["cases"],reference_report["cases"]):
                left,right=Q.comparison_view(actual),Q.comparison_view(expected)
                C.need(left==right,"all exact finite values, signs, layout and per-key semantics: "+side+"/"+actual["id"])
                report["complete_comparisons"].append(dict(side=side,id=actual["id"],
                    complete_native=actual,complete_reference=expected,complete_shared_view=left,exact=True))
        C.need(len(report["complete_comparisons"])==60,"all60 exact finite cross-execution comparisons")
        report.update(status="PASS_FINITE_TYPED3924_MODULE_OPTIMIZER30_AND_FIXED_REFERENCE_ONLY",
            complete_new_image_admission=proof,actual_Module_optimizer_comparisons=60,
            own3924_typed_public_joint_finite_scope_passed=True,
            shared_owner_per_worker=True,original_Torch_source_tag=spec["pinned_Torch_source_tag"],
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error
        report["error"]=traceback.format_exc()
        raise
    finally:
        report["complete_inputs"]=inputs.rows
        try:
            C.write(out/"report.json",report)
            files={}
            for path in sorted(out.rglob("*")):
                C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
                       "entire actual regular output population")
                if path.is_file():
                    files[path.relative_to(out).as_posix()]=C.whole(path)[1]
            C.write(out/"custody.json",dict(schema="heptatorch.optimizer3924.typed-state.complete-actual-custody.v1",
                complete_files=files,files=len(files),bytes=sum(x["identity"]["bytes"] for x in files.values()),
                self_exclusions=["custody.json"]))
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete optimizer report/custody persistence also failed: "+repr(error))
            else:
                raise
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
