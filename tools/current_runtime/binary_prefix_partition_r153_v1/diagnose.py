"""Pure source diagnosis; original guards and both whole source programs are fixed."""
import ast,base64,gzip,hashlib,json,re,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=Path('/dev/shm/heptatorch-audit-dispatch3398-r153-v1')
INPUTS={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,want=None):
 st=p.stat();b=p.read_bytes();end=p.stat();need(all(getattr(st,k)==getattr(end,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode','st_nlink')),'stable complete file identity except access time')
 if want is not None:need(pin(b)==want,'whole input pin '+str(p))
 INPUTS[str(p)]=pin(b);return b
def load(p,name):
 b=read(p);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);need(p.read_bytes()==b,'whole helper unchanged');return m
def functions(b,count):
 rows=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',b,re.M|re.S));a={x[1].decode():x[0] for x in rows}
 need(len(a)==len(rows)==count and b[:rows[0].start()]+b''.join(a.values())==b,'whole ordered function census');return a
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated data-only guard proof')
 index=json.loads(read(HERE/'prepared-inputs.json'))
 for name,want in index.items():read(HERE/'inputs'/name,want)
 actual=functions(read(ORIGINAL/'actual3398.hepta',dict(bytes=11133315,sha256='8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d')),3398)
 old=functions(read(ORIGINAL/'canonical800.hepta',dict(bytes=2664217,sha256='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')),800)
 before=json.loads(read(ORIGINAL/'actual/report.json'));prior=next(r for r in before['stages'] if r['name']=='original-resource-binary')
 need(prior['status']=='FAIL' and 'exploration budget' in prior['traceback'],'original actual capacity failure retained')
 stage=HERE/'inputs';basis=load(stage/'command_routes_basis.py','own_binary_basis');original=load(stage/'binary_prefix.py','own_binary_original');part=load(stage/'fe_partition.py','own_binary_partition')
 try:original.prove_binary(actual,old,basis,part)
 except ValueError as exc:
  need(str(exc)=='FE complete guard partition: all branches must complete within the explicit exploration budget','exact original capacity failure')
  failure=dict(error=str(exc),traceback=traceback.format_exc())
 else:raise ValueError('original capacity failure not reproduced')
 expanded_calls=[]
 def expanded_complete(g,make,name,args,check,**kw):
  need(not {'maximum_leaves','maximum_attempts'}&set(kw),'unchanged original call budget')
  proof=part.complete(g,make,name,args,check,maximum_leaves=512,maximum_attempts=2047,**kw)
  expanded_calls.append(dict(name=name,arguments=part.serial(args,g),attempts=proof['attempts'],leaves=proof['leaf_count'],expressions=proof['split_expression_count']))
  return proof
 expanded=types.SimpleNamespace(load_guard=part.load_guard,serial=part.serial,complete=expanded_complete)
 diagnosis=original.prove_binary(actual,old,basis,expanded)
 replacement=load(stage/'binary_prefix_partitioned.py','own_binary_finite_original_operations')
 proof=replacement.prove_binary(actual,old,basis,part);facts=proof['complete_partitions'];flat=[p for r in facts for p in r['paths']]
 need(len(facts)==16 and {(r['operation'],r['left_original_validation'],r['right_original_validation']) for r in facts}=={(o,l,r) for o in range(1,5) for l in (0,1) for r in (0,1)},'complete four-operation by four-validation product')
 need(all([p['origin'] for p in r['paths']]==['actual','canonical'] for r in facts),'actual and canonical whole prefixes at every domain')
 need(all(p['unfinished_branches']==p['discarded_branches']==0 and p['entire_opaque_comparison_partition_checked'] and p['leaf_count']<=64 and p['attempts']<=255 for p in flat),'entire leaves under unchanged original budgets')
 driver=read(ORIGINAL/'run.py');assignments=[n for n in ast.walk(ast.parse(driver)) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='corruptions' for t in n.targets)]
 need(len(assignments)==1,'original complete semantic corruption collection');changes=ast.literal_eval(assignments[0].value);need(len(changes)==4,'all four original controls')
 controls=[]
 for label,name,edits in changes:
  bad=dict(actual);body=actual[name]
  for a,b in edits:need(a in body,'exact original corruption');body=body.replace(a,b,1)
  bad[name]=body
  try:replacement.prove_binary(bad,old,basis,part)
  except (ValueError,AssertionError,KeyError) as exc:
   need('exploration budget' not in str(exc) and 'complete path budget' not in str(exc),'semantic rejection rather than capacity')
   controls.append(dict(name=label,function=name,error_type=type(exc).__name__,error=str(exc),original=pin(actual[name]),altered=pin(body),rejected=True,budget_rejection=False))
  else:raise ValueError('unrejected original control '+label)
 inverse=json.loads(read(HERE/'whole-helper-inverse.json'))
 for name,want in index.items():
  if name!='binary_prefix_partitioned.py':read(ORIGINAL/'helpers'/name,want)
 for p,want in list(INPUTS.items()):read(Path(p),want)
 result=dict(status='PASS_COMPLETE_FINITE_OPCODE_PARTITION_WITH_ORIGINAL_GUARDS_AND_EFFECTS',original_actual_failure=prior,same_original_budget_failure=failure,capacity_diagnosis_only=dict(maximum_leaves=512,maximum_attempts=2047,calls=expanded_calls,proof=diagnosis,used_as_formal_admission=False),complete_original_operation_values=[1,2,3,4],complete_original_dtype_interval=[0,3],requires_grad_domain='full unsigned64',formal_complete_proof=proof,original_four_controls=controls,formal_original_budgets_unchanged=True,all_original_effect_and_terminal_checks_unchanged=True,no_paths_discarded=True,whole_helper_inverse=inverse,complete_inputs=INPUTS,all_complete_inputs_reread=True,other_agent_files_modified=False,native_or_Torch_executed=False,numerical_or_global_qualification=False)
 b=encoded(result);(HERE/'report.json').write_bytes(b);z=gzip.compress(b,mtime=0,compresslevel=9);text=base64.b64encode(z)+b'\n';(HERE/'report.json.gz.b64').write_bytes(text);transport=dict(json=pin(b),gzip=pin(z),base64=pin(text));(HERE/'transport.json').write_bytes(encoded(transport))
 need(gzip.decompress(base64.b64decode(text))==(HERE/'report.json').read_bytes()==b,'whole lossless report readback')
 print(json.dumps(dict(status=result['status'],report=pin(b),transport=transport,domain_rows=len(facts),formal_leaves=sum(p['leaf_count'] for p in flat),maximum_formal_leaf_count=max(p['leaf_count'] for p in flat),expanded_binary_calls=[x for x in expanded_calls if x['name']=='binary'],controls=controls)))
if __name__=='__main__':
 try:main()
 except BaseException:
  (HERE/'failure.json').write_bytes(encoded(dict(status='FAIL_INDEPENDENT_SOURCE_DIAGNOSIS_PRESERVED',traceback=traceback.format_exc(),inputs=INPUTS,native_or_Torch_executed=False)))
  raise
