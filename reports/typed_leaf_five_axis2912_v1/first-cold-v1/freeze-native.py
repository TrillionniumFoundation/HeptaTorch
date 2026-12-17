#!/usr/bin/env python3
"""Freeze only observed actual2912 identities and preserve both complete original reader/supervisor inverses."""
import ast,hashlib,importlib.util,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-fiveaxis2912-source-hosted-v1/readback-v1/selected/execution')
REPO=ROOT/'repo';TEST=REPO/'tests/typed_leaf_five_axis2904_v1'
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def change(text,edits):
 for a,b,count in edits:
  need(text.count(a)==count,'whole forward selector '+a);text=text.replace(a,b)
 return text
def inverse(text,edits,basis):
 for a,b,count in reversed(edits):
  need(text.count(b)==count,'whole inverse selector '+b);text=text.replace(b,a)
 need(text==basis,'every complete original source byte')
draft=(ROOT/'draft/binding-draft.py').read_text()
need(pin(draft.encode())==dict(bytes=8386,sha256='119d229e9fb471d99c4b1d2ddc04e7355399e01fcbfb92104281720a583a1f30'),'complete fixed binder draft')
basis=(SOURCE/'repository/tests/typed_leaf_four_axis2895_v1/binding.py').read_text()
edits=[
('"""Read every actual2904 artifact and reconstruct the complete exact2895 parent."""','"""Read every actual2912 artifact and both complete2904/2895 source inverses; draft identities fail closed."""',1),
('SOURCE="07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6"','SOURCE="PENDING_ACTUAL_2912_SOURCE"\nSOURCE_BYTES=0\nNATIVE_BYTES=0\nUNITS=0\nNATIVE_PROCESSES=0',1),
('NATIVE="ef8d53ccdbaeb18a9b05e6c181118db970ed6d69d15e6ab17e0c7f763c6e86c9"','NATIVE="PENDING_ACTUAL_2912_ELF"',1),
('PARENT="c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556"','PARENT="07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6"',1),
('COMPOSER="674281d7b3e606afbba6ea4eb41c7af82e7e2c3cf4821c09f06d2906c3fe7f96"','COMPOSER="PENDING_ACTUAL_FROZEN_COMPOSER"',1),
('BUILDER="b3fc2d17aa82553a547d3a0c0d36726a6785444ebbb821f2f296d31962129729"','BUILDER="7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a"',1),
('KERNELS="660d43722de5e2f3f699562df961b634eb638645c297af14d21cd70db8bc68d5"','KERNELS="PENDING_ACTUAL_EMITTED_KERNEL"',1),
('heptatorch.typed-leaf-four-axis2904.build.v1','heptatorch.typed-leaf-five-axis2912.build.v1',1),
('top["functions"]==2904 and top["units"]==55 and top["native_processes"]==56','top["functions"]==2912 and top["units"]==UNITS and top["native_processes"]==NATIVE_PROCESSES',1),
('"complete fixed actual2904 cold identity"','"complete fixed actual2912 cold identity"',1),
('dict(bytes=10952704,sha256=NATIVE)','dict(bytes=NATIVE_BYTES,sha256=NATIVE)',1),
('dict(bytes=9536677,sha256=SOURCE)','dict(bytes=SOURCE_BYTES,sha256=SOURCE)',1),
('top["parent"]["bytes"]==9470918','top["parent"]["bytes"]==9536677',1),
('"whole exact frozen2895 parent"','"whole exact frozen2904 parent"',1),
('"1d19c94fb56999e44a423a05a864deeef5096680b635467a64dac94e9d7f8cb9"','"b1fb48d52d82136f4998a3fbc224b785f10ec352f1aec50f66e8581340d50c6b"',1),
('quadleaf2904','pentaleaf2912',4),
('functions=2904,units=55,prefix="hialeafquad2904"','functions=2912,units=UNITS,prefix="hialeafpenta2912"',1),
('admission["status"]=="PASS_COMPLETE_ACTUAL2895_SOURCE_INVERSE_ONLY"','admission["status"]=="PASS_COMPLETE_ACTUAL2904_AND2895_SOURCE_INVERSES_ONLY"',1),
('and admission["complete_parent_source_inverse"] is True','and admission["complete_parent_source_inverse"] is True\n         and admission["complete_2895_ancestor_source_inverse"] is True',1),
('["quadleaf2895_pair_collision","quadleaf2895_unique","quadleaf2895_geometry","quadleaf2895_axis","quadleaf2895_plan","quadleaf2895_decode","quadleaf2895_previous_geometry","quadleaf2895_previous_plan","quadleaf2895_previous_decode"]','["pentaleaf2904_unique","pentaleaf2904_geometry","pentaleaf2904_axis","pentaleaf2904_plan","pentaleaf2904_decode","pentaleaf2904_previous_geometry","pentaleaf2904_previous_plan","pentaleaf2904_previous_decode"]',1),
('"entire original2895 source inverse and exact modification population"','"both entire original2904 and2895 source inverses and exact modification population"',1),
('PASS_COMPLETE_TYPED_LEAF_FOUR_AXIS2904_BUILD_BINDING','PASS_COMPLETE_TYPED_LEAF_FIVE_AXIS2912_BUILD_BINDING',1),
('functions=2904,source_sha256=SOURCE,native_sha256=NATIVE,objects=55,\n        native_processes=56','functions=2912,source_sha256=SOURCE,native_sha256=NATIVE,objects=UNITS,\n        native_processes=NATIVE_PROCESSES',1),
('exact_source_reconstructed=True,independent_complete_parent_byte_inverse=True,','exact_source_reconstructed=True,independent_complete_parent_byte_inverse=True,\n        independent_complete_2895_ancestor_byte_inverse=True,',1)]
need(change(basis,edits)==draft,'complete draft independent forward');inverse(draft,edits,basis)
frozen_edits=[
('SOURCE="PENDING_ACTUAL_2912_SOURCE"','SOURCE="d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033"',1),
('SOURCE_BYTES=0','SOURCE_BYTES=9621655',1),('NATIVE_BYTES=0','NATIVE_BYTES=11034624',1),
('UNITS=0','UNITS=55',1),('NATIVE_PROCESSES=0','NATIVE_PROCESSES=56',1),
('NATIVE="PENDING_ACTUAL_2912_ELF"','NATIVE="9b4a37157ad9bbd072298dc2147d224e3a8dcc25701cfbaae9b257ccc713bdcd"',1),
('COMPOSER="PENDING_ACTUAL_FROZEN_COMPOSER"','COMPOSER="cd343623b284d92a866165923cdc4e3702f493a64a443e61a30d39caece06a77"',1),
('KERNELS="PENDING_ACTUAL_EMITTED_KERNEL"','KERNELS="d215d9ccbcadbb23adc6b9d45312716d9a2225349247ea360daae5b4297cf868"',1)]
frozen=change(draft,frozen_edits);inverse(frozen,frozen_edits,draft);ast.parse(frozen)
TEST.mkdir(parents=True,exist_ok=False);(TEST/'binding.py').write_text(frozen)
save(TEST/'binding-source-inverse.json',dict(schema='heptatorch.five-axis2912.complete-original-binding-source-inverse.v1',
 original=pin(basis.encode()),draft=pin(draft.encode()),frozen=pin(frozen.encode()),
 original_to_draft_edits=[dict(before=a,after=b,count=c)for a,b,c in edits],
 draft_to_actual_identity_edits=[dict(before=a,after=b,count=c)for a,b,c in frozen_edits],
 complete_original_source_byte_inverse=True,original_full_native_object_process_source_input_and_unchanged_artifact_predicates_preserved=True,
 observed_first_actual_cold_source_and_native_constants_only=True,native_application_executed=False))
for name in ['tools/current_runtime/linker_image16_v1/application_reader.py','tests/native_extensions_v3/cold_pair.py']:
 p=REPO/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(SOURCE/'repository'/name,p)
run_basis=(SOURCE/'repository/tests/typed_leaf_four_axis2895_v1/run-four.py').read_text()
run_draft=(ROOT/'draft/run-five-draft.py').read_text()
run_edits=[
('all 4 four-active-axis leaf sessions','all 4 five-active-axis leaf sessions',1),
("FIXTURE_SHA='ee14634515e3babe11fd423342ca01d167d36153fbdda81da061b453053bc6cf'","FIXTURE_SHA='b9b43a9e40f7a1e8170b4cf5895c42748086df79093b9a2303806bdc315ad635'",1),
("BINDING_SHA='9b5039fc8307ed8f6d407cc3b23502c22355ef6ffe2ca8a49fac2abe94af23d2'","BINDING_SHA='PENDING_ACTUAL_FROZEN_BINDING'",1),
("BUILDER_SHA='b3fc2d17aa82553a547d3a0c0d36726a6785444ebbb821f2f296d31962129729'","BUILDER_SHA='7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a'",1),
('quadleaf2904','pentaleaf2912',2),('PASS_FOUR_ACTIVE_LEAF4_NATIVE_LIFECYCLE','PASS_FIVE_ACTIVE_LEAF4_NATIVE_LIFECYCLE',1),
('PASS_ACTUAL2904_FOUR_ACTIVE4_COMPLETE_NATIVE_PREDICATES','PASS_ACTUAL2912_FIVE_ACTIVE4_COMPLETE_NATIVE_PREDICATES',1),
('FAIL_FOUR_ACTIVE4_COMPLETE_NATIVE_SUPERVISOR','FAIL_FIVE_ACTIVE4_COMPLETE_NATIVE_SUPERVISOR',1)]
need(change(run_basis,run_edits)==run_draft,'whole original native supervisor forward');inverse(run_draft,run_edits,run_basis)
binding_sha=pin(frozen.encode())['sha256']
last=[("BINDING_SHA='PENDING_ACTUAL_FROZEN_BINDING'","BINDING_SHA='"+binding_sha+"'",1)]
run_frozen=change(run_draft,last);inverse(run_frozen,last,run_draft);ast.parse(run_frozen)
(TEST/'run-five.py').write_text(run_frozen)
save(TEST/'run-five-source-inverse.json',dict(schema='heptatorch.five-axis2912.complete-original-four-supervisor-inverse.v1',
 original=pin(run_basis.encode()),draft=pin(run_draft.encode()),frozen=pin(run_frozen.encode()),
 original_to_draft_edits=[dict(before=a,after=b,count=c)for a,b,c in run_edits],
 draft_to_actual_identity_edits=[dict(before=a,after=b,count=c)for a,b,c in last],
 complete_original_source_byte_inverse=True,all_four_helper_pins_and_original900_second_deadline_preserved=True,
 original_numerical_Version_physical_storage_Owner_retained_release_predicates_unchanged=True,
 native_application_executed=False))
print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_NATIVE_BINDER_AND_SUPERVISOR_BYTE_INVERSES',
 binding=pin(frozen.encode()),run_five=pin(run_frozen.encode()),old_reader_inverse_edits=len(edits),
 actual_identity_only_edits=len(frozen_edits))),flush=True)
