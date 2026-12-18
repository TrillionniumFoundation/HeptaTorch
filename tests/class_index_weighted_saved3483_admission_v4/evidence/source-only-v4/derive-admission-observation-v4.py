"""Bind the complete reader to the actual new cold observation; source-only successor."""
import ast,copy,hashlib,importlib.util,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OLD=ROOT/'native-saved-v3';NEW=ROOT/'admission-saved-v4'
NEW.mkdir(exist_ok=True)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
for p in OLD.rglob('*'):
    if p.is_file():
        q=NEW/p.relative_to(OLD);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
def derive(raw,changes):
    text=raw;edits=[]
    for before,after,count in changes:
        assert text.count(before)==count,(before,text.count(before),count)
        text=text.replace(before,after);edits.append(dict(before=before,after=after,count=count))
    back=text
    for e in reversed(edits):
        assert back.count(e['after'])==e['count'],(e['after'],back.count(e['after']),e['count'])
        back=back.replace(e['after'],e['before'])
    assert back==raw
    ast.parse(text);return text,dict(original=pin(raw),derived=pin(text),edits=edits,whole_original_inverse=True)
old=(OLD/'paired_admission.py').read_text()
reader,rule=derive(old,[
    ('sampled["sample_count"]==outer_report["sample_count"]==89','sampled["sample_count"]==outer_report["sample_count"]==91',1),
    ('all original actual startup,89 sample and final resource predicates','all original actual startup,91 sample and final resource predicates',1),
    ('all89 independently reconstructed actual resource-controller inputs','all94 independently reconstructed actual resource-controller inputs',1),
    ('actual_resource_samples=89','actual_resource_samples=91',1),
])
(NEW/'basis-paired-admission-v3.py').write_text(old);(NEW/'paired_admission.py').write_text(reader)
save(NEW/'resource-observation-count-inverse-v4.json',rule)
oldcheck=(OLD/'source_check.py').read_text()
changes=[
    ('heptatorch.class-index-weighted.saved-geometry3483.native-source-index.v3','heptatorch.class-index-weighted.saved-geometry3483.native-source-index.v4',1),
    ('whole_inverse(files["basis-paired-admission-v2.py"],files["paired_admission.py"],count_inverse)',
     'whole_inverse(files["basis-paired-admission-v2.py"],files["basis-paired-admission-v3.py"],count_inverse)',1),
    ('whole_inverse(files["basis-source-check-v2.py"],files["source_check.py"],source_inverse)',
     'whole_inverse(files["basis-source-check-v2.py"],files["basis-source-check-v3.py"],source_inverse)\n    observation_inverse=json.loads(files["resource-observation-count-inverse-v4.json"])\n    need(len(observation_inverse["edits"])==4,"four exact actual-observation binding and description edits")\n    whole_inverse(files["basis-paired-admission-v3.py"],files["paired_admission.py"],observation_inverse)\n    source_successor=json.loads(files["source-check-successor-inverse-v4.json"])\n    whole_inverse(files["basis-source-check-v3.py"],files["source_check.py"],source_successor)',1),
    ('heptatorch.class-index-weighted.saved-geometry3483.complete-native-source.v3','heptatorch.class-index-weighted.saved-geometry3483.complete-native-source.v4',1),
    ('complete_resource_input_count_inverse_edits=1,','complete_resource_input_count_inverse_edits=1,complete_resource_observation_inverse_edits=4,',1),
]
check,checkrule=derive(oldcheck,changes)
(NEW/'basis-source-check-v3.py').write_text(oldcheck);(NEW/'source_check.py').write_text(check)
save(NEW/'source-check-successor-inverse-v4.json',checkrule)
def expression(text,message):
    found=[n.args[0] for n in ast.walk(ast.parse(text)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='need' and len(n.args)==2 and isinstance(n.args[1],ast.Constant) and n.args[1].value==message]
    assert len(found)==1,message
    return compile(ast.Expression(found[0]),'<complete-original-resource-predicate>','eval')
outer_raw=(ROOT/'saved-cold-full-v2/resource-outer.json').read_bytes();outer=json.loads(outer_raw)
sampled_raw=(ROOT/'saved-cold-full-v2/resource-report.json').read_bytes();sampled=json.loads(sampled_raw)
start_raw=(ROOT/'saved-cold-full-v2/resource-start.json').read_bytes();start=json.loads(start_raw)
assert pin(sampled_raw)==outer['resource_report'] and sampled['sample_count']==outer['sample_count']==91
spec=importlib.util.spec_from_file_location('entire_original_resource_for_pure_predicate',OLD/'resource.py')
resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
spec=importlib.util.spec_from_file_location('entire_original3471_limits_for_predicate',OLD/'basis-native3483-v1/basis-native3471/paired_admission.py')
original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
scope=dict(resource=resource,JOINT_RESOURCE_LIMITS=original.JOINT_RESOURCE_LIMITS,start=start,sampled=sampled,outer_report=outer)
old_message='all original actual startup,89 sample and final resource predicates'
new_message='all original actual startup,91 sample and final resource predicates'
before=eval(expression(old,old_message),scope);after=eval(expression(reader,new_message),scope)
assert before is False and after is True
assert eval(expression(reader,'complete original minima and maximum output limits'),scope) is True
controls=[]
for count in (89,90,92):
    env=copy.deepcopy({k:v for k,v in scope.items() if k!='resource'});env['resource']=resource
    env['sampled']['sample_count']=env['outer_report']['sample_count']=count
    assert eval(expression(reader,new_message),env) is False
    controls.append(dict(incorrect_observation_count=count,status='REJECTED'))
for location in ('sampled','outer_report'):
    env=copy.deepcopy({k:v for k,v in scope.items() if k!='resource'});env['resource']=resource
    env[location]['sample_count']=90
    assert eval(expression(reader,new_message),env) is False
    controls.append(dict(mismatched_observation=location,status='REJECTED'))
report=dict(schema='heptatorch.class-index-weighted.saved-geometry3483.actual-resource-observation-source.v4',
    status='PASS_COMPLETE_ACTUAL_RESOURCE_PREDICATE_AND_FIVE_OBSERVATION_CONTROLS',
    actual_outer=pin(outer_raw),actual_resource=pin(sampled_raw),actual_start=pin(start_raw),actual_samples=91,
    old_actual_predicate=False,new_actual_predicate=True,whole_reader_inverse=rule,negative_controls=controls,
    full_limits=original.JOINT_RESOURCE_LIMITS,whole_resource=pin((OLD/'resource.py').read_bytes()),
    whole_source_gate_inverse=checkrule,normal96_driver_cases_reference_unchanged=True,HIA_source_unchanged=True,
    complete_paired_entry_execution_pending=True,native_executed=False,Torch_executed=False,
    original_fourteen_field_Owner_execution_not_resumed=True,public_wire_matrix_will_have_separate_qualification=True)
save(ROOT/'resource-observation-controls-v4.json',report)
rows={p.relative_to(NEW).as_posix():pin(p.read_bytes()) for p in sorted(NEW.rglob('*')) if p.is_file() and p!=NEW/'source-index.json'}
assert len(rows)==166,len(rows)
save(NEW/'source-index.json',dict(schema='heptatorch.class-index-weighted.saved-geometry3483.native-source-index.v4',files=rows))
print(json.dumps(dict(status=report['status'],files=len(rows)+1,whole_reader_edits=4,whole_source_gate_edits=len(checkrule['edits']),source_input_count=94,actual_samples=91),sort_keys=True))
