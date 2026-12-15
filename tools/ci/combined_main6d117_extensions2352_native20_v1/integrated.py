#!/usr/bin/env python3
"""Final read-only admission of same-run60001/native20/pure and independent raw AD-leaf20."""
from pathlib import Path
import argparse,hashlib,json,os,sys,types
HERE=Path(__file__).resolve().parent
DERIVE={'bytes': 9792, 'sha256': '189cc3d89d9b8ec4d46c5003a5db78604e7f94c52472156a42a81ad6f4d291f9', 'git_blob_sha1': '3d54e409c5005fb3708fcfe158ee2ec6352786d7'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def module(path,expected,name):
 raw=Path(path).read_bytes();need(pin(raw)==expected,'whole exact final stage generator')
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 p=argparse.ArgumentParser()
 for key in ('derived','native','pure','reference','comparison','sources-before','sources-after','private-after','output'):
  p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated full evidence integration')
 d=module(HERE/'derive.py',DERIVE,'saved_adleaf60001_main2352_original20_final_stage')
 records={}
 def read(path):
  raw,row=d.read(Path(path));key=str(Path(path).resolve(strict=True))
  need(key not in records or records[key]==row,'same entire physical input')
  records[key]=row;return raw
 def obj(path):return json.loads(read(path))
 derived,context=d.verify_existing(a.derived)
 binding=derived['actual_binding'];elf=binding['actual_elf']
 before=obj(a.sources_before);after=obj(a.sources_after)
 need(before==after,'complete code/interpreter source census stable through all stages')
 native=obj(a.native/'report.json');pure=obj(a.pure/'report.json')
 comparison=obj(a.comparison/'report.json');diff=obj(a.comparison/'differences.json')
 native_proof=obj(a.comparison/'native-proof.json');reference_proof=obj(a.comparison/'reference-proof.json')
 reference=obj(a.reference/'report.json')
 install_before=obj(a.reference/'installation-before.json')
 install_after=obj(a.reference/'installation-after.json');post=obj(a.private_after)
 need(install_before==install_after==post,'complete12567 private installation unchanged before/after entire integration')
 need(native['status']=='PASS_NATIVE_ADLEAF_OWNER_ONLY'
      and native['completed_cases']==native['original_plan_cases']==20 and native['complete_plan_run']is True
      and native['errors']==[]and native['process_no_forced_cleanup']is True
      and(native['frames'],native['owners'],native['snapshots'],native['snapshot_fields'],native['alias_relations'],native['controls'])==
      (1320,4220,2670,45390,5165,620),'all original20 AD lifetimes and all620 native controls')
 need(pure['status']==native_proof['status']=='PASS_FULL_NATIVE_RECORD_REPLAY_ONLY'
      and pure['counts']==native_proof['counts']
      and pure['elf_sha256']==native_proof['elf_sha256']==elf['sha256']
      and pure['source_sha256']==native_proof['source_sha256']==binding['source']['sha256']
      and pure['native_executed']is False and pure['Torch_executed']is False,
      'complete independent original native replay and comparison replay agree')
 expected=dict(cases=20,upstream_errors=0,checkpoints=670,timeline_snapshots=2670,timeline_fields=45390,
  relationships=5165,relationship_fields=20660,saved_events=200,saved_snapshot_fields=2040,saved_scalar_fields=240,
  mismatch_accesses=80,tensor_identity_relations=2670,storage_identity_relations=2670,saved_identity_relations=120,
  public_unpacks=80,public_unpack_fields=240,private_only_phases=40,storage_lifetime_relations=690,
  backward_calls=70,gradient_accesses=70)
 expected_gradients=dict(observations=1030,present=830,absent=200,snapshot_fields=14110,
  public_identity_relations=4425,public_relation_fields=17700,binding_identity_relations=170,
  binding_relation_fields=680,gradient_access_fields=1190,backward_leaf_fields=2380)
 need(comparison['status']=='PASS_FINITE_RAW_SAVED_ADLEAF20'
      and comparison['counts']==expected and comparison['gradient_counts']==expected_gradients
      and comparison['difference_count']==0 and diff==[]
      and comparison['native_source_sha256']==binding['source']['sha256']
      and comparison['native_elf_sha256']==elf['sha256'],'complete actual raw20 AD/gradient cross-implementation comparison')
 need(reference['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION'
      and reference['wheel_members']==reference_proof['wheel_members']==12567
      and reference_proof['counts']==dict(cases=20,lifetimes=20,success=20,errors=0,
        checkpoints=670,snapshots=2670,fields=45390,saved_events=200,public_accesses=80,
        backward_calls=70,gradient_accesses=70),
      'original raw20 official custody and exact complete finite population')
 for key in ('normalize_version','normalize_layout','normalize_alias_direction','runtime_numeric_addresses_compared',
             'public_unpack_explicit_detach','full_SavedVariable_or_autograd_qualification',
             'old228_or_noAD16_or_detached219_qualification_transferred'):
  need(comparison[key]is False,('no normalization, old qualification or cross-runtime addresses',key))
 for key in ('raw_TensorImpl_identity_compared_as_within_run_relations',
             'native_original_UID_saved_private_retention_and_gradient_ownership_checked','original20_plan_unchanged',
             'all620_native_controls_preserved','actual_gradient_fields_and_simultaneous_identity_relations_compared',
             'weak_python_objects_have_no_claimed_native_identity_equivalence',
             'native_record_replayed','reference_record_replayed'):
  need(comparison[key]is True,('whole finite identity and control boundary',key))
 weak=comparison['original_weak_liveness_observations']
 need(len(weak)==20 and all(row['final_storage_expired']is True
      and all(x is False for x in row['final_tensor_weak_liveness'].values())
      and all(x is False for x in row['final_holder_weak_liveness'].values())for row in weak),
      'all actual reference public and Saved-holder weak roles are gone at final cleanup; no HIA Python objects are invented')
 for path,wanted in records.items():need(d.read(Path(path))[1]==wanted,'all complete original evidence inputs unchanged')
 result=dict(schema='heptatorch.saved_adleaf60001_main2352.original20.integrated-result.v1',
  status='PASS_FORMAL_SOURCE_TWO_COLD_RAW_ADLEAF20_NATIVE_PURE_AND_OFFICIAL_FULL17',
  source=binding['source'],actual_elf=elf,functions=2352,wire=60001,units=42,compile_link_processes=86,
  equal_complete_artifacts=132,native_cases=20,native_frames=1320,native_owners=4220,
  original20_comparison=expected,actual_gradient_comparison=expected_gradients,
  whole_132_current_binding_rechecked=True,entire_original_20_input_plan_unchanged=True,
  all670_checkpoints_200_reference_saved_events_260_native_saved_events_preserved=True,
  complete5165_four_directional_relation_fields=True,private_members=12567,
  complete_source_and_private_custody_unchanged=True,full_evidence=records,
  derived_source_manifest=derived['generated_sources'],
  original_mismatch_exception_count=len(comparison['original_mismatch_exceptions']),
  weak_liveness_originals=weak,raw_identity_originals=comparison['original_raw_identity_observations'],
  no_version_layout_or_identity_normalization=True,old228_noAD16_detached219_qualification_transferred=False,
  general_SavedVariable_or_autograd_qualification=False,integrator_native_executed=False,integrator_Torch_executed=False)
 need(result['original_mismatch_exception_count']==80,'all actual Version mismatch exceptions retained')
 need(not a.output.exists(),'fresh complete integrated result')
 with a.output.open('x')as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
