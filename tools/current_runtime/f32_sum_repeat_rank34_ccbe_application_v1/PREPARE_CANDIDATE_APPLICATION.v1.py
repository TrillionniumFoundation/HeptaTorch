#!/usr/bin/env python3
"""Bind the frozen repeat-dimension cases to a new source/native/MACHINE identity."""
import argparse,ast,hashlib,json,os,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
OLD=B/'precision/f32-sum-repeatdims-v1'
SOURCE=(16275736,'ccbe2dd13899c0881c685f809d6d52bdae078450aa909f34a99c65648832ae6c')
PROFILE=(90993,'5f81dd878a0e16987daf3cd7289ada873de28fe8681b26046ff3a966883ab1c9')
COUNTS=dict(functions=4682,blocks=45408,instructions=215592,units_planned=64)
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
OLD_WORKER=(16318,'64afa88eb105a7e007b84f8189b66f12ca2ecc948bb5c88b215807d352b7a4a7')
CLIENT_MANIFEST_SHA='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d'
REFERENCES={'rank3':(115303,'8ccb1f052affd9e385d17257b0d05a73d4fc8bb2d4d14cc1b01822862a801eae'),'rank4':(128358,'21cc72ea7b4bb1e1931929e60d6cf911bb6a6f0dcb8b1f30958a79b232e223bd')}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback')
def item(p):return dict(path=str(p),content=pin(p.read_bytes()))
def read_role(r):
 p=Path(r['path']);b=p.read_bytes();need(pin(b)==r['content'],'complete frozen role '+str(p));return b
def functions(text):
 ls=text.splitlines(keepends=True);return{n.name:''.join(ls[n.lineno-1:n.end_lineno])for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--config',type=Path,required=True);ap.add_argument('--config-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.signal(signal.SIGALRM,lambda *unused:(_ for _ in()).throw(TimeoutError('original15 source preparation bound')));signal.setitimer(signal.ITIMER_REAL,15);start=time.monotonic();cpu=time.process_time()
 raw=a.config.read_bytes();need(hashlib.sha256(raw).hexdigest()==a.config_sha256,'whole new configuration');q=json.loads(raw);need(q['schema']=='heptatorch.ccbe2dd1.repeat-sum.new-native-application-config.v1','configuration identity');need(q['limits']==LIMITS,'unchanged original application bounds');need(q['counts']==COUNTS,'complete current source population');need(q['no_old_identity_replayed']is True,'new finite application only')
 binding_raw=read_role(q['binding']);br=json.loads(binding_raw);machine_raw=read_role(q['machine']);machine=json.loads(machine_raw);manifest_raw=read_role(q['client_manifest']);cm=json.loads(manifest_raw);client=Path(q['client'])
 need(br['schema']==q['binding_schema']and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','actual new native binding');need(br['source_counts']==COUNTS and br['source_units']==64,'new complete64 source counts');need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE,'frozen ccbe whole source/profile');need(br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'new65 without inherited application')
 need(br['original14_limits']==q['original14_limits'],'original fourteen source/native limits');need(len(br['checked_inputs'])==q['binding_input_count']and len({r['path']for r in br['checked_inputs']})==q['binding_input_count'],'whole declared binding population');image=(br['image']['content']['bytes'],br['image']['content']['sha256']);need(br['image']['content']==q['image_content'],'fixed current image bytes')
 need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['all64_machine_frames_decoded']is True and machine['native']['sha256']==image[1]and machine['imported_call_occurrences']==q['imported_call_occurrences'],'actual same-image complete MACHINE64')
 need(pin(manifest_raw)['sha256']==CLIENT_MANIFEST_SHA and len(cm)==16,'unchanged integrated client16');need(set(cm)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'exact client population');client_before=[]
 for name,w in cm.items():
  p=client/'heptatorch'/name;b=p.read_bytes();need(pin(b)==w,'complete unchanged client member');client_before.append(item(p))
 a.output.mkdir(parents=True,exist_ok=False);controls=a.output/'controls';controls.mkdir();old_worker=OLD/'prepared-v1/CHECK_REPEAT_SUM24.v2.py';before=old_worker.read_text();need((len(before.encode()),pin(before.encode())['sha256'])==OLD_WORKER,'whole original failed-baseline worker')
 old_start="   P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');C.need(P.children()==[],'isolated native worker');"
 start_at=before.index(old_start);end_at=before.index("   for r in br['checked_inputs']:\n",start_at);old_admission=before[start_at:end_at]
 new_admission="""   P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');C.need(P.children()==[],'isolated native worker');br=json.loads(Path(q['image_binding']['path']).read_bytes());C.need(br['schema']==BINDING_SCHEMA and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'complete exact new source/native binding')
   C.need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'exact new65 source and image without inherited application')
   C.need(br['source_counts']==SOURCE_COUNTS and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE and len(br['checked_inputs'])==BINDING_INPUT_COUNT and len({r['path']for r in br['checked_inputs']})==BINDING_INPUT_COUNT,'complete frozen current source/profile and physical population')
   report['build_and_machine_scope']='The frozen new native65 and same-image MACHINE64 are diagnostic prerequisites; this application executes both finite cohorts under distinct identities.'
"""
 old_image="IMAGE=(16384000, 'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4')"
 old_source="SOURCE=(16237479, '240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')"
 new_source='SOURCE='+repr(SOURCE)+'\nPROFILE='+repr(PROFILE)+'\nSOURCE_COUNTS='+repr(COUNTS)+'\nBINDING_SCHEMA='+repr(q['binding_schema'])+'\nBINDING_INPUT_COUNT='+repr(q['binding_input_count'])
 edits=[(old_image,'IMAGE='+repr(image)),(old_source,new_source),("schema='heptatorch.D7.repeat-dimension-sum.actual-cohort.v1'","schema='heptatorch.ccbe2dd1.repeat-dimension-sum.actual-cohort.v1'"),(old_admission,new_admission),("machine['imported_call_occurrences']==27476","machine['imported_call_occurrences']=="+repr(q['imported_call_occurrences']))]
 after=before
 for old,new in edits:need(after.count(old)==1,'unique full source edit');after=after.replace(old,new)
 reverse=after
 for old,new in reversed(edits):need(reverse.count(new)==1,'unique full inverse edit');reverse=reverse.replace(new,old)
 need(reverse==before,'complete original worker inverse');of=functions(before);nf=functions(after);need(of.keys()==nf.keys()and all(of[n]==nf[n]for n in of if n!='main'),'all original non-main functions byte equal');compile(after,'CHECK_REPEAT_SUM24.v3.py','exec');worker=controls/'CHECK_REPEAT_SUM24.v3.py';put(worker,after.encode())
 unchanged=[]
 for name in ['SUM_COMMON.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py','RUN_REPEAT_SUM24_ONCE.v1.py','PLAN24.json']:
  p=OLD/'prepared-v1'/name;b=p.read_bytes();put(controls/name,b);unchanged.append(dict(before=item(p),after=item(controls/name)))
 plan=controls/'PLAN24.json';pj=json.loads(plan.read_bytes());need(pin(plan.read_bytes())['sha256']=='63ab9c82e06e09ed3afa5be6accd36c95b02f0a8245cefa976c5582e497db84b'and pj['limits']==LIMITS,'fixed complete original24 plan');used=[item(controls/n)for n in ['SUM_COMMON.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py','RUN_REPEAT_SUM24_ONCE.v1.py','PLAN24.json']]+[q['binding'],q['machine'],q['client_manifest']];requests=[]
 for cohort in ['rank3','rank4']:
  reference=OLD/('reference-'+cohort+'-v1')/'REPORT.json';rb=reference.read_bytes();need((len(rb),hashlib.sha256(rb).hexdigest())==REFERENCES[cohort],'frozen successful original reference');ref=json.loads(rb);need(ref['status']=='PASS_COMPLETE_FIXED_TORCH_SUM_COHORT'and ref['completed_cases']==ref['passed_cases']==12 and ref['completed_stages']==36,'original complete reference scope')
  persistent=Path(q['persistent_root'])/('native-'+cohort+'-candidate-v1');persistent.mkdir(parents=True,exist_ok=False);result=a.output/('native-'+cohort+'-candidate-v1')/'result';need(not result.exists(),'new result identity')
  req=dict(schema='heptatorch.D7.repeat-dimension-sum.once-request.v1',kind='candidate-native',purpose='first actual frozen ccbe2dd1 candidate for the unchanged lawful rank3/4 cases',cohort_name=cohort,cohort=dict(cases=12,stages=36),limits=LIMITS,no_old_identity_replayed=True,ordinary_public_API_only=True,plan=item(plan),worker=item(worker),control_inputs=used+[item(reference)],image_binding=q['binding'],machine=q['machine'],client=str(client),client_manifest=q['client_manifest'],reference=item(reference),output=str(result),persistent_report=str(persistent/'REPORT.json'),worker_report_path=str(result/'REPORT.json'),expected_worker_status='PASS_COMPLETE_NATIVE_SUM_COHORT')
  rp=a.output/('REQUEST.'+cohort+'.json');put(rp,enc(req));requests.append(dict(request=item(rp),process=str(persistent/'process'),persistent_report=str(persistent/'REPORT.json'),original_reference=item(reference)))
 relation=dict(schema='heptatorch.repeat-sum.new-ccbe-application-complete-control-relation.v1',before=item(old_worker),after=item(worker),before_text=before,after_text=after,edits=[dict(before=x,after=y)for x,y in edits],whole_inverse_equal=True,unchanged_function_texts={n:of[n]for n in of if n!='main'},unchanged_controls=unchanged,original_limits=LIMITS,reference_not_rerun=True,original_plan_unchanged=True,old_FAILED_executions_unchanged=True)
 put(a.output/'COMPLETE_CONTROL_RELATION.json',enc(relation));need(old_worker.read_text()==before and Path(q['binding']['path']).read_bytes()==binding_raw and Path(q['machine']['path']).read_bytes()==machine_raw and Path(q['client_manifest']['path']).read_bytes()==manifest_raw,'full role inputs after equal');need(all(item(Path(r['path']))==r for r in client_before),'all16 client files after equal');need(a.config.read_bytes()==raw,'configuration after equal')
 elapsed=time.monotonic()-start;used_cpu=time.process_time()-cpu;need(used_cpu<=10 and elapsed<=15,'original source preparation resources');report=dict(status='PASS_COMPLETE_NEW_CCBE_NATIVE_APPLICATION_CONTROLS_ONLY',configuration=item(a.config),worker=item(worker),full_relation=item(a.output/'COMPLETE_CONTROL_RELATION.json'),new_requests=requests,client16=client_before,all_original_observation_functions_byte_equal=True,source_HIA_modified=False,Torch_executed=False,native_executed=False,source_VM_executed=False,CPU_seconds=used_cpu,wall_seconds=elapsed);put(a.output/'REQUEST_INDEX.json',enc(requests));put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report[k]for k in ['status','CPU_seconds','wall_seconds','worker','new_requests']},sort_keys=True),flush=True);signal.setitimer(signal.ITIMER_REAL,0)
if __name__=='__main__':main()
