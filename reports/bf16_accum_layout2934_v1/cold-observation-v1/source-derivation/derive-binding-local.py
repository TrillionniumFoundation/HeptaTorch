#!/usr/bin/env python3
"""Derive the complete original2929 artifact reader for the observed exact2934 cold build."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE/"sources/basis-binding2929.py"
def sha(raw):return hashlib.sha256(raw).hexdigest()
old=PARENT.read_bytes()
assert sha(old)=="c5bc2c7685537f78d82f2a09282b1c4c764de05e5697babed0cda2cb697de8f2"
rules=[
('"""Read every actual2929 artifact and complete2925/2912/2904/2895 source inverses; native identity observed from this new cold build."""','"""Read every actual2934 artifact and complete2929/2925/2912/2904/2895 source inverses; native identity observed from this new cold build."""',1),
('SOURCE="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"','SOURCE="3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b"',1),
('SOURCE_BYTES=9679306','SOURCE_BYTES=9706126',1),
('NATIVE_BYTES=11091968','NATIVE_BYTES=11116544',1),
('NATIVE="0d39b98bde04c78ac156ab3a6e8d3a759eb45639618261b8ce1775911187029d"','NATIVE="1e477a19ae7a4b183081e97b2325af12518c7392430403117820226b9f8ceda7"',1),
('PARENT="9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06"','PARENT="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"',1),
('COMPOSER="faa83ec90d0aba353cf3d41ec0e4daa543ad43b2e69adfa2b14179da09a5c749"','COMPOSER="412dc62bdcafa0658f8e661b0c8c3dc4d84b799b88a7866a5c9e5a6c8b4f574b"',1),
('BUILDER="bf6ad55105eb84ccdeba3b3b2dbed13e2504ec3ae36985eee98adeaa7b7787d8"','BUILDER="06b1689a65d1ec41ba2c45a100c248c61eed2844ef26fbc25a23ac531117f461"',1),
('KERNELS="10a50ececeb14e85dd3cae1af91b2277a963cb80a1c704c1f8f87b41b031c990"','KERNELS="dea3b3e08c73a7c37a2cc0a9caef82ef143492ae39e2880666c79d77c04c5974"',1),
('"heptatorch.typed-leaf-readonly2929.build.v1"','"heptatorch.bf16-accum-layout2934.build.v1"',1),
('top["functions"]==2929','top["functions"]==2934',1),
('"complete fixed actual2929 cold identity"','"complete fixed actual2934 cold identity"',1),
('top["parent"]["bytes"]==9657236','top["parent"]["bytes"]==9679306',1),
('"whole exact frozen2925 parent"','"whole exact frozen2929 parent"',1),
('producer/"basis-hia-emitter.py"','producer/"basis-parent-composer.py"',2),
('"78f6e3bef2fedaa251c927d71c6a8be80325a9b6a2ffd9631f10436431fe89e7"','"8f9e5d14d01d55a68fcc610d09a6684351499bab4e180c44953dba09dab2440b"',1),
('"0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd"','"faa83ec90d0aba353cf3d41ec0e4daa543ad43b2e69adfa2b14179da09a5c749"',1),
('"leafpure2929_original_complete_artifact_reader"','"gradlayout2934_original_complete_artifact_reader"',1),
('reader.PROFILES["leafpure2929"]=dict(functions=2929,units=UNITS,prefix="hialeafpure2929",','reader.PROFILES["gradlayout2934"]=dict(functions=2934,units=UNITS,prefix="hiagradlayout2934",',1),
('reader.bind(root/"native","leafpure2929")','reader.bind(root/"native","gradlayout2934")',1),
('"leafpure2929_complete_parent_source_inverse"','"gradlayout2934_complete_parent_source_inverse"',1),
('"PASS_COMPLETE_2925_2912_2904_2895_SOURCE_INVERSES_ONLY"','"PASS_COMPLETE_2929_2925_2912_2904_2895_SOURCE_INVERSES_ONLY"',1),
('         and admission["complete_parent_byte_inverse"] is True\n','         and admission["complete_parent_byte_inverse"] is True\n         and admission["complete2925_byte_inverse"] is True\n         and admission["output_identity_frozen"] is True\n',1),
('         and admission["changed_functions"]==["leafmap2912_geometry"]\n         and admission["added_functions"]==["leafpure2925_radices","leafpure2925_difference","leafpure2925_unique","leafpure2925_previous_geometry"],','         and admission["changed_functions"]==["typedclone2711_backward","typed_autograd217_backward"]\n         and admission["added_functions"]==["accumlayout2929_canonical_extent","accumlayout2929_fill","accumlayout2929_accumulate","accumlayout2929_previous_clone_backward","accumlayout2929_previous_view_backward"],',1),
('"all entire original2925,2912,2904,2895 source inverses and exact modification population"','"all entire original2929,2925,2912,2904,2895 source inverses and exact modification population"',1),
('"PASS_COMPLETE_TYPED_LEAF_READONLY2929_BUILD_BINDING"','"PASS_COMPLETE_BF16_ACCUM_LAYOUT2934_BUILD_BINDING"',1),
('        functions=2929,source_sha256=SOURCE','        functions=2934,source_sha256=SOURCE',1),
('        independent_complete_2912_ancestor_byte_inverse=True,','        independent_complete_2925_ancestor_byte_inverse=True,\n        independent_complete_2912_ancestor_byte_inverse=True,',1)
]
derived=old
for before,after,count in rules:
    a=before.encode();b=after.encode();assert derived.count(a)==count,(before,derived.count(a));derived=derived.replace(a,b)
inverse=derived
for before,after,count in reversed(rules):
    a=before.encode();b=after.encode();assert inverse.count(b)==count,(after,inverse.count(b));inverse=inverse.replace(b,a)
assert inverse==old and PARENT.read_bytes()==old
ast.parse(derived)
production=HERE/"publish/tools/current_runtime/bf16_accum_layout2929_v1"
tests=HERE/"publish/tests/bf16_accum_layout2934_v1"
production.mkdir(parents=True,exist_ok=True);tests.mkdir(parents=True,exist_ok=True)
for name in ["compose.py","generate.py","kernels.hepta","basis-parent-composer.py","basis-source-checker.py"]:
    (production/name).write_bytes((HERE/"sources"/name).read_bytes())
builder=(HERE/"sources/basis-build2933.py").read_bytes().replace(b"2933",b"2934")
assert sha(builder)=="06b1689a65d1ec41ba2c45a100c248c61eed2844ef26fbc25a23ac531117f461"
ast.parse(builder);(production/"build.py").write_bytes(builder)
(tests/"binding.py").write_bytes(derived);(tests/"basis-binding2929.py").write_bytes(old)
proof={"status":"PASS_COMPLETE_ORIGINAL2929_BUILD_BINDER_INVERSE_ONLY","original":{"bytes":len(old),"sha256":sha(old)},"derived":{"bytes":len(derived),"sha256":sha(derived)},"edits":[{"before":a,"after":b,"count":n}for a,b,n in rules],"independent_whole_original_byte_inverse":True,"actual2934_native_identity_from_job":"1a2868849c6-774e-3a73","all55_object_reader_assertions_preserved":True,"native_reexecuted":False,"runtime_qualified":False}
(tests/"binding-source-inverse.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print(json.dumps({"binding":proof["derived"],"git_sha":hashlib.sha1(b"blob "+str(len(derived)).encode()+b"\0"+derived).hexdigest(),"whole_inverse":True,"actual_native_reexecuted":False}))
