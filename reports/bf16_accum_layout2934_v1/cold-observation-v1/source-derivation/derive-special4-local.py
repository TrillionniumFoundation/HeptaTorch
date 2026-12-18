import pathlib,hashlib,json,ast
root=pathlib.Path("/dev/shm/heptatorch-bf16-layout2934-recovered-c10d-v1/publish/tests/bf16_accum_layout2934_v1")
original=(root/"basis-run-special4-2929.py").read_bytes()
assert hashlib.sha256(original).hexdigest()=="d7558f4a8e332f9e4403c94e67ca1edd4b79bd18962d5d147a87d01a7df41e53"
edits=[
(b"BINDING_SHA='c5bc2c7685537f78d82f2a09282b1c4c764de05e5697babed0cda2cb697de8f2'",b"BINDING_SHA='be3b4ba70890775daaf2fb523401b572fb66cf3f8145e66642b92b3fe5f452ac'"),
(b"BUILDER_SHA='bf6ad55105eb84ccdeba3b3b2dbed13e2504ec3ae36985eee98adeaa7b7787d8'",b"BUILDER_SHA='06b1689a65d1ec41ba2c45a100c248c61eed2844ef26fbc25a23ac531117f461'"),
(b"PASS_ACTUAL2929_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES",b"PASS_ACTUAL2934_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES")]
derived=original
for a,b in edits:assert derived.count(a)==1;derived=derived.replace(a,b)
inverse=derived
for a,b in reversed(edits):assert inverse.count(b)==1;inverse=inverse.replace(b,a)
assert inverse==original;ast.parse(derived)
(root/"run-special4.py").write_bytes(derived)
proof={"status":"PASS_COMPLETE_ORIGINAL_SPECIAL4_SUPERVISOR_INVERSE_ONLY","original":{"bytes":len(original),"sha256":hashlib.sha256(original).hexdigest()},"derived":{"bytes":len(derived),"sha256":hashlib.sha256(derived).hexdigest()},"edits":[{"before":a.decode(),"after":b.decode(),"count":1}for a,b in edits],"entire_original_source_inverse":True,"original_fixture_or_reference_changed":False,"all_original_hex_Version_physicalStorage_fullOwner_cleanup_predicates_unchanged":True,"original_native_timeout_seconds":900,"numeric_executed":False}
(root/"special4-source-inverse.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps(proof["derived"]))
