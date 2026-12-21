"""Recheck the complete frozen source inventory without importing target modules."""
import argparse,ast,hashlib,json,pathlib,stat
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def main():
 a=argparse.ArgumentParser();a.add_argument('--input-root',type=pathlib.Path,required=True);a.add_argument('--builder',type=pathlib.Path,required=True);a.add_argument('--runner',type=pathlib.Path,required=True);a.add_argument('--review-json',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);q=a.parse_args()
 q.output.mkdir(exist_ok=False);ledger={}
 def read(p,expected=None,relative=None):
  before=ident(p);raw=p.read_bytes();assert stat.S_ISREG(before[2]) and before[-1]==1 and ident(p)==before
  if expected:assert sha(raw)==expected,(str(p),sha(raw),expected)
  ledger[str(p)]={'physical':before,'bytes':len(raw),'sha256':sha(raw),'mode':stat.S_IMODE(before[2])}
  if relative:
   dest=q.output/'inputs'/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);dest.chmod(stat.S_IMODE(before[2]));assert dest.read_bytes()==raw
  return raw
 report_raw=read(q.input_root/'report.json','a543f4c0801f6dff1cd0698006002703965942ba3b63c95f97b44af4fbd21392','inventory.json');inventory=json.loads(report_raw)
 review_raw=read(q.review_json,relative='review-input.json');review=json.loads(review_raw)
 runner=read(q.runner,'652231b2db3d9a602c4743045f535b1dcf1a1119846e0ff184d5e2314acb4511','preflight_original.py')
 builder=read(q.builder,'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46','build.py')
 read(pathlib.Path(__file__),relative='audit.py')
 class Own(ast.NodeVisitor):
  def __init__(self):self.yields=[];self.awaits=[];self.returns=[]
  def visit_FunctionDef(self,n):pass
  def visit_AsyncFunctionDef(self,n):pass
  def visit_ClassDef(self,n):pass
  def visit_Lambda(self,n):pass
  def visit_Yield(self,n):self.yields.append(n.lineno)
  def visit_YieldFrom(self,n):self.yields.append(n.lineno)
  def visit_Await(self,n):self.awaits.append(n.lineno)
  def visit_Return(self,n):self.returns.append(n);self.generic_visit(n)
 functions=[];lazy=[]
 for relative,pin in inventory['files'].items():
  raw=read(q.input_root/'sources'/relative,pin['sha256'],'sources/'+relative);assert len(raw)==pin['bytes']
  tree=ast.parse(raw,filename=relative);defs={n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))};lines=raw.decode().splitlines(keepends=True)
  for name,record in pin['requested'].items():
   n=defs[name];start=min([n.lineno]+[d.lineno for d in n.decorator_list]);body=''.join(lines[start-1:n.end_lineno]).encode()
   assert len(body)==record['body_bytes'] and sha(body)==record['body_sha256']
   own=Own()
   for statement in n.body:own.visit(statement)
   assert own.yields==record['own_yields'] and own.awaits==record['own_awaits']
   literal=any(any(isinstance(z,(ast.GeneratorExp,ast.Lambda)) for z in ast.walk(x.value)) for x in own.returns if x.value is not None)
   fact={'file':relative,'function':name,'sha256':sha(body),'decorators':[ast.unparse(x) for x in n.decorator_list],'own_yields':own.yields,'own_awaits':own.awaits,'async':isinstance(n,ast.AsyncFunctionDef),'literal_lazy_return':literal}
   functions.append(fact)
   if fact['decorators'] or fact['own_yields'] or fact['own_awaits'] or fact['async'] or literal:lazy.append(fact)
 assert len(functions)==41 and len(lazy)==1
 assert lazy[0]['file']=='tests/current_runtime_public_f64_logical192.py' and lazy[0]['function']=='frozen_reader' and lazy[0]['decorators']==['contextmanager'] and lazy[0]['own_yields']
 route=ast.parse((q.output/'inputs/sources/tools/current_runtime/successor_admission/command_routes.py').read_bytes());aliases={}
 for n in route.body:
  if isinstance(n,ast.Assign) and isinstance(n.value,ast.Name):
   for target in n.targets:
    if isinstance(target,ast.Name):aliases[target.id]=n.value.id
 assert aliases['original_command_route']=='_current_complete_original_command_route'
 assert aliases['resource_original_domain']=='_current_complete_original_resource_domain'
 assert review['runner_sha256']==sha(runner) and review['inventory_sha256']==sha(report_raw)
 assert len(review['rows'])==33 and {r['stage'] for r in review['rows']}=={r['name'] for r in inventory['runner']['expanded_stages']}
 assert sum(r['original_public192_defect'] for r in review['rows'])==1
 btree=ast.parse(builder);check=next(n for n in btree.body if isinstance(n,ast.FunctionDef) and n.name=='check_sources')
 assert ast.unparse(check.body[-1])=='return (raw, units, summary)'
 generator=next(x for x in functions if x['function']=='current_source')
 assert not generator['own_yields'] and not generator['async'] and not generator['decorators']
 for p,pin in ledger.items():assert ident(pathlib.Path(p))==pin['physical'] and sha(pathlib.Path(p).read_bytes())==pin['sha256']
 result={'status':'PASS_FROZEN_STATIC_RETURN_INVENTORY_RECHECK','files':len(inventory['files']),'functions':len(functions),'callbacks':33,'other_callbacks_reviewed':32,'functions_rechecked':functions,'known_lazy_return':lazy,'command_name_rebindings':{k:aliases[k] for k in ('original_command_route','resource_original_domain')},'review':review,'all_inputs_physically_unchanged':True,'target_modules_imported':False,'historical_generator_executed':False,'native_executed':False,'source33_qualified':False}
 for name,value in [('report.json',result),('input-physical-ledger.json',ledger)]:
  (q.output/name).write_text(json.dumps(value,indent=2,sort_keys=True)+chr(10))
 print(json.dumps({'status':result['status'],'files':len(inventory['files']),'functions':len(functions),'callbacks':33,'report_bytes':(q.output/'report.json').stat().st_size,'report_sha256':sha((q.output/'report.json').read_bytes()),'target_modules_imported':False},sort_keys=True))
if __name__=='__main__':main()
