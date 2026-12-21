#!/usr/bin/env python3
"""Install one unified3997 Runtime/Module/Optimizer after the complete dtype and image gates."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
COMMON=ROOT/"tests/public_tensor_training_f64_mse_reductions_v1/installation_common.py"
_raw=COMMON.read_bytes()
if hashlib.sha256(_raw).hexdigest()!="42ebaa636859069bc93ecabded86488273bcca2fc864e5c88e82445582f65fc1":
    raise ValueError("whole Module installer source helper")
C=types.ModuleType("module_state_installer_common")
C.__file__=str(COMMON)
exec(compile(_raw,str(COMMON),"exec",dont_inherit=True,optimize=0),C.__dict__)


def install(a):
    spec,inputs=C.sources(a.contract_sha256)
    legacy=a.legacy_root.resolve(strict=True)
    frontend=a.dtype_frontend.resolve(strict=True)
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"new complete installation receipt")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.training-unified.installation.v1",status="FAIL",
        native_executed=False,Torch_executed=False,public_Module_executed=False,
        actual_Module_Torch_qualified=False,actual_Optimizer_Torch_qualified=False,
        public_Optimizer_executed=False,old_image_qualification_transferred=False)
    primary=None
    try:
        for name,pin in spec["complete_original_dtype_files"].items():
            inputs.read(C.relative(frontend,name),pin)
        old=inputs.module(frontend/"tests/public_dtype_frontend_v1/common.py",
            spec["complete_original_dtype_files"]["tests/public_dtype_frontend_v1/common.py"],
            "module_state_original_dtype_join")
        ctx=old.context(legacy,a.dtype_installation)
        before={name:C.whole(legacy/name,row["identity"])[1]
                for name,row in ctx["installation"]["installed_package"].items()}
        C.need(set(before)=={"heptatorch/__init__.py","heptatorch/values.py",
                 "heptatorch/profiles/dtype-spec.json",
                 "heptatorch/profiles/public_dtype_object_v1.json"},
                 "all four complete original installed dtype files")
        pure_raw=inputs.read(a.dtype_qualification)
        pure=C.decode(pure_raw)
        C.need(pure["schema"]=="heptatorch.public.dtype-complete-readback.v1"
            and pure["status"]=="PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE_READBACK"
            and pure["actual_public_entry_receipts_received"] is True
            and pure["all_original_semantic_assertions_retained"] is True
            and pure["all_complete_inputs_unchanged"] is True,
            "original dtype public entry remains completely qualified")
        wanted=dict(actual_public_argument_rows=60372,actual_property_observations=658,
            actual_object_controls=2504,actual_surviving_owner_modes=8,
            actual_pickle_value_protocol_pairs=684,actual_pickle_type_protocol_pairs=12)
        C.need(all(pure["complete_two_cold_join"][k]==v for k,v in wanted.items()),
               "every original dtype and lifetime population retained")
        for path,pin in pure["inputs"].items():
            ctx["inputs"].read(path,pin)
        producer=pure["original_producer"]
        producer_raw=inputs.read(producer["path"],producer)
        C.need(C.decode(producer_raw)["complete_two_cold_join"]==pure["complete_two_cold_join"],
               "whole original six-process dtype producer agrees")
        # Finish the exact old four-file custody BEFORE the one explicit init extension.
        dtype_before=old.finish(ctx)
        old_init=C.whole(legacy/"heptatorch/__init__.py",
                         spec["original_init"])[0]
        C.write_bytes(out/"before/heptatorch-init.py",old_init)
        admission_pin=spec["installed_package"]["heptatorch/_training_admit.py"]
        A=inputs.module(C.relative(ROOT,admission_pin["path"]),admission_pin,
                        "module_state_install_new_image_admission")
        native_path=a.repository.resolve(strict=True)/"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_native_v1/contract.json"
        native_raw=inputs.read(native_path)
        native_pin=C.identity(native_raw)
        template_pin=spec["installed_package"]["heptatorch/profiles/training-native-source-contract.json"]
        template_raw=inputs.read(C.relative(ROOT,template_pin["path"]),template_pin)
        source_pin=spec["installed_package"]["heptatorch/profiles/training-source-spec.json"]
        source=C.decode(inputs.read(C.relative(ROOT,source_pin["path"]),source_pin))
        proof=A.admit(a.native_gate,a.repository,native_pin,source["source"],
                      template_contract=template_raw)
        C.need(proof["status"]=="PASS_COMPLETE_NEW_LOWLEVEL_IMAGE_ONLY"
               and proof["schema"]=="heptatorch.training-unified.public-native-admission.v1"
               and proof["source"]==spec["candidate_source"]
               and proof["actual_ELF_relocation_rows_per_cold"]==32455
               and proof["all_source_call_sites"]==45141
               and proof["Module_application_qualified"] is False
               and proof["Optimizer_application_qualified"] is False
               and proof["Training_application_qualified"] is False,
               "unified3997 low-level image; public Module/optimizer execution remains required")
        proof_raw=C.encode(proof)
        C.write_bytes(out/"complete-native-admission.json",proof_raw)
        pending_pin=spec["installed_package"]["heptatorch/profiles/training-runtime.json"]
        pending=inputs.read(C.relative(ROOT,pending_pin["path"]),pending_pin)
        active=C.decode(pending)
        C.need(active["activation"] is None and active["native"] is None,
               "source-owned runtime profile is still pending")
        active["activation"]=dict(schema="heptatorch.public.training3997.activation.v1",
            status="ADMITTED_UNIFIED3997_LOWLEVEL_TRAINING_UNEXECUTED",source=source["source"],
            native_contract=native_pin,complete_gate_report=proof["complete_gate_report"],
            complete_admission=C.identity(proof_raw),old_image_qualification_transferred=False,
            Module_application_qualified=False,Optimizer_application_qualified=False)
        active["native"]=proof["native"]
        active_raw=C.encode(active)

        candidates=[]
        for name,pin in spec["installed_package"].items():
            raw=inputs.read(C.relative(ROOT,pin["path"]),pin)
            target=C.relative(legacy,name)
            if name=="heptatorch/__init__.py":
                C.need(C.whole(target,spec["original_init"])[0]==old_init,"exact init beforeimage")
            else:
                C.need(not target.exists(),"only fresh Module files: "+name)
            if name=="heptatorch/profiles/training-runtime.json":
                raw=active_raw
            candidates.append((name,target,raw))
        installed={}
        for name,target,raw in candidates:
            if name=="heptatorch/__init__.py":
                continue
            installed[name]=C.write_bytes(target,raw)
        new_init=next(raw for name,target,raw in candidates if name=="heptatorch/__init__.py")
        target=legacy/"heptatorch/__init__.py"
        C.need(C.whole(target,spec["original_init"])[0]==old_init,"init unchanged until final public export")
        temporary=target.with_name("__init__.module-state-new")
        C.write_bytes(temporary,new_init)
        os.replace(temporary,target)
        installed["heptatorch/__init__.py"]=C.whole(target,spec["installed_package"]["heptatorch/__init__.py"])[1]
        unchanged={}
        for name,fact in before.items():
            if name!="heptatorch/__init__.py":
                C.need(C.whole(legacy/name,fact["identity"])[1]==fact,
                       "all other original installed dtype files unchanged")
                unchanged[name]=fact
        C.need(set(installed)==set(spec["installed_package"]),"whole new public installation census")
        for name,fact in installed.items():
            C.need(C.whole(legacy/name,fact["identity"])[1]==fact,"complete installed file readback")
        report.update(status="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED",
            source_root=str(C.ROOT),package_root=str(legacy),native_gate=str(a.native_gate.resolve()),
            native_source_repository=str(a.repository.resolve()),native=proof["native"],
            complete_native_admission=C.identity(proof_raw),complete_native_admission_report=proof,
            source_contract=C.identity(inputs.read(HERE/"contract.json")),
            complete_original_dtype_join=pure["complete_two_cold_join"],
            complete_original_dtype_input_readback_before_init_extension=dtype_before,
            original_four_files_before=before,unchanged_original_dtype_files=unchanged,
            complete_init_extension=dict(before=C.identity(old_init),after=C.identity(new_init),
                complete_before=old_init.decode(),complete_after=new_init.decode()),
            source_pending_runtime_profile=pending.decode(),complete_installed_runtime_profile=active_raw.decode(),
            installed_files=installed,complete_inputs_after=inputs.recheck(),
            dtype_runtime_directories=[row["directory"] for row in ctx["installation"]["cold"]],
            native_or_Torch_run_by_installer=False,original_dtype_HIA_or_C_changed=False,
            all_new_tensor_math_in_HIA=True,full_Module_qualified=False,
            full_Optimizer_qualified=False,unified3997_source=spec["candidate_source"])
        return report
    except BaseException as error:
        primary=error
        report["error"]=traceback.format_exc()
        raise
    finally:
        report["complete_inputs"]=inputs.rows
        try:
            C.write(out/"installation.json",report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete installation report persistence also failed: "+repr(error))
            else:
                raise


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    for name in ("legacy-root","dtype-frontend","dtype-installation","dtype-qualification",
                 "native-gate","repository","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    result=install(a)
    print(result["status"],flush=True)


if __name__=="__main__":
    main()
