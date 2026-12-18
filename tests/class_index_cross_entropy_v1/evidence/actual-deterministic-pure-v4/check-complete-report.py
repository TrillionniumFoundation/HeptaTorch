import base64,hashlib,json,zlib
from pathlib import Path
root=Path("/tmp/heptatorch-class-index-ce-v3");raw64=(root/"pure-v4-complete-report.json.gz.base64").read_text().strip()
packed=base64.b64decode(raw64,validate=True)
assert len(packed)==660698 and hashlib.sha256(packed).hexdigest()=="29c3ca74e33da0b72a2730ae515682aacef3dc3aa77c964087a786212f4e0980"
d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail
assert len(raw)==3848977 and hashlib.sha256(raw).hexdigest()=="20bd1dedca3d03c851e8df6161304b9102d127d7804e3e5a72c9130098da4ecb"
r=json.loads(raw)
assert r["schema"]=="heptatorch.class-index-ce.complete-physical-pure-join.v1" and r["status"]=="PASS_COMPLETE_203_NATIVE_12_ROLLBACK_PHYSICAL_REPLAY_AND_FIXED_REFERENCE"
assert r["cases"]==203 and r["rejection_cases"]==12 and r["snapshots"]==r["compared_snapshots"]==2667 and r["backward_cycles"]==387 and r["compared_fields"]==37338
assert r["frames"]==12382 and r["complete_Owner_endpoints"]==24764 and r["original_native_job"]=="1a28935d9ef-774e-5567"
assert r["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
assert all(r[k] is True for k in ("all_original_fourteen_fields","complete84_descriptor_words","complete8_Owner_tables","all_original_frames_and_physical_Owner_replayed","all_original_resources_and_process_gates","exact_RawFloat_NaN_payload_sign_and_signed_zero","numerical_qualification_granted"))
assert all(r[k] is False for k in ("native_executed","Torch_executed","reference_recollected","parent_numerical_qualification_transferred","full_pytorch_rewrite_complete","numerical_tolerance_used"))
assert r["source"]==dict(bytes=11225915,sha256="1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c")
assert r["native"]==dict(bytes=12636160,sha256="cdf5d5547ff72d0a8d0d7723557c775d5f3bd300433bb3987d921d5c0144520c")
assert r["pair"]==dict(bytes=274793,sha256="c6a58a6d8721150c9b3dedac1d0603dc89f107779745294bc3176bfa4f48da15")
assert r["actual_original_fourteen_field_comparison"]==r["replayed_original_fourteen_field_comparison"]==dict(bytes=925,sha256="2650a443b5d3f90996992ff1df7737dfb1ad4ce32c02d0d521742e61da623dac")
(root/"pure-v4-complete-report.json.gz").write_bytes(packed);(root/"pure-v4-complete-report.json").write_bytes(raw)
review=dict(schema="heptatorch.class-index-ce.complete-pure-report-whole-readback.v1",original=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
 gzip=dict(bytes=len(packed),sha256=hashlib.sha256(packed).hexdigest()),complete_gzip_CRC_and_EOF=True,whole_original_SHA_verified=True,
 complete_current_native_identity_verified=True,all_original_scope_and_resource_fields_verified=True,
 complete_physical_inputs=len(r["complete_physical_inputs"]),all_physical_modes_and_identities_recorded=set(r["complete_physical_inputs"])==set(r["complete_physical_input_modes"])==set(r["complete_physical_input_identities"]),
 original_native_job=r["original_native_job"],cases=203,rejections=12,snapshots=2667,cycles=387,compared_fields=37338,frames=12382,Owner_endpoints=24764,numerical_qualification_granted=True)
assert review["all_physical_modes_and_identities_recorded"]
text=json.dumps(review,sort_keys=True,indent=2)+"\n";(root/"pure-v4-complete-report-readback.json").write_text(text);print(text,end="")
