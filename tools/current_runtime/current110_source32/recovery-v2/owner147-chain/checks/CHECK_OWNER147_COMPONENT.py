#!/usr/bin/env python3
"""Complete actual returned-record/source relation check; does not execute a model."""
import ast,copy,hashlib,json,re,resource,signal,sys,time,traceback,types
from pathlib import Path

def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.stat();b=p.read_bytes();z=p.stat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 reads.append(dict(path=str(p),**pin(b),version=dict(device=a.st_dev,inode=a.st_ino,bytes=a.st_size,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns)))
 return b

def main(output):
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();root=Path('/tmp/heptatorch-source32-ci-recovery-v2');here=Path(__file__).resolve().parent
 source=read(here/'OWNER147_CHAIN_RELATION.py');prior=read(here/'original/OWNER134_CHAIN_RELATION.py');assert source[:len(prior)]==prior and pin(prior)==dict(bytes=24110,sha256='8ca850b8e124feab6034f915ba29e62677f5e62a863971691b9a490236affcfc')
 ast.parse(source);m=types.ModuleType('owner147_component');exec(compile(source,str(here/'OWNER147_CHAIN_RELATION.py'),'exec'),m.__dict__)
 values=dict(current=read(root/'owner147-actual-v2/result/COMPLETE_OWNER147_RETURNED.json'),prior=read(root/'original-owner-inputs-v2/OWNER134_RETURNED.json'),difference=read(root/'owner147-completed-record-v4/COMPLETE_OWNER134_TO147_DIFFERENCE.json'),union=read(root/'semantic147-actual-v2/OWNER147_UNION_SPEC.json'),prior_union=read(root/'owner134-recovered-v1/union.json'),prior_semantic=read(root/'original-owner-inputs-v2/OLD_SEMANTIC_d696.hepta'),semantic=read(root/'semantic147-actual-v2/CURRENT_SEMANTIC_VIEW.hepta'),relation=read(root/'semantic147-actual-v2/COMPLETE_SOURCE_RELATION.json'))
 rx=rb'^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n'
 defs=lambda b:{x[1].decode('ascii'):x[0]for x in re.finditer(rx,b,re.M|re.S)}
 olddefs=defs(values['prior_semantic']);newdefs=defs(values['semantic']);assert len(olddefs)==len(newdefs)==4470
 current=json.loads(values['current'])
 args=[current,values['current'],values['prior'],values['difference'],values['union'],values['prior_union'],values['prior_semantic'],values['semantic'],values['relation'],olddefs,newdefs]
 before,proof=m.ci_owner147_current_to134(*args)
 assert enc(before)==values['prior'] and proof['counts']==dict(source=37,calls=10,steps=5)
 assert len(proof['all_individual_call_step_relations'])==15 and len(proof['source']['all134_full_prefixes'])==134
 observations=[]
 def reject(name,changed):
  try:m.ci_owner147_current_to134(*changed)
  except (AssertionError,KeyError,TypeError,ValueError)as e:observations.append(dict(name=name,status='PASS_REJECTED',error=type(e).__name__,message=str(e)));return
  raise AssertionError('accepted negative: '+name)
 def result_change(name,fn):
  row=list(args);row[0]=copy.deepcopy(current);fn(row[0]);reject(name,row)
 result_change('whole actual graph state changed',lambda x:x['graph_lifecycles'][0].__setitem__('state_hex','00'))
 result_change('actual dptr call counter changed',lambda x:x['graph_lifecycles'][0]['calls'].__setitem__('dptr',x['graph_lifecycles'][0]['calls']['dptr']+1))
 result_change('actual step counter changed',lambda x:x['graph_lifecycles'][0].__setitem__('steps',x['graph_lifecycles'][0]['steps']+1))
 result_change('original helper population dropped',lambda x:x['complete_real_helpers'].pop('dptr'))
 result_change('current inverse row dropped',lambda x:x['full_function_inverses'].pop('retained_enable'))
 result_change('current readonly control dropped',lambda x:x['readonly_controls'].pop())
 result_change('current lifetime dropped',lambda x:x['lifecycles'].pop())
 result_change('unknown whole result field',lambda x:x.__setitem__('unobserved_field',1))
 result_change('original status changed',lambda x:x.__setitem__('status','PASS'))
 result_change('actual current spec changed',lambda x:x['spec'].__setitem__('bytes',x['spec']['bytes']+1))
 for i,name in [(1,'current whole record'),(2,'prior whole record'),(3,'all actual differences'),(4,'complete147 union'),(5,'complete134 union'),(6,'prior semantic'),(7,'current semantic'),(8,'entire source proof')]:
  row=list(args);row[i]=row[i]+b' ';reject('changed '+name,row)
 for i,name in [(9,'prior4470'),(10,'current4470')]:
  row=list(args);row[i]=dict(row[i]);row[i].pop('dptr');reject('omitted '+name+' function',row)
  row=list(args);row[i]=dict(row[i]);row[i]['dptr']=row[i]['dptr']+b'\n';reject('changed '+name+' body',row)
 assert len(observations)==22
 original_functions={n.name:ast.get_source_segment(prior.decode(),n)for n in ast.parse(prior).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 # The entire prefix comparison above is authoritative, including the original
 # repeated verify definitions and all original constants/initialization.
 report=dict(schema='heptatorch.current110.owner147-component-local-checks.v1',status='PASS_COMPLETE_CURRENT147_TO134_COMPONENT_ONLY',source=pin(source),original_relation=pin(prior),original_complete24110_prefix_identical=True,original_named_function_count=len(original_functions),complete_inputs=reads,complete147_to134=proof,refusals=observations,refusal_count=len(observations),complete_model_reexecuted=False,original_134_to70_chain_executed=False,full_SOURCE_admission=None,original32_admission=None,native_executed=False,budget=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu)
 for row in reads:
  p=Path(row['path']);s=p.stat();assert row['version']==dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns);assert pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
 report['all_input_versions_and_bytes_reread_equal']=True;out=Path(output);out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('xb')as f:f.write(enc(report))
 print(json.dumps(dict(status=report['status'],output=str(out),**pin(enc(report)),counts=proof['counts'],refusals=len(observations),elapsed_seconds=report['elapsed_seconds'],cpu_seconds=report['cpu_seconds'])))

reads=[]
if __name__=='__main__':
 try:main(sys.argv[1])
 except BaseException:
  traceback.print_exc();raise
