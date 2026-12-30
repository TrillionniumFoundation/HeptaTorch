"""Local full-budget prewrite and focused integrity checks; no H operations."""
from pathlib import Path
import ast,copy,hashlib,json,os,resource,runpy,signal,subprocess,sys,tempfile,time
W=Path(__file__).resolve().parent
BASE=Path('/tmp/heptatorch-copy112-complex-logical-not-source110-v1/candidate')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'existing local check identity')
 else:p.write_bytes(b)
def fixture():
 D=runpy.run_path(str(W/'prepared/MATERIALIZE_COMPACT8_SOURCE110.py'))
 q=D['FROZEN'];m={}
 for key,name in [('source_index','SOURCE_INDEX.actual.json'),('origin_index','ORIGIN_SOURCE_INDEX.json'),('member_map','MEMBER_PATH_MAP.json'),('parent_source_relation','COMPLETE110_SOURCE_RELATION.json'),('parent_materialization','SOURCE_REPORT.actual.json')]:m[q[key]['path']]=W/'original'/name
 idx=json.loads(m[q['source_index']['path']].read_bytes())
 for g,d,count in D['GROUPS']:
  for n,e in idx[g].items():m[e['path']]=BASE/d/n
 calls=[]
 def read(e):
  b=m[e['path']].read_bytes();need(pin(b)=={k:e[k]for k in('bytes','sha256')},'entire local fixture byte identity');calls.append(dict(e));return b
 return D,json.loads((W/'prepared/PACKET.json').read_bytes()),m,read,calls
def budget_child():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 D,p,m,read,calls=fixture();start=time.monotonic();files,proof=D['derive'](read,p)
 need({n:pin(b)for n,b in files.items()}==D['EXPECTED_OUTPUTS'],'all121 complete outputs exact')
 need(len(files)==121 and len(proof['whole_input_rows'])==115 and len(calls)==230,'complete closed source and input populations')
 for e in proof['whole_input_rows']:read(e)
 need(len(calls)==345,'complete third physical read pass')
 need(proof['changed_members']==3 and proof['unchanged_members']==107 and len(proof['python_syntax_rows'])==43,'three-file and43AST scope')
 signal.alarm(0)
 print(json.dumps(dict(status='PASS_ORIGINAL15CPU30ALARM256M_COMPLETE_PREWRITE',elapsed_seconds=time.monotonic()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,input_paths=len(m),complete_reads=len(calls),outputs=len(files),source_index=proof['source_index'],counts=proof['after_counts'],external_calls=proof['complete64_external_calls'],writes=0,native_execution=False),sort_keys=True))
def main():
 D,p,m,read,calls=fixture();results=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,AssertionError,KeyError,TypeError)as e:results.append(dict(name=name,rejected=True,type=type(e).__name__,error=str(e)))
  else:raise ValueError('negative accepted '+name)
 for name,edit in [('extra-field',lambda x:x.__setitem__('extra',None)),('image-cap',lambda x:x['request']['limits'].__setitem__('image_bytes',16777217)),('wrong-parent-source',lambda x:x['request']['source_index'].__setitem__('sha256','0'*64)),('wrong-target-directory',lambda x:x['request'].__setitem__('output',x['request']['output']+'-wrong')),('corrupt-patch-bytes',lambda x:x.__setitem__('patch_utf8',x['patch_utf8']+' ')),('corrupt-prepared-proof',lambda x:x.__setitem__('prepared_relation_utf8',x['prepared_relation_utf8']+' '))]:
  pp=copy.deepcopy(p);edit(pp);reject(name,lambda pp=pp:D['derive'](read,pp))
 for name,target in [('runtime','/runtime.hepta'),('unit00','/scan3920v1_00.hepta'),('last-client','/canonical-client14/heptatorch/optim.py'),('actual-parent','/REPORT.json')]:
  def damaged(e,target=target):return read(e)+(b' 'if e['path'].endswith(target)else b'')
  reject('complete-input-corruption:'+name,lambda:D['derive'](damaged,p))
 # These focused controls update the test-only fixed request alongside the
 # packet, so the actual inverse/field predicates must reject, not just Q.
 for name,change in [('lost-function',lambda d:d['functions'].pop('owned_rankn_adam_geometry')),('wrong-source-offset',lambda d:d['files']['source82/tools/current_runtime/source/runtime.hepta']['edits'][0].__setitem__('offset',0)),('forged-inverse-before',lambda d:d['functions']['owned_rankn_adam_geometry']['edits'][0]['whole_before'].__setitem__('sha256','0'*64))]:
  pp=copy.deepcopy(p);patch=json.loads(pp['patch_utf8']);change(patch);pp['patch_utf8']=enc(patch).decode();pp['request']['patch']=pin(pp['patch_utf8'].encode());saved=D['derive'].__globals__['FROZEN'];D['derive'].__globals__['FROZEN']=pp['request']
  try:reject('rebound-'+name,lambda:D['derive'](read,pp))
  finally:D['derive'].__globals__['FROZEN']=saved
 counters={}
 def final_changed(e):
  counters[e['path']]=counters.get(e['path'],0)+1
  b=read(e)
  return b+(b' 'if e['path'].endswith('/scan3920v1_00.hepta')and counters[e['path']]==2 else b'')
 reject('mutation-on-complete-final-reread',lambda:D['derive'](final_changed,p))
 # Rebind all envelope pins to exercise the seven-body predicate itself.
 pp=copy.deepcopy(p);patch=json.loads(pp['patch_utf8']);prepared=json.loads(pp['prepared_relation_utf8'])
 name='retained_enable';body=patch['preserved_copy_functions'][name]['whole_utf8']+' '
 witness=dict(pin=pin(body.encode()),whole_utf8=body)
 patch['preserved_copy_functions'][name]=witness;prepared['preserved_copy_functions'][name]=witness
 pp['patch_utf8']=enc(patch).decode();pp['prepared_relation_utf8']=enc(prepared).decode()
 pp['request']['patch']=pin(pp['patch_utf8'].encode());pp['request']['prepared_relation']=pin(pp['prepared_relation_utf8'].encode())
 saved=D['derive'].__globals__['FROZEN'];D['derive'].__globals__['FROZEN']=pp['request']
 try:reject('rebound-preserved-copy-whole-body',lambda:D['derive'](read,pp))
 finally:D['derive'].__globals__['FROZEN']=saved
 # The three-complex witness is independently required after all actual source reads.
 pp=copy.deepcopy(p);patch=json.loads(pp['patch_utf8']);prepared=json.loads(pp['prepared_relation_utf8'])
 name='rankn_logical_not_value';body=patch['preserved_complex_functions'][name]['whole_utf8']+' '
 witness=dict(pin=pin(body.encode()),whole_utf8=body)
 patch['preserved_complex_functions'][name]=witness;prepared['preserved_complex_functions'][name]=witness
 pp['patch_utf8']=enc(patch).decode();pp['prepared_relation_utf8']=enc(prepared).decode()
 pp['request']['patch']=pin(pp['patch_utf8'].encode());pp['request']['prepared_relation']=pin(pp['prepared_relation_utf8'].encode())
 saved=D['derive'].__globals__['FROZEN'];D['derive'].__globals__['FROZEN']=pp['request']
 try:reject('rebound-preserved-complex-whole-body',lambda:D['derive'](read,pp))
 finally:D['derive'].__globals__['FROZEN']=saved
 for name,change in [('parent-schema',lambda x:x.__setitem__('schema','r54.logical-not.complete110-materialization-proof.v1')),('parent-complex-scope',lambda x:x.__setitem__('changed_members',2)),('parent-source-qualification',lambda x:x.__setitem__('full_SOURCE_admission',True))]:
  parent=json.loads(m[p['request']['parent_materialization']['path']].read_bytes());change(parent);raw=enc(parent);pp=copy.deepcopy(p)
  pp['request']['parent_materialization'].update(pin(raw));saved=D['derive'].__globals__['FROZEN'];D['derive'].__globals__['FROZEN']=pp['request']
  def bad_parent(e):return raw if e['path']==pp['request']['parent_materialization']['path']else read(e)
  try:reject('rebound-'+name,lambda:D['derive'](bad_parent,pp))
  finally:D['derive'].__globals__['FROZEN']=saved
 inv=json.loads((W/'prepared/MATERIALIZER_WHOLE_INVERSE.json').read_bytes());current=(W/'prepared/MATERIALIZE_COMPACT8_SOURCE110.py').read_bytes()
 need(D['inverse'](inv,current)['edits']==5,'entire5-step controller inverse')
 inverse_negatives=[]
 for i in range(5):
  bad=copy.deepcopy(inv);bad['edits'][i]['whole_before']['sha256']='0'*64
  try:D['inverse'](bad,current)
  except ValueError as e:inverse_negatives.append(dict(step=i,rejected=True,error=str(e)))
  else:raise ValueError('forged inverse accepted')
 # Exercise the preserved create-only helpers on small local real files.
 io=[]
 with tempfile.TemporaryDirectory(prefix='logical-not-create-only-',dir='/tmp')as td:
  parent=Path(td);stage=parent/'stage';stage.mkdir();D['write'](stage,'a/x.txt',b'original\n');need((stage/'a/x.txt').read_bytes()==b'original\n','whole readback')
  try:D['write'](stage,'a/x.txt',b'changed\n')
  except FileExistsError:io.append(dict(name='existing-file',rejected=True))
  else:raise ValueError('existing file overwritten')
  outside=parent/'outside';outside.write_bytes(b'original');(stage/'link').symlink_to(outside)
  try:D['write'](stage,'link',b'changed')
  except ValueError:io.append(dict(name='symlink',rejected=True))
  else:raise ValueError('symlink followed')
  (stage/'link').unlink();target=parent/'target';target.mkdir()
  try:D['publish'](stage,target)
  except ValueError:io.append(dict(name='existing-directory',rejected=True))
  else:raise ValueError('existing directory replaced')
  target.rmdir();D['publish'](stage,target);need((target/'a/x.txt').read_bytes()==b'original\n','atomic create-only successful output');io.append(dict(name='fresh-publish',passed=True))
 start=time.monotonic();cp=subprocess.run([sys.executable,'-I','-S','-B',str(Path(__file__).resolve()),'--budget-child'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
 process=dict(argv=[sys.executable,'-I','-S','-B',str(Path(__file__).resolve()),'--budget-child'],returncode=cp.returncode,stdout_utf8=cp.stdout.decode(),stderr_utf8=cp.stderr.decode(),elapsed_seconds=time.monotonic()-start,timeout_seconds=35)
 put(W/'prepared/LOCAL_BUDGET_PROCESS.json',enc(process));need(cp.returncode==0 and cp.stderr==b'','real local original-budget full prewrite success')
 result=dict(status='PASS_LOCAL_SOURCE_MATERIALIZER_CONTROLS',positive=json.loads(cp.stdout),negative_controls=results,inverse_negative_controls=inverse_negatives,filesystem_controls=io,full_inverse_steps=5,original14_limits=D['FROZEN']['limits'],H_processes=0,native_execution=False,qualification=None)
 put(W/'prepared/LOCAL_CHECKS.json',enc(result));print(json.dumps(dict(status=result['status'],negative_controls=len(results),inverse_negative_controls=len(inverse_negatives),filesystem_controls=len(io),budget_result=result['positive']),sort_keys=True))
if __name__=='__main__':
 if sys.argv[1:]==['--budget-child']:budget_child()
 else:main()
