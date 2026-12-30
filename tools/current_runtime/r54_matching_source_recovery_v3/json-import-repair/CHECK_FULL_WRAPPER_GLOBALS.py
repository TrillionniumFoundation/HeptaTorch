"""Verify the complete original refusal wrapper's explicit dependencies."""
import ast,builtins,hashlib,json,os,symtable,types,zlib,base64
from pathlib import Path
R=Path(__file__).parent;P=R.parent/'prepared-v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(name,b):
 m=types.ModuleType(name);exec(compile(b,'<'+name+'>','exec'),m.__dict__);return m
before=(P/'RECOVER_SOURCE_INSTALLER.bound.py').read_bytes();after=(R/'RECOVER_SOURCE_INSTALLER.v2.py').read_bytes()
O=module('_recovery_before',before);N=module('_recovery_after',after)
need(after==before.replace(b'header="""import copy\n',b'header="""import copy,json\n')and before.count(b'header="""import copy\n')==1,'one exact import-only repair')
def make(M,code):
 original=(R.parent/'originals/CHECK_SOURCE27_PURE.original.py').read_bytes();s=original.decode();body=s[s.index(' negative=[]\n'):s.index(' whole=json.loads',s.index(' negative=[]\n'))]
 adapted,inv=M.inverse(body.encode(),[(" for e in json.loads((OUT/'EXACT_TEN_LOCK_ROWS.json').read_bytes()):",' for e in exact_locks:'),(" bundle=json.loads((HERE/'SOURCE_INSTALL_BUNDLE.decoded.json').read_bytes())"," need(type(bundle)is dict,'whole bundle supplied by exact positive derivation')")])
 fn=next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)and n.name=='run_refusals');assignment=next(n for n in fn.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='header'for t in n.targets));header=ast.literal_eval(assignment.value)
 return header.encode()+adapted+b' return negative\n',inv
old,old_inv=make(O,before);new,new_inv=make(N,after)
need(old_inv==new_inv and O.top(old)['checks']==N.top(new)['checks'],'all original49 refusal code is byte-identical')
def global_review(code):
 S=symtable.symtable(code.decode(),'<complete_original49>','exec');refs=set()
 def walk(t):
  for s in t.get_symbols():
   if s.is_global()and s.is_referenced():refs.add(s.get_name())
  for c in t.get_children():walk(c)
 walk(S);M=module('_actual_generated_wrapper',code)
 missing=sorted(n for n in refs if n not in M.__dict__ and not hasattr(builtins,n))
 return dict(referenced_global_names=sorted(refs),module_bound_names=sorted(n for n in M.__dict__ if not n.startswith('__')),missing=missing),M
a,A=global_review(old);b,B=global_review(new)
need(a['missing']==['json']and b['missing']==[],'exact old NameError and complete new dependency closure')
need(B.json.loads('{"full_original_body":true}')==dict(full_original_body=True),'actual independent module json binding')
oldlaunch=(P/'RECOVERY_EXECUTION_ARGS.json').read_bytes();newlaunch=(R/'RECOVERY_EXECUTION_ARGS.v2.json').read_bytes();x,y=json.loads(oldlaunch),json.loads(newlaunch)
need(x['args'][:-1]==y['args'][:-1]and y['args'][-1].encode()==after and x['stdin']==y['stdin'],'only exact controller/key change and same whole518954 request')
fields=sorted(k for k in set(x)|set(y)if x.get(k)!=y.get(k));need(fields==['args','idempotency_key'],'all original resource/stdio/host fields unchanged')
need(x['idempotency_key']!=y['idempotency_key'],'fresh failure-preserving retry identity')
for n,bits in [('ORIGINAL49_WRAPPER.before.py',old),('ORIGINAL49_WRAPPER.after.py',new)]:
 p=R/n
 with p.open('xb')as f:f.write(bits);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==bits,'whole independently compiled wrapper')
li=N.meta_inverse(oldlaunch,newlaunch);d=enc(li);z=zlib.compress(d,9);compressed=enc(dict(schema='r54.matching-inspection.complete-launch-inverse-zlib.v1',compressed=pin(z),decoded=pin(d),data_base64=base64.b64encode(z).decode()))
with(R/'RECOVERY_LAUNCH_V1_V2_WHOLE_INVERSE.zlib_base64.json').open('xb')as f:f.write(compressed);f.flush();os.fsync(f.fileno())
report=enc(dict(status='PASS_FULL_ORIGINAL49_WRAPPER_GLOBAL_CLOSURE_IMPORT_ONLY_REPAIR',before_controller=pin(before),after_controller=pin(after),before_wrapper=pin(old),after_wrapper=pin(new),before_global_review=a,after_global_review=b,original49_function_body_unchanged=True,whole_recovery_request_unchanged=pin(y['stdin'].encode()),launch_changed_fields=fields,after_launch=pin(newlaunch),actual49_refusals_executed=False,H_executed=False,production_install_executed=False,SOURCE_executed=False,full_SOURCE_admission=None,original_failure_job='1a2c6b45e70-49c7-2171e'))
with(R/'FULL_WRAPPER_GLOBALS_REVIEW.json').open('xb')as f:f.write(report);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(report=pin(report),missing_before=a['missing'],missing_after=b['missing'],candidate=pin(after),launch=pin(newlaunch)),sort_keys=True))
