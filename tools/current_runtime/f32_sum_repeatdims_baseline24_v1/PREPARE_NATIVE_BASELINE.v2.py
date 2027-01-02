#!/usr/bin/env python3
"""New physical D7 baseline binding; the original observations stay byte-equal."""
import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
ROOT=Path(__file__).resolve().parent
C=ROOT/'prepared-v1'
BINDING=B/'root-integrated-runtime-v7/recovery-v1/RECOVERED_NATIVE_IMAGE_BINDING.json'
OUT=Path('/tmp/heptatorch-precision-f32-repeatdims-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def item(p):return dict(path=str(p),content=pin(p.read_bytes()))
def functions(text):
 ls=text.splitlines(keepends=True);return{n.name:''.join(ls[n.lineno-1:n.end_lineno])for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.signal(signal.SIGALRM,lambda *unused:(_ for _ in()).throw(TimeoutError('original15 source preparation bound')));signal.setitimer(signal.ITIMER_REAL,15);start=time.monotonic();cpu=time.process_time()
 br_raw=BINDING.read_bytes();assert pin(br_raw)==dict(bytes=278928,sha256='054ab713de9615bc7b31e8bc091b8ac9938d289e699901aaa9dc6904ea386a06',git_blob_sha='6246230200e0c38fddcb58e386459ffcb35b0e90');br=json.loads(br_raw)
 assert br['status']=='PASS_COMPLETE_NEW_SOURCE_RELEASE_AND_ORIGINAL_NATIVE_ARCHIVE_READBACK'and br['source_units']==64 and len(br['checked_inputs'])==348 and len(br['whole64_objects'])==64
 src=C/'CHECK_REPEAT_SUM24.v1.py';before=src.read_text();assert pin(before.encode())==dict(bytes=15094,sha256='4b8cdb86f8e75b5b93cf86788a9dd8c303af41686a1531640ef79e88333aa189',git_blob_sha='2a501f70f786b67764609474e360b8dfc9b00fa5')
 edits=[
  ("C.need(br['schema']=='heptatorch.integrated240d4341.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'complete exact D5 original limits/source/native binding')", "C.need(br['schema']=='heptatorch.integrated240d4341.restored-native-image-binding.v1'and br['status']=='PASS_COMPLETE_NEW_SOURCE_RELEASE_AND_ORIGINAL_NATIVE_ARCHIVE_READBACK'and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'complete exact restored D7 limits/source/native binding')"),
  ("br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'fresh D5 physical build identity'", "br['historical_native_build']['completed_native_processes']==65 and br['historical_native_build']['objects_reused']is False and br['native_application_execution_inherited']is False,'fixed historical build bytes with explicit new physical identity'"),
  ("   for r in br['checked_inputs']:\n", "   C.need(br['completed_native_processes_this_recovery']==0 and br['machine_execution_this_recovery']is False and br['original_physical_identity_inherited']is False and br['source_and_native_bytes_from_published_deliveries']is True,'recovery never represented as a repeated build or inherited physical identity')\n   C.need(br['installed_source_members']==113 and br['installed_client_members']==16 and br['restored_original_native_members']==204 and len(br['whole64_objects'])==64 and len(br['checked_inputs'])==348 and len({r['path']for r in br['checked_inputs']})==348,'complete recovered source/client/native populations')\n   C.need(br['source_counts']==dict(functions=4671,blocks=45335,instructions=215204,units_planned=64)and q['machine']['path']==br['historical_machine_report']['path']and q['client']==str(Path(br['client_root']).parent)and q['client_manifest']['path']==br['client_manifest']['path'],'exact whole-source and current-client roles')\n   report['build_and_machine_scope']='Original executions remain historical; every restored current input is re-read before and after this new application.'\n   for r in br['checked_inputs']:\n"),
 ]
 after=before
 for a,b in edits:assert after.count(a)==1;after=after.replace(a,b)
 inverse=after
 for a,b in reversed(edits):assert inverse.count(b)==1;inverse=inverse.replace(b,a)
 assert inverse==before;old=functions(before);new=functions(after);assert old.keys()==new.keys()and all(old[k]==new[k]for k in old if k!='main');compile(after,'CHECK_REPEAT_SUM24.v2.py','exec')
 wp=C/'CHECK_REPEAT_SUM24.v2.py';put(wp,after.encode());put(ROOT/'COMPLETE_RESTORED_BINDING_CONTROL_RELATION.json',enc(dict(schema='heptatorch.repeat-sum.restored-D7-admission-derivation.v2',before=pin(before.encode()),after=pin(after.encode()),before_text=before,after_text=after,edits=[dict(before=a,after=b)for a,b in edits],whole_inverse_equal=True,unchanged_functions=[k for k in old if k!='main'],original_native65_and_MACHINE_execution_not_repeated=True,reference_worker_v1_not_modified=True,binding=item(BINDING))))
 plan=item(C/'PLAN24.json');pj=json.loads((C/'PLAN24.json').read_bytes());machine=Path(br['historical_machine_report']['path']);cm=Path(br['client_manifest']['path']);client=Path(br['client_root']).parent;assert pin(cm.read_bytes())['sha256']=='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d'
 controls=[item(C/n)for n in ['SUM_COMMON.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py','RUN_REPEAT_SUM24_ONCE.v1.py','PLAN24.json']]+[item(BINDING),item(machine),item(cm)];rows=[]
 for name,reference_sha in [('rank3','8ccb1f052affd9e385d17257b0d05a73d4fc8bb2d4d14cc1b01822862a801eae'),('rank4','21cc72ea7b4bb1e1931929e60d6cf911bb6a6f0dcb8b1f30958a79b232e223bd')]:
  reference=ROOT/('reference-'+name+'-v1')/'REPORT.json';rb=reference.read_bytes();assert pin(rb)['sha256']==reference_sha;ref=json.loads(rb);assert ref['status']=='PASS_COMPLETE_FIXED_TORCH_SUM_COHORT'and ref['completed_cases']==ref['passed_cases']==12 and ref['completed_stages']==36
  persistent=ROOT/('native-'+name+'-baseline-v1');persistent.mkdir(exist_ok=False);result=OUT/('native-'+name+'-baseline-v1')/'result';assert not result.exists()
  q=dict(schema='heptatorch.D7.repeat-dimension-sum.once-request.v1',kind='candidate-native',purpose='first actual unchanged-D7 baseline for the newly predeclared rank3/4 cases',cohort_name=name,cohort=dict(cases=12,stages=36),limits=pj['limits'],no_old_identity_replayed=True,ordinary_public_API_only=True,plan=plan,worker=item(wp),control_inputs=controls+[item(reference)],image_binding=item(BINDING),machine=item(machine),client=str(client),client_manifest=item(cm),reference=item(reference),output=str(result),persistent_report=str(persistent/'REPORT.json'),worker_report_path=str(result/'REPORT.json'),expected_worker_status='PASS_COMPLETE_NATIVE_SUM_COHORT')
  dst=ROOT/('native-'+name+'-baseline-v1.REQUEST.json');put(dst,enc(q));rows.append(dict(request=item(dst),process=str(persistent/'process')))
 assert src.read_text()==before and BINDING.read_bytes()==br_raw;used=time.process_time()-cpu;wall=time.monotonic()-start;assert used<=10 and wall<=15;put(ROOT/'NATIVE_REQUEST_INDEX.v2.json',enc(rows));report=dict(status='PASS_COMPLETE_NEW_PHYSICAL_D7_BASELINE_CONTROLS',binding=item(BINDING),source_HIA_unchanged=True,client16_content_unchanged=True,run_case_bit_comparison_wire_cleanup_byte_equal=True,whole_source_inverse=True,new_requests=rows,native_executed=False,Torch_executed=False,CPU_seconds=used,wall_seconds=wall);put(ROOT/'NATIVE_PREPARATION_REPORT.v2.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);signal.setitimer(signal.ITIMER_REAL,0)
if __name__=='__main__':main()
