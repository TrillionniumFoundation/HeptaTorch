#!/usr/bin/env python3
"""Independent source, exact-reference and bounded pipe fixtures; no HIA or Torch execution."""
import argparse,ast,copy,difflib,gzip,hashlib,importlib.util,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175')
BASE=ROOT/'owner/native-lowprecision-public20-v1'
checks=0
def need(v,m):
 global checks
 checks+=1
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only write');f.flush()
 need(p.read_bytes()==b,'whole readback')
def module(path,label):
 s=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(s);sys.modules[label]=m;s.loader.exec_module(m);return m
def inverse(old,new):
 a,b=old.decode(),new.decode();al=a.splitlines(keepends=True);bl=b.splitlines(keepends=True);sm=difflib.SequenceMatcher(None,al,bl,autojunk=False);edits=[];forward=[];reverse=[]
 ao=[0];bo=[0]
 for line in al:ao.append(ao[-1]+len(line))
 for line in bl:bo.append(bo[-1]+len(line))
 for tag,ai,aj,bk,bln in sm.get_opcodes():
  i,j,k,l=ao[ai],ao[aj],bo[bk],bo[bln]
  if tag=='equal':
   need(a[i:j]==b[k:l],'whole unchanged character interval');forward.append(a[i:j]);reverse.append(b[k:l])
  else:
   edits.append(dict(old_start=i,old_end=j,new_start=k,new_end=l,before=a[i:j],after=b[k:l]))
   forward.append(b[k:l]);reverse.append(a[i:j])
 need(''.join(forward)==b and ''.join(reverse)==a,'complete source forward and reverse')
 # Independently replay each stored hunk in reverse offset order.
 x=a;y=b
 for e in reversed(edits):
  need(x[e['old_start']:e['old_end']]==e['before'],'literal original edit interval')
  x=x[:e['old_start']]+e['after']+x[e['old_end']:]
  need(y[e['new_start']:e['new_end']]==e['after'],'literal new edit interval')
  y=y[:e['new_start']]+e['before']+y[e['new_end']:]
 need(x==b and y==a,'independent full hunk replay')
 return dict(before=pin(old),after=pin(new),complete_before=a,complete_after=b,edits=edits,whole_forward=True,whole_reverse=True)
def definitions(raw):
 t=ast.parse(raw);lines=raw.decode().splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def refused(label,fn,rows):
 try:fn()
 except (AssertionError,KeyError,ValueError,TypeError,struct.error)as e:
  rows.append(dict(label=label,rejected=True,error=dict(type=type(e).__name__,message=str(e))));return
 raise AssertionError('negative fixture incorrectly admitted: '+label)
def wire_fixture(W,plan):
 q=[];r=[];obs=[];audit=[];image=dict(bytes=16777216,sha256='a'*64)
 def push(op,fields=(),payload=b'',value=1,reply_payload=b''):
  words=(op,)+tuple(fields);words+= (0,)*(8-len(words))
  body=struct.pack('<8s3Q',b'HTORCH03',1,96+len(payload),0)+struct.pack('<8Q',*words)+payload
  reply=struct.pack('<8s3Q',b'HTORSP03',3,1,0)+struct.pack('<4Q',op,0,value,len(reply_payload))+reply_payload
  q.append(body);r.append(reply)
  if op==53:audit.append(len(q))
 for group,labels in enumerate(W.GROUPS):
  p=0x100000101+group;bh=0;push(53)
  for label in labels:
   if label!='undefined-gradient'and(label==labels[0]or label=='plain'):
    push(92,(p,0x200000101+group));push(53)
   before=len(q);config=list(plan['configs']['plain'if label=='undefined-gradient'else label])
   row=dict(label=label,frame_before_step=before,identity_before=dict(parameter=dict(public_handle=p)),momentum_handle_before=bh,config_words=config)
   if label=='undefined-gradient':push(91,(p,),value=0)
   else:
    if config[1]and not bh:bh=0x300000101+group
    push(61130,(5,p,row['momentum_handle_before'],96),struct.pack('<6Q',*config),bh,struct.pack('<2Q',5,0))
   row.update(frame_after_step=len(q),momentum_handle_after=bh);obs.append(row);push(53)
 need(len(audit)==15 and len(obs)==7,'independent full seven-state synthetic wire population')
 return dict(q=q,r=r,observations=obs,image=image)
def seal_fixture(path,spec,extra=None):
 path.mkdir(parents=True,exist_ok=False)
 def outer(raw,magic):return magic+struct.pack('<Q',len(raw))+raw
 qw=[outer(x,b'HTOWNR01')for x in spec['q']];rw=[outer(x,b'HTOWNS01')for x in spec['r']]
 events=[]
 for i,(a,b)in enumerate(zip(qw,rw)):
  events.append(dict(frame=i+1,request={k:pin(a)[k]for k in('bytes','sha256')},response={k:pin(b)[k]for k in('bytes','sha256')},status=struct.unpack_from('<Q',spec['r'][i],24)[0]))
 files={'requests.frames.bin':b''.join(qw),'responses.frames.bin':b''.join(rw),'frames.jsonl':b''.join(json.dumps(e,sort_keys=True).encode()+b'\n'for e in events),'stderr.bin':b'','stdout-after-responses.bin':b''}
 t=dict(process_stopped=True,clean_eof=True,exit_code=0,cleanup_errors=[],attempted_frames=len(qw),completed_frames=len(rw),stderr={k:pin(b'')[k]for k in('bytes','sha256')},stdout_after_responses={k:pin(b'')[k]for k in('bytes','sha256')},binary_before=spec['image'],binary_after=spec['image'],automatic_request_retry=False)
 for name in('requests.frames.bin','responses.frames.bin','frames.jsonl'):t[name]={k:pin(files[name])[k]for k in('bytes','sha256')}
 if extra:extra(files,t)
 files['transport.json']=enc(t)
 for name,body in files.items():put(path/name,body)
 return path
def change_word(spec,role,frame,offset,value):
 raw=bytearray(spec[role][frame]);struct.pack_into('<Q',raw,offset,value);spec[role][frame]=bytes(raw)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(40,40));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);start,cpu=time.monotonic(),time.process_time()
 report=dict(status='FAIL',native_HIA_executed=False,Torch_executed=False,source_VM_executed=False,synthetic_protocol_only=True,new_image_qualification=False,negatives=[],pipe_fixtures=[],inputs=[])
 try:
  W=module(BASE/'CHECK_NATIVE_SGD20.v3.py','sgd20_worker');O=module(BASE/'RUN_NATIVE_SGD20_ONCE.v3.py','sgd20_outer');P=module(BASE/'PREPARE_NATIVE_SGD20_REQUEST.v3.py','sgd20_prepare')
  paths=[BASE/n for n in('CHECK_NATIVE_SGD20.v1.py','CHECK_NATIVE_SGD20.v3.py','RUN_NATIVE_SGD20_ONCE.v1.py','RUN_NATIVE_SGD20_ONCE.v3.py','PREPARE_NATIVE_SGD20_REQUEST.v1.py','PREPARE_NATIVE_SGD20_REQUEST.v3.py','basis/CHECK_PUBLIC_FIXTURES.py','basis/REFERENCE_PUBLIC.v1.py','basis/RUN_NATIVE_API_ONCE.py')]
  original={}
  for p in paths:
   b=p.read_bytes();ast.parse(b);original[str(p)]=b;report['inputs'].append(dict(path=str(p),content=pin(b)))
  source_relations=[]
  for old,new in(('basis/CHECK_PUBLIC_FIXTURES.py','CHECK_NATIVE_SGD20.v1.py'),('CHECK_NATIVE_SGD20.v1.py','CHECK_NATIVE_SGD20.v3.py'),('basis/RUN_NATIVE_API_ONCE.py','RUN_NATIVE_SGD20_ONCE.v1.py'),('RUN_NATIVE_SGD20_ONCE.v1.py','RUN_NATIVE_SGD20_ONCE.v3.py'),('PREPARE_NATIVE_SGD20_REQUEST.v1.py','PREPARE_NATIVE_SGD20_REQUEST.v3.py')):
   source_relations.append(dict(original_path=old,candidate_path=new,relation=inverse(original[str(BASE/old)],original[str(BASE/new)])))
  put(a.output/'COMPLETE_SOURCE_RELATIONS.json',enc(source_relations))
  before=definitions(original[str(BASE/'basis/CHECK_PUBLIC_FIXTURES.py')]);after=definitions(original[str(BASE/'CHECK_NATIVE_SGD20.v3.py')])
  retained=sorted(set(before)-{'main'});need(all(before[n]==after[n]for n in retained),'all original ten utility/snapshot/protocol bodies unchanged')
  report['retained_original_complete_functions']=retained
  need((len(original[str(BASE/'CHECK_NATIVE_SGD20.v3.py')]),pin(original[str(BASE/'CHECK_NATIVE_SGD20.v3.py')])['sha256'])==P.WORKER,'active worker transitive pin')
  need((len(original[str(BASE/'RUN_NATIVE_SGD20_ONCE.v3.py')]),pin(original[str(BASE/'RUN_NATIVE_SGD20_ONCE.v3.py')])['sha256'])==P.OUTER,'active outer transitive pin')
  cases_path=ROOT/'frontend-lowprecision-public20-v1/basis/CASES.json';ref_path=ROOT/'frontend-lowprecision-public20-v1/basis/FIXED_TORCH20_REPORT.json'
  cases_raw=cases_path.read_bytes();ref_raw=ref_path.read_bytes();need((len(cases_raw),pin(cases_raw)['sha256'])==W.CASES and(len(ref_raw),pin(ref_raw)['sha256'])==W.REFERENCE,'exact retained actual reference')
  plan,reference=json.loads(cases_raw),json.loads(ref_raw);need(W.check_reference(plan,reference),'full actual140 frozen reference checked without Torch')
  report['inputs'] += [dict(path=str(p),content=pin(b))for p,b in((cases_path,cases_raw),(ref_path,ref_raw))]
  report['reference_states']=sum(len(x['observations'])for x in reference['cases'])
  snaps=0
  for case in reference['cases']:
   for row in case['observations']:
    for role in('parameter','gradient','momentum'):
     W.compare_full(copy.deepcopy(row[role]),row[role],'original-reference-'+str(case['case'])+'/'+row['label']+'/'+role);snaps+=1
  report['complete_reference_snapshot_comparisons']=snaps
  for index in(0,5,7,10,15,17):
   expected=reference['cases'][index]['observations'][1]['parameter']
   for key,value in expected.items():
    changed=copy.deepcopy(expected)
    if type(value)is list:changed[key]=value+[123]
    elif type(value)is bool:changed[key]=not value
    elif type(value)is int:changed[key]=value+1
    else:raise AssertionError('unexpected actual reference field type')
    refused('field-'+str(index)+'-'+key,lambda:W.compare_full(changed,expected,'mutated-complete-field'),report['negatives'])
  expected=reference['cases'][5]['observations'][1]['parameter'];changed=copy.deepcopy(expected);changed['shape'][0]=True
  refused('recursive-shape-bool-as-one',lambda:W.compare_full(changed,expected,'typed-shape'),report['negatives'])
  for field,value in(('Torch_executed',False),('status','PASS_OTHER'),('cases',reference['cases'][:-1])):
   altered=copy.deepcopy(reference);altered[field]=value;refused('reference-'+field,lambda:W.check_reference(plan,altered),report['negatives'])
  for kind in('omit-state','reorder-state','case-bool','wrong-fixed-torch'):
   altered=copy.deepcopy(reference)
   if kind=='omit-state':altered['cases'][0]['observations'].pop()
   if kind=='reorder-state':altered['cases'][0]['observations'].reverse()
   if kind=='case-bool':altered['cases'][0]['spec']['case']=False
   if kind=='wrong-fixed-torch':altered['reference']['git']='0'*40
   refused(kind,lambda:W.check_reference(plan,altered),report['negatives'])
  for k,v in plan['configs'].items():
   actual=W.options(plan['configs'],k);need(struct.pack('<4d2Q',actual['lr'],actual['momentum'],actual['dampening'],actual['weight_decay'],int(actual['nesterov']),int(actual['maximize']))==struct.pack('<6Q',*v),'exact original all64 config bits '+k)
  fixture=wire_fixture(W,plan);path=seal_fixture(a.output/'synthetic-wire-positive',fixture);report['synthetic_positive']=W.audit_sgd_trace(path,fixture['image'],fixture['observations'])
  sgd_indices=[i for i,q in enumerate(fixture['q'])if struct.unpack_from('<Q',q,32)[0]==61130]
  first=sgd_indices[0];first_m=sgd_indices[1]
  mutations=[
   ('request-version4',lambda s:change_word(s,'q',first,40,4)),
   ('reply-version4',lambda s:change_word(s,'r',first,64,4)),
   ('semantic-error',lambda s:change_word(s,'r',first,72,611303)),
   ('wrong-parameter',lambda s:change_word(s,'q',first,48,777)),
   ('wrong-previous-buffer',lambda s:change_word(s,'q',first_m,56,777)),
   ('wrong-returned-buffer',lambda s:change_word(s,'r',first_m,48,777)),
   ('literal-config-bit',lambda s:change_word(s,'q',first,96,1)),
   ('wrong-request-inner-size',lambda s:change_word(s,'q',first,16,99)),
   ('reserved-word',lambda s:change_word(s,'q',first,72,1)),
   ('wrong-atomic-status',lambda s:change_word(s,'r',first,24,9)),
   ('wrong-public53-value',lambda s:change_word(s,'r',0,48,0)),
   ('response-extra-byte',lambda s:s['r'].__setitem__(first,s['r'][first]+b'x')),
   ('observation-frame-swap',lambda s:s['observations'][1].__setitem__('frame_before_step',999999)),
   ('observation-config-replaced',lambda s:s['observations'][1].__setitem__('config_words',[0]*6)),
   ('undefined-window-contains-update',lambda s:s['observations'][0].__setitem__('frame_after_step',999999))]
  for label,mutate in mutations:
   bad=copy.deepcopy(fixture);mutate(bad);p=seal_fixture(a.output/('wire-negative-'+label),bad)
   refused(label,lambda:W.audit_sgd_trace(p,bad['image'],bad['observations']),report['negatives'])
  for key,value in(('clean_eof',False),('process_stopped',False),('exit_code',2),('attempted_frames',999),('automatic_request_retry',True),('binary_after',dict(bytes=16777216,sha256='b'*64))):
   bad=copy.deepcopy(fixture);p=seal_fixture(a.output/('wire-negative-terminal-'+key),bad,lambda files,t:t.__setitem__(key,value))
   refused('terminal-'+key,lambda:W.audit_sgd_trace(p,bad['image'],bad['observations']),report['negatives'])
  def trunc(files,t):files['requests.frames.bin']=files['requests.frames.bin'][:-1]
  p=seal_fixture(a.output/'wire-negative-partial-outer',copy.deepcopy(fixture),trunc)
  refused('saved-partial-outer',lambda:W.audit_sgd_trace(p,fixture['image'],fixture['observations']),report['negatives'])
  def stderr_nonempty(files,t):files['stderr.bin']=b'not-empty';t['stderr']={k:pin(files['stderr.bin'])[k]for k in('bytes','sha256')}
  p=seal_fixture(a.output/'wire-negative-stderr',copy.deepcopy(fixture),stderr_nonempty)
  refused('actual-stderr-body',lambda:W.audit_sgd_trace(p,fixture['image'],fixture['observations']),report['negatives'])
  image_path=Path('/synthetic-fixture-only/native')
  image_binding=dict(schema='heptatorch.native-lowprecision-public20.image-binding.v1',status='PASS_READONLY_NEW_NATIVE65_SOURCE_IMAGE_BINDING',original14_limits=W.ORIGINAL14,objects_reused=False,source_units=64,completed_native_processes=65,image=dict(path=str(image_path),content=dict(bytes=16777216,sha256='a'*64)),runtime_has_lowp_v5_provider=True,native_application_execution_inherited=False)
  W.validate_image_binding(enc(image_binding),image_path)
  for cap in W.ORIGINAL14:
   bad=copy.deepcopy(image_binding);bad['original14_limits'][cap]+=1
   refused('image-original-cap-'+cap,lambda:W.validate_image_binding(enc(bad),image_path),report['negatives'])
  for key,value in(('objects_reused',True),('source_units',63),('source_units',64.0),('completed_native_processes',64),('runtime_has_lowp_v5_provider',False),('native_application_execution_inherited',True)):
   bad=copy.deepcopy(image_binding);bad[key]=value
   refused('image-binding-'+key+'-'+str(value),lambda:W.validate_image_binding(enc(bad),image_path),report['negatives'])
  for old in W.FORBIDDEN_IMAGES:
   bad=copy.deepcopy(image_binding);bad['image']['content']['sha256']=old
   refused('old-fixture-image-'+old[:8],lambda:W.validate_image_binding(enc(bad),image_path),report['negatives'])
  actual_failed_bindings={}
  refused('actual-d964-original-link-exit2',lambda:P.verify_native(ROOT/'native-lowprecision015-v1/source-repair-v3/package',ROOT/'native-lowprecision015-v1/natived9640966-lowprecision-reachable-local-v1','d96409664eb10aab8fdc47b71dbd7b46865b8cebd7594d4fdfe8943af280ade4',W,actual_failed_bindings),report['negatives'])
  need(report['negatives'][-1]['error']['message']=='completed actual new65 terminal','actual original link failure precisely rejected')
  put(a.output/'ORIGINAL_LINK_FAILURE_READONLY_BINDINGS.json',enc(actual_failed_bindings))
  parent=ROOT/'frontend-lowprecision-public20-v1/actual-v1/result';pr=(parent/'REPORT.json').read_bytes();parent_report=json.loads(pr)
  need(parent_report['status']=='PASS_ALL20_REAL_NATIVE_LOWP_PUBLIC_FIXTURES'and parent_report['passed_cases']==20,'original20 actual fixture completion')
  parent_rows=[]
  for i,row in enumerate(parent_report['cases']):
   need(row['case']==i and row['public53']['value']==1 and row['public53']['payload_hex']=='','all original public53 success')
   trace=parent/('case-%02d'%i);observed=W.audit_trace(trace);parent_rows.append(observed)
   for role in('parameter','gradient'):
    W.compare(row[role+'_initial'],reference['cases'][i]['initial'][role],'retained-original-initial')
    W.compare(row[role+'_assigned'],reference['cases'][i]['initial'][role],'retained-original-assigned')
  need(sum(r['frames']for r in parent_rows)==1192,'all original1192 actual frames fully read')
  report['original_fixture_readback']=dict(report=pin(pr),cases=20,frames=1192,whole_stream_readback=parent_rows,native_reexecuted=False)
  probes=[
   ('clean-large-dual-stream',"import os\nfor i in range(5):\n os.write(1,b'A'*70000)\n os.write(2,b'B'*50000)\n",8,90,True),
   ('nonzero-partial',"import os,sys\nos.write(1,b'complete-prefix')\nos.write(2,b'original-error')\nsys.exit(7)\n",8,90,False),
   ('orphan-new-session',"import subprocess,sys,time\nsubprocess.Popen([sys.executable,'-I','-S','-c','import os,time;os.write(1,b\"orphan-prefix\");time.sleep(30)'],start_new_session=True)\ntime.sleep(.1)\n",8,90,False),
   ('absolute-timeout',"import subprocess,sys,time\nsubprocess.Popen([sys.executable,'-I','-S','-c','import os,time;os.write(1,b\"child-prefix\");time.sleep(30)'],start_new_session=True)\ntime.sleep(30)\n",.25,90,False),
   ('observed-CPU-refusal',"print('complete-short-process',flush=True)\n",8,.000001,False)]
  for label,code,bound,cpu_bound,wanted in probes:
   d=a.output/('pipe-'+label);d.mkdir();put(d/'PROBE.py',code.encode())
   row=O.supervise([sys.executable,'-I','-S','-B',str(d/'PROBE.py')],d,outer_seconds=bound,CPU_seconds=cpu_bound)
   need(row['protocol_pass']is wanted,'actual bounded synthetic pipe outcome '+label)
   need(row['stdout_EOF']and row['stderr_EOF']and row['cleanup_complete']and not row['remaining_owned_descendants']and row['all_owned_process_identities_gone'],'actual pipe EOF/wait/all descendant cleanup '+label)
   if label=='clean-large-dual-stream':need((d/'stdout.original.log').read_bytes()==b'A'*(5*70000)and(d/'stderr.original.log').read_bytes()==b'B'*(5*50000),'complete multi-chunk pipe bytes')
   if label=='nonzero-partial':need(row['exit_code']==7 and(d/'stdout.original.log').read_bytes()==b'complete-prefix'and(d/'stderr.original.log').read_bytes()==b'original-error','original failure output preserved')
   if label=='absolute-timeout':need(row['timed_out']and row['elapsed_seconds']<5.25,'separate cleanup window bounded')
   if label=='orphan-new-session':need(row['cleanup_reason']=='worker exited with remaining descendants'and row['adopted_waits'],'escaped-session descendant adopted and reaped')
   put(d/'TERMINAL.json',enc(row));report['pipe_fixtures'].append(dict(label=label,actual=row,synthetic_Python_only=True))
  need(O.LIMITS==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),'unchanged production budget')
  for p,b in original.items():need(Path(p).read_bytes()==b,'whole final controller unchanged')
  need(cases_path.read_bytes()==cases_raw and ref_path.read_bytes()==ref_raw,'whole final reference unchanged')
  report.update(status='PASS_STATIC_REFERENCE_AND_SYNTHETIC_PIPE_CONTROLS_ONLY',new_native20_run_prepared=False,new_native20_executed=False,coverage=dict(original_Torch_states=140,reference_snapshot_roles=snaps,synthetic_actual_pipe_cases=len(probes),negative_cases=len(report['negatives'])))
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report.update(assertions=checks,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=40,wall_seconds=60,AS_bytes=1073741824));put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in('status','assertions','coverage','failure','CPU_seconds','wall_seconds')},sort_keys=True),flush=True)
 return int(report['status']!='PASS_STATIC_REFERENCE_AND_SYNTHETIC_PIPE_CONTROLS_ONLY')
if __name__=='__main__':raise SystemExit(main())
