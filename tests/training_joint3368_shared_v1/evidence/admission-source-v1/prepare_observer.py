#!/usr/bin/env python3
import ast,hashlib,json,sys,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent/'repository-v2/tests/training_joint3368_shared_v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return json.dumps(v,sort_keys=True,indent=2)+'\n'
basis=(HERE/'basis-observe3271.py').read_bytes();text=basis.decode();edits=[]
def edit(a,b,n=1):
 global text
 assert a!=b and text.count(a)==n,(a,text.count(a));text=text.replace(a,b);edits.append(dict(before=a,after=b,count=n))
edit('Read every actual3271 cold product and producer before freezing execution identities.','Read every actual3368 dense cold product and producer before freezing execution identities.')
edit("HERE/'source-lock.json'","HERE/'observer-source-lock.json'",2)
edit("  part=json.loads(admission.read(a.paired/'source/partition.json'))","  part=json.loads(admission.read(a.paired/'partition/partition.json'))")
edit("functions=3271","functions=3368")
edit("products=len(pair['builds']['native-first']['products'])","products=pair['builds']['native-first']['product_count']")
edit('heptatorch.training-rankn3271.complete-paired-readback.v1','heptatorch.training-joint3368.complete-paired-readback.v1')
edit('heptatorch.training-rankn3271.observed-pair.v1','heptatorch.training-joint3368.observed-pair.v1')
edit(' admission.validate_inverse()',''' original=admission.read(HERE/'basis-observe3271.py');derived=admission.read(__file__)
 origin=json.loads(admission.read(HERE/'observer-inverse.json'))
 admission.need(admission.pin(original)==origin['basis'] and admission.pin(derived)==origin['derived'],'whole original observer source identities')
 inverse=derived
 for e in reversed(origin['edits']):
  before_text,after_text=e['before'].encode(),e['after'].encode();admission.need(inverse.count(after_text)==e['count'],'whole original observer inverse cardinality');inverse=inverse.replace(after_text,before_text)
 admission.need(inverse==original,'entire original observer source inverse')
 admission.validate_inverse()''')
inverse=text
for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==basis;compile(text,str(HERE/'observe.py'),'exec')
(HERE/'observe.py').write_text(text)
(HERE/'observer-inverse.json').write_text(dump(dict(schema='heptatorch.training-joint3368.observer.whole-inverse.v1',basis=pin(basis),derived=pin(text.encode()),edits=edits,complete_original_observer_inverse=True)))
names=['admission.py','admission-inverse.json','basis-admission3271.py','basis-admission3227.py','original-admission3271-inverse.json','cold-contract.json','observe.py','observer-inverse.json','basis-observe3271.py']
lock=dict(schema='heptatorch.training-joint3368.complete-observer-source-lock.v1',files={n:pin((HERE/n).read_bytes()) for n in names},numerical_qualification_transferred=False)
(HERE/'observer-source-lock.json').write_text(dump(lock))
s=importlib.util.spec_from_file_location('admission',HERE/'admission.py');m=importlib.util.module_from_spec(s);sys.modules['admission']=m;s.loader.exec_module(m)
inverse=m.validate_inverse()
s=importlib.util.spec_from_file_location('joint3368_observer',HERE/'observe.py');o=importlib.util.module_from_spec(s);s.loader.exec_module(o)
actual_sources=o.sources(pin((HERE/'observer-source-lock.json').read_bytes())['sha256'])
old_ast={n.name:ast.get_source_segment((HERE/'basis-admission3271.py').read_text(),n) for n in ast.parse((HERE/'basis-admission3271.py').read_text()).body if isinstance(n,ast.FunctionDef)}
new_ast={n.name:ast.get_source_segment((HERE/'admission.py').read_text(),n) for n in ast.parse((HERE/'admission.py').read_text()).body if isinstance(n,ast.FunctionDef)}
assert all(old_ast[n]==new_ast[n] for n in ('need','pin','read'))
base=dict(source=m.SOURCE,functions=3368,math_profile='avx2_ha',native=None,paired_report=None,builds=None,units=28,products=91)
rejected=[]
for label,k,v in [('wrong_source','source',dict(bytes=0,sha256='0'*64)),('old_function_count','functions',3271),('wrong_math_profile','math_profile','other'),('zero_units','units',0),('object_overflow','units',65),('product_population','products',90)]:
 value=dict(base);value[k]=v
 try:m._admit_observation(Path('/actual-cold-not-read-by-source-controls'),value)
 except ValueError:rejected.append(label)
 else:raise AssertionError(label)
assert len(rejected)==6
report=dict(status='PASS_COMPLETE3368_ADMISSION_AND_OBSERVER_SOURCE_ONLY',admission=pin((HERE/'admission.py').read_bytes()),observer=pin((HERE/'observe.py').read_bytes()),source_lock=pin((HERE/'observer-source-lock.json').read_bytes()),whole_inverses=inverse,all_actual_sources=actual_sources,source_files=len(actual_sources),unchanged_original_helpers=['need','pin','read'],rejected_profile_shape_controls=rejected,native_executed=False,Torch_executed=False,actual_cold_read_executed=False)
E=HERE/'evidence/admission-source-v1';E.mkdir(parents=True,exist_ok=True);(E/'report.json').write_text(dump(report))
print(dump({k:report[k] for k in ('status','admission','observer','source_lock','source_files','rejected_profile_shape_controls')}))
