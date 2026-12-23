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


def verify_active(root,I):
    result=verify(root,I)
    expected=json.loads(r'''{"same_job_source_replay":{"path":"continuation/actual_collector_terminal_recovery_v1/current-integer161-collector-source/158fff26ee038f62a2103ed739d4fb54b4443eae/decoded-source-replay.json","blob_sha":"645f648735797c3890705e57ffe70808bb1bb374","bytes":65624,"sha256":"6ce27edb554ab9fded9242313b1a434ba002915afeea4d41c7511aaf60d6dd3d"},"same_job_canonical_report":{"path":"continuation/actual_collector_terminal_recovery_v1/current-integer161-collector-source/158fff26ee038f62a2103ed739d4fb54b4443eae/decoded-canonical.json","blob_sha":"0555917c7129fb0b5cf71459bf99db4a6faf0938","bytes":382069,"sha256":"c9500079d4c670399e0ae8c6cc65668cde17aee26f17918ea7b8a6f730bd29c3"},"root_finding":{"path":"continuation/actual_collector_terminal_recovery_v1/current-integer161-collector-source/158fff26ee038f62a2103ed739d4fb54b4443eae/root-actual-source-findings.json","blob_sha":"a380b48a451c65df55b9ed4820ef34fad4e8f316","bytes":9989,"sha256":"6e3c2e0800df03cdd5316e98c479724d97281bef6905b0142b38939b1f44a498"},"root_index_only_files":{"path":"continuation/actual_collector_terminal_recovery_v1/current-integer161-collector-source/158fff26ee038f62a2103ed739d4fb54b4443eae/index-only-original-files.json","blob_sha":"b5689bb9a54094f75bb220f44092cb5cb695f3eb","bytes":2141,"sha256":"ffc1301e2f6cee4f3332485b42594665968caf91efabcd2c6489d02869b90409"},"root_capture_metadata":{"path":"continuation/actual_collector_terminal_recovery_v1/current-integer161-collector-source/158fff26ee038f62a2103ed739d4fb54b4443eae/capture.json","blob_sha":"d55b15d15d00340f0eca296267007d7fbe8ec853","bytes":5792,"sha256":"f8f29aa2fd51285fddc0a8cc64d764b24dba58fd1d0b6291d5294059742d5c30"}}''')
    expected_visibility=json.loads(r'''{"complete_collector_SOURCE_report_body_read_by_root":false,"complete_collector_SOURCE_report_git_blob_fetched":false,"complete_collector_SOURCE_report_identity":{"blob_sha":"a871d336d2c40bf26ff5c3eaef478065cfc3a165","bytes":3339675,"sha256":"31efd7bd8eca0b2d33bdab348c6675d4de2b73ec31993245f3ad91dd4469befd"},"complete_collector_SOURCE_report_readback_passed_in_original_workflow":true,"fixed_record_scope":"Whole summary, full source replay, both full canonical SOURCE records and exact root visibility/capture metadata only.","original_index_only_files":[{"role":"current161","identity":{"blob_sha":"a871d336d2c40bf26ff5c3eaef478065cfc3a165","bytes":3339675,"sha256":"31efd7bd8eca0b2d33bdab348c6675d4de2b73ec31993245f3ad91dd4469befd"}},{"role":"current161-stdout","identity":{"blob_sha":"d7682a9de393525ee97938f67db150bc974346fd","bytes":5838337,"sha256":"837199aba40882200a369deada09435f54d33a5fdf1de3b49b90fd8f589af68a"}}],"fresh_both_SOURCE_gates_before_any_HIA_required":true,"historical_322_comparisons_transferred":false}''')
    expected_replay=json.loads(r'''{"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/fixture-input.json","blob_sha":"397002a2fda04d239708a772c8bb076623984316","bytes":193248,"sha256":"ba1e51e527871cb97c3688424b4b643c252b3996c5f26b1f16c09de69074edea"},"driver_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/derivation-driver.json","blob_sha":"40f5c2befa585e278f859877b86bb0520fd8980e","bytes":55218,"sha256":"a629dbc109e8fa0eabd356dd1aee2a37b9e65ac51207bd18b44066a52f9ace41"},"fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/derivation-fixture.json","blob_sha":"bd3a5015650bb92549fbe2842245ee9d4a8fbd69","bytes":217618,"sha256":"c1462fc3c387663ac1b736cbdca564643e3e9d334b03c895ab1088d08e8c2bc6"},"canonical_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/fixture-input.json","blob_sha":"986ac83095f87df0871c50be78fab6fa40981f7a","bytes":216488,"sha256":"5389d7b008b2aec577a2025d0edacff501ec304f8d6a78f0c90ae1e88b31f3c6"}}''')
    need(I["complete_additional_actual_source_evidence"]==expected
         and I["explicit_body_visibility"]==expected_visibility,
         "whole additional successful SOURCE records and explicit index-only visibility")
    observed={key:json.loads(whole(root,pin)) for key,pin in expected.items()}
    summary=json.loads(whole(root,I["reports"]["current161"]))
    canonical=json.loads(whole(root,I["reports"]["canonical"]))
    replay,current,finding,index,capture=(observed[key] for key in
        ("same_job_source_replay","same_job_canonical_report","root_finding","root_index_only_files","root_capture_metadata"))
    wanted=lambda pin:{k:pin[k] for k in ("blob_sha","bytes","sha256")}
    small=lambda pin:{k:pin[k] for k in ("bytes","sha256")}
    need(replay["schema"]=="heptatorch.public4019-integer-axis.current161.source-replay.v1"
         and replay["status"]=="PASS_ACTUAL_COMPLETE_CURRENT161_SOURCE_REPLAY_AND_COMPILE"
         and replay["fixed"]==expected_replay and replay["actual_CPython"] is True
         and replay["all534_complete_inputs_read"] is True
         and len(replay["complete_compiled_inputs"])==210
         and len(replay["complete_unchanged_original_definitions"])==17
         and replay["whole_driver_literal_forward_inverse"] is True
         and replay["whole_fixture_literal_forward_inverse"] is True
         and replay["original322_comparison_loop_identity"]==json.loads(r'''{"blob_sha":"6bb706f43b8d281ecaa7286101a89794e4097acb","bytes":696,"sha256":"b9f0293f30b83d48acb37af19dc6686d3bea8dcf982100062cecc6b8b648815e"}''')
         and all(replay[k] is False for k in ("actual_HIA_compiler","actual_Torch","actual_native",
                 "native_objects_constructed","historical_322_comparisons_transferred")),
         "whole actual original161 source replay, unchanged comparator and complete Python compilation")
    need(summary["complete_source_replay"]["identity"]==small(expected["same_job_source_replay"])
         and summary["complete_canonical_identity"]==wanted(expected["same_job_canonical_report"])
         and summary["complete_canonical_report"]["identity"]==small(expected["same_job_canonical_report"]),
         "the full summary binds the entire same-job source replay and canonical report bytes")
    for field in ("schema","status","actual_CPython","complete_fixture_identity","complete_source_inputs",
                  "complete_unique_input_paths","all_programs_fully_compiled","source_rejection_control_count",
                  "actual_class_source_checks","scalar_behavior_source_controls","original_full_package_import_controls",
                  "actual_native","actual_Torch","actual_HIA_compiler","numerical_qualification_claimed","primary_present"):
        need(current[field]==canonical[field],"both exact full canonical SOURCE records agree: "+field)
    need(len(current["complete_compiled_inputs"])==201
         and len(current["complete_negative_controls"])==10
         and all(row["status"]=="REJECTED" for row in current["complete_negative_controls"])
         and current["complete_cleanup_errors"]==current["complete_retention_errors"]==[]
         and current["complete_integer_axis_SOURCE45_ancestor"]["source_groups"]==45
         and current["integer_axis_ancestor_qualification_scope"]["historical_322_comparisons_transferred"] is False,
         "the whole fresh same-job canonical report preserves every package/source and retention boundary")
    run=I["source_runs"]["current161"]
    need(finding["run"]==capture["run"]==index["run"]==run["run_id"]
         and finding["job"]==capture["job"]==index["job"]==run["job_id"]
         and finding["head"]==capture["head"]==index["head"]==run["head_sha"]
         and capture["run_attempt"]==run["attempt"]
         and capture["workflow_path"]==FIXED["numeric_workflow"]["path"]
         and capture["original_run_conclusion"]==capture["original_job_conclusion"]=="success"
         and finding["original_run_conclusion"]==finding["original_job_conclusion"]=="success"
         and finding["summary"]==I["reports"]["current161"]
         and finding["source_replay"]==expected["same_job_source_replay"]
         and finding["canonical"]==expected["same_job_canonical_report"]
         and finding["index_file"]==expected["root_index_only_files"]
         and finding["capture"]==expected["root_capture_metadata"],
         "complete published capture metadata binds this one actual successful SOURCE run")
    need(finding["whole_decoded_files"]==8 and finding["index_only_files"]==2
         and finding["current161_full_report_body_read_by_root"] is False
         and finding["current161_full_report_identity"]==summary["complete_source_identity"]
         and finding["actual_workflow_complete_report_readback_passed"] is True
         and index["complete_bodies_read_by_root"] is False
         and index["qualification_granted_from_indexes"] is False
         and len(index["indexes"])==2
         and [dict(role=row["role"],identity=row["fact"]["identity"]) for row in index["indexes"]]
             ==expected_visibility["original_index_only_files"]
         and all(row["complete_file_read"] is True and row["complete_local_file_retained"] is True
                 and row["partial_payload_emitted"] is False for row in index["indexes"]),
         "index-only reports remain explicitly unread by root; qualification is not inferred from their identities")
    result.update(full_reports_read=4,complete_additional_actual_source_evidence=expected,
                  complete_body_visibility=expected_visibility,
                  complete_supporting_capture_metadata_files_read=3,
                  whole_summary_source_replay_and_both_canonical_records_read=True,
                  fresh_both_SOURCE_gates_before_any_HIA_required=True)
    return result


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
        report["complete_actual_SOURCE"]=verify_active(root,json.loads(raw))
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
