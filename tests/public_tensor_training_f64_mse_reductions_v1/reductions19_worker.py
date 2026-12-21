#!/usr/bin/env python3
"""One fresh same-image worker for all nineteen fixed none/sum scenarios."""
import argparse
import hashlib
import importlib
import runpy
import sys
import traceback
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
raw=(HERE/"installation_common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="42ebaa636859069bc93ecabded86488273bcca2fc864e5c88e82445582f65fc1":
    raise ValueError("complete3997 installation common")
C=types.ModuleType("reductions19_actual_common");C.__file__=str(HERE/"installation_common.py")
exec(compile(raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)


def source_inputs(expected, reference, execution_sha256):
    public_path=ROOT/"tools/public_tensor_training_f64_mse_reductions_v1/contract.json"
    if not reference:
        spec,inputs=C.sources(expected)
    else:
        inputs=C.Inputs()
        public_raw=inputs.read(public_path)
        C.need(C.identity(public_raw)["sha256"]==expected,
               "exact installed-public source contract in fixed reference child")
        spec=C.decode(public_raw)
        C.need(spec["schema"]=="heptatorch.training-unified.source-contract.v1"
               and spec["native_execution_enabled"] is False
               and spec["actual_native_qualification"] is None
               and spec["actual_Torch_qualification"] is None
               and spec["old_image_qualification_transferred"] is False,
               "source declaration cannot replace actual comparison")
        for group in ("production_files","basis_files"):
            for path,pin in spec[group].items():
                inputs.read(C.relative(ROOT,path),pin)
    public_raw=inputs.read(public_path)
    execution_path=ROOT/"tools/public_tensor_training_f64_mse_reductions_v1/reductions19-execution.json"
    execution_raw=inputs.read(execution_path)
    C.need(C.identity(execution_raw)["sha256"]==execution_sha256,
           "exact separate nineteen-case execution declaration")
    execution=C.decode(execution_raw)
    C.need(execution["schema"]=="heptatorch.f64-mse.reductions19.execution-source.v1"
        and execution["status"]=="SOURCE_ONLY_ACTUAL19_PENDING"
        and execution["actual_native_qualified"] is False
        and execution["actual_Torch_qualified"] is False
        and execution["old_populations_replaced"] is False
        and execution["process_seconds"]==600
        and execution["counts"]==dict(reference_cases=19,native_per_cold=19,comparisons=38,
            MSE_calls_per_cold=21,backward_calls_per_cold=20,Saved_refusals_per_cold=3),
        "separate fixed19 declaration preserves every original population and process limit")
    public_pin=dict(path=public_path.relative_to(ROOT).as_posix(),
        blob_sha=hashlib.sha1(b"blob "+str(len(public_raw)).encode("ascii")+b"\0"+public_raw).hexdigest(),
        **C.identity(public_raw))
    C.need(execution["public_installation_contract"]==public_pin
        and execution["candidate_source"]==spec["candidate_source"]
        and execution["native_contract"]==spec["native_contract"]
        and execution["runtime_profile"]==spec["f64_mse_reductions"]
        and spec["source_population"]["core_functions"]==4005,
        "exact independent installation contract/source/template and reduction profile")
    C.need(set(execution["production_files"])=={"worker","supervisor"}
        and set(execution["basis_files"])=={"entry","observer_contract","backends",
            "parent_execution_contract","parent_mse_gate"},
        "complete exact execution-source role census")
    for group in ("production_files","basis_files"):
        for role,pin in execution[group].items():
            body=inputs.read(C.relative(ROOT,pin["path"]),pin)
            C.need(hashlib.sha1(b"blob "+str(len(body)).encode("ascii")+b"\0"+body).hexdigest()
                ==pin["blob_sha"],"complete fixed execution source "+role)
    C.need(execution["basis_files"]["observer_contract"]==
        spec["new_reductions_population"]["observer_contract"],
        "the original complete nineteen-case population is unchanged")
    return spec,inputs,execution


def complete_error(error):
    return dict(type_module=type(error).__module__, type_name=type(error).__qualname__,
        message=str(error), repr=repr(error), notes=list(getattr(error, "__notes__", [])),
        complete_traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--execution-sha256",required=True)
    p.add_argument("--backend",choices=("native","reference"),required=True)
    p.add_argument("--population",choices=("reductions19",),required=True)
    p.add_argument("--side",choices=("a","b"),default="a")
    for name in ("installation","build","dtype-runtime","repository","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    spec,inputs,execution=source_inputs(a.contract_sha256,a.backend=="reference",a.execution_sha256)
    C.need(execution["production_files"]["worker"]["path"]==Path(__file__).resolve().relative_to(ROOT).as_posix(),
           "this exact physical nineteen-case worker")
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh isolated MSE population worker")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.f64-mse.reductions19.actual-worker.v1",status="FAIL",
        population=a.population,backend=a.backend,side=a.side,source=None,native=None,
        complete_component_result=None,complete_result_receipt=None,
        complete_component_retention={},complete_Owner_journals=[],
        old_image_qualification_transferred=False,original_135_126_21_and_shared_populations_replaced=False,
        primary_present=False,secondary=[],actual_native_executed=False,actual_Torch_executed=False,
        actual_process=None,oracle_provenance=None,reference_custody=None)
    backend=helper=state=None
    primary=None
    def module(role):
        pin=execution["basis_files"][role]
        return inputs.module(C.relative(ROOT,pin["path"]),pin,"reductions19_actual_"+role)
    try:
        B=module("backends")
        entry=module("entry")
        observer_pin=execution["basis_files"]["observer_contract"]
        prepared=entry.prepare(ROOT,observer_pin["path"],observer_pin["sha256"])
        population=prepared.population
        C.need(population["case_count"]==19, "all nineteen complete original scenarios")
        report["public_installation_contract"]=execution["public_installation_contract"]
        report["execution_contract"]=C.identity(inputs.read(
            ROOT/"tools/public_tensor_training_f64_mse_reductions_v1/reductions19-execution.json"))
        report["observers_contract"]=prepared.contract_identity
        report["complete_observer_inputs_before"]=prepared.recheck()
        installation=C.decode(inputs.read(a.installation))
        C.need(installation["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
            and installation["source_contract"]==C.identity(inputs.read(
                ROOT/"tools/public_tensor_training_f64_mse_reductions_v1/contract.json")),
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
            for name,loaded in list(sys.modules.items()):
                if name in ("heptatorch","heptatorch_optimizer") or name.startswith("heptatorch."):
                    path=Path(loaded.__file__).resolve()
                    C.need(path.is_relative_to(installed),"all public imports originate in installed package")
                    inputs.read(path)
            backend=B.NativeBackend(ht,a.build,a.dtype_runtime,a.repository,a.side,out/"native",C)
            report["native"]=backend.runtime._spec["native"]
            report["source"]=backend.runtime._spec["source"]
            C.need(report["source"]==spec["candidate_source"] and report["native"]==installation["native"]
                and backend.runtime._spec["f64_mse_reductions"]==spec["f64_mse_reductions"],
                "same-image public MSE source and immutable compiled arithmetic profile")
            report["native_default_before"]=backend.scalar_default()
            C.need(report["native_default_before"]=="float32","fresh native family starts with original F32 scalar default")
            provenance=dict(source=report["source"],native=report["native"],
                public_contract=installation["source_contract"],complete_installation_receipt=C.identity(inputs.read(a.installation)),
                image_admission_owned_by_original_Runtime=True,actual_numeric_qualification=False)
            binding=dict(source=report["source"],native=report["native"],
                         runtime_profile=spec["f64_mse_reductions"])
            report["complete_actual_binding"]=binding
            value=prepared.collect_native(ht,backend.runtime,provenance,binding,
                report["complete_component_retention"])
            report["complete_component_result"]=value
            C.need(value["complete"] is True and value["native_source"]==report["source"]
                and value["native_image"]==report["native"],"complete same-image observations")
            report["native_default_after"]=backend.scalar_default()
            C.need(report["native_default_after"]=="float32","fresh native family leaves original scalar default unchanged")
            report["actual_native_executed"]=True
        else:
            pin=spec["reference_dependencies"]["custody"]
            helper=inputs.module(C.relative(ROOT,pin["path"]),pin,"mse_original_reference_custody")
            state=helper.begin(ROOT,out,Path(__file__),False)
            support=ROOT/"tests/pytorch_oracle.py"
            inputs.read(support,spec["reference_dependencies"]["oracle"])
            argv=sys.argv
            sys.argv=[str(support),str(out/"NEVER_EXECUTE_NATIVE"),
                str(out/"original-oracle-failure.json"),str(ROOT/"compatibility/pytorch-oracle-lock.json")]
            try:
                scope=runpy.run_path(str(support),run_name="mse_original_fixed_oracle")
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
            C.need(spec["pinned_Torch_source_tag"]=="v2.15.0" and len(spec["pinned_Torch_source_files"])==4,
                "complete original four-source optimizer reference target")
            for row in spec["pinned_Torch_source_files"]:
                name=row["path"]
                C.need(name.startswith("torch/optim/") and name.endswith(".py"),
                       "exact original optimizer module path")
                actual_module=importlib.import_module(name[:-3].replace("/","."))
                actual_path=Path(actual_module.__file__).resolve(strict=True)
                C.need(actual_path==torch_root/name.removeprefix("torch/"),
                       "actual imported original optimizer source origin")
                actual_raw=inputs.read(actual_path,row)
                reference_sources.append(dict(source_tag=spec["pinned_Torch_source_tag"],
                    original_repository="pytorch/pytorch",original_path=name,
                    actual_path=str(actual_path),whole_identity=C.identity(actual_raw),
                    complete_source_utf8=actual_raw.decode("utf-8")))
            report["complete_original_Torch_optimizer_sources"]=reference_sources
            value=prepared.collect_reference(torch,provenance,
                report["complete_component_retention"])
            report["complete_component_result"]=value
            C.need(value["complete"] is True and value["defaults_restored"] is True,
                   "entire fixed reference result and complete profile restoration")
            report["actual_Torch_executed"]=True
        report["complete_observer_inputs_after"]=prepared.recheck()
        C.need(report["complete_observer_inputs_after"]==report["complete_observer_inputs_before"],
               "all original nineteen observation sources remained unchanged")
        fact=C.write(out/"complete-observation.json",report["complete_component_result"])
        report["complete_result_receipt"]=fact
        observation_raw=inputs.read(fact["path"],fact["identity"])
        C.decode(observation_raw)
        C.need(C.whole(fact["path"],fact["identity"])[1]==fact
            and observation_raw==C.encode(report["complete_component_result"]),
            "whole complete observation is physically confirmed before normal finalization")
        if backend is not None:
            backend.close()
            J=inputs.module(installed/"heptatorch/_module_journal.py",
                spec["installed_package"]["heptatorch/_module_journal.py"],"mse_complete_original_journal")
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
                    and fresh["started"]==fresh["finished"]==native["native_frames"] and fresh["open_ordinal"] is None,
                    "all actual native request/response events have complete original terminals")
                report["complete_Owner_journals"].append(dict(
                    root=str(root),runtime=native,terminal=state_row,complete_event_readback=fresh))
            C.need(len(backend.runtimes)==1,"one same-image Owner for the entire new family")
        else:
            helper.finish_reference(state)
        report.update(status="PASS_COMPLETE_REDUCTIONS19_"+a.backend.upper(),
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error
        report.update(primary_present=True,complete_primary=complete_error(error))
        raise
    finally:
        if backend is not None:
            try:
                backend.close(primary)
            except BaseException as error:
                report["secondary"].append(dict(stage="backend-finalization",complete_error=complete_error(error)))
                if primary is None:
                    primary=error
                    report["status"]="FAIL"
                else:
                    primary.add_note("backend finalization also failed: "+repr(error))
        if state is not None:
            try:
                helper.finish_capture(state)
            except BaseException as error:
                report["secondary"].append(dict(stage="reference-capture",complete_error=complete_error(error)))
                if primary is None:
                    primary=error
                    report["status"]="FAIL"
                else:
                    primary.add_note("reference capture also failed: "+repr(error))
        report["primary_present"]=primary is not None
        if primary is not None:
            report["complete_primary"]=complete_error(primary)
        report["complete_inputs"]=inputs.rows
        try:
            C.write(out/"report.json",report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete worker report persistence also failed: "+repr(error))
            else:
                raise
        if primary is not None and sys.exception() is None:
            raise primary
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
