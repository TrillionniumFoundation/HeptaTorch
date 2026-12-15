#!/usr/bin/env python3
"""Read-only final binding of actual SOURCE/cold, original36 native/pure, and full official36 comparison."""
from pathlib import Path
import argparse,hashlib,json,os,sys,types
HERE=Path(__file__).resolve().parent
DERIVE={"bytes":9061,"sha256":"3231e42eab3ef43aec0638ed3457e0401b0a6735897312cd83f6cf092670d715","git_blob_sha1":"6d984d217caa0edeaaaf0cc82a994999a70d4822"}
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
 d=module(HERE/'derive.py',DERIVE,'saved2090_original36_final_stage')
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
 need(native['status']=='PASS_NATIVE_BYTES_VERSION_AND_EIGHT_OWNER_TABLES_ONLY'
      and native['completed_cases']==native['original_plan_cases']==36 and native['complete_plan_run']is True
      and native['errors']==[]and native['process_no_forced_cleanup']is True
      and(native['frames'],native['owners'],native['snapshots'],native['snapshot_fields'],native['alias_relations'],native['controls'])==
      (1332,4032,756,12852,396,540),'complete original36 actual native result')
 need(pure['status']==native_proof['status']=='PASS_FULL_NATIVE_RECORD_REPLAY_ONLY'
      and pure['counts']==native_proof['counts']
      and pure['elf_sha256']==native_proof['elf_sha256']==elf['sha256']
      and pure['source_sha256']==binding['source']['sha256']
      and pure['native_executed']is False and pure['Torch_executed']is False,
      'complete independent original native replay and comparison replay agree')
 expected=dict(cases=36,upstream_errors=0,timeline_snapshots=756,timeline_fields=12852,
  relationships=396,relationship_fields=1584,saved_events=288,saved_snapshot_fields=3672,
  saved_scalar_fields=288,mismatch_accesses=72)
 need(comparison['status']=='PASS_FINITE_NATIVE_REFERENCE_SAVED36'
      and comparison['counts']==expected and comparison['difference_count']==0 and diff==[]
      and comparison['native_source_sha256']==binding['source']['sha256']
      and comparison['native_elf_sha256']==elf['sha256'],'complete strict36 actual cross-implementation comparison')
 need(reference['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION'
      and reference['wheel_members']==reference_proof['wheel_members']==12567
      and reference_proof['counts']==dict(cases=36,lifetimes=36,success=36,errors=0,
        checkpoints=468,snapshots=756,fields=12852,saved_events=288),
      'original36 official custody and exact complete finite population')
 need(comparison['normalize_version']is False and comparison['normalize_layout']is False
      and comparison['normalize_alias_direction']is False
      and comparison['separate19_controls_not_in_denominator']is True
      and comparison['full_SavedVariable_or_autograd_qualification']is False,
      'no removed comparison fields or transferred general qualification')
 for path,wanted in records.items():need(d.read(Path(path))[1]==wanted,'all complete original evidence inputs unchanged')
 result=dict(schema='heptatorch.saved2090.original36.integrated-result.v1',
  status='PASS_FORMAL_SOURCE_TWO_COLD_ORIGINAL36_NATIVE_PURE_AND_OFFICIAL_FULL17',
  source=binding['source'],actual_elf=elf,functions=2090,units=38,compile_link_processes=78,
  equal_complete_artifacts=120,native_cases=36,native_frames=1332,native_owners=4032,
  original36_comparison=expected,whole_120_current_binding_rechecked=True,
  entire_original_36_input_plan_unchanged=True,all13_checkpoints_and_saved_events_preserved=True,
  complete_four_directional_relation_fields=True,private_members=12567,
  complete_source_and_private_custody_unchanged=True,full_evidence=records,
  derived_source_manifest=derived['generated_sources'],
  original_mismatch_exception_count=len(comparison['original_mismatch_exceptions']),
  weak_liveness_originals=comparison['original_weak_liveness_observations'],
  no_version_layout_or_identity_normalization=True,separate_controls19_not_counted=True,
  general_SavedVariable_or_autograd_qualification=False,integrator_native_executed=False,
  integrator_Torch_executed=False)
 need(result['original_mismatch_exception_count']==72,'all actual Version mismatch exceptions retained')
 need(not a.output.exists(),'fresh complete integrated result')
 with a.output.open('x')as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
