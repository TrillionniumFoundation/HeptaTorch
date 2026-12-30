"""Run only local source/transport/control fixtures for the new probe route."""
import ast,hashlib,json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent
B=Path('/tmp/heptatorch-copy-phase64-probe-chain-prepared-v1')
N=Path('/tmp/heptatorch-page-stack-probe-chain-prepared-v1')
T=Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,message):
 if not ok:raise AssertionError(message)
def functions(raw):
 lines=raw.decode().splitlines(keepends=True)
 return{n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def replay(inv):
 before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode();value=before
 need(pin(before)=={k:inv['before'][k]for k in('bytes','sha256')}and pin(after)=={k:inv['after'][k]for k in('bytes','sha256')},'whole inverse endpoints')
 for e in inv['steps']:
  i,a,b=e['offset'],e['removed'].encode(),e['inserted'].encode();need(pin(value)==e['before']and value[i:i+len(a)]==a,'exact forward')
  value=value[:i]+b+value[i+len(a):];need(pin(value)==e['after'],'forward pin')
 need(value==after,'whole after')
 for e in reversed(inv['steps']):
  i,a,b=e['offset'],e['removed'].encode(),e['inserted'].encode();need(pin(value)==e['after']and value[i:i+len(b)]==b,'exact reverse')
  value=value[:i]+a+value[i+len(b):];need(pin(value)==e['before'],'reverse pin')
 need(value==before,'whole original restored')
 return dict(before=pin(before),after=pin(after),steps=len(inv['steps']))
def save(path,raw):
 with path.open('xb')as f:f.write(raw)
 need(path.read_bytes()==raw,'full local write')

old=(W/'CHECK_COPY_PHASE64_PROBE_CHAIN.py').read_bytes();current=old;steps=[]
for a,b,label in(
 ("O=Path('/tmp/heptatorch-copy-phase64-probe-chain-prepared-v1')","O=Path('/tmp/heptatorch-page-stack-probe-chain-prepared-v1')",'new complete preparation path'),
 ("T=Path('/tmp/heptatorch-copy-phase64-probe-chain-local-check-v1')","T=Path('/tmp/heptatorch-page-stack-probe-chain-local-check-v1')",'fresh local fixture output'),
 ('assert len(files)==54 and len(manifest[\'files\'])==37','assert len(files)==56 and len(manifest[\'files\'])==39','two complete new current toolchain source files')):
 a=a.encode();b=b.encode();need(current.count(a)==1,label);i=current.index(a);after=current[:i]+b+current[i+len(a):]
 steps.append(dict(label=label,offset=i,before=pin(current),after=pin(after),removed=a.decode(),inserted=b.decode()));current=after
inv=dict(schema='r54.page-stack.probe-local-check-whole-inverse.v1',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(current),whole_utf8=current.decode()),steps=steps)
replay(inv);save(W/'CHECK_PAGE_STACK_PROBE_CHAIN_FROZEN.py',current)
runpy.run_path(str(W/'CHECK_PAGE_STACK_PROBE_CHAIN_FROZEN.py'),run_name='__main__')
save(N/'CHECK_PAGE_STACK_PROBE_CHAIN_FROZEN.py',current);save(N/'LOCAL_CHECK_WHOLE_INVERSE.json',enc(inv))

local=json.loads((N/'LOCAL_CONTROL_CHECK.json').read_bytes())
need(len(local['pure_payload_negatives'])==23 and len(local['synthetic_comparator_controls'])==17,'all prior local controls retained')
new_bind=json.loads((N/'FIXED_BINDINGS.json').read_bytes());old_bind=json.loads((B/'FIXED_BINDINGS.json').read_bytes())
need(new_bind['endpoints']['legacy']==old_bind['endpoints']['legacy'],'legacy image and full cold endpoint unchanged')
need(new_bind['python']==old_bind['python']and new_bind['wheel']==old_bind['wheel']and new_bind['pip_install']==old_bind['pip_install'],'same exact genuine reference environment')
need(new_bind['matching_client14']==old_bind['matching_client14']and new_bind['populations']==old_bind['populations'],'both complete clients and complete populations retained')
rq=json.loads((T/'NATIVE_REQUEST.ready.json').read_bytes())
need(new_bind['endpoints']['current']['cold']==rq['cold'],'full exact new cold endpoint')
machine=json.loads((N/'ACTUAL_MACHINE_REPORT.json').read_bytes());mr=new_bind['endpoints']['current']['machine']
need(pin((N/'ACTUAL_MACHINE_REPORT.json').read_bytes())=={k:mr[k]for k in('bytes','sha256')},'actual complete machine report pin')
need(machine['native']==rq['cold']['native']and machine['original65']==rq['cold']['build_report']and machine['units_decoded']==64,'same source/new image/complete machine')
need(machine['source_index']==new_bind['endpoints']['current']['source_index'],'unchanged complete current110')
fixed=(N/'payload/FIXED208_WORKER.py').read_bytes();oldfixed=(B/'payload/FIXED208_WORKER.py').read_bytes()
need(fixed==oldfixed,'entire current208 worker unchanged')
unchanged=[]
for name in('COPY112_WORKER.py','COPY112_COMPARE.py','FIXED208_COMPARE.py','FIXED208_WORKER.original.py','helpers/owner_observer.py','helpers/owner_client.py','helpers/current_build.py','installation.py','environment/BIND_GENUINE_REFERENCE_ENVIRONMENT.py','environment/BINDING_REQUEST.ready.json'):
 a=(N/'payload'/name).read_bytes();need(a==(B/'payload'/name).read_bytes(),'entire unchanged probe source: '+name);unchanged.append(dict(name=name,**pin(a)))
need((N/'payload/helpers/page_stack_current_build.py').read_bytes()==(T/'current_build.py').read_bytes(),'full reviewed current cold adapter reused')
need((N/'payload/endpoints/current/PAGE_STACK_BUILD_BINDING.py').read_bytes()==(T/'PAGE_STACK_BUILD_BINDING.py').read_bytes(),'full reviewed current authority helper reused')
need((N/'payload/endpoints/current/EXPECTED_SOURCE.json').read_bytes()==(T/'EXPECTED_SOURCE.json').read_bytes(),'full current cold/70-source/110 physical binding reused')
nb=functions((N/'payload/RUN_PROBE.py').read_bytes());ob=functions((B/'payload/RUN_PROBE.py').read_bytes())
need(set(nb)==set(ob),'no original probe function omitted or added')
bodychanges=[name for name in nb if nb[name]!=ob[name]]
need(bodychanges==['validate_endpoint'],'only explicit current endpoint helper dispatch and report relation changed')
for family,count in(('COPY112',112),('FIXED208',208)):
 before=json.loads((B/'payload'/(family+'_PLAN.json')).read_bytes());after=json.loads((N/'payload'/(family+'_PLAN.json')).read_bytes())
 before['owner_path']=after['owner_path'];need(before==after and len(after['cases'])==count,'whole original case plan and every field: '+family)
inverses={}
for p in sorted(N.rglob('*WHOLE_INVERSE.json')):inverses[p.relative_to(N).as_posix()]=replay(json.loads(p.read_bytes()))
need(len(inverses)>=14,'all exact original and immediate full inverse records')
report=dict(schema='r54.page-stack.probe-local-review.v1',status='PASS_LOCAL_PROBE_PREPARATION_ONLY',complete_file_count=len([p for p in N.rglob('*')if p.is_file()]),
 prior_payload_controls=pin((N/'LOCAL_CONTROL_CHECK.json').read_bytes()),original_23_rejections_retained=True,original_17_comparator_fixtures_retained=True,
 complete_unchanged_sources=unchanged,changed_runner_functions=bodychanges,complete_current_cold=rq['cold'],full_machine_report=mr,
 full_generic_verifier_preserved=pin((N/'ORIGINAL_GENERIC_VERIFY.py').read_bytes()),full_original_frozen_preserved=pin((N/'ORIGINAL_GENERIC_FROZEN.json').read_bytes()),
 original208_complete_worker_unchanged=True,all112_and208_case_fields_unchanged=True,current_physical_toolchain_helper_exact=True,
 original_worker330_comparator30_session10_unchanged=True,new_outer420_memory4GiB_nice19=True,original_materializer15_30_35_256MiB=True,
 whole_inverses=inverses,real_environment_invocation=None,real_native_invocation=None,numerical_qualification=None)
save(N/'PAGE_STACK_PROBE_LOCAL_REVIEW.json',enc(report));save(N/'CHECK_PAGE_STACK_PROBE_CHAIN.py',Path(__file__).read_bytes())
print(json.dumps(dict(report=pin(enc(report)),whole_inverses=len(inverses),installed_files=56,payload_files=39,real_native=None),sort_keys=True))
