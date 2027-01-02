#!/usr/bin/env python3
"""Bind the unchanged Constant24 scenario to the new D7 image and complete client16."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
C=B/'owner/optimizer-scheduler-v1/constant-lr-v1'
OLD=C/'native-controls-v1'
HERE=Path(__file__).resolve().parent
O=HERE/'constant24-v1/controls'
A=HERE/'constant24-v1/actual-native-v1'
CLIENT=C/'d5-composition-v1/client16-v1'
PLAN=C/'reference-controls-v1/PLAN24.json'
REF=C/'actual-reference24-v1/result/REPORT.json'
BIND=B/'root-integrated-runtime-v7/native-binding-v1/NATIVE_IMAGE_BINDING.json'
M=Path('/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/result/REPORT.json')
IMAGE=Path('/tmp/heptatorch-root-integrated-runtime-v7/native65/cold/heptatorch')
RUNTIME=Path('/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1/package/source82/tools/current_runtime/source/runtime.hepta')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def fixed(p,n,sha):
 b=p.read_bytes();need((len(b),pin(b)['sha256'])==(n,sha),'whole fixed input '+str(p));return b
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write')
 need(p.read_bytes()==b,'whole output readback')
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);t=time.monotonic();cpu=time.process_time()
 need(not O.exists()and not A.exists(),'fresh controls and actual execution identities')
 original=fixed(OLD/'CHECK_NATIVE_CONSTANT24.v1.py',24036,'c1d2d5e0c16ea277ee81853ee181fac89c2bd707e770f996ff795ba488e01fa5')
 br=fixed(BIND,255914,'85a0d44f61bdd8d82f564c9f2eaf685d1d2102640940f2cfe3bb74239f52a337');binding=json.loads(br)
 mr=fixed(M,141349,'b4df4ccc88b1d903ffcab3fe387223d6c3772f372f190154541aaa4c358e9fee');machine=json.loads(mr)
 image=fixed(IMAGE,16384000,'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4')
 runtime=fixed(RUNTIME,16237479,'240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
 need(binding['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and binding['runtime']['content']==pin(runtime)and binding['image']['content']==pin(image)and binding['image']['path']==str(IMAGE),'whole exact new source/image binding')
 need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['all64_machine_frames_decoded']is True and machine['imported_call_occurrences']==27476 and machine['native']['sha256']==pin(image)['sha256'],'new complete same-image MACHINE64')
 rb=fixed(REF,2946207,'1eec19335ecea88380bef839f21f164000f54b165f94f94507cb76b8332399ea');ref=json.loads(rb)
 need(ref['status']=='PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE'and ref['completed_cases']==ref['passed_cases']==24 and ref['completed_stages']==183,'unchanged complete fixed actual reference')
 fixed(PLAN,23430,'3eeacd5c8bc7dbd1a0301a4c99b7da18d51d96bcab307e25fef6cd33ec6ed556')
 cm=fixed(CLIENT/'MANIFEST.json',3088,'b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d');manifest=json.loads(cm)
 need(len(manifest)==16 and set(manifest)=={p.relative_to(CLIENT/'client/heptatorch').as_posix()for p in(CLIENT/'client/heptatorch').rglob('*.py')},'whole fixed client16 membership')
 for n,p in manifest.items():need(pin((CLIENT/'client/heptatorch'/n).read_bytes())==p,'complete client16 bytes')
 need((manifest['optim/__init__.py']['bytes'],manifest['optim/__init__.py']['sha256'])==(78633,'5d622a7f0642e394a645cf4feb2ae2317dec0ae0d7652fa7fc303182a06bf7a8'),'same complete optimizer logic')
 need((manifest['optim/lr_scheduler.py']['bytes'],manifest['optim/lr_scheduler.py']['sha256'])==(20406,'62180b5640d1b019ff25f629d6e27392afc7a2a984728443dd86932a45441e6a'),'same complete scheduler logic')
 text=original.decode();edits=[]
 def edit(old,new):
  nonlocal text
  need(text.count(old)==1,'unique exact control edit');text=text.replace(old,new);edits.append(dict(before=old,after=new,occurrences=1))
 for name,raw in [('IMAGE',image),('RUNTIME',runtime)]:
  old=next(x for x in text.splitlines()if x.startswith(name+'='));edit(old,name+'='+repr((len(raw),pin(raw)['sha256'])))
 edit("machine['imported_call_occurrences']==27457","machine['imported_call_occurrences']==27476")
 edit("len(manifest)==15 and set(manifest)","len(manifest)==16 and set(manifest)")
 edit("'exact genuine optim package15'","'exact unified client16 optim package'")
 edit("schema='heptatorch.constant-lr.actual-native-twenty-four.v1'","schema='heptatorch.constant-lr.D7-client16.actual-native-twenty-four.v1'")
 inverse=text
 for e in reversed(edits):need(inverse.count(e['after'])==1,'unique reverse edit');inverse=inverse.replace(e['after'],e['before'])
 need(inverse.encode()==original,'full worker inverse');ast.parse(text)
 fn=lambda s:{x.name:ast.get_source_segment(s,x)for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
 before,after=fn(original.decode()),fn(text);need(before.keys()==after.keys()and all(before[n]==after[n]for n in before if n!='main'),'all scenario/observation/difference/wire/cleanup complete functions unchanged')
 O.mkdir(parents=True);worker=O/'CHECK_NATIVE_CONSTANT24.v1.py';put(worker,text.encode())
 for n,w in [('RUN_NATIVE_CONSTANT24_ONCE.v1.py',(4549,'7fe8438adeae96aeb2b9cb6fab3932e6322bbfc284563139f66c5fbd2056bd27')),('PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')),('PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'))]:put(O/n,fixed(OLD/n,*w))
 oq=json.loads((OLD/'REQUEST.v1.json').read_bytes());q=dict(oq);q['worker']=dict(path=str(worker),content=pin(worker.read_bytes()))
 args=dict(zip(oq['arguments'][::2],oq['arguments'][1::2]));args.update({'--client':str(CLIENT/'client'),'--client-manifest':str(CLIENT/'MANIFEST.json'),'--client-manifest-sha256':pin(cm)['sha256'],'--image':str(IMAGE),'--binding':str(BIND),'--binding-sha256':pin(br)['sha256'],'--machine-report':str(M),'--machine-sha256':pin(mr)['sha256'],'--plan':str(PLAN),'--reference':str(REF),'--output':str(A/'result')})
 q['arguments']=[v for k,x in args.items()for v in(k,x)];q['worker_report_path']=str(A/'result/REPORT.json')
 controls=[O/'RUN_NATIVE_CONSTANT24_ONCE.v1.py',O/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',O/'PROC_EXIT_NATIVE_HELPERS.v2.py',PLAN,REF,BIND,M,CLIENT/'MANIFEST.json'];q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in controls]
 put(O/'REQUEST.v1.json',enc(q));relation=dict(schema='heptatorch.D7-constant24.exact-observer-control-relation.v1',complete_original=original.decode(),complete_candidate=text,edits=edits,original_request=oq,candidate_request=q,all_nonmain_complete_functions_unchanged=sorted(n for n in before if n!='main'),outer_and_helpers_completely_unchanged=True,original_24_cases_183_stages_reference_unchanged=True,original90_120_150_2GiB_unchanged=True,native_VM_Torch_executed=False)
 put(O/'COMPLETE_CONTROL_RELATION.json',enc(relation));report=dict(status='PASS_PREPARED_ONLY',worker=pin(worker.read_bytes()),request=pin(enc(q)),relation=pin(enc(relation)),whole_input_bindings=dict(image=pin(image),runtime=pin(runtime),binding=pin(br),machine=pin(mr),client_manifest=pin(cm),reference=pin(rb)),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t,native_VM_Torch_executed=False)
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original preparation bounds');put(O/'PREPARATION_REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report),flush=True)
if __name__=='__main__':main()
