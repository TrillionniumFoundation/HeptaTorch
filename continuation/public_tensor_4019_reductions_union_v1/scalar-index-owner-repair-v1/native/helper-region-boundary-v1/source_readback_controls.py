#!/usr/bin/env python3
"""Execute complete native-readback source routes and all three real provenance functions."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

FIXED = json.loads(r'''{"source_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/source_collectors.py","blob_sha":"4498f33af2659ef76243cb4f32d2dc326e99dea1","bytes":104524,"sha256":"dd69043ef9879c25299990f467f4005d8a54e78a8faa7d6c1620ed57937b8171"},"source_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/derivation-native-readbacks.json","blob_sha":"f384b9a07c5db06ae6304ff28e1acaf5b3e6bfa7","bytes":143101,"sha256":"4df7d332a4711b366cfb7f0cbd78b786354b6b30bd3f12c5eb27fcc9a1793717"},"physical_common":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"terminal_provenance":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/terminal_provenance.py","blob_sha":"77c0e3b2a529bc942f8398365e66e690e8de9766","bytes":9688,"sha256":"3f42526052a7709b6d3eeeaca7a3bae782a805f7989726a2126bd15841c01ecc"},"joins":{"core":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/join_core_results.py","blob_sha":"e0a144b2e2c36e6152ab1bc1faf0d23e84982530","bytes":19426,"sha256":"a4a4e8a4043171373727cf74312b00dbd60f91c373a50a4ff36b311423f81e54"},"public":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/join_f64_public_results.py","blob_sha":"98d153fad7435f979334da88037431caf286120e","bytes":67160,"sha256":"e46070026c5f5b82272f55f0093af9ef264647da2b8e31ae1d43bf5b11b7c28d"},"reduction":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/join_reduction_results.py","blob_sha":"babe221ed28fffb30a92bfc34082b64c79227091","bytes":40870,"sha256":"8bd346267b1f63b0e34bd6fe18e80c03477b0db3147da9addae213a01fc303b6"},"unified":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/join_unified_results.py","blob_sha":"f02e5976581857143b77444b979aca232e64523c","bytes":24893,"sha256":"e5dc1597182544c115076f516bd0e2c19c7bc5f8be44731c546ed59a947d6f09"}},"expected_routes":[{"role":"core_outer","before":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/collector-supervision-input.json","blob_sha":"f2fe158e13a0fbabd20675e7ad6e5034a4e297f4","bytes":2764,"sha256":"eaa71a55116fa5de8551dc80c5f13a66e1267a1262b19b4e92709c988b517151"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json","blob_sha":"86d0bcb1ad27f1bca8e990dafeb82ec5a890d490","bytes":2868,"sha256":"411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1"}},{"role":"public_outer","before":{"path":"continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/public-collector-supervision-input.json","blob_sha":"67bfa17dc6cf4ab346ffc76d1f2e8fa22a875098","bytes":3231,"sha256":"53310904ae7965d39fcd316d3136169f52f93db51b9e27e624d4799922d9b8d1"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json","blob_sha":"cfe39f48e36eeb3755b991663cb0ad6e02cdbac7","bytes":3292,"sha256":"8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b"}},{"role":"reductions_outer","before":{"path":"continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/reductions-collector-supervision-input.json","blob_sha":"6ddff7edfa15f8a9e16427bcc8c33b754f597dbb","bytes":3381,"sha256":"c8296dc0c76207beb01fc365ea84075b2e8a52e89224453b096e6f9c71b3f1a3"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json","blob_sha":"3a7f1b2d3d462eb6a0b0e45f588c7af08d2e7b24","bytes":3437,"sha256":"bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e"}},{"role":"core_join","before":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/join_native_receipts.py","blob_sha":"58b9810d84060dd736bec1a8fe1a0a92f18dcc66","bytes":14287,"sha256":"56c891486976e857b3470ac518dc715e7fb15dbcdf9cfc20421e2fb427656d6d"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/join_core_results.py","blob_sha":"e0a144b2e2c36e6152ab1bc1faf0d23e84982530","bytes":19426,"sha256":"a4a4e8a4043171373727cf74312b00dbd60f91c373a50a4ff36b311423f81e54"}},{"role":"public_join","before":{"path":"continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/join_f64_public_results.py","blob_sha":"f07f8ead24baa0d4748024c8e593688069416cd8","bytes":63647,"sha256":"05f7062c8d6fc91207d2a198312f0dda5405494a5aada25b23f358bc3c400405"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/join_f64_public_results.py","blob_sha":"98d153fad7435f979334da88037431caf286120e","bytes":67160,"sha256":"e46070026c5f5b82272f55f0093af9ef264647da2b8e31ae1d43bf5b11b7c28d"}},{"role":"reduction_regions","before":{"path":"continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/reduction-readback-regions.json","blob_sha":"aafd40f305fd33eb5e96ce2ab53ca8edbce052c8","bytes":26336,"sha256":"f7c5b488b61120f4379c08dbad061ab23ed39fea4807d6eec4cea882ee1f7655"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reduction-readback-regions.json","blob_sha":"0717bf05c3737e0474df949d3ff00cd1d1b59088","bytes":27561,"sha256":"fd40e6c0c1f1d0a3a8712d9386d7354fe4a158dc549ed83d14f94e02a579dd50"}},{"role":"reduction_join","before":{"path":"continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/join_reduction_results.py","blob_sha":"261cee7f1f5fb5563b623cb7b5a3ff242b6509e4","bytes":37265,"sha256":"4523d1dfda7b464a2b58f86e15d6c06773324163b9508c5968f4f2811a8fca98"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/join_reduction_results.py","blob_sha":"babe221ed28fffb30a92bfc34082b64c79227091","bytes":40870,"sha256":"8bd346267b1f63b0e34bd6fe18e80c03477b0db3147da9addae213a01fc303b6"}},{"role":"unified_join","before":{"path":"continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/join_unified_results.py","blob_sha":"e4c555c1ca4951c5f7b548ebf8611209fb3883d4","bytes":23052,"sha256":"e4e68c6ff04e9762adbe50c7e0b813491c80d6770da7b03dbda499b35230e30d"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/join_unified_results.py","blob_sha":"f02e5976581857143b77444b979aca232e64523c","bytes":24893,"sha256":"e5dc1597182544c115076f516bd0e2c19c7bc5f8be44731c546ed59a947d6f09"}}]}''')

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def need(value,message):
    if not value:
        raise ValueError("Owner native readback SOURCE: "+message)

def split_original_provenance_region(region, expected_body):
    need(type(region) is bytes and len(region) == 2587,
         "exact original provenance region includes its one separator byte")
    need(identity(region) == {"blob_sha":"47a3801dae67c04ccc07dd8253c6184a87a42a70","bytes":2587,"sha256":"ff8f7ff8bb8b8228f8e0289329c8ec0f2317018b80fb2278205a8d493043c98c"},
         "complete fixed2587B original provenance region")
    need(region[2586:] == b"\n",
         "exact single newline separates the original provenance definition")
    body = region[:2586]
    need(identity(body) == expected_body,
         "complete fixed2586B provenance body before the declared separator")
    return body


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--scope",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    root=args.repository.absolute()
    scope=args.scope.absolute()
    output=args.output.absolute()
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated actual CPython3.12")
    need(root==root.resolve(strict=True)==Path.cwd().resolve(strict=True)
         and scope==scope.resolve(strict=True) and not scope.is_relative_to(root)
         and output.parent==scope/"join-source" and not os.path.lexists(output),
         "same exact source checkout and fresh same-job readback SOURCE receipt")
    source=root/FIXED["source_program"]["path"]
    raw=source.read_bytes()
    need(identity(raw)=={k:FIXED["source_program"][k] for k in ("bytes","sha256","blob_sha")}
         and source.read_bytes()==raw,"complete fixed custody source")
    C=types.ModuleType("fixed_owner_native_layout_custody")
    C.__file__=str(source)
    exec(compile(raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)
    inputs=C.Inputs(root)
    report=dict(schema="heptatorch.scalar-index-owner-repair.native-readback-source.v1",
        status="ENTERED",actual_CPython=True,source_only=True,actual_native=False,actual_Torch=False,
        actual_HIA_compiler=False,Runtime_constructed=False,Owner_constructed=False,
        explicit_source_dictionary_fixtures=True,numerical_qualification_claimed=False,
        complete_retention_errors=[],primary_present=False)
    primary=None
    try:
        inputs.read(FIXED["source_program"])
        D=C.decode(inputs.read(FIXED["source_derivation"]))
        need(D["schema"]=="heptatorch.scalar-index-owner-repair.native-readback-derivation.v1"
             and [dict(role=x["role"],before=x["before"],after=x["after"]) for x in D["routes"]]==FIXED["expected_routes"],
             "complete fixed source derivation endpoints")
        routes=[C.exact_route(inputs,row,endpoint["before"],endpoint["after"])
                for row,endpoint in zip(D["routes"],FIXED["expected_routes"],strict=True)]
        need([row["literal_edits"] for row in routes]==[1,1,1,10,9,1,7,4],
             "all exact original outer and native readback derivations")
        preserved=[]
        for row in D["complete_original_definition_preservation"]:
            before=C.definitions(inputs.read(row["before"]))
            after=C.definitions(inputs.read(row["after"]))
            matched=[name for name in before if name in after and before[name]==after[name]]
            need(matched==row["names"],"complete original definition preservation population")
            for name,pin in zip(matched,row["complete_definitions"],strict=True):
                need(pin==dict(name=name,**identity(before[name])),"entire preserved original definition identity")
            preserved.append(dict(role=row["role"],complete_names=matched))
        base=C.source_module(inputs,FIXED["physical_common"],"owner_readback_original_physical_common")
        original=C.source_module(inputs,FIXED["terminal_provenance"],"owner_readback_fixed_provenance")
        original_raw=inputs.read(FIXED["terminal_provenance"])
        helper_region=C.definitions(original_raw)["verify_owner_successor_provenance"]
        helper=split_original_provenance_region(helper_region,D["complete_shared_helper_identity"])
        need(identity(helper)==D["complete_shared_helper_identity"],"complete fixed2586B helper")
        boundary_controls=[dict(name="whole-original-region-and-exact-separator",status="PASS",
            expected_acceptance=True,complete_region=identity(helper_region),
            complete_body=identity(helper),complete_separator=identity(helper_region[2586:]))]
        for name,changed in (
                ("missing-exact-separator",helper_region[:-1]),
                ("changed-exact-separator",helper_region[:-1]+b" "),
                ("additional-separator",helper_region+b"\n"),
                ("changed-complete-body",b"x"+helper_region[1:])):
            try:
                split_original_provenance_region(changed,D["complete_shared_helper_identity"])
            except ValueError as error:
                boundary_controls.append(dict(name=name,status="PASS",expected_acceptance=False,
                    complete_input=identity(changed),error=C.error_record(error)))
            else:
                raise ValueError("altered complete provenance region was accepted: "+name)
        need(len(boundary_controls)==5 and sum(row["expected_acceptance"] for row in boundary_controls)==1,
             "one real complete region and all four exact region-boundary refusals")
        terminal_path=scope/"reduction-collectors-source/public-source/controls/terminal-owner-provenance/source-report.json"
        terminal_raw,terminal_fact=C.whole(terminal_path,limit=C.SOURCE_REPORT_LIMIT)
        terminal=C.decode(terminal_raw)
        need(terminal["status"]=="PASS_ACTUAL_TERMINAL_PROVENANCE_SOURCE_ONLY"
             and terminal["actual_CPython"] is True and terminal["explicit_source_dictionary_fixtures"] is True
             and (terminal["control_count"],terminal["positive_count"],terminal["rejection_count"])==(14,2,12)
             and len(terminal["controls"])==14
             and all(row["status"]=="PASS" for row in terminal["controls"]),
             "all14 complete actual same-job canonical provenance source fixtures")
        rows=[]
        for role in ("core","public","reduction"):
            pin=FIXED["joins"][role]
            body=inputs.read(pin)
            module=C.source_module(inputs,pin,"owner_readback_actual_join_"+role)
            selected=module.verify_owner_successor_provenance
            need(C.definitions(body)["verify_owner_successor_provenance"]==helper
                 and selected.__globals__ is module.__dict__
                 and selected.__code__.co_filename==str(root/pin["path"]),
                 "the actual imported current readback function is the complete fixed helper")
            for control in terminal["controls"]:
                t=copy.deepcopy(control["complete_terminal_fixture"])
                p=copy.deepcopy(control["complete_proof_fixture"])
                profile=control.get("profile_argument",t["owner_successor_profile"])
                frozen=base.encode(dict(terminal=t,proof=p,profile=profile))
                try:
                    accepted=selected(base,t,p,profile)
                except ValueError as error:
                    need(control["expected_acceptance"] is False,"valid current source profile rejected")
                    outcome=dict(status="PASS",expected_acceptance=False,error=C.error_record(error))
                else:
                    need(control["expected_acceptance"] is True and accepted is True,
                         "invalid source provenance accepted")
                    outcome=dict(status="PASS",expected_acceptance=True)
                need(base.encode(dict(terminal=t,proof=p,profile=profile))==frozen,
                     "entire original explicit source fixtures unchanged by readback")
                rows.append(dict(join=role,name=control["name"],source_fixture=control,**outcome))
        need(len(rows)==42 and sum(row["expected_acceptance"] for row in rows)==6,
             "three actual readback helpers retain all14 exact original provenance source controls")
        report.update(status="PASS_ACTUAL_NATIVE_READBACK_SOURCE_ONLY",
            complete_routes=routes,complete_definition_preservation=preserved,
            same_job_canonical_provenance_report=terminal_fact,complete_controls=rows,
            control_count=42,positive_count=6,rejection_count=36,
            current_readback_helpers_executed=3,
            complete_helper_region_boundary=dict(original_region=identity(helper_region),
                helper_body=identity(helper),exact_original_separator=identity(helper_region[2586:]),
                complete_join_regions={role:identity(C.definitions(inputs.read(FIXED["joins"][role]))[
                    "verify_owner_successor_provenance"]) for role in ("core","public","reduction")}),
            helper_region_boundary_controls=boundary_controls,
            helper_region_boundary_control_count=5,helper_region_boundary_positive_count=1,
            helper_region_boundary_rejection_count=4,complete_input_readback=inputs.recheck())
    except BaseException as error:
        primary=error
        report.update(status="FAIL_ACTUAL_NATIVE_READBACK_SOURCE",complete_primary=C.error_record(error))
    finally:
        report["primary_present"]=primary is not None
        try:
            C.write(output,report)
        except BaseException as error:
            if primary is None:
                primary=error
            else:
                primary.add_note("complete native readback SOURCE report retention also failed: "+repr(error))
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"],whole_routes=len(report["complete_routes"]),
        provenance_controls=42,actual_CPython=True,actual_native=False,actual_Torch=False,
        actual_HIA_compiler=False),sort_keys=True),flush=True)

if __name__=="__main__":
    main()
