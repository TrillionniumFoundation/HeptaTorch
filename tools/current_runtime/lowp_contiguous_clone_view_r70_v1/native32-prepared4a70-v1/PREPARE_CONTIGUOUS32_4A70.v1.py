#!/usr/bin/env python3
"""Prepare exact 4a70 contiguous32 only; unchanged reference, client and observations."""
import argparse,ast,copy,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
R=Path('/home/qq/HeptaTorch-work/root-4a70fd0c-native-r70-v1')
OLD=Path('/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/prepared-native-R5-v1')
CLIENT=Path('/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/client-v1/client')
MANIFEST=CLIENT.parent/'CLIENT16_MANIFEST.json'
FIXED={
  "ORIGINAL_R5_PREPARER.py": {
    "bytes": 17163,
    "sha256": "932e30a4c45277cf96936a28aa34eab3b91ac7ba02b16147464f00b5aa1bcb48",
    "git_blob_sha": "59eeebee743f7eb4acc648bf0c558d8fd4c3308e"
  },
  "ROOT_COMPLETE_OLD_WORKER_INVERSE.json": {
    "bytes": 80328,
    "sha256": "4bfd7836df507a04fc2c8286b8c5ea6831c0d67da531be3844c227756706caf5",
    "git_blob_sha": "a3dc0c79bbf16d97d6a85866dfa7e202c3960a63"
  },
  "CONTIGUOUS32_WORKER.4a70.v1.py": {
    "bytes": 23255,
    "sha256": "768f132ea10c0acbce4d67b387c786ab2ffec7d0fbb74432d9a1735f7dbe3478",
    "git_blob_sha": "08abbf8669a6c3f5827d8ad2c7262e09ce65c3d0"
  },
  "COMPLETE_4A70_WORKER_IDENTITY_INVERSE.json": {
    "bytes": 49372,
    "sha256": "0623a5975642866da3e3caa545a371637bf736d43167b475211fb463a2ec7d03",
    "git_blob_sha": "2c8a77b41302fbd857455809726b0d4891325171"
  }
}
OLD_REQUEST={'bytes':7531,'sha256':'ff141c1c1fb46eae62446593a47f4c40055c0b0d76dd3f1513c317361e4435f9','git_blob_sha':'a176f49f604ac2891753ccdfa9952bf34ef565f2'}
BINDING={"bytes":265901,"sha256":"502b55c190d3ccd2ad7b546f2621e00a945e7c12700da2a47479f679aa3ab440","git_blob_sha":"88819d8455aa386fc11e132068514ef2143bff25"}
MACHINE={"bytes":154733,"sha256":"98111e014b8d44e286715523856273bbd30592a272180ad243d437b206ec5888","git_blob_sha":"2cefb951f2fbbf3f65fcd55648f01b4c5ddef2dc"}
SOURCE=(16419917,'4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533')
IMAGE=(16424960,'d6bc499bc5b103cb952a96d850d64df4c914c3d97b1f59c2572ce33606c151b9')
PROFILE=(31801,'1b7509918db3c8706eb843d5305bdfeb263b5fcbae5a6eb858d1b53b93c66383')
COUNTS=dict(functions=4723,blocks=45765,instructions=217405,units_planned=64)
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only output')
 need(p.read_bytes()==b,'complete output readback')
def load(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def source_functions(raw):
 s=raw.decode();tree=ast.parse(s)
 return {n.name:ast.get_source_segment(s,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def exact_worker_relation(raws):
 before=raws['CONTIGUOUS32_WORKER.v1.py'];after=raws['CONTIGUOUS32_WORKER.4a70.v1.py']
 rel=json.loads(raws['COMPLETE_4A70_WORKER_IDENTITY_INVERSE.json'])
 need(rel['before']==pin(before)and rel['after']==pin(after)and rel['complete_before'].encode()==before and rel['complete_after'].encode()==after,'whole parent and new worker')
 cur=before.decode();need(len(rel['identity_edits'])==7,'exact seven identity edits')
 for e in rel['identity_edits']:
  need(cur.count(e['before'])==1,'one old identity literal');cur=cur.replace(e['before'],e['after'],1)
 need(cur.encode()==after,'whole worker forward')
 for e in reversed(rel['identity_edits']):
  need(cur.count(e['after'])==1,'one new identity literal');cur=cur.replace(e['after'],e['before'],1)
 need(cur.encode()==before,'whole worker inverse')
 oldf,newf=source_functions(before),source_functions(after);need(set(oldf)==set(newf),'same full worker functions')
 unchanged=sorted(n for n in oldf if n!='main')
 need(unchanged==sorted(['load','site_audit','snapshot','caught','audit_wire','run_case']),'exact six observation/helper functions')
 for n in unchanged:need(oldf[n]==newf[n],'unchanged complete '+n)
 for stale in ('16535552','16395548','3b116ae68566479827faffa4eb06b7cef6b22f33369eba2fc7de2e79f35d10fa','3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b','4715','45700','217090','25160','27806','integrated3c6fc5a6'):
  need(stale not in after.decode(),'no stale old worker population or identity '+stale)
 rr=json.loads(raws['ROOT_COMPLETE_OLD_WORKER_INVERSE.json'])
 need(rr['before_raw'].encode()==raws['ORIGINAL_R5_CAST_WORKER.py']and rr['after_raw'].encode()==before,'root original whole worker supplement')
 cur=rr['before_raw'];e=rr['supplementary_docstring_edit'];need(cur.count(e['before'])==1,'old complete docstring');cur=cur.replace(e['before'],e['after'],1)
 for e in rr['complete_function_replacements']:
  need(cur.count(e['before'])==1,'whole original function');cur=cur.replace(e['before'],e['after'],1)
 need(cur.encode()==before,'root complete old worker forward')
 for e in reversed(rr['complete_function_replacements']):
  need(cur.count(e['after'])==1,'whole new original function');cur=cur.replace(e['after'],e['before'],1)
 e=rr['supplementary_docstring_edit'];need(cur.count(e['after'])==1,'new complete docstring');cur=cur.replace(e['after'],e['before'],1)
 need(cur.encode()==raws['ORIGINAL_R5_CAST_WORKER.py'],'root complete old worker inverse')
 return dict(status='PASS_WHOLE_WORKER_FORWARD_REVERSE_AND_OBSERVATION_BODIES',identity_edits=7,unchanged_complete_functions=unchanged,original_docstring_supplement_checked=True,before=pin(before),after=pin(after))
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--frozen',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=(time.monotonic(),time.process_time())
 need(a.output.is_absolute()and a.frozen.is_absolute(),'absolute prepared paths');a.output.mkdir(parents=True,exist_ok=False)
 extra={}
 for name,w in FIXED.items():
  b=(a.frozen/name).read_bytes();need(pin(b)==w,'whole frozen input '+name);extra[name]=b
 O=load(a.frozen/'ORIGINAL_R5_PREPARER.py','unchanged_original_contiguous_reference_checker')
 raws={}
 for name,w in O.FROZEN.items():
  b=(a.frozen/name).read_bytes();need(pin(b)==w,'complete original reference/controller input '+name);raws[name]=b
 raws.update(extra);ref,plan=O.check_reference(raws);original_relation=O.worker_inverse(raws);worker_relation=exact_worker_relation(raws)
 oldraw=(OLD/'REQUEST.json').read_bytes();need(pin(oldraw)==OLD_REQUEST,'whole original failed native request');oldq=json.loads(oldraw);need(enc(oldq)==oldraw,'lossless original canonical request')
 need(oldq['limits']==LIMITS and oldq['cohort']==dict(cases=32,stages=96)and oldq['client']==str(CLIENT),'unchanged finite scope/client')
 P=load(a.frozen/'PROC_EXIT_NATIVE_HELPERS.v2.py','original_native_input_helper')
 old_inputs=[]
 for r in oldq['control_inputs']:
  b=Path(r['path']).read_bytes();need(pin(b)==r['content'],'whole old control input');old_inputs.append((r['path'],b))
 need(Path(oldq['worker']['path']).read_bytes()==raws['CONTIGUOUS32_WORKER.v1.py'],'actual original worker unchanged')
 bp=R/'native-binding-v2/NATIVE_IMAGE_BINDING.json';mp=R/'machine-controls/result/REPORT.json'
 bb=bp.read_bytes();mb=mp.read_bytes();manraw=MANIFEST.read_bytes();need(pin(bb)==BINDING and pin(mb)==MACHINE,'whole actual new binding and MACHINE')
 br=json.loads(bb);machine=json.loads(mb);manifest=json.loads(manraw)
 need(br['schema']=='heptatorch.exact4a70fd0c.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'new fixed source/native binding and original14')
 need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE,'whole current source image profile')
 need(br['source_counts']==COUNTS and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False and len(br['checked_inputs'])==316 and len(br['whole64_objects'])==64,'all actual counts and independent native identities')
 checked=[]
 for row in br['checked_inputs']:
  got=P.binding(Path(row['path']));need(got['content']==row['content']and list(got['physical'])==row['physical'],'every complete actual source/native input');checked.append(got)
 need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['imported_call_occurrences']==27920 and machine['all64_machine_frames_decoded']is True,'same image full64 MACHINE')
 need(pin(manraw)==oldq['client_manifest']['content']and len(manifest)==16 and set(manifest)=={p.relative_to(CLIENT/'heptatorch').as_posix()for p in(CLIENT/'heptatorch').rglob('*.py')},'unchanged exact complete client16')
 clients=[]
 for name,w in manifest.items():
  got=P.binding(CLIENT/'heptatorch'/name);need(got['content']==w,'whole client member unchanged');clients.append(got)
 controls=a.output/'casts-controls';inputs=a.output/'inputs';controls.mkdir();inputs.mkdir();rows=[]
 external={oldq['image_binding']['path']:(bp,bb),oldq['machine']['path']:(mp,mb),oldq['client_manifest']['path']:(MANIFEST,manraw)}
 for r in oldq['control_inputs']:
  name=Path(r['path']).name
  if r['path']in external:p,b=external[r['path']]
  else:
   b=raws[name];p=(inputs if name in('PLAN32.json','REFERENCE_CONTIGUOUS32.json','REFERENCE_TERMINAL.json','REFERENCE_REQUEST.json')else controls)/name;put(p,b)
  rows.append(dict(path=str(p),content=pin(b)))
 for name in('ROOT_COMPLETE_OLD_WORKER_INVERSE.json','COMPLETE_4A70_WORKER_IDENTITY_INVERSE.json'):
  p=controls/name;b=raws[name];put(p,b);rows.append(dict(path=str(p),content=pin(b)))
 worker=controls/'CONTIGUOUS32_WORKER.4a70.v1.py';wb=raws[worker.name];put(worker,wb)
 put(inputs/'ORIGINAL_R5_REQUEST.json',oldraw);put(controls/'ORIGINAL_R5_CONTIGUOUS32_WORKER.v1.py',raws['CONTIGUOUS32_WORKER.v1.py'])
 q=copy.deepcopy(oldq);q.update(control_inputs=rows,worker=dict(path=str(worker),content=pin(wb)),plan=dict(path=str(inputs/'PLAN32.json'),content=O.FROZEN['PLAN32.json']),reference=dict(path=str(inputs/'REFERENCE_CONTIGUOUS32.json'),content=O.FROZEN['REFERENCE_CONTIGUOUS32.json']),image_binding=dict(path=str(bp),content=BINDING),machine=dict(path=str(mp),content=MACHINE),output=str(a.output/'run-v1/result'),persistent_report=str(a.output/'ORIGINAL_REPORT.json'),worker_report_path=str(a.output/'run-v1/result/REPORT.json'))
 allowed=['control_inputs','image_binding','machine','output','persistent_report','plan','reference','worker','worker_report_path']
 changed=sorted(k for k in oldq if oldq[k]!=q[k]);need(changed==allowed and set(q)==set(oldq),'only exact identity and path request fields changed')
 need(not Path(q['output']).exists()and not Path(q['persistent_report']).exists()and not(a.output/'run-v1/process').exists(),'new application not started')
 qb=enc(q);put(a.output/'REQUEST.json',qb)
 edits=[dict(key=k,before=oldq[k],after=q[k])for k in changed];forward=copy.deepcopy(oldq)
 for e in edits:need(forward[e['key']]==e['before'],'exact original request field');forward[e['key']]=e['after']
 need(enc(forward)==qb,'complete request forward')
 for e in reversed(edits):need(forward[e['key']]==e['after'],'exact new request field');forward[e['key']]=e['before']
 need(enc(forward)==oldraw,'complete request inverse')
 request_relation=dict(schema='heptatorch.contiguous32.4a70.complete-request-inverse.v1',complete_before=oldraw.decode(),complete_after=qb.decode(),before=pin(oldraw),after=pin(qb),edits=edits,whole_forward_reverse_equal=True,unchanged_reference_and_client=True,unchanged_limits=LIMITS,original_failed_application_preserved=True)
 put(a.output/'COMPLETE_REQUEST_INVERSE.json',enc(request_relation))
 for name,b in raws.items():need((a.frozen/name).read_bytes()==b,'whole frozen input unchanged')
 for p,b in old_inputs:need(Path(p).read_bytes()==b,'old failed request control unchanged')
 need((OLD/'REQUEST.json').read_bytes()==oldraw,'original request unchanged')
 for row in checked+clients:need(P.binding(Path(row['path']))==row,'complete native/client physical identity and full bytes stable')
 need(bp.read_bytes()==bb and mp.read_bytes()==mb and MANIFEST.read_bytes()==manraw,'new complete documents stable')
 relation=dict(schema='heptatorch.contiguous32.4a70.preparation-relation.v1',status='PASS_PREPARED_COMPLETE_4A70_CONTIGUOUS32',worker_identity_relation=worker_relation,original_reference_controller_relation=original_relation,original_reference_report=O.FROZEN['REFERENCE_CONTIGUOUS32.json'],original_reference_terminal=O.FROZEN['REFERENCE_TERMINAL.json'],original_reference_request=O.FROZEN['REFERENCE_REQUEST.json'],request_inverse=pin(enc(request_relation)),source_binding=BINDING,machine=MACHINE,client_manifest=pin(manraw),checked_native_input_count=316,checked_client_files=16,source_counts=COUNTS,imported_call_occurrences=27920,all_original14_limits=br['original14_limits'],runtime_limits=LIMITS,native_execution=False,Torch_execution=False,source_VM_execution=False)
 put(a.output/'COMPLETE_PREPARATION_RELATION.json',enc(relation))
 report=dict(schema='heptatorch.contiguous32.4a70.preparation-report.v1',status=relation['status'],request=dict(path=str(a.output/'REQUEST.json'),content=pin(qb)),complete_worker_identity_inverse=worker_relation,source=SOURCE,image=IMAGE,profile=PROFILE,counts=COUNTS,imports=27920,whole64_objects=64,whole_native_inputs=316,whole_client_files=16,reference_cases=32,reference_stages=96,original_failed_R5_job='1a2d5ae74f6-2493-eb3',runtime_limits=LIMITS,preparation_limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19),launcher=[str(controls/'RUN_CONTIGUOUS32_ONCE.v1.py'),'--request',str(a.output/'REQUEST.json'),'--request-sha256',pin(qb)['sha256'],'--directory',str(a.output/'run-v1/process')],CPU_seconds=time.process_time()-start[1],wall_seconds=time.monotonic()-start[0],native_execution=False,Torch_execution=False,source_VM_execution=False)
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original preparation resource limits');rb=enc(report);put(a.output/'PREPARATION_REPORT.json',rb)
 print(json.dumps(dict(status=report['status'],request=report['request'],report=dict(path=str(a.output/'PREPARATION_REPORT.json'),content=pin(rb)),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],native_execution=False)),flush=True)
if __name__=='__main__':main()
