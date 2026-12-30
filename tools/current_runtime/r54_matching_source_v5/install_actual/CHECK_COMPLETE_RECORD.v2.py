"""Verify the complete actual installation record against the frozen v5 request.
No H or model process is started. Original JSON integer lexemes are parsed by Python.
"""
import ast
import hashlib
import json
from pathlib import Path

BASE = Path("/tmp/heptatorch-d5c0a953b5f8-source-v5")
def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def read(p, expected=None):
    b=Path(p).read_bytes()
    if expected is not None:
        assert pin(b)==expected, str(p)
    return b
def main():
    rb=read(BASE/"actual-install-v5/REPORT.json",dict(bytes=1297537,sha256="458aa17855c4b90e9e823e86dea8d14171c08cb714ba19f020c0e3692e4c2f93"))
    qb=read(BASE/"installer-v2/SOURCE_INSTALL_REQUEST.json",dict(bytes=418175,sha256="952dccab6628f46d0f7b5d5cb7cc14bc4e281ce713ac00d95558ed35a7205366"))
    pb=read(BASE/"installer-v2/LOCAL_COMPLETE_BINDINGS_AND_INVERSES.json",dict(bytes=15302,sha256="50a4c9f91ecc5135691e2761d067115938c0d27e51ac93041bcc6b4b049a0838"))
    R,Q,P=(json.loads(b)for b in(rb,qb,pb))
    assert R["status"]=="PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY"
    assert R["whole_input_rows"]==Q["fixed_inputs"] and len(Q["fixed_inputs"])==605
    assert sum(x["bytes"]for x in Q["fixed_inputs"])==Q["fixed_input_bytes"]==92140702
    expected=Q["bundle_parts"]+Q["fixed_inputs"]
    assert R["predecode_bundle_input_rows"]==Q["bundle_parts"] and len(Q["bundle_parts"])==8
    assert R["ordered_whole_input_reads"]==expected and R["whole_reads"]==len(expected)==613
    runtime=R["runtime_input_readback"]
    assert len(runtime)==1218
    assert [r["input"]for r in runtime]==expected+Q["fixed_inputs"]
    versions={}
    for r in runtime:
        assert set(r)=={"input","result","version"}
        row=r["input"];v=r["version"]
        assert r["result"]=={k:row[k]for k in("bytes","sha256")}
        assert set(v)=={"st_ctime_ns","st_dev","st_ino","st_mtime_ns","st_size"}
        assert all(type(z)is int for z in v.values()) and v["st_size"]==row["bytes"]
        if row["path"] in versions: assert versions[row["path"]]==v
        else: versions[row["path"]]=v
    assert len(versions)==605
    assert set(R["output_rows"])==set(Q["output_pins"]) and len(R["output_rows"])==27
    for name,row in R["output_rows"].items():
        assert row==dict(path=Q["stage"]+"/"+name,**Q["output_pins"][name])
        assert pin(read(BASE/"source/stage"/name))==Q["output_pins"][name]
    actual_ast=[]
    for name in sorted(R["output_rows"]):
        if name.endswith(".py"):
            ast.parse(read(BASE/"source/stage"/name),filename=name)
            actual_ast.append(name)
    assert actual_ast==R["AST"]==P["AST"] and len(actual_ast)==16
    inverse_expected=[dict(x)for x in P["whole_inverse_checks"]]
    assert [x["name"]for x in inverse_expected[:3]]==["WHOLE_INTEGRATION_INVERSE.json","WHOLE_TASK_INVERSE.json","WHOLE_MODEL_INVERSE.json"]
    for x in inverse_expected[:3]:x["name"]="Query/"+x["name"]
    assert R["whole_inverse_checks"]==inverse_expected and len(inverse_expected)==21
    assert R["materialization_resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)
    assert R["SOURCE_resource"]==Q["SOURCE_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
    assert R["outer_resource"]==Q["outer_resource"]==dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19)
    assert all(R[k]is True for k in("all_inverse_checks_before_creation","all_outputs_whole_readback","stage_atomic_publish_completed"))
    assert all(R[k]is False for k in("SOURCE_executed","model_executed","native_executed"))
    assert all(R[k]is None for k in("cold_qualification","original32_qualification","full3043_qualification","full_SOURCE_admission"))
    assert R["revision_binding"]["all_current_runner_IO_Core_Support_manifest_bindings"]is True
    assert R["revision_binding"]["all_original_shared_functions_unchanged"]is True
    assert R["revision_binding"]["only_exact_digest_changed"]is True
    for key in ("prior_failure","latest_failure","core_failure","revision_failure"):
        assert R[key]["previous_failure_preserved"]is True
        assert R[key]["original_raw_MCP_text_read_verbatim"]is True
        assert R[key]["unsafe_integer_parsed_losslessly"]is True
        assert R[key]["full_SOURCE_admission"]is None
    for name in ("actual_preload","previous_preload","previous_v4_preload"):
        assert R[name]["actual_atomic_publication"]is True and R[name]["qualification_transferred"]is False
    out=dict(schema="r54.matching-source-v5.actual-install-readback-review.v1",
        status="PASS_COMPLETE_ACTUAL_INSTALLATION_RECORD_AND_FROZEN_OUTPUT_BINDINGS",
        report=pin(rb),request=pin(qb),prepared_inverse_and_AST_record=pin(pb),
        actual_input_reads=1218,pure_ordered_reads=613,predecode_reads=8,
        distinct_fixed_inputs=605,fixed_input_bytes=92140702,all_five_POSIX_version_fields_equal=True,
        integer_precision="Python exact integers; original report bytes unchanged",
        complete_output_rows=27,whole_local_output_bytes_equal=True,AST=actual_ast,
        whole_inverse_checks=R["whole_inverse_checks"],materialization_resource=R["materialization_resource"],
        SOURCE_resource=R["SOURCE_resource"],outer_resource=R["outer_resource"],
        actual_materialization_observed_in_REPORT=True,
        remote27_outputs_independently_reread_by_this_review=False,
        SOURCE_or_native_execution_performed_by_this_review=False,
        original_failures_retained=True,qualification_transferred=False)
    data=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode()
    p=BASE/"actual-install-v5/COMPLETE_RECORD_REVIEW.json"
    if p.exists():assert p.read_bytes()==data
    else:p.write_bytes(data)
    print(json.dumps(dict(path=str(p),**pin(data),status=out["status"]),sort_keys=True))
if __name__=="__main__":main()
