import base64,hashlib,json,zlib
from pathlib import Path
root=Path("/tmp/heptatorch-class-index-ce-v3");raw64=(root/"joint3471-pure-v2-complete-report.json.gz.base64").read_text().strip()
packed=base64.b64decode(raw64,validate=True)
assert len(packed)==679223 and hashlib.sha256(packed).hexdigest()=="ac35b50230187d71e252196e468e580b26db55421423b327e28ec001bb1a8dfe"
d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail
assert len(raw)==4032281 and hashlib.sha256(raw).hexdigest()=="9ff538d4eecf583e76b18c9b7ed86ad236c19bc3f157c566d595de062aa99d56"
r=json.loads(raw)
assert r["schema"]=="heptatorch.class-index-ce.complete-physical-pure-join.v1" and r["status"]=="PASS_COMPLETE_203_NATIVE_12_ROLLBACK_PHYSICAL_REPLAY_AND_FIXED_REFERENCE"
assert r["cases"]==203 and r["rejection_cases"]==12 and r["snapshots"]==r["compared_snapshots"]==2667 and r["backward_cycles"]==387 and r["compared_fields"]==37338
assert r["frames"]==12382 and r["complete_Owner_endpoints"]==24764 and r["original_native_job"]=="1a28951479a-774e-56d4"
assert r["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
assert all(r[k] is True for k in ("all_original_fourteen_fields","complete84_descriptor_words","complete8_Owner_tables","all_original_frames_and_physical_Owner_replayed","all_original_resources_and_process_gates","exact_RawFloat_NaN_payload_sign_and_signed_zero","numerical_qualification_granted"))
assert all(r[k] is False for k in ("native_executed","Torch_executed","reference_recollected","parent_numerical_qualification_transferred","full_pytorch_rewrite_complete","numerical_tolerance_used"))
assert r["source"]==dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")
assert r["native"]==dict(bytes=12734464,sha256="06c37b7cd5300cbd17e0b13b734ee9f2d98c6b367a11b93a650c093fbd745f6f")
assert r["pair"]==dict(bytes=35298,sha256="5587640030643d50ce8296951293ea7dc0ce2443c13477ba2d9b62b3c18770e5")
assert r["actual_original_fourteen_field_comparison"]==r["replayed_original_fourteen_field_comparison"]==dict(bytes=925,sha256="2650a443b5d3f90996992ff1df7737dfb1ad4ce32c02d0d521742e61da623dac")
(root/"joint3471-pure-v2-complete-report.json.gz").write_bytes(packed);(root/"joint3471-pure-v2-complete-report.json").write_bytes(raw)
review=dict(schema="heptatorch.class-index-ce.complete-pure-report-whole-readback.v1",original=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
 gzip=dict(bytes=len(packed),sha256=hashlib.sha256(packed).hexdigest()),complete_gzip_CRC_and_EOF=True,whole_original_SHA_verified=True,
 complete_current_native_identity_verified=True,all_original_scope_and_resource_fields_verified=True,
 complete_physical_inputs=len(r["complete_physical_inputs"]),all_physical_modes_and_identities_recorded=set(r["complete_physical_inputs"])==set(r["complete_physical_input_modes"])==set(r["complete_physical_input_identities"]),
 original_native_job=r["original_native_job"],cases=203,rejections=12,snapshots=2667,cycles=387,compared_fields=37338,frames=12382,Owner_endpoints=24764,numerical_qualification_granted=True)
assert review["all_physical_modes_and_identities_recorded"]
text=json.dumps(review,sort_keys=True,indent=2)+"\n";(root/"joint3471-pure-v2-complete-report-readback.json").write_text(text);print(text,end="")
