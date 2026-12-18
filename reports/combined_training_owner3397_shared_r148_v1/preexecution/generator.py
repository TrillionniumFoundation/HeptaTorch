#!/usr/bin/env python3
"""Derive a complete3397 observer from the whole frozen3395 reader."""
import ast,copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
I=json.loads((HERE/'inputs.json').read_bytes())
OLD=I['old_files'];CFILES={r['path'].split('/')[-1]:r for r in I['cold_files']}
C=json.loads(CFILES['actual-config.json']['content'])
A=json.loads(I['source_admission']);PAIR=json.loads(I['paired_report'])
OUT=HERE/'observer-v2';OUT.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def put(name,text):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 return pin(text)
class Derivation:
 def __init__(self,basis):self.basis=basis;self.text=basis;self.edits=[]
 def change(self,before,after,count=1):
  need(before!=after and self.text.count(before)==count,'exact replacement cardinality '+repr(before[:100]))
  need(self.text.count(after)==0,'replacement inverse is unambiguous '+repr(after[:100]))
  self.text=self.text.replace(before,after);self.edits.append(dict(before=before,after=after,count=count))
 def proof(self,schema):
  inverse=self.text
  for e in reversed(self.edits):
   need(inverse.count(e['after'])==e['count'],'whole inverse cardinality')
   inverse=inverse.replace(e['after'],e['before'])
  need(inverse==self.basis,'entire original restored')
  ast.parse(self.text)
  return dict(schema=schema,basis=pin(self.basis),derived=pin(self.text),edits=self.edits,whole_original_source_inverse=True,original_semantic_checks_removed=0)
def fn(text,name):
 n=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name)
 return ast.get_source_segment(text,n)
need(A['functions']==3397 and A['source']==C['source_pin']==PAIR['source'],'one complete actual3397 source')
need(PAIR['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and PAIR['complete_products_identical'] and PAIR['partition_units']==29 and PAIR['product_count']==94,'actual paired build')
for row in I['cold_files']:need(pin(row['content'])=={k:row[k] for k in ('bytes','sha256')},'entire frozen cold source '+row['path'])
old_contract=json.loads(OLD['cold-contract.json'])
old_observer_lock=json.loads(OLD['observer-source-lock.json'])
for n,w in old_observer_lock['files'].items():need(pin(OLD[n])==w,'whole original3395 observer '+n)
for n,t in OLD.items():put('original3395/'+n,t)
cold_prefix=CFILES['run.py']['path'].rsplit('/',1)[0]
cold_repo=C['output'].rsplit('/build',1)[0]+'/repository'
contract=dict(schema='heptatorch.combined3397.complete-cold-contract.r148.v1',
 config=C,config_pin=pin(CFILES['actual-config.json']['content']),
 builder_contract=json.loads(CFILES['builder-lock.json']['content']),builder_contract_pin=pin(CFILES['builder-lock.json']['content']),
 cold_driver_pin=pin(CFILES['run.py']['content']),
 cold_source_inputs=json.loads(CFILES['build-inputs-lock.json']['content'])['files'],
 cold_source_lock_pin=pin(CFILES['build-inputs-lock.json']['content']),
 source_inputs=A['inputs'],parents={r['path']:r['pin'] for r in C['source_parents'].values()},
 source_proof_pin=pin(I['source_admission']),
 builder_owner_inverse_pin=pin(CFILES['builder-owner-inverse.json']['content']),
 original3395_admission=pin(OLD['admission.py']),original3395_contract=pin(OLD['cold-contract.json']),
 original3395_observer_census=old_observer_lock,
 whole_completed_cold_controller_inverse=pin(CFILES['controller-inverse.json']['content']),
 cold_repository=cold_repo,cold_package=cold_prefix,
 original_helper_repository=I['original_helper_repository'])
expected={cold_repo+'/'+cold_prefix+'/actual-config.json':contract['config_pin'],
 cold_repo+'/'+cold_prefix+'/run.py':contract['cold_driver_pin'],
 cold_repo+'/'+cold_prefix+'/builder-lock.json':contract['builder_contract_pin'],
 cold_repo+'/'+cold_prefix+'/builder-owner-inverse.json':contract['builder_owner_inverse_pin'],
 C['source']:C['source_pin'],C['source_report']:contract['source_proof_pin'],C['supervisor']:dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')}
for name in ('compiler','linker'):expected[C[name]]=C['tool_pins'][name]
expected.update({C['source_repository']+'/'+p:w for p,w in C['source_producer_inputs'].items()})
expected.update(contract['source_inputs']);expected.update(contract['parents'])
expected.update({row['path']:row['pin'] for row in C['source_artifacts'].values()})
for relative,w in C['builder_pins'].items():
 for root in (C['builder'],C['output']+'/builder'):expected[root+'/'+relative]=w
expected[C['output']+'/composed/aggregate.hepta']=C['source_pin']
expected[C['output']+'/composed/source-admission.json']=contract['source_proof_pin']
need(expected==PAIR['inputs'],'all and only136 complete actual cold inputs reconstructed from independent frozen config/source contracts')
need(len(expected)==136,'complete136-input cold census')
contract['actual_cold_input_census']=expected
contract_text=js(contract);put('cold-contract.json',contract_text)
# Carry the original3395 whole-function source admission through an actually invoked, separately materialized whole module.
cold=CFILES['run.py']['content']
start=cold.index("  source_path=Path(C['source']);")
end=cold.index("  sup=Path(C['supervisor']);",start)
source_block=cold[start:end]
need('P.execute' not in source_block and 'subprocess' not in source_block and len(source_block)>6000,'only the complete original3397 source reader block')
source_block='\n'.join(line[1:] if line.startswith(' ') else line for line in source_block.splitlines())+'\n'
new_complete_sources="""def complete_sources(paired,a,bind):
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 historical=Path(__file__).resolve().parent/'original3395'
 original_path=historical/'admission.py';original_raw=bind(original_path,contract['original3395_admission'])
 spec=importlib.util.spec_from_file_location('whole_original3395_source_admission',original_path)
 original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
 need(read(original_path)==original_raw,'whole original3395 reader remains unchanged')
 for path,want in original.validate_inverse().items():bind(path,want)
 previous=json.loads(bind(historical/'cold-contract.json',contract['original3395_contract']))
 need(original.SOURCE==C['source_parents']['training3395']['pin'],'whole unchanged training3395 parent identity')
 old_proof=json.loads(bind(previous['config']['source_report'],previous['source_proof_pin']))
 original.complete_sources(Path(previous['config']['output']),old_proof,bind)
 for name,want in contract['original3395_observer_census']['files'].items():bind(historical/name,want)
 inputs={}
 def read(path):return bind(path)
"""+source_block+""" need(proof==a and pin(source)==SOURCE,'the complete copied and original3397 source admissions agree')
 need(Path(C['output'])==paired and C['source_pin']==SOURCE and C['source_report_pin']==contract['source_proof_pin'],'exact current source/cold physical paths')
 return contract"""
# Avoid Python local-name capture for the original module read: the outer read remains checked through bind.
new_complete_sources=new_complete_sources.replace("need(read(original_path)==original_raw","need(bind(original_path)==original_raw")
d=Derivation(OLD['admission.py'])
d.change(fn(d.text,'complete_sources'),new_complete_sources)
d.change('import hashlib,json,stat','import hashlib,importlib.util,json,stat')
d.change("SOURCE=dict(bytes=11117635,sha256='fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795')",
 "SOURCE=dict(bytes=11126583,sha256='dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a')")
old_pin='CONTRACT_PIN='+json.dumps(pin(OLD['cold-contract.json']),separators=(',',':'))
d.change(old_pin,'CONTRACT_PIN='+json.dumps(pin(contract_text),separators=(',',':')))
d.change("REPO=Path('/tmp/HeptaTorch-training-f32-joint3395-paired-H-v1/repository')","REPO=Path("+repr(cold_repo)+")")
# Extend, rather than replace, all complete original reader inverses.
d.change("('basis-admission3227.py','basis-admission3271.py','basis-admission3368.py')",
 "('basis-admission3227.py','basis-admission3271.py','basis-admission3368.py','basis-admission3395.py')",2)
needle="dict(bytes=14770,sha256='05daa0fa2f6b965c8375878bba47ee2ee56ce1f6232e11f5e3e0a60c99df63e8'))"
d.change(needle,needle[:-1]+",dict(bytes=17598,sha256='a4f94a1fce5d7182ce20a47186bef71e75c0db3ef517a22a0570c363f4c24e6e'))")
d.change("('original-admission3271-inverse.json','original-admission3368-inverse.json','admission-inverse.json')",
 "('original-admission3271-inverse.json','original-admission3368-inverse.json','original-admission3395-inverse.json','admission-inverse.json')")
d.change("heptatorch.training-joint3395.paired-cold.v1","heptatorch.combined-training-owner3397.paired-cold.r148.v1")
d.change("tools/current_runtime/training_f32_joint3395_cold_v1",cold_prefix)
d.change("heptatorch.training-f32-joint3395.complete-cold-inputs.v1","heptatorch.combined3397.cold-inputs.r148.v2")
d.change("heptatorch.training-f32-joint3395.observed-pair.v1","heptatorch.combined3397.observed-pair.r148.v1")
for prefix in ("frozen['functions']","p['functions']","part['functions']","b['functions']"):
 d.change(prefix+"==3395",prefix+"==3397")
d.change("b['linker_image16_derivation']['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e'",
 "b['linker_image16_derivation']['original_sha256']=='897156a42208e6de7c749c7153d2f363e0b7eab2747892b330be55d8aa734091'")
old_line=" expected.update(contract['source_inputs']);expected.update(contract['parents'])"
new_line=old_line+"""
 expected.update({row['path']:row['pin'] for row in C['source_artifacts'].values()})
 expected[str(package/'builder-owner-inverse.json')]=contract['builder_owner_inverse_pin']
 owner_raw=bind(package/'builder-owner-inverse.json',contract['builder_owner_inverse_pin'])
 owner_proof=json.loads(owner_raw);owner_builder_rows={row['path']:row for row in owner_proof['files']}
 need(len(owner_builder_rows)==3 and owner_proof['all_original_predicates_unchanged'] and owner_proof['semantic_checks_removed']==0,'all three complete Owner builder inverses')
 cold_proof=json.loads(bind(package/'controller-inverse.json',contract['whole_completed_cold_controller_inverse']))
 cold_original=bind(package/'basis-run3395-fma.py',cold_proof['basis'])
 cold_derived=bind(package/'run.py',cold_proof['successor']);cold_inverse=cold_derived
 for edit in reversed(cold_proof['edits']):
  before,after=edit['before'].encode(),edit['after'].encode()
  need(cold_inverse.count(after)==edit['count'],'whole original dense cold controller inverse cardinality')
  cold_inverse=cold_inverse.replace(after,before)
 need(cold_inverse==cold_original and cold_proof['whole_original_controller_inverse'] and cold_proof['original_semantic_checks_removed']==0,'entire original dense cold controller restored')
 need(all(cold_proof[k] for k in ('original_process_predicates_unchanged','original_native_toolchain_unchanged','original_compiler_and_linker_limits_unchanged','original_whole_product_census_mode_hash_and_reread_predicates_unchanged')),'every original dense build predicate retained')"""
d.change(old_line,new_line)
old_line="  need(stat.S_IMODE((paired/'builder'/rel).lstat().st_mode)==0o644,'actual complete copied builder mode')"
new_line=old_line+"""
  if relative in owner_builder_rows:
   row=owner_builder_rows[relative];old=row['whole_original'].encode();new=row['whole_successor'].encode()
   actual=bind(Path(C['builder'])/rel,w)
   need(actual==new and pin(old)==row['original'] and pin(new)==row['successor']==w and row['count']==1,'whole old and selected builder bodies '+relative)
   before=row['before'].encode();after=row['after'].encode()
   need(old.count(before)==new.count(after)==1 and old.replace(before,after,1)==new and new.replace(after,before,1)==old and row['complete_original_source_inverse'],'exact original builder Owner binding inverse '+relative)"""
d.change(old_line,new_line)
old_line=" need(p['inputs']==expected and json.loads(bind(paired/'inputs.json'))==expected,'all and only complete original cold inputs and physical paths')"
d.change(old_line," need(expected==contract['actual_cold_input_census'] and len(expected)==136,'complete frozen136-input actual cold census')\n"+old_line)
# Descriptive messages follow the current build; whole predecessor text is kept in the inverse.
d.change('Read both actual dense3395 cold trees, original inputs, and complete Q60/training inverses.',
 'Read both actual dense3397 cold trees, all original source readers and complete new Owner inverses.')
d.change('explicit actual3395 image observations','explicit actual3397 image observations')
d.change('exact actual3395 dense cold pair and limited source scope','exact actual3397 dense cold pair and limited source scope')
d.change('all six complete new cold producer files, including the whole original controller inverse',
 'all eight complete current cold producer files, including the whole original controller and Owner inverses')
admission_proof=d.proof('heptatorch.combined3397.complete-admission-inverse.r148.v1')
put('admission.py',d.text);put('admission-inverse.json',js(admission_proof))
# Include all previous intermediate sources unchanged under their complete current chain names.
for name in old_observer_lock['files']:
 if name not in ('admission.py','observe.py','cold-contract.json','admission-inverse.json','observer-inverse.json'):put(name,OLD[name])
put('basis-admission3395.py',OLD['admission.py'])
put('original-admission3395-inverse.json',OLD['admission-inverse.json'])
put('basis-observe3395.py',OLD['observe.py'])
put('original-observer3395-inverse.json',OLD['observer-inverse.json'])
put('basis-cold-run3397.py',cold)
put('source-gate-preservation.json',js(dict(schema='heptatorch.combined3397.shared-complete-source-preservation.r148.v1',
 original3395_source_reader=pin(OLD['admission.py']),original3395_complete_source_function=pin(fn(OLD['admission.py'],'complete_sources')),
 original3395_function_executed_unchanged=True,current3397_cold_controller=pin(cold),current3397_complete_source_block=pin(cold[start:end]),
 complete_block_indentation_shift_only=True,current3397_complete_source_function=pin(new_complete_sources),
 all_original_parent_and_new_source_predicates_retained=True,original_semantic_checks_removed=0)))
o=Derivation(OLD['observe.py'])
o.change("('basis-observe3271.py','basis-observe3368.py')","('basis-observe3271.py','basis-observe3368.py','basis-observe3395.py')")
needle="dict(bytes=4622,sha256='74bebc8a699b24ede0190ffd0295d939cd2dbf28d266434b488ef4a8f2c12fb5'))"
o.change(needle,needle[:-1]+",dict(bytes=5122,sha256='cc40a9120ad5cc882e09e3badfe93dff1a17ae99522248a00de712b2b1f64219'))")
o.change("('original-observer3368-inverse.json','observer-inverse.json')",
 "('original-observer3368-inverse.json','original-observer3395-inverse.json','observer-inverse.json')")
o.change('functions=3395','functions=3397')
o.change('heptatorch.training-f32-joint3395.complete-paired-readback.v1','heptatorch.combined3397.complete-paired-readback.r148.v1')
o.change('heptatorch.training-f32-joint3395.observed-pair.v1','heptatorch.combined3397.observed-pair.r148.v1')
o.change('Read every actual3395 dense cold product and all original producers before freezing execution identities.',
 'Read every actual3397 dense cold product and all complete original readers before freezing execution identities.')
put('observe.py',o.text);put('observer-inverse.json',js(o.proof('heptatorch.combined3397.complete-observer-inverse.r148.v1')))
files={p.relative_to(OUT).as_posix():pin(p.read_bytes()) for p in sorted(OUT.rglob('*')) if p.is_file()}
lock=dict(schema='heptatorch.combined3397.complete-observer-source-lock.r148.v1',files=files,numerical_qualification_transferred=False)
lock_text=js(lock);put('observer-source-lock.json',lock_text)
complete={p.relative_to(OUT).as_posix():dict(pin=pin(p.read_bytes()),text=p.read_text()) for p in sorted(OUT.rglob('*')) if p.is_file()}
result=dict(schema='heptatorch.combined3397.shared-observer-derivation.r148.v1',status='PASS_COMPLETE_SOURCE_DERIVATION_ONLY',
 namespace=I['new_namespace'],repository=I['new_repository'],source=A['source'],native=PAIR['native'],
 source_inputs=len(A['inputs']),cold_inputs=len(expected),original_helper_count=len(json.loads(OLD['source-lock.json'])['original_sources']),
 observer_files=len(complete),observer_source_lock=pin(lock_text),original3395_complete_source_reader_executed_by_successor=True,
 all_original_reader_and_observer_inverses_complete=True,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,files=complete)
(HERE/'observer-package-v2.json').write_text(js(result))
print(js({k:v for k,v in result.items() if k!='files'}),end='')
