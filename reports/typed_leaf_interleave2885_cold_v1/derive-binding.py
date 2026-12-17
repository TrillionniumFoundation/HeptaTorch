import ast,base64,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
for row in json.loads((ROOT/'reader-delivery.json').read_bytes())['files']:
    raw=base64.b64decode(row['base64'],validate=True);assert pin(raw)=={k:row[k]for k in ['bytes','sha256']}
    path=ROOT/'repo'/row['path'];path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw)
basis=ROOT/'repo/tests/typed_leaf_version2873_v1/binding.py';raw=basis.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='5fb45af4e58eae7fd4ac89b1d07f3a3b24ebaea751f186b043ea2cecf266f699'
source=raw.decode();edits=[
 ('Read every actual leaf-version2876 artifact and reconstruct the complete exact2873 parent.','Read every actual leaf-interleave2885 artifact and reconstruct the complete exact2876 parent.'),
 ('SOURCE="66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95"','SOURCE="68dbaa4ec0e2c7aefdf76dd6997feff61c288c7fafd2a1533da401a2f45ed071"'),
 ('NATIVE="7aa92416175c82e04c621855e0eb8781fb8a65325446c0b3d086e0fb263c2a30"','NATIVE="42c89d47d9e7f75226b8bd3825b7ddb23454cba4c10ff3d08a790c5969977e02"'),
 ('PARENT="0b778db8ef648ec5c0335d8dd7e1ab46c37f0ca26c4f6b1c847a2ca32eab68f3"','PARENT="66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95"'),
 ('COMPOSER="4b04a898b67ef6a6a7aa7f349c9afcdc7f2a289d8558fdc57fa56ee8ee11d0f2"','COMPOSER="b339e33ce8e74e751c0020a6881626f924f86b330f13f2c0aaa5b4ab5c5214a3"'),
 ('BUILDER="c9060a045aa244aca9dbb40b354149607b6fb6c9193e94d2089db960f463de93"','BUILDER="04b3253a93d56acca9b3792d47b625ca1864a8afc006770084f2f280efc8759c"'),
 ('KERNELS="e8583b020cfc56d536b76b0fcce240f0478dddf38dd9ac8c2f43c13e2d42e678"','KERNELS="9e4307ce88364dd91b25716d9bdbf041e33fa952c8718791edcba4718f842b98"'),
 ('"heptatorch.typed-leaf-version2876.build.v1"','"heptatorch.typed-leaf-interleave2885.build.v1"'),
 ('top["functions"]==2876','top["functions"]==2885'),
 ('"complete fixed actual2876 cold identity"','"complete fixed actual2885 cold identity"'),
 ('dict(bytes=10813440,sha256=NATIVE)','dict(bytes=10842112,sha256=NATIVE)'),
 ('dict(bytes=9389554,sha256=SOURCE)','dict(bytes=9417336,sha256=SOURCE)'),
 ('top["parent"]["bytes"]==9381699','top["parent"]["bytes"]==9389554'),
 ('"whole exact frozen2873 parent"','"whole exact frozen2876 parent"'),
 ('"leafversion2876_original_complete_artifact_reader"','"interleaf2885_original_complete_artifact_reader"'),
 ('reader.PROFILES["leafversion2876"]=dict(functions=2876,units=55,prefix="hialeafversion2876",',
  'reader.PROFILES["interleaf2885"]=dict(functions=2885,units=55,prefix="hialeafinter2885",'),
 ('reader.bind(root/"native","leafversion2876")','reader.bind(root/"native","interleaf2885")'),
 ('"leafversion2876_complete_parent_source_inverse"','"interleaf2885_complete_parent_source_inverse"'),
 ('"PASS_COMPLETE_ACTUAL2873_SOURCE_INVERSE_ONLY"','"PASS_COMPLETE_ACTUAL2876_SOURCE_INVERSE_ONLY"'),
 ('admission["changed_functions"]==["typedclone2711_identity_gradient", "typed_autograd217_backward"]',
  'admission["changed_functions"]==["leaflayout2849_geometry", "leaflayout2849_plan", "leaflayout2849_decode"]'),
 ('len(admission["added_functions"])==3','len(admission["added_functions"])==9'),
 ('"entire original2873 source inverse and exact modification population"','"entire original2876 source inverse and exact modification population"'),
 ('status="PASS_COMPLETE_TYPED_LEAF_VERSION2876_BUILD_BINDING"','status="PASS_COMPLETE_TYPED_LEAF_INTERLEAVE2885_BUILD_BINDING"'),
 ('functions=2876,source_sha256=SOURCE','functions=2885,source_sha256=SOURCE')]
changed=source
for before,after in edits:
    assert changed.count(before)==1,before;changed=changed.replace(before,after,1)
inverse=changed
for before,after in reversed(edits):
    assert inverse.count(after)==1,after;inverse=inverse.replace(after,before,1)
assert inverse==source;ast.parse(changed)
out=ROOT/'repo/tests/typed_leaf_interleave2876_v1/binding.py';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(changed)
report=dict(status='PASS_COMPLETE_ORIGINAL2876_BINDER_BYTE_INVERSE_ONLY',original=pin(raw),current=pin(changed.encode()),
    substitutions=[dict(before=a,after=b,count=1)for a,b in edits],complete_original_source_byte_inverse=True,
    all55_object_reader_and15_input_three_process_source_inverse_predicates_preserved=True,actual_native_executed=False)
(ROOT/'binding-source-admission.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:report[k]for k in ['status','original','current']}))
