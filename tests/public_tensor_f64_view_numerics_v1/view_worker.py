#!/usr/bin/env python3
"""One isolated nonzero-view diagnostic; no acceptance population is changed."""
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
raw=(ROOT/"tests/public_tensor_mse_scalar_broadcast_cases_v1/execution_context.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="374636b714ae66f56a5cea9ee8d0d056a33c9996d0304118f6d0ac38c7bc0e19":
    raise ValueError("complete fixed scalar execution context")
X=types.ModuleType("scalar61_execution_context");X.__file__=str(ROOT/"tests/public_tensor_mse_scalar_broadcast_cases_v1/execution_context.py")
exec(compile(raw,X.__file__,"exec",dont_inherit=True,optimize=0),X.__dict__)
C=None


def source_inputs(expected, reference, execution_sha256):
    global C
    C,spec,inputs,execution=X.load(ROOT,expected,execution_sha256,reference)
    return spec,inputs,execution


def diagnostic_inputs(spec, inputs, execution, expected):
    """Bind the independent population and the actual new image's complete view body."""
    path = ROOT / "tools/public_tensor_f64_view_numerics_v1/execution.json"
    raw = inputs.read(path)
    C.need(type(expected) is str and len(expected) == 64
        and all(c in "0123456789abcdef" for c in expected)
        and C.identity(raw)["sha256"] == expected, "complete explicit view diagnostic declaration")
    D = C.decode(raw)
    C.need(D["schema"] == "heptatorch.f64-view.nonzero-five.execution-source.v1"
        and D["status"] == "SOURCE_ONLY_INDEPENDENT_DIAGNOSTIC_PENDING"
        and D["numeric_qualified"] is False and D["full_PyTorch_qualified"] is False
        and D["included_in_core61"] is False and D["old_populations_replaced"] is False
        and D["old_image_qualification_transferred"] is False
        and D["process_seconds"] == 600
        and D["counts"] == dict(reference_cases=5,native_per_cold=5,comparisons=10,processes=3,
            view_calls_per_cold=5,clone_calls_per_cold=1,MSE_calls_per_cold=5,
            backward_calls_per_cold=5,retain_calls_per_cold=11),
        "five independent actual view cases; no broad or inherited qualification")
    C.need(set(D["production_files"]) == {"worker","supervisor"}
        and set(D["basis_files"]) == {"diagnostic","reference_profile","population",
            "view_component","view_body","view_source_contract","view_unit","native_template"},
        "complete independent executable and exact view-image source roles")
    ep = D["parent_scalar_execution"]
    C.need(type(D["candidate_source"]) is dict and type(D["native_contract"]) is dict
        and type(D["public_installation_contract"]) is dict and type(D["runtime_profile"]) is dict,
        "pending null image declarations cannot execute")
    C.need(ep["path"] == "tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json"
        and D["public_installation_contract"] == execution["public_installation_contract"]
        and D["candidate_source"] == execution["candidate_source"] == spec["candidate_source"]
        and D["native_contract"] == execution["native_contract"] == spec["native_contract"]
        and D["runtime_profile"] == execution["runtime_profile"] == spec["f64_mse_scalar_broadcast"],
        "exact same-image public, scalar execution and independent view diagnostic")
    eraw = inputs.read(C.relative(ROOT,ep["path"]),ep)
    C.need(C.decode(eraw) == execution, "complete unchanged scalar execution declaration")
    C.need(D["observers_contract"] == execution["basis_files"]["observer_contract"],
        "all unchanged scalar observer and low-level reader sources")
    fixed = __import__("json").loads("{\"diagnostic\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/diagnostic.py\",\"blob_sha\":\"b66bca4319147f60b60f1120c3ff6e0153dc8cf0\",\"bytes\":31323,\"sha256\":\"6b280f127dfe36ce957fc7bb64fb4bf046cd90018f905fb249f4df1095ece3c0\"},\"reference_profile\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/reference_profile.py\",\"blob_sha\":\"a0aea65d91b60d8109b7e0f89420b50015b1a7e8\",\"bytes\":5745,\"sha256\":\"71dd31d052965241e1592a181482ac631d7950be0b7ab145a7ca6e1315a0205e\"},\"population\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/cases.json\",\"blob_sha\":\"69f0e6ca370135b441bfb29fc0111f5fa5cf96e3\",\"bytes\":6907,\"sha256\":\"3591cf7c0868951c7f2f9e308cf779c5912cd58a43518804075390cb313d8427\"},\"view_component\":{\"path\":\"tools/current_runtime/main3908_f64_view44_v1/function-component-inline.json\",\"blob_sha\":\"e092e560ae71b3f69c3926116b01edfa9c4dbcd7\",\"bytes\":48869,\"sha256\":\"ce3c45cabfc5c679fa481c22aec7df6b70d3dba388771727682cada6a582d767\"},\"view_body\":{\"path\":\"tools/current_runtime/main3908_f64_view44_v1/view.hepta\",\"blob_sha\":\"1118dfea1a06e5b870b406ad3b4dc35070f50b06\",\"bytes\":5525,\"sha256\":\"d2f04ce130f04863a18f57e6a6276855c8088d6bc108660556284af2d5fb0330\"}}")
    for role,pin in fixed.items():
        C.need(D["basis_files"][role] == pin, "fixed complete diagnostic source "+role)
    wanted = dict(worker="view_worker.py",supervisor="view_run.py")
    for role,pin in D["production_files"].items():
        C.need(pin["path"] == "tests/public_tensor_f64_view_numerics_v1/"+wanted[role],
            "exact physical finite executable role "+role)
    whole = {}
    for group in ("production_files","basis_files"):
        for role,pin in D[group].items():
            body = inputs.read(C.relative(ROOT,pin["path"]),pin)
            C.need(hashlib.sha1(b"blob "+str(len(body)).encode("ascii")+b"\0"+body).hexdigest()
                == pin["blob_sha"], "whole Git identity of finite diagnostic "+role)
            whole[role] = body
    population = C.decode(whole["population"])
    C.need(population["counts"] == D["counts"] and population["case_count"] == 5
        and population["comparisons"] == 10, "whole fixed population declaration")
    template_pin = D["basis_files"]["native_template"]
    installed_pin = spec["installed_package"]["heptatorch/profiles/training-native-source-contract.json"]
    C.need({k:template_pin[k] for k in ("bytes","sha256","blob_sha")} ==
        {k:installed_pin[k] for k in ("bytes","sha256","blob_sha")}
        and spec["production_files"].get(template_pin["path"],spec["basis_files"].get(template_pin["path"])) == template_pin
        and template_pin["path"] != spec["native_contract"]["path"],
        "immutable installed template rather than in-place activated canonical native contract")
    native = C.decode(whole["native_template"])
    C.need({k:D["native_contract"][k] for k in ("bytes","sha256","blob_sha")} ==
        {k:template_pin[k] for k in ("bytes","sha256","blob_sha")}
        and native["source_contract"] == D["basis_files"]["view_source_contract"]
        and native["candidate_source"] == D["candidate_source"],
        "the admitted immutable native template names this whole SOURCE contract")
    source = C.decode(whole["view_source_contract"])
    unit_pin = D["basis_files"]["view_unit"]
    C.need(source["source"] == D["candidate_source"] and source["native_execution_enabled"] is False
        and len(source["complete_units"]) == 64
        and len([p for p in source["complete_units"] if all(p.get(k)==unit_pin[k]
            for k in ("path","bytes","sha256","blob_sha"))]) == 1,
        "the exact actual view unit belongs to all64 source image")
    component = C.decode(whole["view_component"])
    C.need(component["schema"] == "heptatorch.f64-opcode17-kind44.function-component.v2"
        and len(component["replacements"]) == 1 and component["additions"] == []
        and component["replacements"][0]["name"] == "view"
        and component["replacements"][0]["after"].encode("utf-8") == whole["view_body"],
        "the fixed one-function inline successor with intact original fallback")
    unit,body = whole["view_unit"],whole["view_body"]
    span = D["actual_view_body"]
    C.need(set(span)=={"name","start","end","whole_body"}
        and span["name"]=="view" and type(span["start"]) is int and type(span["end"]) is int
        and 0 <= span["start"] < span["end"] <= len(unit)
        and span["whole_body"] == D["basis_files"]["view_body"]
        and unit[span["start"]:span["end"]] == body and unit.count(body) == 1
        and sum(line.startswith(b"fn view(") for line in unit.splitlines()) == 1,
        "complete actual current inline view body, not a predecessor or a sampled range")
    return D

def complete_error(error):
    return dict(type_module=type(error).__module__, type_name=type(error).__qualname__,
        message=str(error), repr=repr(error), notes=list(getattr(error, "__notes__", [])),
        complete_traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--execution-sha256",required=True)
    p.add_argument("--diagnostic-sha256",required=True)
    p.add_argument("--backend",choices=("native","reference"),required=True)
    p.add_argument("--population",choices=("view-nonzero-five",),required=True)
    p.add_argument("--side",choices=("a","b"),default="a")
    for name in ("installation","build","dtype-runtime","repository","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    spec,inputs,execution=source_inputs(a.contract_sha256,a.backend=="reference",a.execution_sha256)
    diagnostic=diagnostic_inputs(spec,inputs,execution,a.diagnostic_sha256)
    C.need(diagnostic["production_files"]["worker"]["path"]==Path(__file__).resolve().relative_to(ROOT).as_posix(),
           "this exact physical five-case worker")
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh isolated MSE population worker")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.f64-view.nonzero-five.actual-worker.v1",status="FAIL",
        population=a.population,backend=a.backend,side=a.side,source=None,native=None,
        complete_component_result=None,complete_result_receipt=None,
        complete_component_retention={},complete_Owner_journals=[],
        old_image_qualification_transferred=False,original_19_135_126_21_and_shared_populations_replaced=False,
        numeric_qualified=False,included_in_core61=False,full_PyTorch_qualified=False,
        primary_present=False,secondary=[],actual_native_executed=False,actual_Torch_executed=False,
        actual_process=None,oracle_provenance=None,reference_custody=None)
    backend=helper=state=None
    primary=None
    def module(role):
        pin=execution["basis_files"][role]
        return inputs.module(C.relative(ROOT,pin["path"]),pin,"scalar61_actual_"+role)
    try:
        B=module("backends")
        entry=module("entry")
        observer_pin=execution["basis_files"]["observer_contract"]
        prepared=entry.prepare(ROOT,observer_pin["path"],observer_pin["sha256"])
        dp=diagnostic["basis_files"]["diagnostic"]
        supplement=inputs.module(C.relative(ROOT,dp["path"]),dp,"finite_nonzero_view_supplement")
        population_pin=diagnostic["basis_files"]["population"]
        C.need(supplement.POPULATION==C.decode(inputs.read(C.relative(ROOT,population_pin["path"]),population_pin)),
               "complete independent nonzero-view population")
        profile_pin=diagnostic["basis_files"]["reference_profile"]
        profile=inputs.module(C.relative(ROOT,profile_pin["path"]),profile_pin,"finite_view_reference_profile")
        report["diagnostic_contract"]=C.identity(inputs.read(ROOT/"tools/public_tensor_f64_view_numerics_v1/execution.json"))
        report["public_installation_contract"]=execution["public_installation_contract"]
        report["execution_contract"]=C.identity(inputs.read(
            ROOT/"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json"))
        report["observers_contract"]=prepared.contract_identity
        report["complete_observer_inputs_before"]=prepared.recheck()
        installation=C.decode(inputs.read(a.installation))
        C.need(installation["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
            and installation["source_contract"]==C.identity(inputs.read(
                C.relative(ROOT,execution["public_installation_contract"]["path"]))),
            "complete new-image installation precedes either actual observation")
        C.need(installation["source_root"]==str(ROOT)
            and installation["native_source_repository"]==str(a.repository.resolve(strict=True)),
            "immutable source root and active native repository keep their distinct roles")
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
                and backend.runtime._spec["f64_mse_scalar_broadcast"]==spec["f64_mse_scalar_broadcast"],
                "same-image public MSE source and immutable compiled arithmetic profile")
            report["native_default_before"]=backend.scalar_default()
            C.need(report["native_default_before"]=="float32","fresh native family starts with original F32 scalar default")
            provenance=dict(source=report["source"],native=report["native"],
                public_contract=installation["source_contract"],complete_installation_receipt=C.identity(inputs.read(a.installation)),
                image_admission_owned_by_original_Runtime=True,actual_numeric_qualification=False)
            binding=dict(source=report["source"],native=report["native"],
                         runtime_profile=spec["f64_mse_scalar_broadcast"])
            report["complete_actual_binding"]=binding
            value=supplement.collect_native(prepared,ht,backend.runtime,provenance,binding,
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
            value=supplement.collect_reference(prepared,torch,provenance,
                report["complete_component_retention"],profile)
            report["complete_component_result"]=value
            C.need(value["complete"] is True and value["defaults_restored"] is True,
                   "entire fixed reference result and complete profile restoration")
            report["actual_Torch_executed"]=True
        report["complete_observer_inputs_after"]=prepared.recheck()
        C.need(report["complete_observer_inputs_after"]==report["complete_observer_inputs_before"],
               "all complete scalar observation sources remained unchanged")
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
        report.update(status="COMPLETE_DIAGNOSTIC_OBSERVATION_"+a.backend.upper(),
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
