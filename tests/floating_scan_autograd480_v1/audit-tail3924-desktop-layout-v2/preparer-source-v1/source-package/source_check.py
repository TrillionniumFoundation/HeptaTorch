"""Check only the explicit layout-aware desktop480 preparer; run no native/reference."""
import argparse,ast,copy,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=dict(bytes=114319,sha256='797e41883dd99b33c9054185090db5613d145caf58808295eaccdeffff65faad')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def module(p,n):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def inverse(before,after,proof,count):
 need(pin(before)==proof['basis'] and pin(after)==proof['derived'],'complete inverse identities')
 now=before.decode()
 for row in proof['edits']:
  need(now.count(row['before'])==1,'one forward anchor');now=now.replace(row['before'],row['after'],1)
 need(now.encode()==after,'whole forward')
 for row in reversed(proof['edits']):
  need(now.count(row['after'])==1,'one reverse anchor');now=now.replace(row['after'],row['before'],1)
 need(now.encode()==before and len(proof['edits'])==count,'whole reverse')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--layout-plan',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source execution')
 names={'admission-template.py','checker-template.py','basis-desktop-admission.py','basis-desktop-checker.py','generate.py','basis-primary-admission.py','basis-request.json','admission-inverse.json','layout-reader-inverse.json','source_check.py','source-lock.json'}
 need(not HERE.is_symlink() and not any(p.is_symlink()for p in HERE.rglob('*')) and {p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==names,'closed eleven-file preparation source')
 lock=json.loads((HERE/'source-lock.json').read_bytes());need({r['path']for r in lock['files']}==names-{'source-lock.json'},'complete source lock')
 originals={}
 for row in lock['files']:
  p=HERE/row['path'];s=p.lstat();b=p.read_bytes()
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(b)=={k:row[k]for k in('bytes','sha256')},'exact complete source mode and bytes')
  originals[row['path']]=b
  if p.suffix=='.py':compile(b,str(p),'exec')
 proof=json.loads(originals['layout-reader-inverse.json'])
 inverse(originals['basis-desktop-admission.py'],originals['admission-template.py'],proof['admission'],2)
 inverse(originals['basis-desktop-checker.py'],originals['checker-template.py'],proof['source_checker'],3)
 inverse(originals['basis-primary-admission.py'],originals['admission-template.py'],json.loads(originals['admission-inverse.json']),8)
 need(pin(originals['generate.py'])==proof['unchanged_generator']==dict(bytes=8502,sha256='574af9106418f15a75220bee3e733475a417228a903f3986ce784a580558a3b3'),'entire original generator unchanged')
 trees=[ast.parse(originals[n])for n in ['basis-desktop-admission.py','admission-template.py']]
 for name in ['recorded','admit']:
  f=[next(x for x in t.body if isinstance(x,ast.FunctionDef)and x.name==name)for t in trees]
  need(ast.dump(f[0],include_attributes=False)==ast.dump(f[1],include_attributes=False),'whole physical admission unchanged '+name)
 rawplan=a.layout_plan.read_bytes();need(pin(rawplan)==PLAN,'complete actually executed two-host plan')
 plan=json.loads(rawplan)
 need(plan['unit_count']==31 and plan['external_calls']==31897 and plan['moved_function']=='native_f32_glu_word','actual plan identity')
 rows=[]
 for r in plan['whole31_unit_inverses']:
  moved=r['name']in['scan3920v1_16','scan3920v1_20']
  rows.append(dict(name=r['name'],before=r['original'],after=r['derived'],function_order_unchanged=not moved,whole_original_unit_inverse=r['whole_forward_and_reverse_equal'],added_actual_imports=['native_f32_glu_word','scanad3845_view_state']if r['name']=='scan3920v1_20'else[],removed_actual_imports=['native_f32_glu_sigmoid_word']if r['name']=='scan3920v1_20'else[]))
 fixture=dict(original_partition_placement_preserved=False,all_other_function_positions_order_and_bytes_preserved=True,original31_function_relocation_count=1,moved_function='native_f32_glu_word',moved_function_body_unchanged=True,original_math_and_new78_functions_unchanged=True,single_function_layout=plan,external_calls=31897,candidate_manifest=dict(bytes=5578,sha256='bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30'),changed_units=['scan3920v1_16','scan3920v1_20'],added_import_units=['scan3920v1_20'],original31_unit_inverses=rows,checker_whole_inverse=dict(whole_original_inverse=True,unchanged_admission_helpers=['need','pin','encode','ident','read','save','module','closed','verify_patch','verify_builder']))
 from types import SimpleNamespace
 R=SimpleNamespace(need=need,pin=pin,encode=encode,SOURCE=plan['source'],PROJECTED=plan['projected'])
 A=module(HERE/'admission-template.py','layout_aware_reader_source_only')
 A.validate_layout(R,fixture)
 controls=[
 ('placement-claim',['original_partition_placement_preserved'],True),
 ('other-placement',['all_other_function_positions_order_and_bytes_preserved'],False),
 ('relocation-count',['original31_function_relocation_count'],2),
 ('moved-function',['moved_function'],'f64_dtype_audit'),
 ('moved-body-changed',['moved_function_body_unchanged'],False),
 ('other-math-changed',['original_math_and_new78_functions_unchanged'],False),
 ('complete-plan-changed',['single_function_layout','insertion_index'],34),
 ('external-calls',['external_calls'],31896),
 ('manifest',['candidate_manifest','bytes'],5577),
 ('changed-unit-order',['changed_units'],['scan3920v1_20','scan3920v1_16']),
 ('added-import-unit',['added_import_units'],[]),
 ('missing-unit',['original31_unit_inverses'],rows[:-1]),
 ('duplicate-unit',['original31_unit_inverses',1,'name'],rows[0]['name']),
 ('before-unit-pin',['original31_unit_inverses',17,'before','bytes'],0),
 ('after-unit-pin',['original31_unit_inverses',21,'after','bytes'],0),
 ('false-unit-inverse',['original31_unit_inverses',0,'whole_original_unit_inverse'],False),
 ('concealed-order-change',['original31_unit_inverses',17,'function_order_unchanged'],True),
 ('missing-import',['original31_unit_inverses',21,'added_actual_imports'],['scanad3845_view_state']),
 ('omitted-import-removal',['original31_unit_inverses',21,'removed_actual_imports'],[]),
 ('changed-unchanged-unit-import',['original31_unit_inverses',0,'added_actual_imports'],['x']),
 ('false-checker-inverse',['checker_whole_inverse','whole_original_inverse'],False),
 ('missing-physical-helper',['checker_whole_inverse','unchanged_admission_helpers'],['need'])]
 refusals=[]
 for label,path,value in controls:
  bad=copy.deepcopy(fixture);dest=bad
  for key in path[:-1]:dest=dest[key]
  dest[path[-1]]=copy.deepcopy(value)
  try:A.validate_layout(R,bad)
  except (ValueError,KeyError,TypeError)as e:refusals.append(dict(name=label,rejected=True,error=str(e)))
  else:raise ValueError('admitted corrupt complete-layout report: '+label)
 need(len(refusals)==22,'all exact new layout controls')
 request=json.loads(originals['basis-request.json'])
 need(request['host']=='desktop' and request['executable']=='/usr/bin/python3' and request['cwd']=='/tmp' and request['timeout_seconds']==1200 and request['args'][:4]==['-I','-S','-B','-c'] and set(request)=={'host','executable','args','cwd','timeout_seconds','idempotency_key','stdin'},'entire original outer1200/resource contract')
 basis=json.loads(request['stdin'])['files'];need(set(basis)=={'run.py','basis-run.py','controller-inverse.json','source_check.py','source-lock.json'},'entire original five-file source')
 need(not a.output.exists() and not a.output.is_symlink(),'fresh source-only output');os.umask(0o022);a.output.mkdir(parents=True)
 for name,text in basis.items():
  p=a.output/'basis'/name;p.parent.mkdir(exist_ok=True)
  with p.open('xb')as f:f.write(text.encode())
  p.chmod(0o644)
 inherited=module(a.output/'basis/source_check.py','unchanged_original_480_controller_source').check(a.output/'basis')
 need(inherited['status']=='PASS' and inherited['whole_forward_inverse_edits']==13 and inherited['original14_limits_unchanged'] and inherited['original480_unchanged'] and inherited['observer_v2_unchanged'],'all original predecessor gates actually rerun')
 for name,b in originals.items():need((HERE/name).read_bytes()==b,'all source bytes reread')
 report=dict(schema='scan3924.audit-tail.desktop-layout-preparer-source.v2',status='PASS_SOURCE_ONLY_COMPLETE_LAYOUT_READER_AND_ORIGINAL_GATES',source_files=11,complete_layout_plan=PLAN,whole_desktop_admission_inverse_edits=2,whole_primary_admission_inverse_edits=8,whole_checker_inverse_edits=3,physical_reader_functions_unchanged=['recorded','admit'],original_generator_unchanged=True,inherited_complete_original_gate=inherited,layout_controls=refusals,fixture_scope='READER_SOURCE_TEST_FROM_EXACT_ACTUAL_LAYOUT_PLAN_NOT_NEW_PAIRED_RESULT',original14_limits_unchanged=True,deadline_seconds=1200,original480_observer_unchanged=True,fixed_reference_reexecuted=False,full_current_physical_admission_executed=False,native_executed=False,numerical_qualification_granted=False,desktop9e83_status='UNKNOWN')
 b=encode(report);(a.output/'report.json').write_bytes(b);print(json.dumps(dict(status=report['status'],report=pin(b),new_layout_controls=22,native_executed=False),sort_keys=True))
if __name__=='__main__':main()
