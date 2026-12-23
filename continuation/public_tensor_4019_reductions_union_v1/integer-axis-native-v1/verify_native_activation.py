#!/usr/bin/env python3
"""Require both exact complete actual SOURCE records before any fresh native gate."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback

FIXED=json.loads(r'''{"canonical_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/fixture-input.json","blob_sha":"986ac83095f87df0871c50be78fab6fa40981f7a","bytes":216488,"sha256":"5389d7b008b2aec577a2025d0edacff501ec304f8d6a78f0c90ae1e88b31f3c6"},"canonical_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/source_controls.py","blob_sha":"b38f45d3c44345526e35fbbbcb02316ec5cbdc8d","bytes":30925,"sha256":"99737f59fd09e991e695e0a8cd03711ae3f236a02ca147968ac08ff4cc650d21"},"canonical_workflow":{"path":".github/workflows/hia-public4019-integer-axis-composition-source.yml","blob_sha":"5c46564a2134df9ffa2b1423b5eb4d8ba7600d71","bytes":120006,"sha256":"ed3daf32db78c6773755957191a0eb8e5a58daa9cce656bc0235cfb854418a7d"},"numeric_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/fixture-input.json","blob_sha":"397002a2fda04d239708a772c8bb076623984316","bytes":193248,"sha256":"ba1e51e527871cb97c3688424b4b643c252b3996c5f26b1f16c09de69074edea"},"numeric_driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/run_current161.py","blob_sha":"ffd096d00a3fe183137d28a50a6e3b2d7ed06739","bytes":110814,"sha256":"b89e7608ea0e8e016722776a72fb33bde0515e1703e5ae570a38b058930b423a"},"numeric_workflow":{"path":".github/workflows/hia-public4019-integer161-collector-source.yml","blob_sha":"450b7fdae5a0bacd04e2f92690d8493bfb998aa2","bytes":136402,"sha256":"fef34306ef4346e0332c5001c613d41aff9a954caf4786d426079ee478c978b0"},"versioned_control_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/versioned-control-component.json","blob_sha":"cca9f6b4cc0c92482c1dd2ea57c770ccf88838a9","bytes":38468,"sha256":"f51dbc371e2e097ad73dc62b5123e245e5be179fa31c8ecfbf0193892321a582"},"runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/candidate-tensors.py","blob_sha":"82a272efa88d220f02aaa78b3fd11af7e495045a","bytes":148911,"sha256":"98d66e0fe8f13aa9be46ce7fbe55ff0e860d6c616c12cbf46fb597bd63d4759c"},"common_build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/fixture-input.json","blob_sha":"d54737006eef1475f8eb9ae21c19581d671411fc","bytes":129968,"sha256":"320c6a21cb96bd5225ff559684d7cc331adcf741e3ae82d6d637853792765d5c"}}''')
FIELDS=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
MAX_BYTES=8*(1<<20)

def need(ok,message):
    if not ok:
        raise ValueError("current161 native activation: "+message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def whole(root,pin):
    need(set(pin)=={"path","blob_sha","bytes","sha256"} and type(pin["bytes"]) is int
         and 0<pin["bytes"]<=MAX_BYTES,"one bounded complete physical source pin")
    part=Path(pin["path"])
    need(not part.is_absolute() and ".." not in part.parts and part.as_posix()==pin["path"],
         "canonical fixed relative source")
    path=root/part
    need(path.resolve(strict=True)==path and not path.is_symlink(),"whole canonical fixed source")
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_size==pin["bytes"],"bounded actual physical file size")
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        need(all(getattr(before,k)==getattr(opened,k) for k in FIELDS),"same opened fixed file")
        raw=stream.read(pin["bytes"]+1)
        need(len(raw)==pin["bytes"] and stream.read(1)==b"","complete bounded EOF")
        after=os.fstat(stream.fileno())
    final=path.lstat()
    need(all(getattr(before,k)==getattr(after,k)==getattr(final,k) for k in FIELDS)
         and identity(raw)=={k:pin[k] for k in ("blob_sha","bytes","sha256")},"whole physical and byte identity")
    return raw


def verify(root,I):
    need(I["schema"]=="heptatorch.public4019-integer-axis.current161.native-activation.v1"
         and I["status"]=="ACTIVE_WITH_BOTH_COMPLETE_ACTUAL_CPYTHON_SOURCE_REPORTS"
         and I["fixed"]==FIXED and set(I["reports"])==set(I["source_runs"])=={"canonical","current161"},
         "HELD until both new complete actual SOURCE reports are explicitly bound")
    need(all(I[key] is False for key in ("historical_322_comparisons_transferred","actual_native",
              "actual_Torch","full_PyTorch_qualification")),"SOURCE activation grants no native qualification")
    for pin in FIXED.values():
        whole(root,pin)
    reports={}
    for role in ("canonical","current161"):
        need(type(I["reports"][role]) is dict and type(I["source_runs"][role]) is dict,
             "actual complete source report and current run identity: "+role)
        metadata=I["source_runs"][role]
        need(set(metadata)=={"run_id","job_id","attempt","head_sha","workflow","status","conclusion"}
             and all(type(metadata[k]) is int and metadata[k]>0 for k in ("run_id","job_id","attempt"))
             and re.fullmatch(r"[0-9a-f]{40}",metadata["head_sha"]) is not None
             and metadata["workflow"]==FIXED["canonical_workflow" if role=="canonical" else "numeric_workflow"]
             and metadata["status"]=="completed" and metadata["conclusion"]=="success",
             "one complete successful declared run for this exact source program and workflow")
        raw=whole(root,I["reports"][role])
        reports[role]=json.loads(raw)
    C,S=reports["canonical"],reports["current161"]
    fixture=json.loads(whole(root,FIXED["canonical_fixture"]))
    expected={row["path"]:{k:row[k] for k in ("blob_sha","bytes","sha256")} for row in fixture["files"]}
    need(C["schema"]=="heptatorch.public4019-integer-axis.source-controls.v1"
         and C["status"]=="PASS_SOURCE_IMPORT_CONTROLS_ONLY" and C["actual_CPython"] is True
         and C["complete_fixture_identity"]=={k:FIXED["canonical_fixture"][k] for k in ("blob_sha","bytes","sha256")}
         and C["complete_source_inputs"]==expected and len(expected)==C["complete_unique_input_paths"]==516
         and len(C["complete_compiled_inputs"])==201 and C["all_programs_fully_compiled"] is True
         and C["source_rejection_control_count"]==len(C["complete_negative_controls"])==10
         and all(row["status"]=="REJECTED" for row in C["complete_negative_controls"])
         and C["actual_class_source_checks"]==44 and C["scalar_behavior_source_controls"]==75
         and C["original_full_package_import_controls"]==5
         and C["complete_integer_axis_SOURCE45_ancestor"]["source_groups"]==45
         and C["integer_axis_ancestor_qualification_scope"]["historical_322_comparisons_transferred"] is False
         and C["primary_present"] is False
         and C["complete_cleanup_errors"]==C["complete_retention_errors"]==[],
         "complete exact new canonical SOURCE success, without inherited numerical results")
    need(S["schema"]=="heptatorch.public4019-integer-axis.current161.actual-SOURCE-summary.v1"
         and S["status"]=="PASS_CURRENT4019_INTEGER161_COLLECTOR_SOURCE_ONLY"
         and S["actual_CPython"] is True
         and S["fixture"]==FIXED["numeric_fixture"] and S["canonical_fixture"]==FIXED["canonical_fixture"]
         and S["versioned_control_component"]==FIXED["versioned_control_component"]
         and S["runtime_candidate"]==FIXED["runtime"] and S["common_build_fixture"]==FIXED["common_build_fixture"]
         and S["current_programs_fully_compiled"]==210 and S["complete_current_inventory"]==534
         and S["canonical"]==dict(inputs=516,compiled=201,package_controls=5,class_checks=44,rejections=10,scalar_groups=75)
         and S["original_method_SOURCE"]==dict(sum=23,mean=49,integer=40,private_boundary=32,serialization=17,smoke_processes=1)
         and S["all161_original_paired_case_rows_preserved"] is True
         and S["all_original_comparators_preserved"] is True
         and S["native_global_F64_control_scope"]=="ONE_EXPLICIT_VERSION_PENDING_NATIVE_EXECUTION"
         and S["original_global_F64_refusal_claimed_passed"] is False
         and S["historical_322_comparisons_transferred"] is False
         and S["primary_present"] is False and S["retention_errors"]==[],
         "complete actual collector SOURCE summary after its original full physical readback")
    for key in ("actual_native","actual_Torch","actual_HIA_compiler","numerical_qualification_claimed"):
        need(C[key] is False and S[key] is False,"both records retain SOURCE-only scope: "+key)
    for key in ("complete_source_identity","complete_canonical_identity"):
        row=S[key]
        need(set(row)=={"blob_sha","bytes","sha256"} and type(row["bytes"]) is int and row["bytes"]>0
             and re.fullmatch(r"[0-9a-f]{40}",row["blob_sha"]) is not None
             and re.fullmatch(r"[0-9a-f]{64}",row["sha256"]) is not None,
             "complete current source report identities retained by the actual final SOURCE gate")
    return dict(canonical=I["reports"]["canonical"],current161=I["reports"]["current161"],
                complete_source_runs=I["source_runs"],full_reports_read=2,
                current_native_SOURCE_report_reexecuted_in_this_job_required=True)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,"isolated actual CPython3.12")
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root==Path.cwd().resolve(strict=True),"one current checkout")
    output=args.output.absolute()
    need(output.resolve()==output and not output.exists(),"fresh retained activation report")
    output.parent.mkdir(parents=True,exist_ok=True)
    report=dict(schema="heptatorch.public4019-integer-axis.current161.actual-activation-readback.v1",
        status="ENTERED",actual_CPython=True,actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
        historical_322_comparisons_transferred=False,full_PyTorch_qualification=False,primary_present=False)
    primary=None
    try:
        path=root/args.input
        size=path.lstat().st_size
        need(size<=MAX_BYTES and not path.is_symlink(),"bounded activation declaration")
        with path.open("rb") as stream:
            raw=stream.read(MAX_BYTES+1)
            need(len(raw)<=MAX_BYTES and stream.read(1)==b"","bounded declaration EOF")
        pin=dict(path=args.input,**identity(raw))
        need(pin["sha256"]==args.input_sha256 and whole(root,pin)==raw,"whole fixed activation declaration")
        report["activation_input"]=pin
        report["complete_actual_SOURCE"]=verify(root,json.loads(raw))
        report["status"]="PASS_BOTH_NEW_ACTUAL_SOURCE_REPORTS_BOUND_FRESH_NATIVE_STILL_REQUIRED"
    except BaseException as error:
        primary=error
        report.update(status="FAIL_OR_HELD_CURRENT161_NATIVE_ACTIVATION",primary_present=True,
                      complete_error=dict(type=type(error).__qualname__,message=str(error),
                                          traceback="".join(traceback.format_exception(error))))
    raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with output.open("xb") as stream:
        need(stream.write(raw)==len(raw),"complete activation receipt")
    need(output.read_bytes()==raw,"complete activation receipt readback")
    if primary is not None:
        raise primary


if __name__=="__main__":
    main()
