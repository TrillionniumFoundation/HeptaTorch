#!/usr/bin/env python3
"""Final read-only admission of same-run2115/native16/pureV2 and independent raw official16."""
from pathlib import Path
import argparse,hashlib,json,os,sys,types
HERE=Path(__file__).resolve().parent
DERIVE={'bytes': 9124, 'sha256': 'e919d80d5f9026a42928a4c942cd83b377081f0c5190c3e259c3fed4490fe7ba', 'git_blob_sha1': '6f012efd6b642362b7a031dae7165980713989b7'}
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
 d=module(HERE/'derive.py',DERIVE,'saved_original2115_original16_final_stage')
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
 need(native['status']=='PASS_NATIVE_ORIGINAL_TENSOR_AND_EIGHT_OWNER_TABLES_ONLY'
      and native['completed_cases']==native['original_plan_cases']==16 and native['complete_plan_run']is True
      and native['errors']==[]and native['process_no_forced_cleanup']is True
      and(native['frames'],native['owners'],native['snapshots'],native['snapshot_fields'],native['alias_relations'],native['controls'])==
      (776,2472,392,6664,160,336),'all original16 lifetimes and all336 native controls')
 need(pure['status']==native_proof['status']=='PASS_FULL_NATIVE_RECORD_REPLAY_ONLY'
      and pure['counts']==native_proof['counts']
      and pure['elf_sha256']==native_proof['elf_sha256']==elf['sha256']
      and pure['source_sha256']==native_proof['source_sha256']==binding['source']['sha256']
      and pure['native_executed']is False and pure['Torch_executed']is False,
      'complete independent original native replay and comparison replay agree')
 expected=dict(cases=16,upstream_errors=0,checkpoints=304,timeline_snapshots=392,timeline_fields=6664,
  relationships=160,relationship_fields=640,saved_events=128,saved_snapshot_fields=1632,saved_scalar_fields=144,
  mismatch_accesses=32,tensor_identity_relations=392,storage_identity_relations=392,saved_identity_relations=96,
  public_unpacks=80,public_unpack_fields=240,private_only_phases=32,storage_lifetime_relations=320)
 need(comparison['status']=='PASS_FINITE_RAW_SAVEDORIGINAL16'
      and comparison['counts']==expected and comparison['difference_count']==0 and diff==[]
      and comparison['native_source_sha256']==binding['source']['sha256']
      and comparison['native_elf_sha256']==elf['sha256'],'complete actual raw16 cross-implementation comparison')
 need(reference['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION'
      and reference['wheel_members']==reference_proof['wheel_members']==12567
      and reference_proof['counts']==dict(cases=16,lifetimes=16,success=16,errors=0,
        checkpoints=304,snapshots=392,fields=6664,saved_events=128,public_accesses=80),
      'original raw16 official custody and exact complete finite population')
 for key in ('normalize_version','normalize_layout','normalize_alias_direction','runtime_numeric_addresses_compared',
             'public_unpack_explicit_detach','full_SavedVariable_or_autograd_qualification','detached219_qualification_transferred'):
  need(comparison[key]is False,('no normalization, detached qualification or cross-runtime addresses',key))
 for key in ('raw_TensorImpl_identity_compared_as_within_run_relations',
             'native_original_UID_and_saved_private_retention_checked','original16_plan_unchanged',
             'all336_native_controls_preserved','weak_python_objects_have_no_claimed_native_identity_equivalence'):
  need(comparison[key]is True,('whole finite identity and control boundary',key))
 for path,wanted in records.items():need(d.read(Path(path))[1]==wanted,'all complete original evidence inputs unchanged')
 result=dict(schema='heptatorch.saved_original2115.original16.integrated-result.v1',
  status='PASS_FORMAL_SOURCE_TWO_COLD_RAW_ORIGINAL16_NATIVE_PURE_AND_OFFICIAL_FULL17',
  source=binding['source'],actual_elf=elf,functions=2115,units=39,compile_link_processes=80,
  equal_complete_artifacts=123,native_cases=16,native_frames=776,native_owners=2472,
  original16_comparison=expected,whole_123_current_binding_rechecked=True,
  entire_original_16_input_plan_unchanged=True,all19_checkpoints_and128_saved_events_preserved=True,
  complete160_four_directional_relation_fields=True,private_members=12567,
  complete_source_and_private_custody_unchanged=True,full_evidence=records,
  derived_source_manifest=derived['generated_sources'],
  original_mismatch_exception_count=len(comparison['original_mismatch_exceptions']),
  weak_liveness_originals=comparison['original_weak_liveness_observations'],
  raw_identity_originals=comparison['original_raw_identity_observations'],
  no_version_layout_or_identity_normalization=True,detached219_qualification_transferred=False,
  general_SavedVariable_or_autograd_qualification=False,integrator_native_executed=False,integrator_Torch_executed=False)
 need(result['original_mismatch_exception_count']==32,'all actual Version mismatch exceptions retained')
 need(not a.output.exists(),'fresh complete integrated result')
 with a.output.open('x')as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
