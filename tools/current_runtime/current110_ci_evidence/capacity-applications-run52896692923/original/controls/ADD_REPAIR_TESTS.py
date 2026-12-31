#!/usr/bin/env python3
"""Add a regression through the exact generated named worker and actual bridge."""
import ast, copy, hashlib, json
from pathlib import Path

BASE=Path('/workspace/heptatorch-precision-capacity-applications-v2/final/prepared')
ROOT=Path('/workspace/heptatorch-precision-capacity-sgd-failure-v1/repair')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def put(name,raw):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw)
 assert p.read_bytes()==raw
def step(raw,old,new,label):
 assert raw.count(old)==1 and old!=new,label
 at=raw.index(old);result=raw[:at]+new+raw[at+len(old):]
 return result,dict(label=label,offset=at,removed=old.decode(),inserted=new.decode(),before=pin(raw),after=pin(result))
def proof(a,b,steps):
 current=a
 for s in steps:
  at=s['offset'];old=s['removed'].encode();new=s['inserted'].encode()
  assert pin(current)==s['before']and current[at:at+len(old)]==old
  current=current[:at]+new+current[at+len(old):];assert pin(current)==s['after']
 assert current==b
 for s in reversed(steps):
  at=s['offset'];old=s['removed'].encode();new=s['inserted'].encode()
  assert current[at:at+len(new)]==new
  current=current[:at]+old+current[at+len(new):]
 assert current==a
 return dict(schema='r56.capacity-sgd-repair.test-and-metadata-whole-inverse.v1',before=dict(**pin(a),whole_utf8=a.decode()),after=dict(**pin(b),whole_utf8=b.decode()),steps=steps,whole_forward_equal=True,whole_inverse_equal=True)

ADDITION=r'''
 def test_13_exact_generated_named_worker_capacity_bridge(self):
  import builtins
  S=MODULES['sgd'];B=MODULES['bridge'];f=fixture()
  direct=json.loads((META/'SGD_WORKER_BRIDGE_REPAIR.json').read_bytes())
  old_worker,new_worker=source_reverse(self,direct)
  worker_path=REPO/'tools/current_runtime/current110_capacity_apps/SGD_RUN.py'
  bridge_path=REPO/'tools/current_runtime/current110_capacity_apps/CI_BRIDGE.py'
  self.assertEqual(worker_path.read_bytes(),new_worker)
  invraw=(worker_path.parent/'SGD_RUN_WHOLE_INVERSE.json').read_bytes()
  inverse=json.loads(invraw);original=inverse['before']['whole_utf8'].encode()
  self.assertEqual(S.whole_inverse(inverse,original,new_worker)['edits'],4)
  self.assertEqual(S.FIXED['worker'],pin(new_worker));self.assertEqual(S.FIXED['inverse'],pin(invraw))
  self.assertEqual(defs(old_worker).keys(),defs(new_worker).keys())
  self.assertEqual([n for n in defs(old_worker)if defs(old_worker)[n]!=defs(new_worker)[n]],['ci_build'])
  for i in range(4):
   bad=copy.deepcopy(inverse);bad['steps'][i]['inserted']+='\n'
   refuse(self,'named_worker_inverse_mutation_'+str(i),lambda bad=bad:S.whole_inverse(bad,original,new_worker),'inverse')
  record('actual_named_worker_four_complete_inverse_steps_and_unchanged_case_bodies')
  root=Path(f['source_lock']['capacity_transition']['ci_root'])
  repo=Path(f['source_lock']['capacity_transition']['repository'])
  q=dict(schema=B.REQUEST_SCHEMA,source_lock=f['source_lock'],actual_lock=f['actual_lock'],candidate=str(root/'capacity-sgd-lifecycle/result/candidate110'),bridge=dict(path=str(bridge_path),**pin(bridge_path.read_bytes())),admission=dict(path=str(repo/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py'),**B.ADMISSION_PIN))
  marker=object();arrivals=[];compiled=[]
  with tempfile.TemporaryDirectory(prefix='capacity-named-worker-regression-')as td:
   temporary=Path(td);sequence=[0]
   badbridge=temporary/'changed-bridge.py';badbridge.write_bytes(bridge_path.read_bytes()+b'\n')
   def invoke(raw,request_value=None,args_change=None,frozen_change=None,call_change=None):
    sequence[0]+=1;request_value=copy.deepcopy(q if request_value is None else request_value)
    request_path=temporary/('request-'+str(sequence[0])+'.json');request_raw=enc(request_value);request_path.write_bytes(request_raw)
    actual=request_value['actual_lock']
    args=types.SimpleNamespace(ci_bridge=bridge_path,ci_request=request_path,ci_request_sha256=pin(request_raw)['sha256'],source_index_sha256=actual['source_index']['sha256'],expected_sha256=actual['native']['sha256'],role='client14')
    frozen=dict(limits=copy.deepcopy(request_value['source_lock']['limits']),roles=['client14','canonical-client14'])
    call=dict(candidate=Path(request_value['candidate']),index=Path(actual['source_index']['path']),binary=Path(actual['native']['path']),build=Path(actual['build']['path']))
    if args_change:args_change(args)
    if frozen_change:frozen_change(frozen)
    if call_change:call_change(call)
    m=types.ModuleType('exact_named_worker_regression');m.__file__=str(worker_path)
    builtins.exec(compile(raw,str(worker_path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    def execute_exact_bridge(code,scope):
     self.assertEqual(code.co_filename,str(bridge_path.resolve()))
     builtins.exec(code,scope);compiled.append(code.co_filename)
     # This explicit local seam starts after all original bind_native argument
     # guards. It does not execute or claim endpoint/native/model qualification.
     def terminal_custody_seam(value):
      self.assertEqual(value,request_value);arrivals.append(copy.deepcopy(value));return marker
     scope['custody']=terminal_custody_seam
    m.exec=execute_exact_bridge
    return m.ci_build(args,call['candidate'],call['index'],call['binary'],call['build'],frozen)
   refuse(self,'actual_old_worker_reproduces_exact_capacity_bridge_failure',lambda:invoke(old_worker),'whole fixed current CI custody bridge')
   self.assertEqual(arrivals,[]);self.assertEqual(compiled,[])
   for role in('client14','canonical-client14'):
    self.assertIs(invoke(new_worker,args_change=lambda a,role=role:setattr(a,'role',role)),marker)
    record('exact_repaired_worker_'+role+'_reaches_explicit_terminal_custody_seam')
   self.assertEqual(len(arrivals),2)
   for field in('ci_bridge','ci_request','ci_request_sha256'):
    refuse(self,'named_worker_missing_'+field,lambda field=field:invoke(new_worker,args_change=lambda a:setattr(a,field,None)),'complete current CI custody declaration')
   refuse(self,'named_worker_bridge_one_byte_changed',lambda:invoke(new_worker,args_change=lambda a:setattr(a,'ci_bridge',badbridge)),'whole fixed current CI custody bridge')
   refuse(self,'named_worker_request_digest_changed',lambda:invoke(new_worker,args_change=lambda a:setattr(a,'ci_request_sha256','0'*64)),'exact complete current CI worker request')
   changes=[('schema',lambda x:x.update(schema='unbound'),'actual CI SGD/lifecycle request schema'),
    ('extra_request_key',lambda x:x.update(extra=True),'closed actual SGD/lifecycle endpoint'),
    ('overlapping_candidate',lambda x:x.update(candidate=x['source_lock']['package']),'distinct complete current source copy'),
    ('admission_digest',lambda x:x['admission'].update(sha256='0'*64),'fixed current complete65/machine64 admission'),
    ('source_identity',lambda x:x['actual_lock']['source_index'].update(sha256='0'*64),'same actual source authority')]
   for name,change,message in changes:
    bad=copy.deepcopy(q);change(bad)
    refuse(self,'named_worker_'+name,lambda bad=bad:invoke(new_worker,request_value=bad),message)
   for field in('candidate','index','binary','build'):
    refuse(self,'named_worker_wrong_'+field,lambda field=field:invoke(new_worker,call_change=lambda x:x.update({field:Path('/wrong/'+field)})),'actual whole CI image and source arguments')
   for field in('source_index_sha256','expected_sha256'):
    refuse(self,'named_worker_wrong_'+field,lambda field=field:invoke(new_worker,args_change=lambda a:setattr(a,field,'0'*64)),'actual whole CI image and source arguments')
   refuse(self,'named_worker_one_role_omitted',lambda:invoke(new_worker,frozen_change=lambda x:x.update(roles=['client14'])),'unchanged original14 and both client roles')
   refuse(self,'named_worker_limit_omitted',lambda:invoke(new_worker,frozen_change=lambda x:x['limits'].pop(next(iter(x['limits'])))),'unchanged original14 and both client roles')
   self.assertEqual(len(arrivals),2)
  record('exact_original_bind_native_guards_run_without_native_or_endpoint_qualification')

'''

def main():
 old=(BASE/'test_applications.py').read_bytes();test=old;steps=[]
 test,s=step(test,b"self.assertEqual(len(m['runtime']),8)",b"self.assertEqual(len(m['runtime']),10)",'two_exact_capacity_worker_assets');steps.append(s)
 test,s=step(test,b"record('all8_new_and_all41_original_source_assets_full_bytes')",b"record('all10_new_and_all41_original_source_assets_full_bytes')",'updated_runtime_asset_count_label');steps.append(s)
 test,s=step(test,b'\n\ndef main():',ADDITION.encode()+b'\n\ndef main():','exact_generated_worker_regression_after_original12_groups');steps.append(s)
 ast.parse(test)
 oldtree,newtree=ast.parse(old),ast.parse(test)
 oldclass=next(n for n in oldtree.body if isinstance(n,ast.ClassDef));newclass=next(n for n in newtree.body if isinstance(n,ast.ClassDef))
 def methods(tree,raw):
  lines=raw.splitlines(keepends=True)
  return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,ast.FunctionDef)}
 a,b=methods(oldclass,old),methods(newclass,test)
 assert len(a)==12 and len(b)==13 and set(a)<=set(b)
 assert [n for n in a if a[n]!=b[n]]==['test_03_fixed_runtime_and_original_input_pins']
 put('prepared/test_applications.py',test)
 put('proofs/TESTS_WHOLE_INVERSE.json',enc(proof(old,test,steps)))
 direct=(ROOT/'proofs/WORKER_DIRECT_INVERSE.json').read_bytes()
 put('prepared/SGD_WORKER_BRIDGE_REPAIR.json',direct)
 oldrel=(BASE/'ORIGINAL_OUTER_BLOCK_RELATION.json').read_bytes();rel=json.loads(oldrel)
 newouter=(ROOT/'prepared/current110_capacity_apps_ci.py').read_bytes()
 rel['derived']=dict(**pin(newouter),git_blob=git(newouter));newrel=enc(rel)
 _,s=step(oldrel,oldrel,newrel,'only_exact_derived_outer_identity')
 put('prepared/ORIGINAL_OUTER_BLOCK_RELATION.json',newrel)
 put('proofs/OUTER_RELATION_WHOLE_INVERSE.json',enc(proof(oldrel,newrel,[s])))
 print(json.dumps(dict(test_groups=13,original_groups=12,only_original_group_changed='test03_count8_to10',test_pin=pin(test)),sort_keys=True))

if __name__=='__main__':main()
