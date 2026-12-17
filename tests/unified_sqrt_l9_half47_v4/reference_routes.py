"""Whole-source reference routing at each actual producer; no producer path aliases."""
import ast,importlib,json,sys
from pathlib import Path
PINS={
 'current_runtime_half_neg_successor.py':'1d5a464ad7ff3ac56656cd361de2024ca77db3ead2e9da6687a043039a3a5b41',
 'current_runtime_half_addsub_successor.py':'153badd8fba008f88fd87ebbf71388b90504fd5dedeb8a78c86f9a5e18298528',
 'current_runtime_half_div_successor.py':'f31377a5aa6450e29bb7220c1af2e0bc1fa8a5405efe04b81c48e56cf7b3aeb8'}
NAMES={name:'common2662-'+name for name in PINS}
def method(raw,cls,name):
 c=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef) and n.name==cls)
 n=next(n for n in c.body if isinstance(n,ast.FunctionDef) and n.name==name)
 return b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def derive(repository,base):
 repository=Path(repository);outputs={};digests={}
 for name in PINS:
  old=base.read(repository/'tests'/name,PINS[name]);edits=[]
  if name=='current_runtime_half_neg_successor.py':
   edits=[(b"        self.reference = run.read_reference(self.reference_directory,\n                                            self.reference_execution, inputs)",
     b"        self.reference = EXACT_ADAPTER.actual_negation_reference(\n            self.reference_directory, self.reference_execution, inputs)",1,
     'whole original read_reference executes at its true independently recorded producer repository')]
  elif name=='current_runtime_half_addsub_successor.py':
   edits=[(PINS['current_runtime_half_neg_successor.py'].encode(),digests['current_runtime_half_neg_successor.py'].encode(),1,
     'actual complete derived negation helper identity with preserved numerical and Owner methods'),
     (b'            path = tests / helper\n            inputs.bind(path, digest)',
      b'            path = EXACT_ADAPTER.successor_source(helper, digest, inputs)\n            inputs.bind(path, digest)',1,
      'explicit actual physical predecessor helper source, original source retained and inverted')]
  else:
   edits=[(PINS['current_runtime_half_addsub_successor.py'].encode(),digests['current_runtime_half_addsub_successor.py'].encode(),1,
     'actual complete derived add/sub helper identity with preserved numerical and Owner methods'),
     (b"        helper=self.repository/'tests/current_runtime_half_addsub_successor.py'\n        inputs.bind(helper,ADDSUB_HELPER)",
      b"        helper=EXACT_ADAPTER.successor_source('current_runtime_half_addsub_successor.py', ADDSUB_HELPER, inputs)\n        inputs.bind(helper,ADDSUB_HELPER)",1,
      'explicit actual physical add/sub helper source, original source retained and inverted')]
  if name=='current_runtime_half_div_successor.py':
   edits += [(b"            self.half_div_successor=Successor(repository,reader_directory,\n                division_reference['root'],division_reference['execution'],inputs,self.half_addsub_successor)",
     b"            self.half_div_successor=Successor(repository,reader_directory,\n                division_reference['root'],division_reference['execution'],inputs,self.half_addsub_successor)\n"
     b"            self.half_sqrt_successor=EXACT_ADAPTER.sqrt_successor(self.half_div_successor,inputs)",1,
     'bind both exact original sqrt inputs through the complete existing actual unary15 reader'),
    (b"def entry(driver):return self.half_div_successor.wrap_entry(original)(driver)",
     b"def entry(driver):return self.half_sqrt_successor.wrap_entry(original)(driver)",1,
     'scope only2 additional sqrt slots around the unchanged88 arithmetic rejection dispatchers')]
  allowed={'Successor','adapter_type'} if name=='current_runtime_half_div_successor.py' else {'Successor'}
  body,proof=base.edited(old,edits,allowed_functions=allowed)
  a=next(n for n in ast.parse(old).body if isinstance(n,ast.ClassDef) and n.name=='Successor')
  b=next(n for n in ast.parse(body).body if isinstance(n,ast.ClassDef) and n.name=='Successor')
  an={n.name for n in a.body if isinstance(n,ast.FunctionDef)};bn={n.name for n in b.body if isinstance(n,ast.FunctionDef)}
  base.need(an==bn and {n for n in an if method(old,'Successor',n)!=method(body,'Successor',n)}=={'__init__'},
    'only explicit reference/source binding changes; every numeric, Owner and rejection method byte unchanged')
  proof.update(unchanged_Successor_methods=sorted(an-{'__init__'}),
    actual_physical_source_and_reference_binding_changed=True,original_numerical_Owner_and_reject_predicates_changed=False,
    explicit_two_sqrt_entry_dispatch_added=(name=='current_runtime_half_div_successor.py'))
  outputs[NAMES[name]]=body;outputs[NAMES[name]+'.inverse.json']=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode()
  digests[name]=base.sha(body)
 return outputs
def actual_negation_reference(context,directory,execution,inputs):
 shared=context.shared;need=shared.need
 cohort=shared.bind_actual(shared.COHORT,context.repository,shared.PREFIX,inputs)
 item=cohort['cohorts']['half_neg'];repository=Path(item['repository'])
 need(Path(directory).resolve(strict=True)==Path(item['reference']) and Path(execution).resolve(strict=True)==Path(item['execution']),
   'exact already recorded shared actual371 paths')
 prefixes=('half_neg','numeric_predicates','current_runtime_typed_relu_controls','current_runtime_half_div_controls')
 selected=lambda name:any(name==p or name.startswith(p+'.') for p in prefixes)
 previous={name:value for name,value in sys.modules.items() if selected(name)};prior=list(sys.path)
 try:
  for name in previous:del sys.modules[name]
  sys.path.insert(0,str(repository/'tests'))
  run=importlib.import_module('half_neg.run');cases=importlib.import_module('half_neg.cases')
  need(Path(run.__file__).resolve(strict=True)==repository/'tests/half_neg/run.py'
    and Path(cases.__file__).resolve(strict=True)==repository/'tests/half_neg/cases.py'
    and run.ROOT==repository,'actual whole source modules retain their real __file__ and computed ROOT')
  need(shared.pin(inputs.bind(run.__file__))['sha256']=='f36fe06d82b539d5f4d3324a91ce2d0d9ab6a9d2033892e274d8c1377c53bec2',
    'entire unchanged actual original371 reader')
  for name,value in sorted(sys.modules.items()):
   if selected(name) and getattr(value,'__file__',None):
    path=Path(value.__file__).resolve(strict=True)
    need(path.is_relative_to(repository/'tests'),'every selected actual reader dependency belongs to its real producer')
    inputs.bind(path)
  actual=run.read_reference(Path(directory),Path(execution),inputs)
  need(actual['report_sha256']==item['report']['sha256'] and actual['report']['cases']==371,
    'whole original read_reference passes at the actual producer; every row/blob/PID/argv remains bound')
  return actual
 finally:
  for name in list(sys.modules):
   if selected(name):del sys.modules[name]
  sys.modules.update(previous);sys.path[:]=prior
