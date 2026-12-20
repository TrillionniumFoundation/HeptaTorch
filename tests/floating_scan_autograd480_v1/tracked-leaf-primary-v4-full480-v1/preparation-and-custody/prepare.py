"""Bind unchanged original480/25 to the complete formal v4 seven-report chain."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,os,shutil
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def edits(before,changes):
 text=before.decode();rows=[]
 for a,b in changes:
  need(text.count(a)==1,'one exact forward edit '+a[:120]);text=text.replace(a,b,1);rows.append(dict(before=a,after=b))
 after=text.encode()
 for row in reversed(rows):
  need(text.count(row['after'])==1,'one exact reverse edit '+row['after'][:120]);text=text.replace(row['after'],row['before'],1)
 need(text.encode()==before,'whole original inverse')
 return after,dict(basis=pin(before),derived=pin(after),edits=rows)
V4_SOURCE='''    need(pair['complete_source_gate']==R.PROOF and proof['status']=='PASS_COMPLETE_PARENT_AND_TRACKED_LEAF_SOURCE_ONLY'
         and proof['schema']=='heptatorch.scan3924.tracked-leaf-source.v4','complete actual v4 source proof identity')
    need(proof['source_lock']==pair['source_index']==dict(bytes=1312,sha256='1f378f6698ab08c1974760d82b8746cc4f7549949c9f17864333a949c93dd863')
         and proof['candidate_manifest']==pair['candidate_manifest']==dict(bytes=5559,sha256='14acbfccafd7ca7752bacf92062d81b03944f442875dd357778f306787644690'),
         'whole original v4 source package and candidate manifest')
    need(proof['unit_count']==31 and proof['external_calls']==binding['counts']['external_calls']==31898
         and proof['external_call_headroom']==870 and len(proof['inputs'])==binding['counts']['source_inputs']==95,
         'complete actual v4 source input and external-call census')
    need(proof['original_limits']==dict({k:v for k,v in R.LIMITS.items()if k!='image_bytes'},link_bytes=8388608),
         'all unchanged original v4 source limits')
    need(proof['complete_original_parent_gate_executed'] and proof['complete_source_and_projected_inverses']
         and proof['all_earlier_audit_checks_and_legacy_fallback_preserved']
         and proof['changed_functions']==['rankn_descriptor_valid']
         and proof['unchanged_full_functions']==3923 and proof['unchanged_projected_functions']==3719,
         'one strict tracked-leaf branch and all other entire bodies unchanged')
    need(proof['full_function_population']==3924 and proof['projected_function_population']==3720
         and proof['module_namespaced_function_counts']==dict(core=3720,rng03=18,owners=10)
         and proof['legal_private_module_overlaps']==['get4','getr','getw','put4','putw','read4']
         and proof['original_namespace_negative_controls']==EXPECTED_NAMESPACE_CONTROLS,
         'whole v4 populations and all four original namespace controls')
    need(proof['original_partition_placement_preserved'] and proof['all_other_function_positions_order_and_bytes_preserved']
         and proof['original_math_and_new78_functions_unchanged'] and proof['additional_function_relocations']==0
         and proof['changed_units']==['scan3920v1_04'] and proof['added_import_units']==[],
         'only unit04 changes with no import or placement change')
    rows=proof['original31_unit_inverses'];parents=parent['original31_unit_inverses']
    need(len(rows)==len(parents)==31 and [r['name']for r in rows]==[r['name']for r in parents],
         'entire v4-to-v3 unchanged31 unit order')
    for row,previous in zip(rows,parents):
        need(row['before']==previous['after'] and row['whole_original_unit_inverse']
             and row['original_function_order_and_placement_preserved'],'whole actual v4 per-unit inverse chain')
        need((row['before']!=row['after']) is (row['name']=='scan3920v1_04'),'only unit04 actual bytes changed')
    whole=proof['whole_source_checks']
    need(set(whole)=={'full3924','retained3720'},'both complete v4 HIA grammars and call graphs')
    for name,functions,calls in [('full3924',3924,43912),('retained3720',3720,41034)]:
        row=whole[name]
        need(row['functions']==functions and row['calls']==calls and row['highest_ssa_slot']==1504
             and row['complete_call_DAG'] and row['complete_original_parser_and_all_function_checks'],
             'every current HIA body, SSA and complete acyclic call graph')
    need(proof['paired_builder_whole_inverse']['whole_original_inverse']
         and proof['paired_builder_whole_inverse']['unchanged_original_phase_supervisor'],
         'whole v4 paired builder and unchanged original1200 supervisor')
    need(proof['parent_source']==parent['source']==dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')
         and proof['parent_source_gate']==binding['pins']['parent_source_proof']
         and proof['parent_manifest']==parent['candidate_manifest']
         and pair['parent_manifest_sha256']==parent['candidate_manifest']['sha256'],
         'complete actual v4-to-v3 source/report/manifest join')
    need(not proof['compiler_executed'] and not proof['native_executed'] and not proof['numerical_qualification']
         and not proof['Torch_executed'] and not proof['full_pytorch_rewrite_complete']
         and proof['audit']==dict(process_attempts=0,Torch_import_attempts=0),'actual v4 pure source boundary')
    previous=SimpleNamespace(**dict(vars(R),SOURCE=parent['source'],PROJECTED=parent['projected'],PROOF=binding['pins']['parent_source_proof']))
    inherited_binding=dict(binding,counts=dict(binding['counts'],source_inputs=binding['counts']['parent_source_inputs'],
        parent_source_inputs=binding['counts']['grandparent_source_inputs'],grandparent_source_inputs=binding['counts']['greatgrandparent_source_inputs']),
        pins=dict(binding['pins'],parent_source_proof=binding['pins']['grandparent_source_proof'],grandparent_source_proof=binding['pins']['greatgrandparent_source_proof']))
    # This is a source ancestry join, not a fabricated historical paired-build receipt.
    source_anchor=dict(complete_source_gate=proof['parent_source_gate'],source_index=parent['source_lock'],
        candidate_manifest=proof['parent_manifest'],parent_manifest_sha256=parent['parent_manifest']['sha256'])
    validate_v3_source_gate(previous,inherited_binding,source_anchor,parent,grandparent,greatgrandparent)
'''
CHECK='''"""Closed26 v4 controller, complete original20 gate and unchanged v3 source predicates."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inverse(before,after,proof):
 need(pin(before)==proof['basis']and pin(after)==proof['derived'],'whole explicit inverse identities');text=before.decode()
 for r in proof['edits']:
  need(text.count(r['before'])==1,'one forward edit');text=text.replace(r['before'],r['after'],1)
 need(text.encode()==after,'whole forward equality')
 for r in reversed(proof['edits']):
  need(text.count(r['after'])==1,'one reverse edit');text=text.replace(r['after'],r['before'],1)
 need(text.encode()==before,'whole original reverse equality')
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def fn(t,name):return next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name)
def check(root):
 root=Path(root);lock=json.loads((root/'source-lock.json').read_bytes());names={r['path']for r in lock['files']}|{'source-lock.json'}
 need(len(names)==26 and len(lock['files'])==25 and not any(p.is_symlink()for p in root.rglob('*'))
      and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed complete26 v4 sources')
 for row in lock['files']:
  p=root/row['path'];s=p.lstat();b=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(b)=={k:row[k]for k in('bytes','sha256')},'whole v4 source bytes/modes')
  if p.suffix=='.py':compile(b,str(p),'exec')
 old=module(root/'basis/source_check.py','v4_full480_original20_gate').check(root/'basis')
 need(old['status']=='PASS_SOURCE_ONLY'and old['source_files']==20 and old['current_full_six_report_physical_admission_required']and old['original14_limits_unchanged']and old['original480_observer_unchanged'],'entire original20 and all older source gates')
 d=json.loads((root/'derivation.json').read_bytes())
 for name in('run','admission'):inverse((root/'basis'/(name+'.py')).read_bytes(),(root/(name+'.py')).read_bytes(),d[name])
 trees=[ast.parse((root/x).read_bytes())for x in('basis/run.py','run.py')]
 for name in('need','pin','encode','identity','read','module','recorded_input','admit_paired'):
  need(ast.dump(fn(trees[0],name),include_attributes=False)==ast.dump(fn(trees[1],name),include_attributes=False),'unchanged whole original helper '+name)
 limits=lambda t:[ast.dump(n,include_attributes=False)for n in t.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='LIMITS'for x in n.targets)]
 need(limits(trees[0])==limits(trees[1]),'entire original14 limits')
 observations=lambda t:[ast.dump(n,include_attributes=False)for n in ast.walk(fn(t,'main'))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='observe_all']
 need(observations(trees[0])==observations(trees[1])and len(observations(trees[1]))==1,'entire unchanged original480 observation')
 texts=[(root/x).read_text()for x in('basis/admission.py','admission.py')];at=[ast.parse(x)for x in texts]
 for name in('validate_layout','recorded','validate_inherited_sources'):
  need(ast.dump(fn(at[0],name),include_attributes=False)==ast.dump(fn(at[1],name),include_attributes=False),'whole original report helper '+name)
 marker="    need(pair['complete_source_gate']==R.PROOF"
 start=texts[0].index(marker);end=texts[0].index('\\ndef validate_inherited_sources(',start)
 oldblock=texts[0][start:end]
 derived=fn(at[1],'validate_v3_source_gate').body[1:]
 expected=ast.parse('def validate_v3_source_gate(R,binding,pair,proof,parent,grandparent):\\n'+oldblock).body[0].body
 need([ast.dump(x,include_attributes=False)for x in derived]==[ast.dump(x,include_attributes=False)for x in expected],
      'every original v3 source predicate preserved as an unchanged complete AST block')
 a=texts[0].index('def validate_reports(');b=texts[1].index('def validate_reports(');c=texts[1].index(marker,b)
 inverse(texts[0][a:start].encode(),texts[1][b:c].encode(),d['pair_prefix'])
 need(len(d['pair_prefix']['edits'])==4 and d['actual_reports']==7 and d['original480_25_source_unchanged'],'complete native prefix and seven actual report chain')
 binding=json.loads((root/'binding.json').read_bytes());need(binding['scope']=='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'and binding['desktop9e83_status']=='UNKNOWN','explicit new v4 physical scope')
 return dict(schema='scan3924.tracked-leaf.complete480-controller-source.v4',status='PASS_SOURCE_ONLY',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',source_files=26,inherited_source_gate=old,
  original14_limits_unchanged=True,deadline_seconds=1200,original480_observer_unchanged=True,original25_controls_unchanged=True,original_fixed_reference_unchanged=True,current_full_seven_report_physical_admission_required=True,
  original_v3_source_predicate_AST_unchanged=True,numerical_qualification_granted=False,native_executed=False,reference_reexecuted=False,desktop9e83_status='UNKNOWN',old_physical_qualification_transferred=False)
'''
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--paired-root',type=Path,required=True);p.add_argument('--suite-root',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();os.umask(0o022)
 pairroot=a.paired_root.resolve(strict=True);suite=a.suite_root.resolve(strict=True);output=a.output.absolute();basis=suite/'controller'
 need(pin((basis/'source-lock.json').read_bytes())==dict(bytes=3051,sha256='dcf520f35483a1abdc39e3e51fc7c11dd17ec753eb9e3c49fd70269e678797c3'),'whole original20 controller source lock')
 names=dict(paired='paired.json',source_proof='complete-source.json',parent_source_proof='complete-source-parent-v3.json',grandparent_source_proof='complete-source-parent-v3-parent-v2.json',greatgrandparent_source_proof='complete-source-parent-v3-parent-v2-parent.json',first_build='native-first/build.json',second_build='native-second/build.json')
 reports={k:json.loads((pairroot/n).read_bytes())for k,n in names.items()};pins={k:pin((pairroot/n).read_bytes())for k,n in names.items()};pair=reports['paired'];proof=reports['source_proof'];parent=reports['parent_source_proof'];grand=reports['grandparent_source_proof'];great=reports['greatgrandparent_source_proof']
 need(pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and pair['native']==dict(bytes=13639680,sha256='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf'),'actual complete formal v4 paired cold build')
 pins.update(image=pair['native'],source=pair['source'],projected=pair['projected_source'])
 reference=a.reference.resolve(strict=True);refpin=pin(reference.read_bytes());need(refpin==dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2'),'whole fixed original480 reference')
 output.mkdir(parents=True,exist_ok=False);controller=output/'controller';controller.mkdir();shutil.copytree(basis,controller/'basis')
 for name in('observer','pure'):shutil.copytree(suite/name,output/name)
 binding=dict(schema='scan3924.tracked-leaf.primary-binding.v4',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',pins=pins,counts=dict(paired_inputs=len(pair['inputs']),source_inputs=len(proof['inputs']),parent_source_inputs=len(parent['inputs']),grandparent_source_inputs=len(grand['inputs']),greatgrandparent_source_inputs=len(great['inputs']),external_calls=31898),root=str(output),reference=str(reference),reference_pin=refpin,desktop9e83_status='UNKNOWN',current_pair_root=str(pairroot))
 save(controller/'binding.json',enc(binding))
 raw=(basis/'run.py').read_bytes();tree=ast.parse(raw);changes=[]
 for name,value in dict(ROOT='Path('+repr(str(output))+')',IMAGE=repr(pins['image']),BUILD=repr(pins['first_build']),PROOF=repr(pins['source_proof']),PAIR=repr(pins['paired']),SOURCE=repr(pins['source']),PROJECTED=repr(pins['projected']),SECOND_BUILD=repr(pins['second_build']),CURRENT_PAIR_ROOT='Path('+repr(str(pairroot))+')').items():
  n=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));changes.append((ast.get_source_segment(raw.decode(),n),name+'='+value))
 changes.extend([("host_scope='PRIMARY_CURRENT_PAIRED_IMAGE'","host_scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'"),("schema='scan3924.rank5.complete480.paired31.primary.v3'","schema='scan3924.tracked-leaf.complete480.paired31.primary.v4'")]);run,rp=edits(raw,changes);save(controller/'run.py',run)
 before=(basis/'admission.py').read_bytes();text=before.decode();start=text.index("    need(pair['complete_source_gate']==R.PROOF");end=text.index('\ndef validate_inherited_sources(',start);oldblock=text[start:end]
 prefix_start=text.index('def validate_reports(');oldprefix=text[prefix_start:start]
 prefixchanges=[('def validate_reports(R, binding, pair, proof, parent, first, second, grandparent):','def validate_reports(R, binding, pair, proof, parent, first, second, grandparent, greatgrandparent):'),("'grandparent_source_inputs','external_calls'","'grandparent_source_inputs','greatgrandparent_source_inputs','external_calls'"),("{'parent_source_proof','grandparent_source_proof'}","{'parent_source_proof','grandparent_source_proof','greatgrandparent_source_proof'}"),("binding['schema']=='scan3924.rank5.primary-binding.v3'","binding['schema']=='scan3924.tracked-leaf.primary-binding.v4'")]
 newprefix,pp=edits(oldprefix.encode(),prefixchanges)
 changes=[("SCOPE = 'PRIMARY_CURRENT_PAIRED_IMAGE'","SCOPE = 'PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'"),("CURRENT_SOURCE = dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')","CURRENT_SOURCE = dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5')"),(oldprefix,newprefix.decode()),(oldblock,V4_SOURCE+'\ndef validate_v3_source_gate(R,binding,pair,proof,parent,grandparent):\n    need=R.need\n'+oldblock),
 ("('complete-source-parent-v2.json',binding['pins']['parent_source_proof'])","('complete-source-parent-v3.json',binding['pins']['parent_source_proof'])"),
 ("('complete-source-parent-v2-parent.json',binding['pins']['grandparent_source_proof']))","('complete-source-parent-v3-parent-v2.json',binding['pins']['grandparent_source_proof']),\n          ('complete-source-parent-v3-parent-v2-parent.json',binding['pins']['greatgrandparent_source_proof']))"),
 ('pair,proof,parent,first,second,grandparent=map(json.loads,raw_reports)','pair,proof,parent,first,second,grandparent,greatgrandparent=map(json.loads,raw_reports)'),
 ('validate_reports(R,binding,pair,proof,parent,first,second,grandparent)','validate_reports(R,binding,pair,proof,parent,first,second,grandparent,greatgrandparent)'),
 ("R.need(R.pin(raw_reports[2])==proof['parent_source_gate'] and R.pin(raw_reports[5])==parent['parent_source_gate'],'whole actual two-level parent raw identities')","R.need(R.pin(raw_reports[2])==proof['parent_source_gate'] and R.pin(raw_reports[5])==parent['parent_source_gate'] and R.pin(raw_reports[6])==grandparent['parent_source_gate'],'whole actual three-level parent raw identities')"),
 ('for report in(pair,proof,parent,first,second,grandparent):','for report in(pair,proof,parent,first,second,grandparent,greatgrandparent):'),
 ("    (original/'reexecuted-grandparent-source.json').write_bytes(raw_reports[5])","    (original/'reexecuted-grandparent-source.json').write_bytes(raw_reports[5])\n    (original/'reexecuted-greatgrandparent-source.json').write_bytes(raw_reports[6])"),
 ("schema='scan3924.audit-tail.current-physical-admission.v1'","schema='scan3924.tracked-leaf.current-physical-admission.v4'"),
 ("        grandparent_source_proof=binding['pins']['grandparent_source_proof'],","        grandparent_source_proof=binding['pins']['grandparent_source_proof'],greatgrandparent_source_proof=binding['pins']['greatgrandparent_source_proof'],\n        complete_seven_report_chain=True,all_original_v3_source_predicates_preserved=True,old_physical_qualification_transferred=False,")]
 after,apf=edits(before,changes);save(controller/'admission.py',after);save(controller/'source_check.py',CHECK.encode());save(controller/'derivation.json',enc(dict(schema='scan3924.tracked-leaf480.complete-source-inverse.v4',run=rp,admission=apf,pair_prefix=pp,actual_reports=7,original480_25_source_unchanged=True,reference_reexecuted=False,native_executed=False)))
 rows=[]
 for f in sorted(controller.rglob('*')):
  if f.is_file():f.chmod(0o644);rows.append(dict(path=f.relative_to(controller).as_posix(),**pin(f.read_bytes())))
 need(len(rows)==25,'closed26 v4 controller');save(controller/'source-lock.json',enc(dict(schema='scan3924.tracked-leaf480.controller-source.v4',files=rows)))
 spec=importlib.util.spec_from_file_location('tracked_leaf480_gate',controller/'source_check.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);gate=m.check(controller)
 save(output/'preparation.json',enc(dict(schema='scan3924.tracked-leaf480.preparation.v4',status='PASS_SOURCE_ONLY',source_gate=gate,binding=binding,source_lock=pin((controller/'source-lock.json').read_bytes()))))
 phase=Path('/run/heptatorch-scan3924-rank5-portable-v1/qualify480-v2/run-phases-v1.py');save(output/'run-phases-v1.py',phase.read_bytes());save(output/'prepare.py',Path(__file__).read_bytes())
 print(json.dumps(dict(status=gate['status'],source_files=26,source_lock=pin((controller/'source-lock.json').read_bytes()),counts=binding['counts']),sort_keys=True))
if __name__=='__main__':main()
