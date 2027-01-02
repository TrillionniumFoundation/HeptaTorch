#!/usr/bin/env python3
"""Integrate the fixed MultiStepLR module into D4 client16 and bind D5 native24."""
import ast,copy,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175');D4=B/'root-integrated-runtime-v4';D5=B/'root-integrated-runtime-v5';M=B/'owner/optimizer-scheduler-v1/multi-step-lr-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 need(p.is_file()and not p.is_symlink(),'regular input');v=p.stat();b=p.read_bytes();need(p.stat()==v,'whole stable input')
 if w is not None:need({k:pin(b)[k]for k in w}==w,'fixed whole input '+str(p))
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete write');f.flush();os.fsync(f.fileno())
 need(read(p)==b,'whole output readback');return dict(path=str(p),content=pin(b))
def edit(s,b,a):
 need(s.count(b)==1,'one exact source edit');r=s.replace(b,a);need(r.count(a)==1 and r.replace(a,b)==s,'exact inverse');return r
def main():
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
 out=D5/'multistep-controls-v1';need(not out.exists(),'fresh controls');out.mkdir();cp=D5/'multistep-client16-v1';need(not cp.exists(),'fresh client');cp.mkdir()
 parent=D4/'client16-v1/client/heptatorch';pmraw=read(D4/'client16-v1/CLIENT16_MANIFEST.json',dict(bytes=3088,sha256='c4837111cb6abac0635554ccdaba2bb2cf7db633d4605f558e635ddfd03adc9f'));pm=json.loads(pmraw);need(len(pm)==16 and set(pm)=={p.relative_to(parent).as_posix()for p in parent.rglob('*.py')},'original16 population')
 old=read(parent/'optim/lr_scheduler.py',pm['optim/lr_scheduler.py']);new=read(M/'client-source-v1/client/heptatorch/optim/lr_scheduler.py',dict(bytes=17091,sha256='947c9e0ed84abaadeef3e67768c86f3d4b49c1e7a8891ebd8e369bb96ff6af68'))
 s=old.decode();edits=[]
 def ce(b,a):
  nonlocal s
  s=edit(s,b,a);edits.append(dict(before=b,after=a))
 ce('from functools import wraps\n','from functools import wraps\nfrom bisect import bisect_right\nfrom collections import Counter\n')
 ce('__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR"]','__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR"]')
 tail=new.decode()[len(s):];need(tail.startswith('\nclass MultiStepLR('),'only complete fixed new class appended');s+=tail;need(s.encode()==new,'whole module equals independently tested owner candidate')
 rev=s[:-len(tail)]
 for e in reversed(edits):rev=edit(rev,e['after'],e['before'])
 need(rev.encode()==old,'whole scheduler reverse');classes={n.name:ast.get_source_segment(old.decode(),n)for n in ast.parse(old.decode()).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))};nc={n.name:ast.get_source_segment(new.decode(),n)for n in ast.parse(new.decode()).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))};need(all(nc[k]==v for k,v in classes.items()),'all original scheduler classes/functions unchanged')
 manifest={}
 for name,w in sorted(pm.items()):
  raw=read(parent/name,w);candidate=new if name=='optim/lr_scheduler.py'else raw;compile(candidate,str(cp/'client/heptatorch'/name),'exec');put(cp/'client/heptatorch'/name,candidate);manifest[name]=pin(candidate)
 need(sum(manifest[n]!=pm[n]for n in pm)==1,'only one file differs');cm=put(cp/'MANIFEST.json',enc(manifest))
 put(cp/'COMPLETE_CLIENT_RELATION.json',enc(dict(schema='heptatorch.D5.multistep.client16-composition.v1',parent_manifest=dict(path=str(D4/'client16-v1/CLIENT16_MANIFEST.json'),content=pin(pmraw)),before=dict(**pin(old),source=old.decode()),after=dict(**pin(new),source=new.decode()),exact_edits=edits,appended_complete_class=tail,whole_inverse=True,all_original_classes_functions_identical=True,unchanged15={n:pm[n]for n in pm if n!='optim/lr_scheduler.py'},candidate_manifest=cm)))
 ow=M/'native-controls-v1/CHECK_NATIVE_MULTISTEP24.v1.py';original=read(ow,dict(bytes=24821,sha256='61b840f012b65a120daa586dc38caca5c3bcdd895132d33de2e4d028e49d84d3'));text=original.decode();wes=[]
 def we(b,a):
  nonlocal text
  text=edit(text,b,a);wes.append(dict(before=b,after=a))
 we("IMAGE=(16355328, '6ebe6e2fec618af4680d9b8dff56f8893da7f0214b64841a331acd545f719c3e')","IMAGE=(16359424, 'f7c09dba7f30bfdb654ab9da2accd2fe8513bb1861d6a03f0e34d50337cf25e4')")
 we("RUNTIME=(16205748, 'd4a09509201e8e11208a264f87f1feae13e794eca193b225d15427aa8fda951b')","RUNTIME=(16212284, 'e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2')")
 we("br['schema']=='heptatorch.steplr.native65-image-binding.v1'","br['schema']=='heptatorch.integratede5b9115d.native65-image-binding.v1'")
 we("machine['imported_call_occurrences']==27453","machine['imported_call_occurrences']==27456")
 we("len(manifest)==15","len(manifest)==16");we("'exact genuine optim package15'","'exact genuine optim package16'")
 reverse=text
 for e in reversed(wes):reverse=edit(reverse,e['after'],e['before'])
 need(reverse.encode()==original,'whole worker inverse');changed=text.encode();compile(changed,str(out/'CHECK_NATIVE_MULTISTEP24_D5.v1.py'),'exec');fa={n.name:ast.get_source_segment(original.decode(),n)for n in ast.parse(original.decode()).body if isinstance(n,ast.FunctionDef)};fb={n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)};need(set(fa)==set(fb)and all(fa[n]==fb[n]for n in fa if n!='main'),'all original scenario, numeric, wire and cleanup functions unchanged')
 worker=put(out/'CHECK_NATIVE_MULTISTEP24_D5.v1.py',changed);put(out/'COMPLETE_WORKER_RELATION.json',enc(dict(schema='heptatorch.D5.multistep.complete-worker-rebinding.v1',before=dict(path=str(ow),**pin(original),source=original.decode()),after=dict(**pin(changed),source=text),edits=wes,whole_inverse=True,complete_unchanged_functions={n:pin(fa[n].encode())for n in fa if n!='main'})))
 oqraw=read(M/'native-controls-v1/REQUEST.v1.json',dict(bytes=5145,sha256='7188f6759f947b3a04ce75eec31096bca26f03114c0de29749449df8fb03ef76'));oq=json.loads(oqraw);q=copy.deepcopy(oq)
 copied={}
 for name in ('RUN_NATIVE_MULTISTEP24_ONCE.v1.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py'):
  src=M/'native-controls-v1'/name;rows=[r for r in oq['control_inputs']if r['path']==str(src)];need(len(rows)==1,'unique original control role');raw=read(src,rows[0]['content']);compile(raw,str(out/name),'exec');copied[str(src)]=put(out/name,raw)
 bp=D5/'native-binding-v1/NATIVE_IMAGE_BINDING.json';braw=read(bp,dict(bytes=255912,sha256='7f6af99bbfca6fa74e7d9f21e48eb28eb31163c904400b279bbfd81fed078311'));binding=json.loads(braw)
 hp=out/'PROC_EXIT_NATIVE_HELPERS.v2.py';sp=importlib.util.spec_from_file_location('D5_original_pinned_helpers',hp);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 need(binding['schema']=='heptatorch.integratede5b9115d.native65-image-binding.v1'and binding['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','new complete source/native binding')
 need(P.strict_equal(binding['original14_limits'],P.ORIGINAL14)and binding['source_units']==64 and binding['completed_native_processes']==65 and binding['objects_reused']is False and binding['native_application_execution_inherited']is False,'all original limits and fresh native identity')
 need(binding['runtime']['content']['bytes']==16212284 and binding['runtime']['content']['sha256']=='e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2','whole new runtime')
 image=Path(binding['image']['path']);need(image==Path('/tmp/heptatorch-root-integrated-runtime-v5/native65/cold/heptatorch')and binding['image']['content']['bytes']==16359424 and binding['image']['content']['sha256']=='f7c09dba7f30bfdb654ab9da2accd2fe8513bb1861d6a03f0e34d50337cf25e4','whole new image identity')
 for r in binding['checked_inputs']:
  got=P.binding(Path(r['path']));need(got['content']==r['content']and got.get('physical',got.get('version'))==r['physical'],'complete source/native bytes and original physical binding')
 mp=D5/'machine-v2/controls/result/REPORT.json';mraw=read(mp,dict(bytes=141843,sha256='5f70bc7bf8915173aafc1fbe101a97fe1e22ec78c1a1a1d330e4ee09edd26dfa'));machine=json.loads(mraw)
 need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==binding['image']['content']['sha256']and machine['imported_call_occurrences']==27456 and machine['all64_machine_frames_decoded']is True and machine['all14_limits_unchanged']is True,'actual full MACHINE64 on same image')
 tp=D5/'machine-process-v2/TERMINAL.json';traw=read(tp,dict(bytes=876,sha256='2351f187a24d8c260fb3709fe67912dc40581fcc767adfb16de2f6deb49c53fb'));terminal=json.loads(traw);need(terminal['status']=='PASS'and terminal['exit_code']==0 and terminal['wait_returned']is True and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['timed_out']is False and terminal['actual_resources_pass']is True,'actual machine final terminal')
 reference=D5/'fixed-multistep-reference-v2/REPORT.json';refraw=read(reference,dict(bytes=3282263,sha256='828f7b560db273952f43a8722adc7c400764a0a037ed32454539d8507218c787'));ref=json.loads(refraw)
 need(ref['status']=='PASS_ACTUAL_FIXED_TORCH_MULTISTEP_REFERENCE'and ref['completed_cases']==ref['passed_cases']==24 and ref['completed_stages']==204 and ref['Torch_executed']is True and ref['HIA_executed']is False,'unchanged whole reference85106')
 plan=M/'reference-controls-v1/PLAN24.json';read(plan,dict(bytes=36699,sha256='dfadecee743af193c918d241ba66378c0a100d90085fd4dfa7dd335f7c824c41'))
 args=dict(zip(q['arguments'][::2],q['arguments'][1::2]));need(len(args)*2==len(q['arguments']),'unique complete argument keys');oldargs=dict(args)
 result=D5/'actual-multistep-native24-v1/result';need(not result.exists()and not(D5/'actual-multistep-native24-v1/process').exists(),'fresh future application identity')
 updates={'--client':str(cp/'client'),'--client-manifest':cm['path'],'--client-manifest-sha256':cm['content']['sha256'],'--image':str(image),'--binding':str(bp),'--binding-sha256':pin(braw)['sha256'],'--machine-report':str(mp),'--machine-sha256':pin(mraw)['sha256'],'--reference':str(reference),'--output':str(result)};need(set(updates)<set(args),'only declared identity fields');args.update(updates);q['arguments']=[v for k in oldargs for v in(k,args[k])]
 replacements={**copied,oldargs['--reference']:dict(path=str(reference),content=pin(refraw)),oldargs['--binding']:dict(path=str(bp),content=pin(braw)),oldargs['--machine-report']:dict(path=str(mp),content=pin(mraw)),oldargs['--client-manifest']:cm}
 q['control_inputs']=[replacements.get(r['path'],r)for r in oq['control_inputs']]
 for p in (cp/'COMPLETE_CLIENT_RELATION.json',out/'COMPLETE_WORKER_RELATION.json',tp):q['control_inputs'].append(dict(path=str(p),content=pin(read(p))))
 for r in q['control_inputs']:read(Path(r['path']),r['content'])
 q['worker']=worker;q['worker_report_path']=str(result/'REPORT.json');qraw=enc(q);request=put(out/'REQUEST.v1.json',qraw)
 rollback=copy.deepcopy(q);rollback['arguments']=oq['arguments'];rollback['control_inputs']=oq['control_inputs'];rollback['worker']=oq['worker'];rollback['worker_report_path']=oq['worker_report_path'];need(rollback==oq,'complete request inverse; all nonidentity fields preserved')
 put(out/'COMPLETE_REQUEST_RELATION.json',enc(dict(schema='heptatorch.D5.multistep.request-identity-only.v1',before=dict(**pin(oqraw),source=oqraw.decode()),after=dict(**pin(qraw),source=qraw.decode()),argument_changes={k:dict(before=oldargs[k],after=args[k])for k in oldargs if args[k]!=oldargs[k]},whole_inverse=True,unchanged_fields={k:oq[k]for k in oq if k not in('arguments','control_inputs','worker','worker_report_path')})))
 elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(used<=10 and elapsed<=15,'preparation original resource bounds')
 put(out/'PREPARATION_REPORT.json',enc(dict(schema='heptatorch.D5.multistep.actual-preparation.v1',status='PASS_COMPLETE_D5_BINDINGS_CLIENT16_AND_CONTROL_INVERSES',native_executed=False,Torch_executed=False,source_VM_executed=False,reference_reexecuted=False,client_files=16,client_changed_files=['optim/lr_scheduler.py'],all_original_scheduler_classes_functions_unchanged=True,scenario_numeric_wire_cleanup_functions_unchanged=True,worker_edits=wes,worker=worker,request=request,client_manifest=cm,native_binding=dict(path=str(bp),content=pin(braw)),MACHINE=dict(path=str(mp),content=pin(mraw)),MACHINE_terminal=dict(path=str(tp),content=pin(traw)),original_reference=dict(path=str(reference),content=pin(refraw)),CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19),application_limits=oq['limits'],cohort=oq['cohort'])))
 signal.alarm(0);print(json.dumps(dict(status='PASS_PREPARED_ONLY',request=request,client_manifest=cm,CPU_seconds=used,wall_seconds=elapsed)),flush=True)
if __name__=='__main__':main()
