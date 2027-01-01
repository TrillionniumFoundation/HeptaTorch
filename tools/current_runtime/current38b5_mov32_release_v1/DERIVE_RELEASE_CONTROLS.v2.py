import ast,hashlib,json,resource,signal,types
from pathlib import Path
R=Path(__file__).resolve().parent
B=R.parent
O=B/'integration88f4-mov32-v1'
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fixed(p,w):
 b=p.read_bytes();assert pin(b)==w;return b
def put(n,b):
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
C=B/'precision/adam-rankn-client-v1/client-source-v1/result/client/heptatorch'
manifest=fixed(C.parent.parent/'CLIENT14_MANIFEST.json',dict(bytes=2683,sha256='1578c6bd60f64d9de6461779c5a9d4f1c18486755594034d5e8255010dd88cc0'))
A=fixed(B/'precision/adam-rankn-client-v1/actual-native28-38b5-v1/result/REPORT.json',dict(bytes=4814989,sha256='60c881b7cfda5ad7cbee65d02a00c217eae398d3102b57ab381d275cce60ac91'))
J=json.loads(A);cm=json.loads(manifest);assert len(cm)==14 and J['passed_cases']==28 and J['completed_stages']==252
assert J['status']=='PASS_ACTUAL_NATIVE_ADAM28_ALL252_FIXED_TORCH_STAGES' and not J['Torch_executed'] and not J['source_VM_executed']
rows=[]
for n,w in sorted(cm.items()):
 p=C/n;b=fixed(p,{k:w[k]for k in('bytes','sha256')});assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==w['git_blob_sha']
 for k in('whole_inputs_before','whole_inputs_after'):
  q=[v for v in J[k]if v['path']==str(p)];assert len(q)==2 and all(v['content']==w for v in q) and q[0]==q[1]
 rows.append(dict(path='basis/client/heptatorch/'+n,**w))
assert {p.name for p in C.glob('*.py')}==set(cm)
binding=enc(dict(schema='heptatorch.validated-Adam28-client14-binding.v1',files=rows,original_manifest=pin(manifest),original_native28_report=dict(git_blob_sha='443334613f744d8f48a445550e326d219176f620',**pin(A)),new_compact_image_acceptance_is_separate=True))
put('VALIDATED_CLIENT14_BINDING.json',binding)
before=fixed(O/'BUILD_RELEASE.py',dict(bytes=11106,sha256='89304cf530d31417758fa495442f6bc490f1573b617e94b35181fa122fee9165')).decode()
profile=dict(bytes=118015,sha256='9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3')
entry=fixed(O/'release-v1/ENTRY.py',dict(bytes=11422,sha256='e2c1427007c58ba71c1110e73484ccbcd717b8d17da9fa5f9ec025e719c5a289'))
old_literal='EXPECTED_PROFILE = {"bytes":107174,"sha256":"49cf760a608045baf84f4b1550619c9d537a9b3145dda75cd063a55b9bde0da9"}'
new_literal='EXPECTED_PROFILE = '+json.dumps(profile,separators=(',',':'));assert entry.decode().count(old_literal)==1
expected_entry=pin(entry.decode().replace(old_literal,new_literal).encode())
changes=[
('PROFILE = {"bytes": 107174, "sha256": "49cf760a608045baf84f4b1550619c9d537a9b3145dda75cd063a55b9bde0da9"}','PROFILE = '+json.dumps(profile)),
('RUNTIME = {"bytes": 15863089, "sha256": "88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81"}','RUNTIME = {"bytes": 15866790, "sha256": "38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac"}'),
('dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760','0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d'),
('CAPTURE_INDEX = {"bytes": 246898, "sha256": "3ac0ca490a1424d32383cf8d439c09a4f7c311a667a019724f91ebd146845aaf"}','CAPTURE_INDEX = '+json.dumps(pin(binding))),
('{"functions": 4540, "blocks": 44496, "instructions": 210296, "units_planned": 64}','{"functions": 4540, "blocks": 44504, "instructions": 210332, "units_planned": 64}'),
('HeptaTorch_current88f4_mov32_release_v1.zip','HeptaTorch_current38b5_mov32_release_v1.zip'),
('"current88f4-materialized-layout-mov32"','"current38b5-adam-held-view-mov32"'),
('"source_commit": "dbee22324fc3d248dbb55e44dd7cb366802d242b"','"source_commit": "9e75b3e79f6edfcc3619e9c0d0e2a623c362cf2c"'),
('"native_build_commit": "bf1b434502e1d581aa1c0a008dad7ae3a75fd8df"','"native_build_original_report": {"bytes": 214467, "sha256": "471acd6563618060c6c603e8819f2ba9ad14ef1abeafab74e36c71c7a0f8e4c5", "git_blob_sha": "8f65071040a6f519ba135a2e4244b0bb5167f8f5"}'),
('"client_from_complete_native60_capture": CAPTURE_INDEX','"client_from_complete_native28_binding": CAPTURE_INDEX'),
('"source_compiler_binding_commit": "bf1b434502e1d581aa1c0a008dad7ae3a75fd8df"','"source_compiler_binding_profile": PROFILE'),
('e2c1427007c58ba71c1110e73484ccbcd717b8d17da9fa5f9ec025e719c5a289',expected_entry['sha256'])]
after=before
for a,z in changes:
 assert after.count(a)==1 and z not in after,a
 after=after.replace(a,z)
inverse=after
for a,z in reversed(changes):
 assert inverse.count(z)==1
 inverse=inverse.replace(z,a)
assert inverse==before;ast.parse(after)
template=fixed(O/'INSTALL_TEMPLATE.py',dict(bytes=7946,sha256='728b86fe8ecda286dab5441ae4752a70313d931e1578570240383a7d28156c98'))
basis=fixed(O/'basis/ENTRY.py',dict(bytes=11421,sha256='a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20'))
out=[put('BUILD_RELEASE.py',after.encode()),put('INSTALL_TEMPLATE.py',template),put('basis/ENTRY.py',basis)]
relation=dict(schema='heptatorch.adam38b5-compact-release.whole-binding-inverse.v1',before=pin(before.encode()),after=pin(after.encode()),before_utf8=before,after_utf8=after,edits=changes,whole_forward_reverse_inverse=True,original_archive_source_installer_and_resource_algorithms_unchanged=True,expected_new_entry=expected_entry,complete_client_validation_input=pin(binding),native_executed=False)
out.append(put('COMPLETE_RELEASE_BUILDER_RELATION.json',enc(relation)))
print(json.dumps(dict(status='PASS_BINDINGS_ONLY',rows=out,expected_new_entry=expected_entry,client_binding=pin(binding)),sort_keys=True),flush=True)
