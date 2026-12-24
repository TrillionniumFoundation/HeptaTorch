#!/usr/bin/env python3
"""Join both original suites against the same complete fresh union cold builds."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

FIXED = json.loads("{\"build_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/fixture-input.json\",\"blob_sha\":\"99868bbebe8d719393cb3005fe2cf2d394ac6a12\",\"bytes\":202040,\"sha256\":\"e9d1e0d9e7b9e8467639246e8835db9f0f55143976de0ef0395f338730da7207\"},\"suites\":{\"mean\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/mean-fixture-input.json\",\"blob_sha\":\"c1555f7ceabfc0f2bafdfdea244dd26f36778895\",\"bytes\":207327,\"sha256\":\"53058b0d0cd1eea3c349fd10f63ca196be4182b4d296fde00a311ff2fdbdaa61\"},\"typed\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/typed-fixture-input.json\",\"blob_sha\":\"10ee49e574b7cc92ef8e76d5f9eace9e17f0c4fc\",\"bytes\":205251,\"sha256\":\"c33692fcc7b2616621e50ce6e44ae7e4cedf2169eb39cffe7ffc2ade4a7215da\"}},\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/core-collector-supervision-input.json\",\"blob_sha\":\"2109326baa5c60872a92e6f0eef2ac5662c4abc5\",\"bytes\":2908,\"sha256\":\"6be1a6679024a24bd0f28a3fd427f481ea2f4d91ee1ba781beaafa3496195e37\"},\"supervisor\":{\"path\":\"continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py\",\"blob_sha\":\"68fdaa77e091c9357d97de5adb90718eeee4fd92\",\"bytes\":31530,\"sha256\":\"2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d\"},\"candidate_source\":{\"blob_sha\":\"71227ddd093529ef2ff642cb6550646218dc04dc\",\"bytes\":13396449,\"sha256\":\"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897\"},\"candidate_component\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json\",\"blob_sha\":\"0b16e21ffcbddcf08bb391baf3e460676bf3abdd\",\"bytes\":476708,\"sha256\":\"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844\"},\"union_source_inputs\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/source-admission-input.json\",\"blob_sha\":\"72d666e9699e8789eaca0ee8ec68544d585800c7\",\"bytes\":4511,\"sha256\":\"a3a4b363abbbc7ca3a77c1348c8a3c02e431ad206f0d8b9a2c6fed0376d85f7f\"},\"runtime\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/candidate-tensors.py\",\"blob_sha\":\"53430c7f46ba70c5a82cd9f73205a8aae780e6a5\",\"bytes\":125163,\"sha256\":\"b39614609b1094cceeca147772e140bae8cf2e58f32a8d892d5eae30762c4796\"},\"runtime_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/runtime-loading-component.json\",\"blob_sha\":\"7e22c1cfc48875fca3b5c20b317cdab87bcf8ad6\",\"bytes\":335664,\"sha256\":\"a625e784905a1deb1db0645a88242b2d9c74cbac23647f61f4f1bc64b73dbd41\"},\"owner_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\",\"bytes\":49592,\"sha256\":\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"complete_unit_inputs\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},\"terminal_provenance\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"b03668cbeb6cb5cb675ffe26a10b4b533e79ff17\",\"bytes\":9817,\"sha256\":\"52a31956beac5942903a4171bc325e980585d63719ab8a3043613e8268092c7c\"}}")

def verify_owner_successor_provenance(base, terminal, proof, profile):
    expected = {"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta","blob_sha":"00ea4f1eae4724c56de25c64774f6ed63fc43bb0","bytes":49592,"sha256":"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f"},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"737e48f1449c8499f2ccc926f09e4f25c0234c32","bytes":62485,"sha256":"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"746b217187595d54a2db4aa83a940e3bdd0d7f5b","bytes":153001,"sha256":"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8"}}
    profiles = {"public4019-float32-metadata-owner-candidate-v1":"heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1","float32-metadata-owner-original-core-suites-v1":"heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1"}
    base.need(type(profile) is str and profile in profiles,
              "one explicitly fixed current Owner successor profile")
    base.need(type(terminal) is dict and type(proof) is dict,
              "complete terminal and independently admitted build proof")
    base.need(terminal.get("owner_successor_profile") == profile
              and proof.get("schema") == profiles[profile]
              and proof.get("status") == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
              and terminal.get("original_Owner_source_unchanged") is False
              and proof.get("original_Owner_source_unchanged") is False
              and proof.get("exact_owner_successor_verified") is True
              and proof.get("all63_predecessor_non_owner_units_unchanged") is True
              and terminal.get("complete_original_build_readback") == proof,
              "exact current profile and full terminal/build Owner provenance join")
    for field, terminal_field in (("owner_source", "owner_successor_source"),
                                  ("owner_component", "owner_successor_component"),
                                  ("complete_unit_inputs", "owner_successor_complete_units")):
        base.need(proof.get(field) == terminal.get(terminal_field) == expected[field],
                  "full path/blob/bytes/SHA Owner successor provenance " + field)
    return True

def need(value,message):
    if not value:
        raise ValueError("complete union native join: "+message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def physical(info):
    return tuple(getattr(info,k) for k in
        ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"))

def whole(path,pin=None):
    path=Path(path).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"canonical whole input")
    before=path.stat()
    raw=path.read_bytes()
    need(physical(before)==physical(path.stat()) and len(raw)==before.st_size,"complete stable EOF")
    observed=identity(raw)
    if pin is not None:
        need(all(observed[k]==pin[k] for k in ("bytes","sha256")),"whole pinned identity")
        if "blob_sha" in pin:
            need(observed["blob_sha"]==pin["blob_sha"],"whole Git blob identity")
    return raw,dict(path=str(path),identity=observed)

def main():
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated actual CPython3.12")
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--scope",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    root,scope=a.repository.absolute(),a.scope.absolute()
    need(root.resolve(strict=True)==root and scope.resolve(strict=True)==scope,"canonical current scope")
    output=a.output.absolute()
    need(output.resolve()==output and not output.exists(),"fresh complete joint receipt")
    result=dict(schema="heptatorch.f64-mean-avx2-order-union.actual-native-joint-qualification.v1",
        status="ENTERED",suites={},actual_CPython=True,actual_compiler=False,actual_native=False,
        actual_Torch=False,production_admission_granted=False,full_PyTorch_qualification=False)
    try:
        raw,build_fact=whole(scope/"native/build/result.json")
        build=json.loads(raw)
        whole(root/FIXED["build_fixture"]["path"],FIXED["build_fixture"])
        need(build["schema"]=="heptatorch.float32-metadata-owner-preservation.actual-build.v1"
             and build["status"]=="PASS_FLOAT32_METADATA_OWNER_SUCCESSOR_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
             and build["original_production_owners_unchanged"] is False
             and build["exact_owner_successor_verified"] is True
             and build["owner_component"]==FIXED["owner_component"]
             and build["source_qualification"]["complete_unit_inputs"]==FIXED["complete_unit_inputs"]
             and build["all63_predecessor_non_owner_units_unchanged"] is True
             and build["fixture_input"]=={k:FIXED["build_fixture"][k] for k in ("bytes","sha256")}
             and build["candidate_source"]==FIXED["candidate_source"]
             and build["source_qualification"]["union_component"]==FIXED["candidate_component"]
             and build["source_qualification"]["union_source_inputs"]==FIXED["union_source_inputs"]
             and build["historical_native_qualification_transferred"] is False
             and build["native_application_executed"] is False and build["error"] is None
             and build["actual_cold_processes"]==130 and len(build["cold"])==2
             and len(build["private_probe_preparation_processes"])==2,"complete fresh union build")
        need(build["cold"][0]["image"]==build["cold"][1]["image"]==build["image"],"equal independent images")
        for side,audit in zip(("a","b"),build["cold"]):
            need(len(audit["complete_objects"])==64,"all64 fresh cold objects")
            whole(scope/"native/build/cold"/side/"heptatorch",build["image"])
        outer_I=json.loads(whole(root/FIXED["outer_input"]["path"],FIXED["outer_input"])[0])
        wrapper_raw,unused=whole(root/FIXED["supervisor"]["path"],FIXED["supervisor"])
        wrapper=types.ModuleType("union_join_original_outer")
        wrapper.__file__=str(root/FIXED["supervisor"]["path"])
        exec(compile(wrapper_raw,wrapper.__file__,"exec",dont_inherit=True,optimize=0),wrapper.__dict__)
        need(outer_I["wrapper"]==FIXED["supervisor"]
             and outer_I["limits"]==dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60),
             "exact actual13-tested complete outer supervisor")
        totals=[0,0,0,0,0]
        for suite in ("mean","typed"):
            fixture=FIXED["suites"][suite]
            I=json.loads(whole(root/fixture["path"],fixture)[0])
            need(I["suite_key"]==suite and I["build_fixture"]==FIXED["build_fixture"]
                 and I["candidate_component"]==FIXED["candidate_component"]
                 and I["programs"]["runtime_candidate"]==FIXED["runtime"]
                 and I["runtime_loading_component"]==FIXED["runtime_component"],"same union component and Runtime")
            directory=scope/suite
            raw,collection_fact=whole(directory/"qualification/collection-report.json")
            report=json.loads(raw)
            status=("PASS_ISOLATED_F64_MEAN_AD_COMPLETE71X2_STRICT_COMPARISON"
                    if suite=="mean" else "PASS_ISOLATED_TYPED_PERMUTE_NOAD_NATIVE_AND_FIXED_TORCH_70X2")
            count,controls,owners=(142,28,2) if suite=="mean" else (140,30,32)
            need(report["status"]==status and report["fixture"]==fixture
                 and report["candidate"]==FIXED["runtime"] and report["component"]==FIXED["runtime_component"]
                 and len(report["complete_comparisons"])==count
                 and all(row["equal"] is True for row in report["complete_comparisons"])
                 and len(report["complete_processes"])==3
                 and report["actual_Torch_reference_processes"]==1
                 and report["actual_native_Runtime_processes"]==2
                 and report["complete_original_empty_Owner_proofs"]==owners
                 and report["complete_retention_errors"]==[] and report["primary_present"] is False
                 and report["old_image_qualification_transferred"] is False
                 and report["full_PyTorch_qualification"] is False,"both complete original suites passed")
            need((report["actual_native_only_controls"] if suite=="mean"
                  else report["native_only_controls_passed"])==controls,"all original native-only controls")
            profile=report["complete_candidate_copy"]["value"]["candidate_profile"]
            need(profile["fixture"]==fixture and profile["source"]==FIXED["candidate_source"]
                 and profile["native"]==build["image"] and profile["build"]==str(scope/"native")
                 and profile["complete_build_report"]=={k:build_fact["identity"][k] for k in ("bytes","sha256")},
                 "same actual common build physically bound in both package copies")
            raw,outer_fact=whole(directory/"collector-supervision/outer-receipt.json")
            outer=json.loads(raw)
            selected=next(row for row in outer_I["collectors"] if row["key"]=="union_"+suite)
            need(outer["status"]=="PASS_BOUNDED_ORIGINAL_COLLECTOR_EXECUTION"
                 and outer["exit_code"]==0 and outer["timed_out"] is False
                 and outer["complete_cleanup_errors"]==[]
                 and outer["fixed_limits"]==outer_I["limits"]
                 and outer["fixed_context"]["selected_collector"]==selected
                 and outer["complete_stream_sealing"]["status"]=="COMPLETE_ORIGINAL_RAW_STREAMS",
                 "each complete original collector and all descendants terminated within exact bounds")
            sealed=outer["complete_stream_sealing"]["complete_manifest"]
            raw,unused=whole(directory/"collector-supervision/complete-stream-seal.json",sealed["fact"]["identity"])
            need(json.loads(raw)==sealed["value"],"whole original complete stream seal")
            streams={}
            for name,row in sealed["value"]["complete_streams"].items():
                path=directory/"collector-supervision"/("collector."+name)
                need(row["path"]==str(path),"exact sealed stream path")
                streams[name]=wrapper.stream_fact(path,row["physical"])
                need(streams[name]==row,"whole original raw stream independently re-read to EOF")
            need(set(streams)=={"stdout","stderr"},"both whole original raw streams")
            admissions=[]
            terminals=[]
            for side in ("a","b"):
                raw,fact=whole(directory/"qualification/children"/("native-"+side)/"original-runtime/admission.json")
                ad=json.loads(raw)["complete_original_build_readback"]
                need(ad["schema"]=="heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1"
                     and ad["status"]=="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
                     and ad["suite_key"]==suite and ad["fixture"]==fixture and ad["cold_side"]==side
                     and ad["build_fixture"]==FIXED["build_fixture"]
                     and ad["union_component"]==FIXED["candidate_component"]
                     and ad["union_source_inputs"]==FIXED["union_source_inputs"]
                     and ad["source"]=={k:FIXED["candidate_source"][k] for k in ("bytes","sha256")}
                     and ad["native"]==build["image"]
                     and ad["actual_ELF_relocation_rows_per_cold"]==31889
                     and ad["all_source_call_sites"]==45478
                     and ad["old_image_qualification_transferred"] is False,
                     "every actual Runtime independently readmitted the numerical successor and all four whole parents")
                terminal_raw,terminal_fact=whole(directory/"qualification/children"/("native-"+side)/"original-runtime/runtime.json")
                terminal=json.loads(terminal_raw)
                verify_owner_successor_provenance(types.SimpleNamespace(need=need),terminal,ad,
                    "float32-metadata-owner-original-core-suites-v1")
                need(terminal["closed"] is True and terminal["native_exit_code"]==0
                     and terminal["status"]=="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
                     and terminal["source"]==ad["source"] and terminal["native"]==ad["native"],
                     "same complete closed terminal joins the exact successful core admission")
                terminals.append(terminal_fact)
                admissions.append(fact)
            result["suites"][suite]=dict(fixture=fixture,complete_collection=collection_fact,
                complete_outer=outer_fact,complete_streams=streams,complete_runtime_admissions=admissions,
                complete_current_closed_terminal_provenance=terminals,
                strict_comparisons=count,native_only_controls=controls,original_empty_Owner_proofs=owners,
                actual_native_Runtime_processes=2,actual_Torch_reference_processes=1)
            totals=[a+b for a,b in zip(totals,(count,controls,owners,2,1))]
        need(totals==[282,58,34,4,2],"both original suites without dropped colds or controls")
        result.update(status="PASS_ACTUAL_UNION_BOTH_ORIGINAL_SUITES_ONLY",complete_build=build_fact,
            source=FIXED["candidate_source"],image=build["image"],actual_compiler=True,
            actual_native=True,actual_Torch=True,cold_builds=2,complete_units_per_cold=64,
            compiler_and_session_linker_processes=130,original_owner_preparation_processes=2,
            strict_comparisons=totals[0],native_only_controls=totals[1],original_empty_Owner_proofs=totals[2],
            actual_native_Runtime_processes=totals[3],actual_Torch_reference_processes=totals[4],
            all_original_numerical_predicates_retained=True,full_PyTorch_qualification=False)
    except BaseException as error:
        result["status"]="FAIL_COMPLETE_UNION_NATIVE_JOIN"
        result["complete_failure"]=dict(type=type(error).__name__,message=str(error),
            traceback="".join(traceback.format_exception(error)))
        raise
    finally:
        raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
        need(len(raw)<=524288,"bounded whole joint receipt")
        with output.open("xb") as target:
            need(target.write(raw)==len(raw),"complete joint receipt")
        need(output.read_bytes()==raw,"complete joint receipt readback")
        print(json.dumps(dict(status=result["status"],production_admission_granted=False,
            full_PyTorch_qualification=False),sort_keys=True),flush=True)

if __name__=="__main__":
    main()
