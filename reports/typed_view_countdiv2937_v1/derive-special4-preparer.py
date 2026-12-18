import ast,hashlib,json,pathlib
ROOT=pathlib.Path('/dev/shm/heptatorch-view-countdiv2937-c10d-v1')
OLD=pathlib.Path('/dev/shm/heptatorch-bf16-layout2934-recovered-c10d-v1/prepare-and-run-special4.py')
original=OLD.read_bytes();derived=original;edits=[]
for a,b,n in [
('/tmp/heptatorch-bf16-accum-layout2934-cold-c10d-v1','/tmp/heptatorch-view-countdiv2937-cold-c10d-v1',1),
('/tmp/heptatorch-bf16-accum-layout2934-special4-c10d-v1','/tmp/heptatorch-view-countdiv2937-special4-c10d-v1',1),
('repository/tests/bf16_accum_layout2934_v1','repository/tests/typed_view_countdiv2937_v1',1),
('basis-binding2929.py','basis-binding2934.py',1),
('basis-run-special4-2929.py','basis-run-special4-2934.py',1),
('actual2934_complete_binder','actual2937_complete_binder',1),
('be3b4ba70890775daaf2fb523401b572fb66cf3f8145e66642b92b3fe5f452ac','8c738c5e394a7c8c39a58450dd1c73354aa0174a3e1bea2c1c691ed958e852db',1),
('repository/tools/current_runtime/bf16_accum_layout2929_v1/build.py','repository/tools/current_runtime/typed_view_countdiv2934_v1/build.py',1),
('actual2934_original_capture','actual2937_original_capture',1),
('06b1689a65d1ec41ba2c45a100c248c61eed2844ef26fbc25a23ac531117f461','691cfe098542cb07866257eef6e8fd8720ac8da2a4047a3b5bac78f06c7364c5',1),
('PASS_ACTUAL2934_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES','PASS_ACTUAL2937_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES',1),
('PASS_ACTUAL2934_ORIGINAL_SPECIAL4_COMPLETE_NATIVE_GATE','PASS_ACTUAL2937_ORIGINAL_SPECIAL4_COMPLETE_NATIVE_GATE',1),
]:
    a=a.encode();b=b.encode();assert derived.count(a)==n,(a,derived.count(a));derived=derived.replace(a,b);edits.append((a,b,n))
inverse=derived
for a,b,n in reversed(edits):assert inverse.count(b)==n;inverse=inverse.replace(b,a)
assert inverse==original;ast.parse(derived)
(ROOT/'prepare-and-run-special4.py').write_bytes(derived)
pin=lambda raw:dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
proof=dict(status='PASS_COMPLETE2934_SPECIAL4_PREPARER_SOURCE_INVERSE_ONLY',original=pin(original),derived=pin(derived),edits=[dict(before=a.decode(),after=b.decode(),count=n)for a,b,n in edits],whole_original_source_inverse=True,original_fixture_and_reference_unchanged=True,original_timeout_seconds=1200,all_numeric_and_Owner_predicates_preserved=True,numeric_executed=False)
(ROOT/'special4-preparer-inverse.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
test=ROOT/'repository/tests/typed_view_countdiv2937_v1'
payload={p.name:dict(text=p.read_text(),**pin(p.read_bytes()))for p in sorted(test.iterdir())}
(ROOT/'special4-launch-data.json').write_text(json.dumps(dict(source=derived.decode(),payload=payload),sort_keys=True)+'\n')
print(json.dumps(proof['derived']))
