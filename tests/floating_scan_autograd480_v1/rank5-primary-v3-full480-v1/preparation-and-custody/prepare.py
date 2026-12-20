#!/usr/bin/env python3
"""Bind the unchanged full480 observer to actual Primary v3 six-report custody."""
import ast,hashlib,importlib.util,json,os,shutil,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASIS=Path('/run/heptatorch-scan3924-audit-tail480-desktop-layout-actual-v1/controller-v2')
OLD=Path('/run/heptatorch-scan3924-primary-diagnostic-v1')
PAIR=Path('/tmp/HeptaTorch-scan3924-rank5-view-audit-H-v3/paired-native-v3-resume-v1')
REFERENCE=OLD/'independent-recovery-v1/originals/reference/scan-ad-report.json'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
def edits(raw,rows):
 before=raw;value=raw.decode();proof=[]
 for a,b in rows:
  need(value.count(a)==1,'unique whole edit anchor '+a[:100]);value=value.replace(a,b,1);proof.append(dict(before=a,after=b))
 after=value.encode()
 for row in reversed(proof):
  need(value.count(row['after'])==1,'unique reverse anchor');value=value.replace(row['after'],row['before'],1)
 need(value.encode()==before,'complete inverse')
 return after,dict(basis=pin(before),derived=pin(after),edits=proof)
def assignment(name,p):return name+'='+repr(p)
def main():
 os.umask(0o022)
 controller=ROOT/'controller';controller.mkdir(exist_ok=False)
 shutil.copytree(BASIS,controller/'basis')
 for name in ('observer','pure'):shutil.copytree(OLD/name,ROOT/name)
 reports={n:json.loads((PAIR/n).read_bytes())for n in('paired.json','complete-source.json','complete-source-parent-v2.json','complete-source-parent-v2-parent.json','native-first/build.json','native-second/build.json')}
 pair=reports['paired.json'];proof=reports['complete-source.json'];parent=reports['complete-source-parent-v2.json'];grandparent=reports['complete-source-parent-v2-parent.json']
 pins={k:pin((PAIR/n).read_bytes())for k,n in dict(paired='paired.json',source_proof='complete-source.json',parent_source_proof='complete-source-parent-v2.json',grandparent_source_proof='complete-source-parent-v2-parent.json',first_build='native-first/build.json',second_build='native-second/build.json').items()}
 pins.update(image=pair['native'],source=pair['source'],projected=pair['projected_source'])
 need(pins['paired']==dict(bytes=102872,sha256='52658ef7af58fd45e873d05952402012f246a9a0012f79c318deab50c0bfae27'),'formal Primary paired original')
 need(pin(REFERENCE.read_bytes())==dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2'),'whole fixed reference')
 binding=dict(schema='scan3924.rank5.primary-binding.v3',scope='PRIMARY_CURRENT_PAIRED_IMAGE',pins=pins,
  counts=dict(paired_inputs=len(pair['inputs']),source_inputs=len(proof['inputs']),parent_source_inputs=len(parent['inputs']),grandparent_source_inputs=len(grandparent['inputs']),external_calls=31898),
  root=str(ROOT),reference=str(REFERENCE),reference_pin=pin(REFERENCE.read_bytes()),desktop9e83_status='UNKNOWN',current_pair_root=str(PAIR))
 save(controller/'binding.json',enc(binding))
 run=(BASIS/'run.py').read_bytes();tree=ast.parse(run)
 names=dict(ROOT='Path('+repr(str(ROOT))+')',IMAGE=repr(pins['image']),BUILD=repr(pins['first_build']),PROOF=repr(pins['source_proof']),PAIR=repr(pins['paired']),SECOND_BUILD=repr(pins['second_build']),SOURCE=repr(pins['source']),PROJECTED=repr(pins['projected']),CURRENT_PAIR_ROOT='Path('+repr(str(PAIR))+')')
 r_edits=[]
 for name,value in names.items():
  node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets))
  r_edits.append((ast.get_source_segment(run.decode(),node),name+'='+value))
 r_edits.extend([("host_scope='DESKTOP_CURRENT_PAIRED_IMAGE'","host_scope='PRIMARY_CURRENT_PAIRED_IMAGE'"),("schema='scan3924.audit-tail.complete480.paired31.v1'","schema='scan3924.rank5.complete480.paired31.primary.v3'")])
 newrun,runproof=edits(run,r_edits);save(controller/'run.py',newrun)
 old=(BASIS/'admission.py').read_text();start=old.index('def validate_reports(');source_start=old.index("    need(pair['complete_source_gate']",start);end=old.index('\ndef recorded(',source_start)
 prefix=old[start:source_start]
 p_edits=[('def validate_reports(R, binding, pair, proof, parent, first, second):','def validate_reports(R, binding, pair, proof, parent, first, second, grandparent):'),
  ("{'paired_inputs','source_inputs','external_calls'}","{'paired_inputs','source_inputs','parent_source_inputs','grandparent_source_inputs','external_calls'}"),
  ("|{'parent_source_proof'}","|{'parent_source_proof','grandparent_source_proof'}"),
  ("binding['schema']=='scan3924.audit-tail.desktop-binding.v1'","binding['schema']=='scan3924.rank5.primary-binding.v3'")]
 prefix,prefixproof=edits(prefix.encode(),p_edits)
 inherited=old[source_start:end]
 oldhead="    need(pair['complete_source_gate']==R.PROOF and proof['status']=='PASS_COMPLETE_PARENT_AND_SINGLE_AUDIT_TAIL_SOURCE_ONLY',\n         'complete successor source proof identity')\n    need(proof['source_lock']==pair['source_index'] and proof['candidate_manifest']==pair['candidate_manifest'],\n         'entire current source package and partition identity')"
 newhead="    need(proof['status']=='PASS_COMPLETE_PARENT_AND_SINGLE_AUDIT_TAIL_SOURCE_ONLY' and proof['source']==R.SOURCE and proof['projected']==R.PROJECTED,\n         'complete reexecuted v2 source proof identity')\n    need(proof['source_lock']==dict(bytes=1711,sha256='5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90') and proof['candidate_manifest']==dict(bytes=5578,sha256='bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30'),\n         'entire reexecuted v2 source package and partition identity')"
 i_edits=[(oldhead,newhead),
  ("proof['external_calls']==binding['counts']['external_calls']<=32768","proof['external_calls']==31897<=32768"),
  ("len(proof['inputs'])==binding['counts']['source_inputs']","len(proof['inputs'])==binding['counts']['parent_source_inputs']==90"),
  ("proof['parent_source_gate']==binding['pins']['parent_source_proof']","proof['parent_source_gate']==binding['pins']['grandparent_source_proof']"),
  ("len(parent['inputs'])==86","len(parent['inputs'])==binding['counts']['grandparent_source_inputs']==86"),
  ("parent['candidate_manifest']['sha256']==pair['parent_manifest_sha256']\n         =='89499f968c7d0d509df0757758f6fbbf17d25c06cf22fbde5e19d038f26b2fb5'","parent['candidate_manifest']['sha256']=='89499f968c7d0d509df0757758f6fbbf17d25c06cf22fbde5e19d038f26b2fb5'")]
 inherited_new,inheritedproof=edits(inherited.encode(),i_edits)
 current='''    need(pair['complete_source_gate']==R.PROOF and proof['status']=='PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY',
         'complete actual v3 source proof identity')
    need(proof['source_lock']==pair['source_index']==dict(bytes=1174,sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39')
         and proof['candidate_manifest']==pair['candidate_manifest']==dict(bytes=5561,sha256='97fe19f86ff8e63661e2d8106ef2c390c6a069bffa246f372535e2be489fa47f'),
         'entire actual nine-file v3 source package and manifest')
    need(proof['unit_count']==31 and proof['external_calls']==binding['counts']['external_calls']==31898
         and proof['external_call_headroom']==870 and len(proof['inputs'])==binding['counts']['source_inputs']==98,
         'whole actual v3 source census and original32768 ceiling')
    need(proof['original_limits']==dict({k:v for k,v in R.LIMITS.items()if k!='image_bytes'},link_bytes=8388608),
         'all original v3 source limits')
    need(proof['complete_original_parent_gate_executed'] and proof['complete_source_and_projected_inverses']
         and proof['all_earlier_audit_checks_and_legacy_fallback_preserved']
         and proof['changed_functions']==['to_view_audit']
         and proof['unchanged_full_functions']==3923 and proof['unchanged_projected_functions']==3719,
         'only exact to_view_audit body changed over v2')
    need(proof['full_function_population']==3924 and proof['projected_function_population']==3720
         and proof['module_namespaced_function_counts']==dict(core=3720,rng03=18,owners=10)
         and proof['legal_private_module_overlaps']==['get4','getr','getw','put4','putw','read4']
         and proof['original_namespace_negative_controls']==EXPECTED_NAMESPACE_CONTROLS,
         'whole populations ownership and all4 actually rerun namespace controls')
    need(proof['original_partition_placement_preserved'] and proof['all_other_function_positions_order_and_bytes_preserved']
         and proof['original_math_and_new78_functions_unchanged'] and proof['additional_function_relocations']==0
         and proof['changed_units']==proof['added_import_units']==['scan3920v1_03'],
         'original placement unchanged and exactly one actual import unit')
    rows=proof['original31_unit_inverses'];parents=parent['original31_unit_inverses']
    need(len(rows)==len(parents)==31 and [r['name']for r in rows]==[r['name']for r in parents],
         'entire v3-to-v2 unchanged31 unit order')
    for row,previous in zip(rows,parents):
        need(row['before']==previous['after'] and row['whole_original_unit_inverse']
             and row['original_function_order_and_placement_preserved'],'whole actual per-unit inverse chain')
        need((row['before']!=row['after']) is (row['name']=='scan3920v1_03'),'only unit03 actual bytes changed')
    need(proof['paired_builder_whole_inverse']['whole_original_inverse']
         and proof['paired_builder_whole_inverse']['unchanged_original_phase_supervisor'],
         'whole v3 paired builder and original1200 supervisor')
    need(proof['parent_source']==parent['source']==dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')
         and proof['parent_source_gate']==binding['pins']['parent_source_proof']
         and proof['parent_manifest']==parent['candidate_manifest']
         and pair['parent_manifest_sha256']==parent['candidate_manifest']['sha256'],
         'complete actual current-to-v2 parent source/report/manifest join')
    need(not proof['compiler_executed'] and not proof['native_executed'] and not proof['numerical_qualification']
         and not proof['Torch_executed'] and not proof['full_pytorch_rewrite_complete']
         and proof['audit']==dict(process_attempts=0,Torch_import_attempts=0),'actual v3 pure source boundary')
    previous=SimpleNamespace(**dict(vars(R),SOURCE=parent['source'],PROJECTED=parent['projected']))
    validate_inherited_sources(previous,binding,parent,grandparent)

def validate_inherited_sources(R,binding,proof,parent):
    need=R.need
'''
 newfunction=prefix.decode()+current+inherited_new.decode()
 a_edits=[("SCOPE = 'DESKTOP_CURRENT_PAIRED_IMAGE'","SCOPE = 'PRIMARY_CURRENT_PAIRED_IMAGE'"),
  ("CURRENT_SOURCE = dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')","CURRENT_SOURCE = dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')"),
  (old[start:end],newfunction),
  ("('complete-source-parent.json',binding['pins']['parent_source_proof']),","('complete-source-parent-v2.json',binding['pins']['parent_source_proof']),"),
  ("('native-first/build.json',R.BUILD),('native-second/build.json',R.SECOND_BUILD))","('native-first/build.json',R.BUILD),('native-second/build.json',R.SECOND_BUILD),\n          ('complete-source-parent-v2-parent.json',binding['pins']['grandparent_source_proof']))"),
  ("pair,proof,parent,first,second=map(json.loads,raw_reports)","pair,proof,parent,first,second,grandparent=map(json.loads,raw_reports)"),
  ("validate_reports(R,binding,pair,proof,parent,first,second)","validate_reports(R,binding,pair,proof,parent,first,second,grandparent)"),
  ("R.need(R.pin(raw_reports[2])==proof['parent_source_gate'],'whole actual parent raw identity')","R.need(R.pin(raw_reports[2])==proof['parent_source_gate'] and R.pin(raw_reports[5])==parent['parent_source_gate'],'whole actual two-level parent raw identities')"),
  ("for report in(pair,proof,parent,first,second):","for report in(pair,proof,parent,first,second,grandparent):"),
  ("(original/'reexecuted-parent-source.json').write_bytes(raw_reports[2])","(original/'reexecuted-parent-source.json').write_bytes(raw_reports[2])\n    (original/'reexecuted-grandparent-source.json').write_bytes(raw_reports[5])"),
  ("scope=SCOPE,paired=R.PAIR,source_proof=R.PROOF,parent_source_proof=binding['pins']['parent_source_proof'],","scope=SCOPE,paired=R.PAIR,source_proof=R.PROOF,parent_source_proof=binding['pins']['parent_source_proof'],\n        grandparent_source_proof=binding['pins']['grandparent_source_proof'],")]
 admission,aproof=edits(old.encode(),a_edits);save(controller/'admission.py',admission)
 derivation=dict(schema='scan3924.rank5.full480-controller-derivation.v3',run=runproof,admission=aproof,
  unchanged_pair_conditions=prefixproof,inherited_source_conditions=inheritedproof,
  observer_source_lock=pin((ROOT/'observer/source-lock.json').read_bytes()),pure_source_lock=pin((ROOT/'pure/source-lock.json').read_bytes()),
  closed_basis_files=14,closed_observer_files=19,closed_pure_files=7,actual_reports=6,original480_and_25_controls_unchanged=True,
  reference_reexecuted=False,native_executed=False)
 save(controller/'derivation.json',enc(derivation))
 save(controller/'source_check.py',(ROOT/'source-check-template.py').read_bytes())
 rows=[]
 for f in sorted(controller.rglob('*')):
  if f.is_file():
   f.chmod(0o644);rows.append(dict(path=f.relative_to(controller).as_posix(),**pin(f.read_bytes())))
 save(controller/'source-lock.json',enc(dict(schema='scan3924.rank5.full480-controller-source-lock.v3',files=rows)))
 need(len(rows)==19,'closed20 controller files')
 for f in controller.rglob('*.py'):compile(f.read_bytes(),str(f),'exec')
 spec=importlib.util.spec_from_file_location('current480source',controller/'source_check.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 result=m.check(controller);save(ROOT/'preparation.json',enc(dict(status='PASS_PREPARATION_SOURCE_ONLY',source_gate=result,binding=binding,controller_source_lock=pin((controller/'source-lock.json').read_bytes()))))
 print(json.dumps(dict(status=result['status'],files=len(rows)+1,controller_source_lock=pin((controller/'source-lock.json').read_bytes()),observer_lock=derivation['observer_source_lock'],pure_lock=derivation['pure_source_lock']),sort_keys=True))
if __name__=='__main__':main()
