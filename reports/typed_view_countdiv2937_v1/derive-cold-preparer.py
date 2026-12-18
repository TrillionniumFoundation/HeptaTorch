import ast,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
old=pathlib.Path('/dev/shm/heptatorch-bf16-layout2934-recovered-c10d-v1/sources/cold-preparer.py').read_text();s=old
changes=[
('ROOT=pathlib.Path("/tmp/heptatorch-bf16-accum-layout2934-cold-c10d-v1")','ROOT=pathlib.Path("/tmp/heptatorch-view-countdiv2937-cold-c10d-v1")'),
('OLD=pathlib.Path("/tmp/heptatorch-readonly2929-cold-c10d-v1")','OLD=pathlib.Path("/tmp/heptatorch-bf16-accum-layout2934-cold-c10d-v1")'),
('PARENT=OLD/"build/cold2929/aggregate.hepta"','PARENT=OLD/"cold-v1/aggregate.hepta"'),
('tools/current_runtime/bf16_accum_layout2929_v1','tools/current_runtime/typed_view_countdiv2934_v1'),
('OLD/"build/cold2929/build.json"','OLD/"cold-v1/build.json"'),
('OLD/"build/cold2929/inputs-before.json"','OLD/"cold-v1/inputs-before.json"'),
('OLD/"build/cold2929/inputs-after.json"','OLD/"cold-v1/inputs-after.json"'),
('parent2929/aggregate.hepta','parent2934/aggregate.hepta'),
('rows.append(copy(PARENT,parent,{"bytes":9679306,"sha256":"b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"}))','rows.append(copy(PARENT,parent,{"bytes":9706126,"sha256":"3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b"}))'),
('"actual2934_builder"','"actual2937_builder"'),
('"heptatorch.bf16-accum-layout2934.build.v1" and result["functions"]==2934','"heptatorch.typed-view-countdiv2937.build.v1" and result["functions"]==2937'),
('"actual exact2934 build"','"actual exact2937 build"'),
('result["source"]["sha256"]=="3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b" and result["source"]["bytes"]==9706126','result["source"]["sha256"]=="99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756" and result["source"]["bytes"]==9716085'),
('"PASS_ACTUAL2934_COLD_NATIVE_BUILD_ONLY"','"PASS_ACTUAL2937_COLD_NATIVE_BUILD_ONLY"'),
]
proof=[]
for a,b in changes:
    n=s.count(a);assert n>0,a;s=s.replace(a,b);proof.append(dict(before=a,after=b,count=n))
rev=s
for e in reversed(proof):assert rev.count(e['after'])==e['count'];rev=rev.replace(e['after'],e['before'])
assert rev==old;ast.parse(s)
(ROOT/'cold-preparer.py').write_text(s);(ROOT/'cold-preparer-inverse.json').write_text(json.dumps({'basis_sha256':hashlib.sha256(old.encode()).hexdigest(),'source_sha256':hashlib.sha256(s.encode()).hexdigest(),'full_original_preparer_inverse':True,'changes':proof},sort_keys=True,indent=2)+'\n')
print(json.dumps({'bytes':len(s),'sha256':hashlib.sha256(s.encode()).hexdigest()}))
