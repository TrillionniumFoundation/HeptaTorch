"""Keep exact core-body census synchronized with the actual3838 retained source."""
from pathlib import Path
import ast,hashlib,json
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def apply(before,rows):
 value=before.decode()
 for e in rows:assert value.count(e['before'])==e['count'];value=value.replace(e['before'],e['after'])
 after=value.encode()
 for e in reversed(rows):assert value.count(e['after'])==e['count'];value=value.replace(e['after'],e['before'])
 assert value.encode()==before
 return after,dict(original=pin(before),derived=pin(after),changes=rows,whole_forward=True,whole_reverse=True)
native=(R/'original-portable-check-sources.py').read_bytes();assert pin(native)==dict(bytes=18771,sha256='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e')
t=ast.parse(native);function=ast.get_source_segment(native.decode(),next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name=='check_sources')).encode()
assert b'core.keys() == runtime["definitions"].keys()'in function and b'"complete_core_bodies_matched": len(core)'in function
draft=R/'draft-v4';draft.mkdir(exist_ok=False)
for p in (R/'draft-v3').rglob('*'):
 if p.is_file():save(draft/p.relative_to(R/'draft-v3'),p.read_bytes())
helper='''def native_block_inverse(old,new):
 changes=[('capacity["external_call_sites"]==31560','capacity["external_call_sites"]==31568'),('summary["complete_core_bodies_matched"]==3633','summary["complete_core_bodies_matched"]==3634')]
 value=old
 for before,after in changes:
  need(value.count(before)==1 and new.count(after)==1,"one exact original/new native census predicate")
  value=value.replace(before,after)
 need(value==new,"entire native reader forward with only actual call/core counts")
 for before,after in reversed(changes):
  need(value.count(after)==1,"one exact reverse native census predicate");value=value.replace(after,before)
 need(value==old,"entire original native reader recovered")
 return dict(original=pin(old.encode()),derived=pin(new.encode()),whole_forward=True,whole_reverse=True,external_calls_before=31560,external_calls_after=31568,core_bodies_before=3633,core_bodies_after=3634)
'''
old_line=' need(old_native.count(\'capacity["external_call_sites"]==31560\')==1 and new_native.replace(\'capacity["external_call_sites"]==31568\',\'capacity["external_call_sites"]==31560\')==old_native,"entire original31-unit object/ELF/stack/linker/product reader only exact call count changes")\n'
new_lines=''' native_inverse=native_block_inverse(old_native,new_native);native_controls=[]
 for label,bad in [("stale3837-core-count",new_native.replace('summary["complete_core_bodies_matched"]==3634','summary["complete_core_bodies_matched"]==3633')),("wrong3839-core-count",new_native.replace('summary["complete_core_bodies_matched"]==3634','summary["complete_core_bodies_matched"]==3635')),("wrong-current-call-count",new_native.replace('capacity["external_call_sites"]==31568','capacity["external_call_sites"]==31567')),("unlisted-native-reader-byte",new_native+" ")]:
  try:native_block_inverse(old_native,bad)
  except ValueError:native_controls.append(dict(name=label,rejected=True))
  else:raise ValueError("invalid native census reader accepted "+label)
 need(len(native_controls)==4,"all exact native block/census refusals")
'''
before=(draft/'source_check.py').read_bytes();rows=[dict(before='def source_request_controls(E):\n',after=helper+'def source_request_controls(E):\n',count=1),dict(before=old_line,after=new_lines,count=1),dict(before='exact_new_external_call_count=31568,original14_limits_unchanged',after='exact_new_external_call_count=31568,exact_new_complete_core_bodies=3634,native_block_whole_inverse=native_inverse,native_census_negative_controls=native_controls,original14_limits_unchanged',count=1)]
after,checker_inverse=apply(before,rows);(draft/'source_check.py').write_bytes(after);ast.parse(after)
before=(R/'prepare_v3.py').read_bytes();marker="change('capacity[\"external_call_sites\"]==31560','capacity[\"external_call_sites\"]==31568')\n";addition="change('summary[\"complete_core_bodies_matched\"]==3633','summary[\"complete_core_bodies_matched\"]==3634')\n"
rows=[dict(before='DRAFT=ROOT/"draft-v3"',after='DRAFT=ROOT/"draft-v4"',count=1),dict(before='OUT=ROOT/"package-v3"',after='OUT=ROOT/"package-v4"',count=1),dict(before=marker,after=marker+addition,count=1)]
after,generator_inverse=apply(before,rows);save(R/'prepare_v4.py',after);ast.parse(after)
save(R/'census-v4-inverses.json',enc(dict(schema='heptatorch.joint3838.complete-core-census-whole-inverse.v1',source_checker=checker_inverse,generator=generator_inverse,original_check_sources_full_file=pin(native),original_check_sources_full_function=pin(function),expected_retained_core_bodies=3634,original3837_retained_core_bodies=3633,actual3838_full_J_was_not_started=True,original3837_parent_J_unchanged=True,all_original_limits_unchanged=True)))
save(R/'check_sources-complete-function.txt',function)
save(R/'v3-core-census-source-defect.json',enc(dict(status='PRE_EXECUTION_SOURCE_REVIEW_FOUND_STALE_CORE_CENSUS',affected=dict(path='package-v3/admission.py',**pin((R/'package-v3/admission.py').read_bytes())),old_predicate='summary["complete_core_bodies_matched"]==3633',actual3838_retained_functions=3634,upstream_summary='len(core), after requiring core.keys() == runtime["definitions"].keys()',original_checker=pin(native),full_current_J_executed=False,old_source_gates_retained=True,original3837_J_9084_unmodified=True,native_math_unchanged=True)))
print(json.dumps(dict(status='PREPARED_EXACT_CORE_CENSUS_SUCCESSOR_ONLY',generator=pin(after),source_checker=pin((draft/'source_check.py').read_bytes()),expected_core_bodies=3634),sort_keys=True))
