import ast,hashlib,json,pathlib
ROOT=pathlib.Path('/dev/shm/heptatorch-view-countdiv2937-c10d-v1')
OLD=pathlib.Path('/dev/shm/heptatorch-bf16-layout2934-recovered-c10d-v1/publish/tests/bf16_accum_layout2934_v1')
OUT=ROOT/'repository/tests/typed_view_countdiv2937_v1'
OUT.mkdir(parents=True,exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(name,obj):(OUT/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
original=(OLD/'binding.py').read_bytes()
assert pin(original)['sha256']=='be3b4ba70890775daaf2fb523401b572fb66cf3f8145e66642b92b3fe5f452ac'
edits=[]
def replace(a,b,count=1):
    global derived
    a=a.encode();b=b.encode();assert derived.count(a)==count,(a,derived.count(a),count)
    derived=derived.replace(a,b);edits.append((a,b,count))
derived=original
replace('Read every actual2934 artifact and complete2929/2925/2912/2904/2895 source inverses','Read every actual2937 artifact and complete2934/2929/2925/2912/2904/2895 source inverses')
replace('SOURCE="3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b"','SOURCE="99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756"')
replace('SOURCE_BYTES=9706126','SOURCE_BYTES=9716085')
replace('NATIVE_BYTES=11116544','NATIVE_BYTES=11128832')
replace('NATIVE="1e477a19ae7a4b183081e97b2325af12518c7392430403117820226b9f8ceda7"','NATIVE="6e5fcbef509adc3c19eb368c76d65d87886b4401c5712761fa892d5b995f73ed"')
replace('PARENT="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"','PARENT="3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b"')
replace('COMPOSER="412dc62bdcafa0658f8e661b0c8c3dc4d84b799b88a7866a5c9e5a6c8b4f574b"','COMPOSER="3b95eb02ec282030179563d3bf3ec6d9e11aebb029c6be54f0dd1c63b0b4542e"')
replace('BUILDER="06b1689a65d1ec41ba2c45a100c248c61eed2844ef26fbc25a23ac531117f461"','BUILDER="691cfe098542cb07866257eef6e8fd8720ac8da2a4047a3b5bac78f06c7364c5"')
replace('KERNELS="dea3b3e08c73a7c37a2cc0a9caef82ef143492ae39e2880666c79d77c04c5974"','KERNELS="d1fdb788e1d82a5a54fd417d98b89a19f2318023dc626ea11be4ae32e99c8ab3"')
replace('heptatorch.bf16-accum-layout2934.build.v1','heptatorch.typed-view-countdiv2937.build.v1')
replace('top["functions"]==2934','top["functions"]==2937')
replace('complete fixed actual2934 cold identity','complete fixed actual2937 cold identity')
replace('top["parent"]["bytes"]==9679306','top["parent"]["bytes"]==9706126')
replace('whole exact frozen2929 parent','whole exact frozen2934 parent')
replace('8f9e5d14d01d55a68fcc610d09a6684351499bab4e180c44953dba09dab2440b','50e34512c7955b9ed5a648bfa81b5386caf45ebae270a515dc708ed0cdb4530f')
replace('gradlayout2934_original_complete_artifact_reader','viewcountdiv2937_original_complete_artifact_reader')
replace('reader.PROFILES["gradlayout2934"]=dict(functions=2934,units=UNITS,prefix="hiagradlayout2934",','reader.PROFILES["viewcountdiv2937"]=dict(functions=2937,units=UNITS,prefix="hiaviewcountdiv2937",')
replace('reader.bind(root/"native","gradlayout2934")','reader.bind(root/"native","viewcountdiv2937")')
replace('gradlayout2934_complete_parent_source_inverse','viewcountdiv2937_complete_parent_source_inverse')
replace('PASS_COMPLETE_2929_2925_2912_2904_2895_SOURCE_INVERSES_ONLY','PASS_COMPLETE_2934_2929_2925_2912_2904_2895_SOURCE_INVERSES_ONLY')
replace('and admission["complete_parent_byte_inverse"] is True','and admission["complete_parent_byte_inverse"] is True\n         and admission["complete2929_byte_inverse"] is True')
replace('admission["changed_functions"]==["typedclone2711_backward","typed_autograd217_backward"]','admission["changed_functions"]==["leaflayout2849_scatter"]')
replace('admission["added_functions"]==["accumlayout2929_canonical_extent","accumlayout2929_fill","accumlayout2929_accumulate","accumlayout2929_previous_clone_backward","accumlayout2929_previous_view_backward"]','admission["added_functions"]==["leafdiv2934_span","leafdiv2934_normalize","leafdiv2934_previous_scatter"]')
replace('all entire original2929,2925,2912,2904,2895 source inverses and exact modification population','all entire original2934,2929,2925,2912,2904,2895 source inverses and exact modification population')
replace('PASS_COMPLETE_BF16_ACCUM_LAYOUT2934_BUILD_BINDING','PASS_COMPLETE_TYPED_VIEW_COUNTDIV2937_BUILD_BINDING')
replace('functions=2934,source_sha256=SOURCE','functions=2937,source_sha256=SOURCE')
replace('independent_complete_2925_ancestor_byte_inverse=True,','independent_complete_2929_ancestor_byte_inverse=True,\n        independent_complete_2925_ancestor_byte_inverse=True,')
inverse=derived
for a,b,n in reversed(edits):
    assert inverse.count(b)==n,(b,inverse.count(b),n)
    inverse=inverse.replace(b,a)
assert inverse==original
ast.parse(derived)
(OUT/'binding.py').write_bytes(derived)
(OUT/'basis-binding2934.py').write_bytes(original)
save('binding-source-inverse.json',dict(status='PASS_COMPLETE2934_BINDER_SOURCE_INVERSE_ONLY',original=pin(original),derived=pin(derived),edits=[dict(before=a.decode(),after=b.decode(),count=n)for a,b,n in edits],whole_original_source_inverse=True,all_original_complete_artifact_and_process_readers_preserved=True,original_build_inputs=17,original_outer_processes=3,actual_cold_units=55,actual_native_processes=56,native_executed_by_this_deriver=False,prior_numeric_qualification_transferred=False))
binding_sha=pin(derived)['sha256']
original=(OLD/'run-special4.py').read_bytes()
assert pin(original)['sha256']=='101f012ec464e51de6401f73ac47beb5b0c6b22a0238c1802901a02c17e85550'
derived=original;edits=[]
replace("BINDING_SHA='be3b4ba70890775daaf2fb523401b572fb66cf3f8145e66642b92b3fe5f452ac'","BINDING_SHA='"+binding_sha+"'")
replace("BUILDER_SHA='06b1689a65d1ec41ba2c45a100c248c61eed2844ef26fbc25a23ac531117f461'","BUILDER_SHA='691cfe098542cb07866257eef6e8fd8720ac8da2a4047a3b5bac78f06c7364c5'")
replace('PASS_ACTUAL2934_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES','PASS_ACTUAL2937_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES')
inverse=derived
for a,b,n in reversed(edits):
    assert inverse.count(b)==n;inverse=inverse.replace(b,a)
assert inverse==original;ast.parse(derived)
(OUT/'run-special4.py').write_bytes(derived)
(OUT/'basis-run-special4-2934.py').write_bytes(original)
save('special4-source-inverse.json',dict(status='PASS_COMPLETE_ORIGINAL_SPECIAL4_SUPERVISOR_INVERSE_ONLY',original=pin(original),derived=pin(derived),edits=[dict(before=a.decode(),after=b.decode(),count=n)for a,b,n in edits],entire_original_source_inverse=True,original_fixture_or_reference_changed=False,all_original_hex_Version_physicalStorage_fullOwner_cleanup_predicates_unchanged=True,original_native_timeout_seconds=900,numeric_executed=False))
print(json.dumps({p.name:pin(p.read_bytes())for p in sorted(OUT.iterdir())},sort_keys=True))
