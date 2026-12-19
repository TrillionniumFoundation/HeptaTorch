#!/usr/bin/env python3
"""Check complete common3692 observer source derivation without native execution."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat,sys,textwrap
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary source input')
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable complete source')
 return raw
def literal(raw,name):
 for node in ast.parse(raw).body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
   return ast.literal_eval(node.value)
 raise ValueError('missing literal '+name)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==1,'isolated source verifier')
 lock=json.loads(read(HERE/'source-lock.json'))
 need(len(lock['files'])==19,'complete source population')
 for name,wanted in lock['files'].items():
  raw=read(HERE/name);need(pin(raw)==wanted,'whole source '+name)
  if name.endswith('.py'):ast.parse(raw,filename=name)
 inverse=json.loads(read(HERE/'whole-factory-inverses.json'))
 need(len(inverse['records'])==4,'all four original factories')
 for record in inverse['records']:
  before=read(HERE/record['basis']);after=read(HERE/record['target'])
  need(pin(before)=={k:record['original'][k] for k in ('bytes','sha256')} and pin(after)=={k:record['derived'][k] for k in ('bytes','sha256')},'complete inverse endpoints')
  forward=before.decode();reverse=after.decode()
  for e in record['changes']:
   need(forward.count(e['before'])==e['count'],'entire forward occurrence');forward=forward.replace(e['before'],e['after'])
  for e in reversed(record['changes']):
   need(reverse.count(e['after'])==e['count'],'entire inverse occurrence');reverse=reverse.replace(e['after'],e['before'])
  need(forward.encode()==after and reverse.encode()==before,'all previous bytes restored')
 spec=importlib.util.spec_from_file_location('complete_common3692_source_admission',HERE/'common-source-admission.py')
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 raw=read(HERE/'source-proof-fixture.json');need(pin(raw)==module.PROOF,'whole existing source-only fixture')
 common=module.validate(json.loads(raw))
 need(common['source']==module.COMMON,'entire original common3675 proof')
 for name in ('templates/native-factory.py','templates/source-check.py','templates/pure-factory.py','bind.py'):
  need(literal(read(HERE/name),'SOURCE')==module.SOURCE,'exact new common source literal')
 need(literal(read(HERE/'templates/native-factory.py'),'SOURCE_PROOF')==module.PROOF,'exact complete common proof literal')
 template=read(HERE/'templates/native-factory.py').decode()
 begin="need(rankproof['schema']";end="'complete leading-rank source proof and original limits')"
 snippets=[];offset=0
 while True:
  i=template.find(begin,offset)
  if i<0:break
  j=template.index(end,i)+len(end);fragment=textwrap.dedent(template[i:j])
  node=ast.parse(fragment).body[0];need(isinstance(node,ast.Expr) and isinstance(node.value,ast.Call),'complete rank gate')
  snippets.append(ast.dump(node.value.args[0],include_attributes=False));offset=j
 need(len(snippets)==2 and snippets[0]==snippets[1],'same complete rank gate at preparation and native admission')
 original=read(HERE/'basis/original3608-native.py')
 need(pin(original)==dict(bytes=11896,sha256='fee7bfc501504e8651c7c31b943984bc04cc2558a42c54f7958bc26b816447c1'),'whole original native observer')
 for name,wanted in lock['files'].items():need(pin(read(HERE/name))==wanted,'all source inputs unchanged')
 print(json.dumps(dict(status='PASS_COMPLETE_COMMON3692_MSE_FACTORY_SOURCE_ONLY',source=module.SOURCE,proof=module.PROOF,files=20,whole_factory_inverses=4,identical_full_rank_predicates=2,original_comparer_bytes=14817,actual_common_cold_admission_still_required=True,native_executed=False,Torch_executed=False,numerical_qualification=False),sort_keys=True))
if __name__=='__main__':main()
