#!/usr/bin/env python3
"""Retarget the whole original binary96 controller; preserve every runtime predicate."""
import ast,base64,copy,gzip,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def j(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
raw=(HERE/'input.json').read_bytes();need(pin(raw)==dict(bytes=1303506,sha256='166279ea6d45885abeb1fbd36ac03ce98d267a47d97b984269480252047ba1cd'),'entire frozen original inputs');C=json.loads(raw)
raw=(HERE/'consumer-package.json').read_bytes();need(pin(raw)==dict(bytes=649679,sha256='ff0789b9c5c63988de4a10bdae2b74b80813060586b806299c8202159217c938'),'entire frozen published consumer package');package=json.loads(raw)
for name,row in package['files'].items():need((HERE/'consumer'/name).read_bytes()==row['text'].encode() and pin(row['text'].encode())==row['pin'],'entire already-frozen consumer '+name)
OUT=HERE/'controller';OUT.mkdir(exist_ok=False);FILES={}
def add(name,text):
 need(name not in FILES,'one complete controller file '+name);data=text.encode();(OUT/name).write_bytes(data);FILES[name]=dict(text=text,pin=pin(data));return pin(data)
def apply(text,edits):
 basis=text
 for a,b,count in edits:need(text.count(a)==count and b not in text,'complete controller forward cardinality '+a[:90]);text=text.replace(a,b)
 inverse=text
 for a,b,count in reversed(edits):need(inverse.count(b)==count,'complete controller reverse cardinality');inverse=inverse.replace(b,a)
 need(inverse==basis,'entire original controller inverse')
 return text,dict(original=pin(basis.encode()),effective=pin(text.encode()),whole_original_source_inverse=True,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
def fn(text,name):
 nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name];need(len(nodes)==1,'one complete controller function '+name);return ast.get_source_segment(text,nodes[0])
basis=C['original_controller'];spec0=json.loads(C['original_spec']);spec=copy.deepcopy(spec0)
spec.update(schema='heptatorch.combined3397.original-binary96-native-replay-spec.r148.v1',group='/data/heptatorch-native-gap-r6-binary96-3397-native-replay-r148-v1',build_root='/data/heptatorch-combined-training-owner3397-r148-cold-v2',
 source=C['profile']['source'],native=C['profile']['native'],paired_report=C['profile']['paired_report'],execution_lock=C['profile_pin'],execution_lock_path=C['profile_path'],
 original_reader_repository=spec0['build_root']+'/repository',successor_source_ref='89420aaa1a16d362ff5af57047ccac98385f0e35',successor_inputs={C['shared_namespace']+'/'+n:w for n,w in C['shared_files'].items()})
for name,row in package['files'].items():spec['successor_inputs'][C['namespace']+'/'+name]=row['pin']
need(len(spec['successor_inputs'])==86,'complete72 shared plus14 independent consumer sources')
guard='''def complete_controller_inverse():
 import ast
 here=Path(__file__).resolve().parent;proof=json.loads((here/'controller-inverse.json').read_bytes())
 before=fixed(here/'basis-controller3368.py',proof['original']);after=fixed(Path(__file__).resolve(),proof['effective'])
 text=after.decode()
 for edit in reversed(proof['edits']):
  need(text.count(edit['after'])==edit['count'],'whole controller inverse cardinality');text=text.replace(edit['after'],edit['before'])
 need(text.encode()==before,'entire original10684-byte96 controller restored')
 def function(raw,name):
  source=raw.decode();nodes=[n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==name]
  need(len(nodes)==1,'one complete original controller function '+name);return ast.get_source_segment(source,nodes[0]).encode()
 for name,want in proof['unchanged_functions'].items():
  left=function(before,name);right=function(after,name)
  need(left==right and dict(bytes=len(right),sha256=hashlib.sha256(right).hexdigest())==want,'every whole original controller/resource function '+name)
 original=json.loads(fixed(here/'basis-spec3368.json',proof['original_spec']))
 for key in ('gate_inputs','binding_inputs','reader_build_inputs','gate_root','reference','source_ref','binding_source_ref','build_source_ref','source_prefix'):
  need(SPEC[key]==original[key],'entire original physical reference and helper census '+key)
 need(SPEC['original_reader_repository']==original['build_root']+'/repository','all five original builder helpers remain at their original physical root')
 need(len(SPEC['successor_inputs'])==86,'all72 shared and14 consumer successors retained')
 return proof
'''
edits=[
 ("'H-joint-binary-spec-v2.json'","'actual-spec.json'",1),
 ("P=D/'tests/training_joint3368_binary96_v1';C=BR/'build'","P=D/'tests/combined_training_owner3397_binary96_r148_v1';C=BR/'build';OLD_READER=Path(SPEC['original_reader_repository'])",1),
 ("need(__debug__ and sys.flags.isolated",guard+"need(__debug__ and sys.flags.isolated",1),
 ("G.mkdir(parents=True,exist_ok=False);started=time.monotonic()","controller_inverse=complete_controller_inverse()\nG.mkdir(parents=True,exist_ok=False);started=time.monotonic()",1),
 ("schema='heptatorch.training-joint3368.binary96.complete-H-gate-attempt.v1'","schema='heptatorch.combined3397.binary96.complete-H-gate-attempt.r148.v1'",1),
 ("binding_source_ref=SPEC['binding_source_ref'],Torch_executed=False","binding_source_ref=SPEC['binding_source_ref'],successor_source_ref=SPEC['successor_source_ref'],Torch_executed=False",1),
 (" save(G/'request-spec.json',SPEC)\n"," save(G/'request-spec.json',SPEC)\n save(G/'whole-controller-inverse.json',controller_inverse)\n",1),
 ("build_restore=restore(R,SPEC['reader_build_inputs']","build_restore=restore(OLD_READER,SPEC['reader_build_inputs']",1),
 (" need(len(binding_restore)==39,'every complete independent binding-only source')\n"," need(len(binding_restore)==39,'every complete independent binding-only source')\n successor_restore=restore(D,SPEC['successor_inputs'],SPEC['successor_source_ref'],'');save(G/'combined3397-successor-restoration.json',successor_restore)\n need(len(successor_restore)==86,'all complete72 shared and14 consumer files')\n",1),
 ("pair['functions']==3368","pair['functions']==3397",1),
 ("pair['schema']=='heptatorch.training-joint3368.paired-cold.v1'","pair['schema']=='heptatorch.combined-training-owner3397.paired-cold.r148.v1'",1),
 ("'complete actual3368 dense pair; the shared reader rereads the entire separate source proof, three full parents, original builder and every process; their producers were not rerun here'","'complete actual3397 dense pair; the shared reader rereads the entire source proof, four immediate and seven ancestor inverses, original builders and every process; their producers were not rerun here'",1),
 ("observed['schema']=='heptatorch.training-joint3368.observed-pair.v1'","observed['schema']=='heptatorch.combined3397.observed-pair.r148.v1'",1),
 ("'original complete3368 root admission schema'","'actual complete3397 root admission schema'",1),
 ("observed['functions']==3368","observed['functions']==3397",1),
 ("((D,SPEC['gate_inputs']),(R,SPEC['reader_build_inputs']),(D,SPEC['binding_inputs']))","((D,SPEC['gate_inputs']),(OLD_READER,SPEC['reader_build_inputs']),(D,SPEC['binding_inputs']),(D,SPEC['successor_inputs']))",1),
 ("PASS_COMPLETE_TRAINING_JOINT3368_BINARY96_NATIVE_AND_FULL_RAW_REPLAY","PASS_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_NATIVE_AND_FULL_RAW_REPLAY",1),
 ("FAIL_COMPLETE_TRAINING_JOINT3368_BINARY96_ATTEMPT_RETAINED","FAIL_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_ATTEMPT_RETAINED",1),
]
controller,inverse=apply(basis,edits)
names=('need','pin','save','fixed','restore','module','only_arg','profile','execute','argv_fields')
inverse['unchanged_functions']={}
for name in names:need(fn(basis,name)==fn(controller,name),'whole unchanged controller function '+name);inverse['unchanged_functions'][name]=pin(fn(basis,name).encode())
start=basis.index(" for mode in ('native','replay'):");end=basis.index(" for root,inventory in ",start)
native_block=basis[start:end];need(native_block in controller,'entire original numeric/resource and full raw replay main block unchanged')
inverse.update(original_spec=pin(C['original_spec'].encode()),complete_original_native_and_replay_block=pin(native_block.encode()),all_original_resource_functions_whole_unchanged=True,
 all_original_96_85_11_237_12_predicates_unchanged=True,all_original_PID_EOF_pressure_Owner_reference_and_lifetime_predicates_unchanged=True,numerical_qualification_transferred=False)
compile(controller,str(OUT/'run.py'),'exec',dont_inherit=True,optimize=0)
add('basis-controller3368.py',basis);add('basis-spec3368.json',C['original_spec']);add('run.py',controller);add('controller-inverse.json',j(inverse));add('actual-spec.json',j(spec))
payload=(HERE/'consumer-package.json').read_bytes();packed=gzip.compress(payload,mtime=0);need(gzip.decompress(packed)==payload,'whole consumer gzip transport')
(HERE/'consumer-package.json.gz').write_bytes(packed);(HERE/'consumer-package.json.gz.b64').write_text(base64.b64encode(packed).decode()+'\n')
package_out=dict(schema='heptatorch.combined3397.original-binary96-controller-package.r148.v1',files=FILES,consumer_package=pin(payload),consumer_package_gzip=pin(packed),source_commit=spec['successor_source_ref'],
 consumer_namespace=C['namespace'],shared_namespace=C['shared_namespace'],shared_source_repository='/data/heptatorch-native-gap-r6-shared3397-admission-r148-v1/repository',shared_files=C['shared_files'],
 original_reference_repository=spec['gate_root'],original_reference=spec['reference'],group=spec['group'],source=spec['source'],native=spec['native'],
 status='PASS_WHOLE_ORIGINAL_CONTROLLER_INVERSE_AND_UNCHANGED_RUNTIME_BLOCK_ONLY',native_executed=False,Torch_executed=False,numerical_qualification=False)
(HERE/'controller-package.json').write_text(j(package_out))
print(j({k:package_out[k] for k in ('status','consumer_package','consumer_package_gzip','source_commit','group')}),end='')
