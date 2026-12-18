#!/usr/bin/env python3
"""Independently read the complete fixed original-input deployment report."""
import base64,hashlib,json,stat,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
 packed=base64.b64decode((HERE/"foundation-actual-v3-report.json.gz.b64").read_bytes(),validate=False)
 assert len(packed)==270376 and sha(packed)=="fa816b22f8411548c4fae47db191b0e188ece059f2dc32903fa7a6843feb9bcb"
 d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush()
 assert d.eof and not d.unused_data and not d.unconsumed_tail
 assert len(raw)==1778311 and sha(raw)=="88baa2a45375a8e89fef97bd120e17c9315a7d5a98ad61588c2a8c77c7c26719"
 report=json.loads(raw)
 manifest_raw=(HERE/"repository/tools/current_runtime/f64_factory3485_noalias_acceptance_deployment_v1/foundation-manifest.json").read_bytes()
 assert len(manifest_raw)==680860 and sha(manifest_raw)=="873fe0fe9bf60b8f471d314deacb9310a206e7945ec7f4e0706ca74379aafcd3"
 manifest=json.loads(manifest_raw)
 assert report["status"]=="PASS_FIXED_ORIGINAL_SOURCE_INPUT_DEPLOYMENT_ONLY"
 assert report["fixed_commit"]==manifest["commit"]=="0eed51343a919fdf15775ef25a3b4135dfda0519"
 assert report["complete_files"]==len(report["files"])==len(manifest["files"])==2130
 assert report["complete_bytes"]==sum(x["bytes"]for x in report["files"])==52242980
 expected=manifest["files"];actual={x["relative"]:x for x in report["files"]}
 assert len(actual)==2130 and set(actual)==set(expected)
 seen=set();strong=0
 for relative,pin in expected.items():
  row=actual[relative]
  assert row["path"]==report["repository"]+"/"+relative
  for key in ("bytes","git_blob_sha1","mode"):assert row[key]==pin[key],(relative,key)
  if "sha256" in pin:assert row["sha256"]==pin["sha256"];strong+=1
  s=row["physical"]
  assert all(type(s[k])is int for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
  assert stat.S_ISREG(s["st_mode"]) and stat.S_IMODE(s["st_mode"])==row["mode"]
  assert s["st_size"]==row["bytes"] and s["st_nlink"]==1
  identity=(s["st_dev"],s["st_ino"]);assert identity not in seen;seen.add(identity)
 assert strong==manifest["original_sha256_contracts"]==524
 assert report["original_contract_populations"]=={"original206":206,"original40-basis":34,"original221":221,"frozen-inputs.json":23,"frozen-observer-inputs.json":90,"unchanged-controller-reader":1}
 assert report["all_whole_bytes_modes_git_and_physical_postreads_passed"] is True
 assert report["local_materializer_tracking_index_verified"] is True
 assert report["git_calls"]==len(report["processes"])==72
 assert all(x["exit_code"]==0 and x["stdout_EOF"]is True and x["stderr_EOF"]is True and x["timed_out"]is False for x in report["processes"])
 assert len(report["bounded_object_requests"]["batches"])==60
 assert report["bounded_object_requests"]["automatic_retries"]==0
 assert all(report[k]is False for k in ("complete_repository_checkout_claimed","credential_values_read_or_printed","git_remote_ref_writes_requested","historical_qualification_credited","numerical_qualification_transferred","source_gates_executed","compiler_executed","native_executed","Torch_executed","original35_executed","F64_executed"))
 result=dict(schema="heptatorch.fixed-original-deployment.complete-report-readback.v1",status="PASS_COMPLETE_REPORT_READBACK_ONLY",raw_bytes=len(raw),raw_sha256=sha(raw),gzip_bytes=len(packed),gzip_sha256=sha(packed),complete_files=2130,complete_bytes=52242980,original_sha256_contracts=strong,exact_integer_physical_records=True,distinct_file_identities=len(seen),git_processes=72,gzip_CRC_and_complete_EOF=True,source_or_numerical_qualification_transferred=False)
 (HERE/"foundation-complete-report-readback-v3.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
