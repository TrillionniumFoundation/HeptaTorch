"""Bounded ordinary Python isolation and synthetic contracts; no HIA/Torch."""
import argparse,copy,importlib.util,json,sys,types
from pathlib import Path
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--reader',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 a.output.mkdir(exist_ok=False);M=load(a.reader/'reader.py','isolated_full_reader_control')
 lock=M.pin((a.reader/'inputs.json').read_bytes())['sha256'];K,C,inputs=M.bootstrap(lock);rows=[]
 def yes(n,f):
  r=f();rows.append(dict(name=n,kind='accept'));return r
 def no(n,f):
  try:f()
  except (AssertionError,ValueError,KeyError,TypeError,FileNotFoundError) as e:rows.append(dict(name=n,kind='reject',error=type(e).__name__,message=str(e)));return
  raise AssertionError('accepted '+n)
 yes('complete four fixed inputs',lambda:M.need(len(inputs)==4,'four whole fixed files'))
 hook="import json,os,subprocess,sys\nfrom pathlib import Path\np=Path(sys.argv[1]);blocked=[]\ndef hook(event,args):\n if event.startswith('subprocess.'):\n  blocked.append(event);raise RuntimeError('source-only permanent hook control')\nsys.addaudithook(hook)\ntry:subprocess.run([sys.executable,'-c','raise AssertionError(\"must never execute\")'],check=True)\nexcept RuntimeError:pass\nelse:raise AssertionError('hook did not refuse attempted child')\nwith p.open('x') as f:f.write('ordinary source output\\n')\nassert len(blocked)==1\nprint(json.dumps({'permanent_hook_installed':True,'attempted_inner_child_rejected':True,'actual_created_mode':p.stat().st_mode&0o777}),flush=True)\n"
 K.save(a.output/'hook-child.py',hook.encode())
 argv=[sys.executable,'-I','-S','-B',str(a.output/'hook-child.py'),str(a.output/'child-created.txt')]
 t1=yes('actual first isolated source hook process',lambda:C.stage(K,argv,a.output,a.output/'first-process',1200))
 r1=yes('complete original first process readback',lambda:C.read_stage(K,a.output/'first-process',argv,a.output,t1))
 actual=K.parse_json(K.read(a.output/'first-process/stdout')[0]);M.need(actual=={'permanent_hook_installed':True,'attempted_inner_child_rejected':True,'actual_created_mode':0o644},'actual isolation test fields')
 argv2=[sys.executable,'-I','-S','-B','-c','print("parent remains able to launch a separate ordinary Python child",flush=True)']
 t2=yes('actual parent can launch after child permanent hook',lambda:C.stage(K,argv2,a.output,a.output/'second-process',1200))
 r2=yes('complete original second process readback',lambda:C.read_stage(K,a.output/'second-process',argv2,a.output,t2))
 args=types.SimpleNamespace(expected_binding_status='SYNTHETIC_INTERFACE_STATUS_NOT_ACTUAL_BINDING',expected_profile='SYNTHETIC_INTERFACE_PROFILE',expected_native_sha256='d'*64,consumer=Path('/explicit-cold-consumer'),build=Path('/explicit-cold'),source_package=Path('/explicit-original77'),expected_source_report_sha256='a'*64,expected_successor_report_sha256='b'*64,expected_consumer_lock_sha256='c'*64)
 inp={'selected_source':{'bytes':11574785,'sha256':'e'*64},'actual_build':{'scope':'synthetic physical row, not actual'},'cold_consumer':{'scope':'synthetic consumer row, not actual'}}
 result={'status':args.expected_binding_status,'profile':args.expected_profile,'source':inp['selected_source'],'native_sha256':args.expected_native_sha256,'functions':3485,'units':30,'native_compile_and_link_processes':31,'source_input_count':77,'original_direct_roles':33,'build_report':inp['actual_build'],'consumer_inputs':inp['cold_consumer'],'complete_native_artifact_binding':{'native_sha256':args.expected_native_sha256},'complete_source_replay':{'all_original_fields_and_physical_identities_equal':True,'source':inp['selected_source']},'explicit_source_replay_processes':{'before':{},'after':{}},'original_outer_processes':[{}, {}, {}],**{n:False for n in M.FALSE_FIELDS}}
 yes('synthetic reader result contract only',lambda:M.validate_result(K,args,inp,result))
 for field in M.FALSE_FIELDS:
  v=copy.deepcopy(result);v[field]=True;no('no transfer '+field,lambda v=v:M.validate_result(K,args,inp,v))
 for field,want in [('functions',3485),('units',30),('native_compile_and_link_processes',31),('source_input_count',77),('original_direct_roles',33)]:
  v=copy.deepcopy(result);v[field]=float(want);no('exact integer '+field,lambda v=v:M.validate_result(K,args,inp,v))
 for name,mut in [
  ('wrong status',lambda v:v.__setitem__('status','PASS')),
  ('wrong profile',lambda v:v.__setitem__('profile','PARENT_COLD')),
  ('wrong source',lambda v:v['source'].__setitem__('sha256','0'*64)),
  ('wrong native',lambda v:v.__setitem__('native_sha256','0'*64)),
  ('different original report',lambda v:v['build_report'].__setitem__('new',True)),
  ('different consumer fields',lambda v:v['consumer_inputs'].__setitem__('new',True)),
  ('artifact mismatch',lambda v:v['complete_native_artifact_binding'].__setitem__('native_sha256','0'*64)),
  ('missing before replay',lambda v:v['explicit_source_replay_processes'].pop('before')),
  ('missing original stage',lambda v:v['original_outer_processes'].pop()),
  ('physical equality bool boundary',lambda v:v['complete_source_replay'].__setitem__('all_original_fields_and_physical_identities_equal',1))]:
  v=copy.deepcopy(result);mut(v);no(name,lambda v=v:M.validate_result(K,args,inp,v))
 expected=[sys.executable,'-I','-S','-B','/explicit-cold-consumer/binding.py','--build','/explicit-cold','--source-package','/explicit-original77','--expected-source-report-sha256','a'*64,'--expected-successor-report-sha256','b'*64,'--expected-lock-sha256','c'*64,'--output','/explicit-external-output.json']
 yes('entire fixed full binding argv vector',lambda:M.need(M.command(args,Path('/explicit-external-output.json'))==expected,'exact isolated full reader argv'))
 no('caller fixed adapter lock',lambda:M.bootstrap('0'*64))
 _,_,ending=M.bootstrap(lock);M.need(K.same(inputs,ending),'all producer source bytes and identities unchanged')
 report={'status':'PASS_BOUNDED_ISOLATION_AND_SYNTHETIC_CONTRACT_ONLY','positive':sum(r['kind']=='accept' for r in rows),'rejected':sum(r['kind']=='reject' for r in rows),'rows':rows,'actual_ordinary_python_children':2,'attempted_hook_rejected_inner_children':1,'actual_inner_children':0,'HIA_executed':False,'Torch_executed':False,'compiler_executed':False,'full_binding_executed':False,'source_inputs':inputs,'original_processes':[r1,r2],'actual_hook_observation':actual,'all_source_inputs_unchanged':True}
 K.save(a.output/'report.json',report);print(json.dumps({n:report[n] for n in ('status','positive','rejected','actual_ordinary_python_children')}),flush=True)
if __name__=='__main__':main()
