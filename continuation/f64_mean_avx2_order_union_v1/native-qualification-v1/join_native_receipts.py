#!/usr/bin/env python3
"""Join both original suites against the same complete fresh union cold builds."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

FIXED=json.loads(r'''{"build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/fixture-input.json","blob_sha":"cb5c886fa1777cdf312501aa805d5b3ba18d03b4","bytes":114796,"sha256":"d0b79dd4f493f5ccffbee1e7b84b15fb8deb3f005fc04981bd8b13c2e0b1d6b0"},"suites":{"mean":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/mean-fixture-input.json","blob_sha":"7ef93db109cca0fff8a1f5aa95a62ab89984cdc7","bytes":128188,"sha256":"02a66041fb95ca2f4f7af39899fa8993ab71d1c0bd745f97afa80ec3ce2edec6"},"typed":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/typed-fixture-input.json","blob_sha":"09b0e51bde0798b62ef13da641c1196de4c0f881","bytes":126097,"sha256":"84b4d5e3c27e5ab44f6b2325499cb01757f2d42e4bf7c43b1992d187870015c2"}},"outer_input":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/collector-supervision-input.json","blob_sha":"c3e5c8ad45e6df99b49a21eb55ca3960ad85fb44","bytes":2788,"sha256":"73a94fcf077bb3cc8a6cd46eb24867fa013f5ea506bb71a178a477f3afc526ee"},"supervisor":{"path":"continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py","blob_sha":"68fdaa77e091c9357d97de5adb90718eeee4fd92","bytes":31530,"sha256":"2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d"},"candidate_source":{"blob_sha":"71227ddd093529ef2ff642cb6550646218dc04dc","bytes":13396449,"sha256":"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897"},"candidate_component":{"path":"continuation/f64_mean_avx2_order_union_v1/complete-component.json","blob_sha":"9b27ef6457d1e30c0b701fb8028688a6c9f1c917","bytes":476648,"sha256":"882f665d179883b22104dbaba6bc3ace5a1fc3c707f4bd88a87f821085759ee0"},"union_source_inputs":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/source-input.json","blob_sha":"0d40370696778600a8792d6c1c7d19d5185fca64","bytes":7221,"sha256":"6b5682e7a4415b565254b49b795786128c0f90cc47480743617f7421cad38649"},"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"6e065b089fb5f65f868ed52e2e6e02adc8ce27e3","bytes":122999,"sha256":"1781d9f002f592729a583d4e8cadcc2124923bb21b87a1b0124e8bde97c0ab69"},"runtime_component":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/runtime-loading-component.json","blob_sha":"a3300fdd54211829da848bb5515cd93511528ded","bytes":277067,"sha256":"bc9d0c2a5a32705d330977676bee74becc3e073ed372baa33558567f6fff8a08"}}''')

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
        need(build["schema"]=="heptatorch.f64-mean-avx2-order-union.actual-build.v1"
             and build["status"]=="PASS_TYPED_PERMUTE_F64_MEAN_AD_UNION_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"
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
            for side in ("a","b"):
                raw,fact=whole(directory/"qualification/children"/("native-"+side)/"original-runtime/admission.json")
                ad=json.loads(raw)["complete_original_build_readback"]
                need(ad["schema"]=="heptatorch.f64-mean-avx2-order-union.complete-candidate-native-admission.v1"
                     and ad["status"]=="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
                     and ad["suite_key"]==suite and ad["fixture"]==fixture and ad["cold_side"]==side
                     and ad["build_fixture"]==FIXED["build_fixture"]
                     and ad["union_component"]==FIXED["candidate_component"]
                     and ad["union_source_inputs"]==FIXED["union_source_inputs"]
                     and ad["source"]=={k:FIXED["candidate_source"][k] for k in ("bytes","sha256")}
                     and ad["native"]==build["image"]
                     and ad["actual_ELF_relocation_rows_per_cold"]==31867
                     and ad["all_source_call_sites"]==45456
                     and ad["old_image_qualification_transferred"] is False,
                     "every actual Runtime independently readmitted the numerical successor and all four whole parents")
                admissions.append(fact)
            result["suites"][suite]=dict(fixture=fixture,complete_collection=collection_fact,
                complete_outer=outer_fact,complete_streams=streams,complete_runtime_admissions=admissions,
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
