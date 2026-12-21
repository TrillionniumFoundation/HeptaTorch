#!/usr/bin/env python3
"""One fresh process for one unified3991 population and the fixed reference."""
import argparse
import hashlib
import importlib
import runpy
import sys
import traceback
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="2d6ddf813e4bfb9df54d7327094464bbfa7f340ea7da0032443096fb815e7e5e":
    raise ValueError("complete Module worker common")
C=types.ModuleType("module_actual_common");C.__file__=str(HERE/"common.py")
exec(compile(raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)


def source_inputs(expected, reference):
    if not reference:
        return C.sources(expected)
    inputs=C.Inputs()
    raw=inputs.read(ROOT/"tools/public_tensor_training_f64_mse_reductions_v1/original_gates/execution-contract.json")
    C.need(C.identity(raw)["sha256"]==expected,"exact source contract in fixed reference child")
    spec=C.decode(raw)
    C.need(spec["schema"]=="heptatorch.training3997.original-populations.execution-contract.v1"
           and spec["native_execution_enabled"] is False
           and spec["actual_native_qualification"] is None
           and spec["actual_Torch_qualification"] is None
           and spec["old_image_qualification_transferred"] is False,
           "source declaration cannot replace this actual comparison")
    for group in ("production_files","basis_files"):
        for path,pin in spec[group].items():
            inputs.read(C.relative(ROOT,path),pin)
    C.public_installation_identity(inputs,spec)
    return spec,inputs


def load_observation_modules(spec,inputs):
    result={}
    for name,pin in spec["population_modules"].items():
        if name=="cumsum_actions":
            continue
        result[name]=inputs.module(C.relative(ROOT,pin["path"]),pin,
                                  "training_source_"+name)
    C.need("population" not in sys.modules and "cumsum_population" in result,
           "fresh exact population import for unchanged original actions")
    sys.modules["population"]=result["cumsum_population"]
    try:
        pin=spec["population_modules"]["cumsum_actions"]
        result["cumsum_actions"]=inputs.module(C.relative(ROOT,pin["path"]),pin,
                                              "training_original_cumsum_actions")
    finally:
        del sys.modules["population"]
    return result


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--backend",choices=("native","reference"),required=True)
    p.add_argument("--population",choices=("optimizer","linear","cumsum","training"),required=True)
    p.add_argument("--side",choices=("a","b"),default="a")
    for name in ("installation","build","dtype-runtime","repository","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    spec,inputs=source_inputs(a.contract_sha256,a.backend=="reference")
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh actual Module worker output")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.training-unified.actual-observations.v1",status="FAIL",
        population=a.population,backend=a.backend,side=a.side,cases=[],case_outputs=[],complete_Owner_journals=[],
        old_image_qualification_transferred=False,full_Module_qualified=False,
        full_Optimizer_qualified=False,actual_source_profile=spec["runtime_source_profile"],
        full_copy_qualified=False,rank5_Module_case_qualified=False,
        actual_process=None,oracle_provenance=None,reference_custody=None)
    backend=helper=state=None
    primary=None
    try:
        B=inputs.module(HERE/"backends.py",spec["production_files"][
            "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/backends.py"],"module_actual_backends")
        O=inputs.module(HERE/"observe.py",spec["production_files"][
            "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/observe.py"],"training_observation_sequence")
        modules=load_observation_modules(spec,inputs)
        expected=O.names(a.population,modules)
        C.need(expected==spec["populations"][a.population]["names"]
            and len(expected)==spec["populations"][a.population]["count"],
            "complete source-owned original or new public population")
        installation=C.decode(inputs.read(a.installation))
        report["complete_installation_context"]=C.validate_installation_context(
            inputs,spec,installation,a.repository)
        C.need(installation["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
            and installation["source_contract"]==C.public_installation_identity(inputs,spec),
            "complete new-image installation precedes either actual observation")
        for path,fact in installation["complete_inputs_after"].items():
            C.need(C.whole(path,fact["identity"])[1]==fact,"whole installation input custody")
        installed=Path(installation["package_root"]).resolve(strict=True)
        for name,fact in installation["installed_files"].items():
            C.need(C.whole(installed/name,fact["identity"])[1]==fact,"all complete installed native sources")
        if a.backend=="native":
            C.need(not any(name in ("heptatorch","heptatorch_optimizer") or name.startswith("heptatorch.") for name in sys.modules),
                   "fresh installed public entry import")
            sys.path.insert(0,str(installed))
            ht=importlib.import_module("heptatorch")
            C.need(Path(ht.__file__).resolve()==installed/"heptatorch/__init__.py",
                   "the actual installed package entry")
            for name,module in list(sys.modules.items()):
                if name in ("heptatorch","heptatorch_optimizer") or name.startswith("heptatorch."):
                    path=Path(module.__file__).resolve()
                    C.need(path.is_relative_to(installed),"all public imports originate in installed package")
                    inputs.read(path)
            backend=B.NativeBackend(ht,a.build,a.dtype_runtime,a.repository,a.side,out/"native",C)
            report["native"]=backend.runtime._spec["native"]
            report["source"]=backend.runtime._spec["source"]
            C.need(report["source"]==spec["candidate_source"]
                and report["native"]==installation["native"],
                "this worker uses only the newly admitted complete image")
        else:
            pin=spec["reference_dependencies"]["custody"]
            helper=inputs.module(C.relative(ROOT,pin["path"]),pin,"module_original_reference_custody")
            state=helper.begin(ROOT,out,Path(__file__),False)
            support=ROOT/"tests/pytorch_oracle.py"
            inputs.read(support,spec["reference_dependencies"]["oracle"])
            argv=sys.argv
            sys.argv=[str(support),str(out/"NEVER_EXECUTE_NATIVE"),
                str(out/"original-oracle-failure.json"),str(ROOT/"compatibility/pytorch-oracle-lock.json")]
            try:
                scope=runpy.run_path(str(support),run_name="module_original_fixed_oracle")
            finally:
                sys.argv=argv
            torch,provenance=scope["torch"],scope["PROVENANCE"]
            C.need(provenance["status"]=="PASS" and len(provenance["checks"])==11
                and all(type(x) is bool and x for x in provenance["checks"].values())
                and str(torch.__version__)=="2.15.0+cpu"
                and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
                and torch.backends.cpu.get_cpu_capability()==torch._C._get_cpu_capability()=="AVX2"
                and torch.get_num_threads()==1,"original11 provenance requirements and fixed CPU dispatch")
            report["oracle_provenance"]=provenance
            report["reference_custody"]=helper.capture(ROOT,out,Path(__file__),torch,provenance,False,state)
            process=state["context"]["initialized_process"]
            report["actual_process"]=dict(pid=process["pid"],argv=process["argv"],python=process["python"])
            reference_sources=[]
            torch_root=Path(torch.__file__).resolve(strict=True).parent
            C.need(spec["pinned_Torch_source_tag"]=="v2.15.0"
                and len(spec["pinned_Torch_source_files"])==4,
                "complete original four-source optimizer reference target")
            for row in spec["pinned_Torch_source_files"]:
                name=row["path"]
                C.need(name.startswith("torch/optim/") and name.endswith(".py"),
                       "exact original optimizer module path")
                actual_module=importlib.import_module(name[:-3].replace("/","."))
                actual_path=Path(actual_module.__file__).resolve(strict=True)
                expected_path=torch_root/name.removeprefix("torch/")
                C.need(actual_path==expected_path,"actual imported original optimizer source origin")
                actual_raw=inputs.read(actual_path,row)
                reference_sources.append(dict(source_tag=spec["pinned_Torch_source_tag"],
                    original_repository="pytorch/pytorch",original_path=name,
                    actual_path=str(actual_path),whole_identity=C.identity(actual_raw),
                    complete_source_utf8=actual_raw.decode("utf-8")))
            report["complete_original_Torch_optimizer_sources"]=reference_sources
            backend=B.TorchBackend(torch)
        def persist(ordinal,name,value):
            fact=C.write(out/"cases"/(str(ordinal).zfill(2)+"-"+name+".json"),value)
            report["cases"].append(value)
            report["case_outputs"].append(fact)
            return fact
        complete=O.observe(a.population,backend,modules,persist,C,report)
        report["complete_population_observation"]=complete
        C.need(report["cases"]==[row["complete_result"] for row in complete["complete_original_cases"]]
            and report["case_outputs"]==[row["complete_durable_case_receipt"] for row in complete["complete_original_cases"]]
            and len(report["cases"])==len(report["case_outputs"])==len(expected),
            "all cases are fully preserved before the following observation")
        backend.close()
        if a.backend=="native":
            J=inputs.module(installed/"heptatorch/_module_journal.py",
                spec["installed_package"]["heptatorch/_module_journal.py"],"module_complete_journal")
            for runtime,root in backend.runtimes:
                native=C.decode(inputs.read(root/"runtime.json"))
                state_row=C.decode(inputs.read(root/"runtime-state.json"))
                C.need(native["status"]=="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
                    and native["closed"] is True and native["broken_transport"] is False
                    and native["native_exit_code"]==0 and not native["errors"]
                    and native["source"]==report["source"] and native["native"]==report["native"]
                    and native["original_Owner_source_unchanged"] is True,
                    "complete unchanged Owner EOF/exit/transport semantics")
                saved=C.decode(inputs.read(root/"request-events-readback.json"))
                fresh=J.read_event_log(root/"request-events.jsonl",saved["identity"],require_terminal=True)
                inputs.read(root/"request-events.jsonl",saved["identity"])
                C.need(fresh==saved and fresh["complete_request_events"]==native["complete_request_events"]
                    and fresh["started"]==fresh["finished"]==native["native_frames"]
                    and fresh["open_ordinal"] is None,
                    "all actual native request/response events have complete original terminals")
                report["complete_Owner_journals"].append(dict(
                    root=str(root),runtime=native,terminal=state_row,complete_event_readback=fresh))
            C.need(len(backend.runtimes)==O.OWNER_COUNTS[a.population],
                   "exact original population Owner count; training uses one Owner")
        else:
            helper.finish_reference(state)
        report.update(status="PASS_COMPLETE_UNIFIED_"+a.population.upper()+"_"+("NATIVE" if a.backend=="native" else "FIXED_REFERENCE"),
            actual_native_executed=a.backend=="native",actual_Torch_executed=a.backend=="reference",
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error;report["error"]=traceback.format_exc()
        if backend is not None and hasattr(backend,"training_partial"):
            report["complete_partial_training_case"]=backend.training_partial
        raise
    finally:
        if backend is not None:
            try:backend.close(primary)
            except BaseException as error:
                if primary is None:
                    primary=error;report["status"]="FAIL";report["cleanup_error"]=traceback.format_exc()
                else:primary.add_note("backend finalization also failed: "+repr(error))
        if state is not None:
            try:helper.finish_capture(state)
            except BaseException as error:
                if primary is not None:primary.add_note("reference capture also failed: "+repr(error))
                else:primary=error;report["status"]="FAIL";report["capture_error"]=traceback.format_exc()
        report["complete_inputs"]=inputs.rows
        try:C.write(out/"report.json",report)
        except BaseException as error:
            if primary is not None:primary.add_note("complete report persistence also failed: "+repr(error))
            else:raise
        if primary is not None and sys.exception() is None:
            raise primary
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
