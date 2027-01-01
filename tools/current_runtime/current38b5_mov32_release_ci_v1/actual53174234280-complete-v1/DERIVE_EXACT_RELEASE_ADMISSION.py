#!/usr/bin/env python3
"""Explicitly derive the completed original CI reader for the exact38b5 release."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R.parent/'ci53162950886-complete-custody-v1/ADMIT_MOV32_CI.v3.py'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 before=OLD.read_text();assert pin(before.encode())['sha256']=='63a4749b626c4507ba8c61ed24ac5c60be14a5dad30c4e31ab99f90b41ba8a40'
 after=before;edits=[]
 def edit(left,right,count=None):
  nonlocal after
  offsets=[];pos=0
  while True:
   at=after.find(left,pos)
   if at<0:break
   offsets.append(at);pos=at+len(left)
  assert offsets and (count is None or len(offsets)==count),(left,len(offsets),count)
  newer=after.replace(left,right)
  edits.append({'before':left,'after':right,'count':len(offsets),'before_offsets':offsets,'after_offsets':[p+i*(len(right)-len(left)) for i,p in enumerate(offsets)]})
  after=newer
 def constant(name,value):
  old=next(x for x in after.splitlines() if x.startswith(name+'='))
  edit(old,name+'='+json.dumps(value,separators=(',',':')),1)
 for a,b in [('53162950886','53174234280'),('18411711313','18414762781'),('164627436406','164663039937'),('2102104c19e2e525e7dd509d05b7cb994b27c948','0cca47e692398f3170d7521410202bf260cbc10b'),('582','588'),('192479190','192385639'),('26763','26768'),('8487','8490'),('466080','466176'),('470176','470272'),('33332276','33339989'),('50679842','50370719')]:edit(a,b)
 constant('ORIGINAL','/home/runner/work/_temp/heptatorch-current38b5-mov32-release-v1-53174234280-1/')
 constant('ARCHIVE',{'bytes':35457057,'sha256':'058aab88c4bd94785793d41a36885795edd0853ef90f0beb0abbc3d1e879b912','git_blob_sha':'a8ee23ef471c2a28aab42462f77bd4078a30863c'})
 constant('CENSUS',{'bytes':545649,'sha256':'f88e2e34b30d25340aad6ac533c38c8209e530a45ae0cffb1e28cc69d598f37d'})
 constant('SOURCE',{'bytes':15866790,'sha256':'38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac'})
 image={'bytes':16441344,'sha256':'0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d'}
 constant('BASE_IMAGE',image);constant('IMAGE',image)
 constant('BASE_PROFILE',{'bytes':118015,'sha256':'e36b3a17e0f6aab92e1bf447cb21d31fc664f621c8777a9d40e6b276397160e0'})
 constant('PROFILE',{'bytes':118015,'sha256':'9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3'})
 constant('PACKED',{'bytes':411886,'sha256':'7a4351c4488d5292ffaa3882fdbc09d5749957a5f642eac8721f5c31e459540e'})
 constant('DECODED',{'bytes':4100174,'sha256':'badc895fc06a0fc74a2a1a7a4f97835c2eaa1374a3be2d3e2c8a55a996cc661c'})
 constant('COUNTS',{'functions':4540,'blocks':44504,'instructions':210332,'units_planned':64})
 for a,b in [
 ('list(range(1,13))+[24,25]','list(range(1,14))+[26,27]'),
 ('heptatorch.mov32.explicit88f4-preparation.v1','heptatorch.current38b5-mov32.explicit-release-preparation.v1'),
 ('compiler_mov32_native65_once_v1','current38b5_mov32_release_ci_v1'),
 ('/MOV32_CI.py','/RELEASE_CI.py'),
 ('current88f4_release_v1','current38b5_mov32_release_v1'),
 ('24213','28209'),('19a80409007ee9000c9903d179692ba3568e29191a7ff108e44b9effa5c32d9d','c519c977795b959c4ec890244a154cd622559c328731df88b61af72a0a6e7650'),
 ('len(checkout["all_inputs"])==78','len(checkout["all_inputs"])==88'),
 ('full78 checkout','full88 checkout'),
 ('CHECK_MOV32_CI_PREFLIGHT.py','CHECK_RELEASE_CI_PREFLIGHT.py'),
 ('heptatorch-88f4-mov32-native65-once-v1.yml','heptatorch-current38b5-mov32-release-four-stage-once-v1.yml'),
 ('len(preflight["complete_four_control_inverses"])==4','len(preflight["complete_five_control_inverses"])==5'),
 ('7cc449f3c2300824b43bd5c14e380a5a24354fe1f207731311cea6913940ca64','073a6beb3ea142e3d6647528b7605e9a3772be3f5bd3d751ec4302e835041176')]:edit(a,b)
 edit('old_profile=A.raw("preparation/installed/package/PROFILE.json",BASE_PROFILE);new_profile=A.raw("preparation/package/PROFILE.json",PROFILE);profile=parse(new_profile)',
      'installed_profile=A.raw("preparation/installed/package/PROFILE.json",PROFILE);new_profile=A.raw("preparation/package/PROFILE.json",PROFILE);profile=parse(new_profile)\n    need(installed_profile==new_profile and d["all113_installed_package_bytes_preserved"]is True,"entire113 installed package retained without mutation")\n    equal(d["retained_historical_before_profile"],BASE_PROFILE,"historical compiler profile remains a separate identity")\n    need(A.raw(A.bind(d["installed_profile"],"preparation/installed-profile"))==new_profile,"installed profile row exactly bound")\n    need(A.raw(A.bind(d["installed_release_image"],"preparation/installed-release-image"),IMAGE)==A.raw("preparation/installed/bin/heptatorch",IMAGE),"exact complete installed release image")',1)
 edit('if name!="tools/current_runtime/build.py":need(old==new,"whole unchanged source/client/inspector "+name)',
      'need(old==new,"whole unchanged source/client/builder/inspector "+name)',1)
 edit('relation_summary=profile_relation(relation,old_profile,new_profile,A.raw("preparation/installed/package/tools/current_runtime/build.py"),A.raw("preparation/package/tools/current_runtime/build.py"))',
      'historical_profile=relation["before_profile_complete_utf8"].encode();historical_builder=relation["before_builder_complete_utf8"].encode()\n    relation_summary=profile_relation(relation,historical_profile,new_profile,historical_builder,A.raw("preparation/package/tools/current_runtime/build.py"))\n    relation_summary.update(all113_installed_bytes_preserved=True,historical_before_profile_is_installed_profile=False)\n    equal(short(pin(historical_profile)),BASE_PROFILE,"whole retained historical profile")\n    equal(release["source_profile"],PROFILE,"installed release exact source profile")\n    equal(release["source_compiler_binding_profile"],PROFILE,"installed release exact tool-bound profile")',1)
 edit('{"ENTRY.py","SUPERVISED65.py","MACHINE64.py","CI.py","CHECK_COMPLETE_ORIGINAL_HEADER.py"}',
      '{"ENTRY.py","SUPERVISED65.py","MACHINE64.py","CI.py","CHECK_COMPLETE_ORIGINAL_HEADER.py","ADMIT_CURRENT_CI.py"}',1)
 edit('"all five complete controls"','"all six complete controls"',1)
 edit('for x in preflight["updated_profile_metadata_negative_controls"]+preflight["real_relation_negative_controls"]:need(x["rejected"]is True,"original real preflight rejection retained")',
      'need(len(preflight["whole_image_rejection_controls"])==9 and preflight["whole_image_positive"]["whole_bytes_equal"]is True,"all original full-image preflight controls")\n    for x in preflight["updated_profile_metadata_negative_controls"]+preflight["real_relation_negative_controls"]+preflight["whole_image_rejection_controls"]:need(x["rejected"]is True,"original real preflight rejection retained")',1)
 edit('for name in("ENTRY.py","SUPERVISED65.py","MACHINE64.py","CHECK_COMPLETE_ORIGINAL_HEADER.py"):A.raw',
      'for name in("ENTRY.py","SUPERVISED65.py","MACHINE64.py","CHECK_COMPLETE_ORIGINAL_HEADER.py","ADMIT_CURRENT_CI.py"):A.raw',1)
 edit('need(installed!=fresh and len(installed)-len(fresh)==327680 and CAPS["image_bytes"]-len(fresh)==335872,"distinct complete old base and new MOV32 image; measured exact page reduction")',
      'need(installed==fresh and len(fresh)==16441344 and CAPS["image_bytes"]-len(fresh)==335872,"entire fresh original65 image equals the exact installed release image")\n    final_detail=admit_final(A,stages,proof_summary,prep)',1)
 edit('"dual_relation_rejection_controls":dual}))','"dual_relation_rejection_controls":dual,"original_final_readback":final_detail}))',1)
 edit('"old_installed_base_image":BASE_IMAGE','"installed_release_image":BASE_IMAGE',1)
 edit('"new_fresh_image_equal_installed_old_base":False','"whole_fresh_image_equal_installed":True',1)
 edit('"actual_image_reduction_bytes":327680','"actual_image_difference_from_installed_bytes":0',1)
 edit('"all_four_original_stream_pairs_fully_hashed":True','"all_four_original_stream_pairs_fully_hashed":True,"original_final90CPU120wall2GiB_verified":True,"actual_final_report_metadata_mutants_rejected":12',1)
 edit('heptatorch.actual-mov32-ci53174234280.independent-admission.v1','heptatorch.actual-exact38b5-release-ci53174234280.independent-admission.v1',1)
 edit('PASS_COMPLETE_ORIGINAL_MOV32_CI_READ_ONLY_ADMISSION','PASS_COMPLETE_ORIGINAL_EXACT38B5_RELEASE_CI_READ_ONLY_ADMISSION',1)
 addon=(R/'EXACT_RELEASE_ADMISSION_ADDITIONS.py').read_text()
 assert pin(addon.encode())['sha256']=='ba136414e41af882483d39b63076a75f8049cd411693269bf987120e0ee63986'
 edit('def main():\n',addon+'\ndef main():\n',1)
 inverse=after
 for e in reversed(edits):
  for at in reversed(e['after_offsets']):
   assert inverse[at:at+len(e['after'])]==e['after']
   inverse=inverse[:at]+e['before']+inverse[at+len(e['after']):]
 assert inverse==before
 ast.parse(after)
 old_ast,new_ast=ast.parse(before),ast.parse(after)
 old_functions={n.name:ast.get_source_segment(before,n) for n in old_ast.body if isinstance(n,ast.FunctionDef)}
 new_functions={n.name:ast.get_source_segment(after,n) for n in new_ast.body if isinstance(n,ast.FunctionDef)}
 preserved=('machine_records','independent_paths','verify_executed_builder','original_process','admit_toolchain','admit_native','check_stage_contract','checked_properties','rejection_controls','dual_relation_refusals','profile_relation','local_original_process')
 assert all(old_functions[n]==new_functions[n] for n in preserved)
 with (R/'ADMIT_EXACT_RELEASE_CI.py').open('xb') as f:f.write(after.encode())
 relation={'schema':'heptatorch.ci53174234280.complete-independent-admission-source-relation.v1','before':pin(before.encode()),'after':pin(after.encode()),'before_complete_utf8':before,'after_complete_utf8':after,'edits':edits,'whole_forward_and_reverse_equal':True,'inverse_uses_recorded_full_substring_offsets':True,'complete_unchanged_computational_functions':list(preserved),'no_archived_controller_or_original_model_executed':True,'new_final_read_only_join_and12_metadata_rejections':pin(addon.encode())}
 with (R/'ADMISSION_FULL_DERIVATION.json').open('xb') as f:f.write(enc(relation))
 print(json.dumps({'status':'PASS_COMPLETE_EXPLICIT_ADMISSION_DERIVATION','code':pin(after.encode()),'unchanged_full_functions':list(preserved),'exact_edits':len(edits)},sort_keys=True))
if __name__=='__main__':main()

