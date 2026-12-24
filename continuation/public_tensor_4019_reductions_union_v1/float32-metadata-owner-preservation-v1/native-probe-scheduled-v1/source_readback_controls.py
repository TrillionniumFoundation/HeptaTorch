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

FIXED = json.loads("{\"source_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/source_collectors.py\",\"blob_sha\":\"c87433f39187efe83326fb8c4219ba5eee4ae4fa\",\"bytes\":131791,\"sha256\":\"1cf9bf2a17066cf81a95030a865e4d4cf3b4bc98970cbb230bb694caef98acb9\"},\"source_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-native-readbacks.json\",\"blob_sha\":\"b04af121b4308773abc1e47804620fcc42331540\",\"bytes\":385499,\"sha256\":\"1e9abf03f2d11aa0a040d05252de01a3a24b2b1db6ef9675be04ac457fe3197c\"},\"physical_common\":{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"terminal_provenance\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"b03668cbeb6cb5cb675ffe26a10b4b533e79ff17\",\"bytes\":9817,\"sha256\":\"52a31956beac5942903a4171bc325e980585d63719ab8a3043613e8268092c7c\"},\"joins\":{\"core\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_core_results.py\",\"blob_sha\":\"8b21b88bdcc064a7bc8e6f8e5d422fef75464a14\",\"bytes\":19875,\"sha256\":\"e712b6cd19f864961a971e4fcff5fb79f28011ac0199a7575395a725d8281868\"},\"public\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_f64_public_results.py\",\"blob_sha\":\"2faa16e26242d97823db2f3209df4993f7c2713e\",\"bytes\":67518,\"sha256\":\"9023164f355a3c2eb45f247b0667531e776da11b06079d2399f2781f6d08de66\"},\"reduction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_reduction_results.py\",\"blob_sha\":\"a5539010db8e3bc82912d43f522f83bf5ae09781\",\"bytes\":44002,\"sha256\":\"3931fee66ce0d3b6f71bcbb269cbda865702a99613b295cf2f22f7b9fcf8522b\"},\"unified\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_unified_results.py\",\"blob_sha\":\"a306ad81fdf8f9e90c2243cac3b717fec4e86722\",\"bytes\":26467,\"sha256\":\"2c51623dafc4256c33252cd863c805d0fbe8b7411d41b20799e35e5053334113\"}},\"expected_routes\":[{\"role\":\"core_outer\",\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/core-collector-supervision-input.json\",\"blob_sha\":\"278e804c02bc74540baea23ef155f32b3b60c2a3\",\"bytes\":2892,\"sha256\":\"34f0ccfae95889b5f3425b7a6502e997c3da54d8fcd3d3f4ece9dad37d3d6c9e\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/core-collector-supervision-input.json\",\"blob_sha\":\"2109326baa5c60872a92e6f0eef2ac5662c4abc5\",\"bytes\":2908,\"sha256\":\"6be1a6679024a24bd0f28a3fd427f481ea2f4d91ee1ba781beaafa3496195e37\"}},{\"role\":\"public_outer\",\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json\",\"blob_sha\":\"0da48c59b6eb784e20ab5cf2e17cb7f03636edb6\",\"bytes\":3388,\"sha256\":\"cce29b62cf51e409c0f22d0eaaf611b1f3c46b94ee5b68b9aa492a67149bcba1\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json\",\"blob_sha\":\"5b8510b752b9dd56afddf7c625de88d5ce48e217\",\"bytes\":3404,\"sha256\":\"f539a9300909441da76ea58674e63a00ee6decb0f6a7bfb4c86a4b3f0746d0ca\"}},{\"role\":\"reductions_outer\",\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/reductions-collector-supervision-input.json\",\"blob_sha\":\"3e032042efc8f614bcd344efab436e71a21bc2cd\",\"bytes\":3533,\"sha256\":\"9e5f3b24423712cf7c0e4a4e3ea6e1ac1d010745ec1861b30030ec4f9e0e32b2\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/reductions-collector-supervision-input.json\",\"blob_sha\":\"bbb763f31bf17d5b0e2985b4855653f1e1f20056\",\"bytes\":3549,\"sha256\":\"1cfdb7a33268a77488a5f762b4f9351697b82335ccf059fd6837ce922659da49\"}},{\"role\":\"core_join\",\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_core_results.py\",\"blob_sha\":\"c562c08f3ebc3a0e57f09d2b53c370f6eb32f73c\",\"bytes\":19787,\"sha256\":\"964434f40c03d010987c5f41240638b9c63402d4d73650c863e8b530e9e418cb\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_core_results.py\",\"blob_sha\":\"8b21b88bdcc064a7bc8e6f8e5d422fef75464a14\",\"bytes\":19875,\"sha256\":\"e712b6cd19f864961a971e4fcff5fb79f28011ac0199a7575395a725d8281868\"}},{\"role\":\"public_join\",\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_f64_public_results.py\",\"blob_sha\":\"7dffcca57a502eb879d0fef37d4d39ee801a95f4\",\"bytes\":67423,\"sha256\":\"62d1551c6c993573733b13cc47b3d497e1cf346761df06910c461ee2c128a934\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_f64_public_results.py\",\"blob_sha\":\"2faa16e26242d97823db2f3209df4993f7c2713e\",\"bytes\":67518,\"sha256\":\"9023164f355a3c2eb45f247b0667531e776da11b06079d2399f2781f6d08de66\"}},{\"role\":\"reduction_regions\",\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/reduction-readback-regions.json\",\"blob_sha\":\"0e32790c4d014599c34372233a49aa1c149ed877\",\"bytes\":27711,\"sha256\":\"e009c704bb55dfe67bc0f4012a83b253169213f3613fecf74981464cf562c60c\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/reduction-readback-regions.json\",\"blob_sha\":\"ad6988a5644b9607ea4952e9ec0f4da1216bfef9\",\"bytes\":28581,\"sha256\":\"a8c035f0ff2431287b781a6b15a637d990fa537921ad07aa08b89702bea5f72d\"}},{\"role\":\"reduction_join\",\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_reduction_results.py\",\"blob_sha\":\"13a87a28d1037ab339cc826065f5cab49d4ab12a\",\"bytes\":41299,\"sha256\":\"87cad43a1dd49139ee3fd14b0efcae4bb20c352c05bf12b34aaee5aea55c67ce\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_reduction_results.py\",\"blob_sha\":\"a5539010db8e3bc82912d43f522f83bf5ae09781\",\"bytes\":44002,\"sha256\":\"3931fee66ce0d3b6f71bcbb269cbda865702a99613b295cf2f22f7b9fcf8522b\"}},{\"role\":\"unified_join\",\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_unified_results.py\",\"blob_sha\":\"efe494817c8e6372c6278b7c40bb4b28d00e34d4\",\"bytes\":25553,\"sha256\":\"00c2e72c80a9d4c93eadc9ce54089ecd950c9e75ff3457b069b6f33624be717b\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/join_unified_results.py\",\"blob_sha\":\"a306ad81fdf8f9e90c2243cac3b717fec4e86722\",\"bytes\":26467,\"sha256\":\"2c51623dafc4256c33252cd863c805d0fbe8b7411d41b20799e35e5053334113\"}}]}")

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def need(value,message):
    if not value:
        raise ValueError("Owner native readback SOURCE: "+message)

def split_original_provenance_region(region, expected_body):
    need(type(region) is bytes and len(region) == 2645,
         "exact current provenance region includes its one separator byte")
    need(identity(region) == {"blob_sha":"02f01002b088a7c062eddbedb8a962a045403319","bytes":2645,"sha256":"3b4c4dc983a5f97d1e5c97ef120888e0c642cef1048656ee620cf3b26731c538"},
         "complete fixed2645B current provenance region")
    need(region[2644:] == b"\n",
         "exact single newline separates the current provenance definition")
    body = region[:2644]
    need(identity(body) == expected_body,
         "complete fixed2644B provenance body before the declared separator")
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
    report=dict(schema="heptatorch.float32-metadata-owner-preservation.native-readback-source.v1",
        status="ENTERED",actual_CPython=True,source_only=True,actual_native=False,actual_Torch=False,
        actual_HIA_compiler=False,Runtime_constructed=False,Owner_constructed=False,
        explicit_source_dictionary_fixtures=True,numerical_qualification_claimed=False,
        complete_retention_errors=[],primary_present=False)
    primary=None
    try:
        inputs.read(FIXED["source_program"])
        D=C.decode(inputs.read(FIXED["source_derivation"]))
        need(D["schema"]=="heptatorch.float32-metadata-owner-preservation.native-readback-derivation.v1"
             and [dict(role=x["role"],before=x["before"],after=x["after"]) for x in D["routes"]]==FIXED["expected_routes"],
             "complete fixed source derivation endpoints")
        routes=[C.exact_route(inputs,row,endpoint["before"],endpoint["after"])
                for row,endpoint in zip(D["routes"],FIXED["expected_routes"],strict=True)]
        need([row["literal_edits"] for row in routes]==[1,1,1,3,4,1,5,2],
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
        need(identity(helper)==D["complete_shared_helper_identity"],"complete fixed2644B helper")
        boundary_controls=[dict(name="whole-original-region-and-exact-separator",status="PASS",
            expected_acceptance=True,complete_region=identity(helper_region),
            complete_body=identity(helper),complete_separator=identity(helper_region[2644:]))]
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
                helper_body=identity(helper),exact_original_separator=identity(helper_region[2644:]),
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
