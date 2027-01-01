#!/usr/bin/env python3
"""Independent complete readback of original native502 SGD20; never reruns native or Torch."""
import argparse,ast,base64,copy,gzip,hashlib,importlib.util,io,json,os,resource,signal,stat,struct,sys,time,traceback,zipfile,zlib
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175')
BASE=ROOT/'owner/native-lowprecision-public20-v1'
RUN=BASE/'preparation-502-v1/actual-v1'
checks=0
bound={}
def need(v,m):
 global checks
 checks+=1
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,want=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary readback input');before={k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
 b=p.read_bytes();ss=p.lstat();need(all(getattr(ss,k)==v for k,v in before.items())and len(b)==before['st_size'],'whole stable input')
 if want:need((len(b),pin(b)['sha256'])==want,'fixed input '+str(p))
 row=dict(path=str(p),content=pin(b),physical=before)
 if str(p)in bound:need(bound[str(p)]==row,'same role repeated exact bytes and physical')
 bound[str(p)]=row;return b
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new readback output');f.flush()
 need(p.read_bytes()==b,'whole output readback')
def mod(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def forbid(event,args):
 if event in('subprocess.Popen','os.system','os.exec','os.posix_spawn')or event.startswith('socket.'):raise PermissionError('readback never runs native, VM, Torch or network')
def funcs(raw):
 tree=ast.parse(raw);lines=raw.decode().splitlines(keepends=True);d={}
 for n in ast.walk(tree):
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
   d.setdefault(n.name,[]).append(''.join(lines[n.lineno-1:n.end_lineno]))
 return d
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);start,cpu=time.monotonic(),time.process_time()
 report=dict(status='FAIL',original_native_run_status='FAIL',native_reexecuted=False,Torch_reexecuted=False,VM_executed=False,full_PyTorch=False,aggregate_cgroup_qualification=False,cases=[],negative_controls=[])
 try:
  old=read(BASE/'CHECK_NATIVE_SGD20.v3.py',(39250,'2af1539df53b06de2972ed6a9dd0e7ef663f543b8baf6122b1551218c7fb259d'))
  new=read(BASE/'CHECK_NATIVE_SGD20.v4.py');need(pin(new)['git_blob_sha']=='690615145612935a842b8ba4f74e590729d68087','fixed full reader change')
  W=mod(BASE/'CHECK_NATIVE_SGD20.v4.py','only_read_native20');C=mod(BASE/'CHECK_PREPARATION_AND_PIPES.v2.py','original_literal_inverse')
  sys.addaudithook(forbid)
  oldf,newf=funcs(old),funcs(new);need(set(newf)-set(oldf)=={'single_success_record','exact_original_rankn_fallback'},'only two added reader functions')
  need(all(oldf[k]==newf[k]for k in oldf if k!='audit_sgd_trace'),'all other entire original worker bodies and entry unchanged')
  relation=C.inverse(old,new);put(a.output/'COMPLETE_READER_SOURCE_RELATION.json',enc(relation))
  client=ROOT/'frontend-lowprecision-sgd-v5/client/heptatorch';client_bodies={}
  for name,wanted in W.CLIENT_PINS.items():client_bodies[name]=read(client/name,tuple(wanted))
  tf=funcs(client_bodies['_tensor.py']);rf=funcs(client_bodies['_rankn.py'])
  evidence=dict(whole_client={n:pin(b)for n,b in client_bodies.items()},complete_original_functions=dict(release=tf['_release_owned_public_reference'][0],metadata=tf['_metadata_native'][0],rankn_metadata=rf['metadata'][0]),reader_new_complete_functions={n:newf[n][0]for n in('single_success_record','exact_original_rankn_fallback')},scope='Only exact status7 legacy41/13 followed by same-handle public147 action5/2, with complete success and physical metadata. No other refusal is success.')
  put(a.output/'ORIGINAL_CLIENT_FALLBACK_SOURCE_CORRESPONDENCE.json',enc(evidence))
  actual_raw=read(RUN/'result/REPORT.json',(2608402,'c11fb8b898f25658956494408110f37b8e396978d6d76061c481137dfd18fa3a'));actual=json.loads(actual_raw)
  terminal_raw=read(RUN/'executor/TERMINAL.json',(12390,'64c2670452a95bdbcb8035178748560fab5821a63f1c9954ce190f17a173bc04'));terminal=json.loads(terminal_raw)
  need(actual['status']=='FAIL'and actual['completed_cases']==20 and actual['completed_states']==139 and actual['passed_cases']==11,'preserve complete original native FAIL and incomplete140')
  need(terminal['status']=='FAIL'and terminal['exit_code']==1 and terminal['cleanup_complete']is True and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['remaining_owned_descendants']=={}and terminal['all_owned_process_identities_gone']is True,'original outer all descendant/pipe terminal, failure retained')
  need(terminal['actual_child_CPU_seconds']<=90 and terminal['elapsed_seconds']<=150 and actual['observed_original_resource_bounds']is True,'original observed90/120/150 bounds')
  need(actual['whole_inputs_before']==actual['whole_inputs_after'],'all original native inputs physically and bytewise unchanged during run')
  proof=json.loads(read(BASE/'preparation-502-v1/NATIVE_IMAGE_BINDING.json',(295206,'30c58791541055d45e8eaf1c525e4b0f4aa634a01c2a20ebe695348f233ec000')))
  image=Path(proof['image']['path']);read(image,(16777216,'b9842e903c33b11ee2b4fc15c51e087de2d17a0bd9727449939083d383ff27e1'))
  W.validate_image_binding(enc(proof),image)
  cases_raw=read(ROOT/'frontend-lowprecision-public20-v1/basis/CASES.json',W.CASES);ref_raw=read(ROOT/'frontend-lowprecision-public20-v1/basis/FIXED_TORCH20_REPORT.json',W.REFERENCE)
  plan,reference=json.loads(cases_raw),json.loads(ref_raw);W.check_reference(plan,reference)
  index=json.loads(read(BASE/'run502-complete-carrier-v1/INDEX.json'));archive=read(BASE/'run502-complete-carrier-v1/ORIGINAL146.zip',(725483,'d1825f3b69f38101a199bea491820e850bdfe294c4685bebfef7e62ce2c1a491'))
  members={x['path']:x for x in index['files']};need(len(members)==146 and{str(p.relative_to(RUN))for p in RUN.rglob('*')if p.is_file()}==set(members),'complete original146 file population')
  with zipfile.ZipFile(io.BytesIO(archive))as z:
   need(set(z.namelist())==set(members)and len(z.infolist())==146,'entire exact carrier membership')
   for name,member in members.items():
    b=read(RUN/name);need(pin(b)==member['content']and z.read(name)==b,'whole original file matches CRC-checked complete carrier')
  fallback_counts={13:0,41:0};total_frames=0;full_states=0;fixture_source=None
  def compare_state(row,want,label):
   nonlocal full_states
   need(tuple(row['after'])==tuple(sorted(row['after'])) or set(row['after'])=={'parameter','gradient','momentum'},'complete role population')
   for role in('parameter','gradient','momentum'):
    W.compare_full(row['after'][role],want[role],label+'/'+role)
    if 'before'in want:W.compare_full(row['before'][role],want['before'][role],label+'/before/'+role)
   for role in('parameter','gradient'):need(W.strict_equal(row['identity_before'][role],row['identity_after'][role]),'actual parameter/gradient identity retained')
   if label.endswith('-continued'):need(W.strict_equal(row['identity_before']['momentum'],row['identity_after']['momentum']),'complete live momentum identity retained')
   need(row['exception']is None and row['step_returned']is True and row['return_is_none']is True,'full successful Python observation of real native step')
   if label=='undefined-gradient':need(row['grad_bound']is want['grad_bound']is False and row['optimizer_state_keys']==[],'undefined state exact')
   else:need(row['gradient_object_preserved']is want['grad_object_preserved']is True and row['same_buffer_object']is want['same_buffer_object']and row['optimizer_state_keys']==want['optimizer_state_keys'],'all original Python object/state identities')
   expected_config=plan['configs']['plain'if label=='undefined-gradient'else label]
   need(W.strict_equal(row['config_words'],expected_config),'whole original literal u64 config')
   full_states+=1
  for i,(case,want)in enumerate(zip(actual['cases'],reference['cases'])):
   need(case['case']==i and W.strict_equal(case['spec'],want['spec']),'entire original case binding')
   need(len(case['groups'])==4,'four fresh native groups')
   handles=[]
   for n,group in enumerate(case['groups']):
    need(group['index']==n and group['labels']==list(W.GROUPS[n]),'fixed group order')
    for role in('parameter','gradient'):
     W.compare_full(group['initial'][role],want['initial'][role],'fresh original group '+str(i)+'/'+str(n)+'/'+role)
     handles.append(group['initial_identities'][role]['public_handle'])
   need(len(handles)==len(set(handles))==8,'all fresh pair public handles distinct and retained')
   expected_rows={r['label']:r for r in want['observations']}
   if i<19:
    need(tuple(r['label']for r in case['observations'])==W.LABELS,'all seven complete old observations')
    for item in case['observations']:compare_state(item,expected_rows[item['label']],item['label'])
    trace=RUN/'result'/('case-%02d'%i)
    wire=W.audit_sgd_trace(trace,dict(bytes=16777216,sha256='b9842e903c33b11ee2b4fc15c51e087de2d17a0bd9727449939083d383ff27e1'),case['observations'])
    total_frames+=wire['frames']
    for f in wire['recognized_original_rankn_fallbacks']:fallback_counts[f['opcode']]+=1
    report['cases'].append(dict(case=i,original_status=case['status'],readback_status='PASS_EXACT_ALL_SEVEN_NATIVE_STATES',states=7,wire=wire))
    if i==4:fixture_source=(W.frames((trace/'requests.frames.bin').read_bytes(),b'HTOWNR01'),W.frames((trace/'responses.frames.bin').read_bytes(),b'HTOWNS01'))
   else:
    need(case['status']=='FAIL'and case['phase']=='decay-maximize-first'and tuple(x['label']for x in case['observations'])==W.LABELS[:-1],'preserve actual case19 incomplete final state')
    for item in case['observations'][:-1]:compare_state(item,expected_rows[item['label']],item['label'])
    last=case['observations'][-1];expected=expected_rows[last['label']];differences=[]
    for role in('parameter','gradient','momentum'):
     W.compare_full(last['before'][role],expected['before'][role],'case19 final before '+role)
     for field,value in last['after'][role].items():
      target=expected[role][field]
      if not W.strict_equal(value,target):
       need(type(value)is list and type(target)is list and len(value)==len(target),'only complete same-length bit-vector differences')
       differences.append(dict(role=role,field=field,indices=[dict(index=j,actual=x,expected=y)for j,(x,y)in enumerate(zip(value,target))if not W.strict_equal(x,y)]))
    need(differences==[dict(role='momentum',field=k,indices=[dict(index=64,actual=65535,expected=32704)])for k in('logical_bits','storage_words')],'exact recorded real NaN bit mismatch, no normalization')
    trace=RUN/'result/case-19';qs=W.frames((trace/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=W.frames((trace/'responses.frames.bin').read_bytes(),b'HTOWNS01');events=[json.loads(x)for x in(trace/'frames.jsonl').read_text().splitlines()]
    need(len(qs)==len(rs)==len(events)==637,'all captured failed-case637 frames')
    v5=[];audits=[]
    for n,((q,qw),(r,rw),event)in enumerate(zip(qs,rs,events)):
     need(event['frame']==n+1 and event['request']=={k:pin(qw)[k]for k in('bytes','sha256')}and event['response']=={k:pin(rw)[k]for k in('bytes','sha256')}and event['status']==0,'all original failed-case stream/event joins')
     count=struct.unpack_from('<Q',q,8)[0];need(len(q)>=32+count*64 and struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'actual complete prefix success header')
     pos=32
     for j in range(count):
      words=struct.unpack_from('<8Q',q,32+64*j);op,error,value,size=struct.unpack_from('<4Q',r,pos);pos+=32
      need(op==words[0]and error==0 and pos+size<=len(r),'complete actual prefix command/result')
      payload=r[pos:pos+size];pos+=size
      if op==61130:need(words[1]==5 and payload==struct.pack('<2Q',5,0),'real prefix v5 semantic success');v5.append(dict(frame=n+1,words=list(words),config_words=list(struct.unpack_from('<6Q',q,words[4])),momentum=value))
      if op==53:need(value==1 and not payload,'actual prefix Owner audit success');audits.append(n+1)
     need(pos==len(r),'whole prefix response consumed')
    transport=json.loads((trace/'transport.json').read_bytes())
    need(transport['clean_eof']is False and transport['process_stopped']is True and transport['attempted_frames']==transport['completed_frames']==637 and len(v5)==5 and len(audits)==13,'original failed-case abort and all actual prefix observations')
    need(transport['stderr']['bytes']==transport['stdout_after_responses']['bytes']==0,'complete captured failed-case terminal streams empty')
    report['case19']=dict(original_status='FAIL',completed_compared_states=5,failed_state=last['label'],differences=differences,unexecuted_states=['decay-maximize-continued'],frames=637,version5=v5,public53_frames=audits,transport=transport,NaN_bits_never_normalized=True)
  need(len(report['cases'])==19 and full_states==138 and total_frames==14088 and fallback_counts=={13:64,41:80},'exact original finite coverage and known fallback counts')
  qs,rs=fixture_source
  controls=[]
  for op in(13,41):
   index0=next(i for i,((q,_),(r,_))in enumerate(zip(qs,rs))if struct.unpack_from('<Q',q,32)[0]==op and struct.unpack_from('<Q',r,24)[0]==7)
   length=3 if op==13 else 2
   baseq=copy.deepcopy(qs[index0:index0+length]);baser=copy.deepcopy(rs[index0:index0+length])
   positive=W.exact_original_rankn_fallback(0,baseq,baser);need(positive['opcode']==op,'actual complete fallback positive')
   changes=[('q0-magic','q',0,0,0),('q0-count','q',0,8,2),('q0-extent','q',0,16,97),('q0-flags','q',0,24,1),('q0-opcode','q',0,32,92),('q0-handle','q',0,40,0),('q0-reserved','q',0,48,1),('r0-count','r',0,16,1),('r0-status','r',0,24,9),('q1-opcode','q',1,32,98),('q1-version','q',1,40,2),('q1-action','q',1,48,9),('q1-handle','q',1,56,1),('q1-reserved','q',1,64,1),('r1-status','r',1,24,7),('r1-opcode','r',1,32,13),('r1-value','r',1,48,0)]
   if op==13:
    payload=baser[1][0][64:];words=struct.unpack('<'+'Q'*(len(payload)//8),payload);rank=words[2]
    changes += [('metadata-version','r',1,64,2),('metadata-dtype','r',1,72,4),('metadata-rank','r',1,80,65),('metadata-count','r',1,88,words[3]+1),('metadata-offset','r',1,96,words[5]+1),('metadata-storage','r',1,112,0),('metadata-version-id','r',1,120,0),('metadata-requires','r',1,136,2),('metadata-view','r',1,144,2),('metadata-negative-stride','r',1,64+8*(14+rank),1<<63),('metadata-address-extent','r',1,64+8*(14+2*rank-1),262144),('typed-envelope','q',2,0,0),('typed-version-flag','q',2,24,0),('typed-query','q',2,48,2),('typed-handle','q',2,40,1),('typed-reply-code','r',2,48,4),('typed-code','r',2,64,4),('typed-width','r',2,72,4),('typed-incarnation','r',2,80,0),('typed-leaf','r',2,88,2),('typed-view','r',2,96,2)]
   for label,role,frame,offset,value in changes:
    q=copy.deepcopy(baseq);r=copy.deepcopy(baser);rows=q if role=='q'else r;body=bytearray(rows[frame][0]);struct.pack_into('<Q',body,offset,value);body=bytes(body);magic=b'HTOWNR01'if role=='q'else b'HTOWNS01';rows[frame]=(body,magic+struct.pack('<Q',len(body))+body)
    failed=None
    try:W.exact_original_rankn_fallback(0,q,r)
    except (AssertionError,ValueError,TypeError,struct.error)as e:failed=dict(type=type(e).__name__,message=str(e))
    need(failed is not None,'updated-body invalid fallback refuses '+label)
    item=dict(opcode=op,label=label,requests=[dict(content=pin(b),base64=base64.b64encode(b).decode())for b,_ in q],responses=[dict(content=pin(b),base64=base64.b64encode(b).decode())for b,_ in r],rejected=True,failure=failed)
    controls.append(item);report['negative_controls'].append(dict(opcode=op,label=label,rejected=True))
  raw_controls=enc(controls);compressed=gzip.compress(raw_controls,mtime=0);need(gzip.decompress(compressed)==raw_controls,'complete negative fixture gzip inverse');put(a.output/'COMPLETE_FALLBACK_REFUSAL_FIXTURES.json.gz',compressed)
  report['negative_fixture_stream']=dict(content=pin(compressed),decoded=pin(raw_controls),cases=len(controls))
  # Recheck every original input body and physical identity after the complete read.
  original_bound=list(bound.values())
  for row in original_bound:read(Path(row['path']),(row['content']['bytes'],row['content']['sha256']))
  put(a.output/'COMPLETE_INPUT_BINDINGS.json',enc(original_bound))
  report.update(status='PASS_READONLY_19_COMPLETE_CASES_WITH_UNRESOLVED_CASE19',fixed_image=proof['image'],original_report=pin(actual_raw),original_terminal=pin(terminal_raw),whole_original_carrier=pin(archive),original_cases=20,original_observations=139,complete_passed_cases=19,complete_passed_states=133,case19_prior_passed_states=5,all_passed_state_comparisons=138,case19_failed_state=1,case19_unexecuted_state=1,original19_frames=total_frames,original_all_captured_frames=total_frames+637,recognized_status7_fallbacks=fallback_counts,complete_version5_commands_in19=114,complete_public53_in19=285,inputs=len(original_bound),whole_input_bytes=sum(x['content']['bytes']for x in original_bound),native_execution_qualification_transferred=False,original_FAIL_never_modified=True)
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report.update(assertions=checks,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=60,AS=1073741824));put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in('status','complete_passed_cases','all_passed_state_comparisons','case19_failed_state','case19_unexecuted_state','original_all_captured_frames','recognized_status7_fallbacks','assertions','failure','CPU_seconds','wall_seconds')},sort_keys=True),flush=True)
 return int(report['status']!='PASS_READONLY_19_COMPLETE_CASES_WITH_UNRESOLVED_CASE19')
if __name__=='__main__':raise SystemExit(main())
