import base64,gzip,hashlib,json,zlib
from pathlib import Path
root=Path(__file__).resolve().parent
manifest=json.loads((root/"manifest.json").read_bytes())
documents={};proof=[]
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
for row in manifest["files"]:
 chunks=[]
 for off in range(0,row["gzip"]["bytes"],65536):
  encoded=(root/"chunks"/(row["name"]+"."+str(off)+".b64")).read_bytes().strip()
  chunks.append(base64.b64decode(encoded,validate=True))
 packed=b"".join(chunks)
 assert pin(packed)==row["gzip"]
 decoder=zlib.decompressobj(16+zlib.MAX_WBITS)
 raw=decoder.decompress(packed,row["raw"]["bytes"]+1)+decoder.flush()
 assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
 assert pin(raw)==row["raw"]
 documents[row["name"]]=json.loads(raw)
 (root/(row["name"]+".gz")).write_bytes(packed)
 proof.append(dict(name=row["name"],raw=pin(raw),gzip=pin(packed),full_gzip_EOF=True))
q,n,p,s=[documents[k] for k in ("qualification-complete.json","native-complete.json","pure-complete.json","source-stage-complete.json")]
assert q["status"]=="PASS_EXACT2448_TYPEDRELU776_UNARY15_SUCCESSOR_AND_COMPLETE_PHYSICAL_REPLAY"
assert n["status"]=="PASS" and n["failures"]==[] and n["cases"]==776
assert p["status"]=="PASS_COMPLETE_TYPEDRELU776_UNARY15_SUCCESSOR_RAW_REPLAY_ON_EXACT2448"
assert q["counts"]==p["original_qualifier_result"]
counts=q["counts"]
assert counts["cases"]==776 and counts["frames"]==22148 and counts["assertions"]==76380 and counts["bitwise_elements"]==559749
assert counts["actual_allocation_refusals"]==counts["identical_request_recoveries"]==4
assert counts["protocol_controls"]==90 and counts["unary_control_successors"]["explicit_numerical_successors"]==15
assert counts["unknown_suffix_controls"]==8 and counts["original_failure_reclassified"] is False
assert q["complete_build_before"]==q["complete_build_after"]
assert q["all_inputs_unchanged"] is True and q["private_before_after_equal"] is True
assert p["complete_files_read"]==10583 and p["complete_captured_Owner_archives"]==3175
assert p["complete_captured_Owner_logical_bytes"]==2256101360
assert len(n["results"])==776 and all(x["status"]=="PASS" for x in n["results"])
assert s["full_original_files_unchanged"] is True and s["predecessor_driver_bytes_unchanged"] is True
result=dict(schema="heptatorch.f64-2448.relu776.cloud-full-json-readback.v1",status="PASS_COMPLETE_RAW_JSON_SHA_AND_GZIP_EOF_READBACK",
 complete_files=proof,full_native_case_count=776,full_numerical_gate_status=q["status"],actual_Torch_and_native_in_source_reports=True,
 cloud_native_executed=False,cloud_Torch_executed=False,raw_Owner_archives_downloaded=False,original_failures_reclassified=False,
 mathematical_domain_beyond_fixed776_qualified=False,full_pytorch_rewrite_complete=False)
(root/"cloud-full-readback.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
