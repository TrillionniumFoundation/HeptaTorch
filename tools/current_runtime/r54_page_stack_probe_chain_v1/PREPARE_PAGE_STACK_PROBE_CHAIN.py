"""Derive the independent full112/full208 probe route for the actual new linker.

No remote execution occurs here.  The seven roles retain the previously frozen
workers, plans, integer-word comparison and physical-read helpers.  Only the
current cold endpoint uses the explicit page-stack toolchain relation.
"""
import ast
import hashlib
import json
from pathlib import Path
import runpy

W=Path(__file__).resolve().parent
B=Path('/tmp/heptatorch-copy-phase64-probe-chain-prepared-v1')
N=Path('/tmp/heptatorch-page-stack-probe-chain-prepared-v1')
T=Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1')

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,message):
 if not ok:raise AssertionError(message)
def change(raw,old,new,label,steps):
 if isinstance(old,str):old=old.encode()
 if isinstance(new,str):new=new.encode()
 need(raw.count(old)==1,'one exact complete edit: '+label)
 at=raw.index(old);after=raw[:at]+new+raw[at+len(old):]
 steps.append(dict(label=label,offset=at,before=pin(raw),after=pin(after),removed=old.decode(),inserted=new.decode()))
 return after
def inverse(before,after,label,steps=None):
 if steps is None:steps=[dict(label=label,offset=0,before=pin(before),after=pin(after),removed=before.decode(),inserted=after.decode())]
 work=before
 for e in steps:
  at,a,b=e['offset'],e['removed'].encode(),e['inserted'].encode()
  need(pin(work)==e['before']and work[at:at+len(a)]==a,'complete forward step')
  work=work[:at]+b+work[at+len(a):];need(pin(work)==e['after'],'complete forward pin')
 need(work==after,'whole current result')
 for e in reversed(steps):
  at,a,b=e['offset'],e['removed'].encode(),e['inserted'].encode()
  need(pin(work)==e['after']and work[at:at+len(b)]==b,'complete reverse step')
  work=work[:at]+a+work[at+len(b):];need(pin(work)==e['before'],'complete reverse pin')
 need(work==before,'whole original recovered')
 return dict(schema='r54.page-stack.probe-whole-inverse.v1',label=label,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),steps=steps)
def write(path,raw):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as stream:stream.write(raw)
 need(path.read_bytes()==raw,'whole local readback: '+str(path))

need(not N.exists(),'fresh independent local preparation output')
body_before=(W/'COPY_PHASE64_PROBE_RUNNER_BODY.py').read_bytes();body=body_before;body_steps=[]
body=change(body," build=module(payload/'helpers/current_build.py','probe_complete_original_build_adapter')",
 " helper='helpers/page_stack_current_build.py'if endpoint=='current'else'helpers/current_build.py'\n build=module(payload/helper,'probe_complete_original_build_adapter')",
 'explicit current toolchain adapter, original legacy adapter retained',body_steps)
body=change(body,"  native_executed=False,probe_qualification=None)",
 "  complete_executed_toolchain_relation=result.get('complete_executed_toolchain_relation'),\n  native_executed=False,probe_qualification=None)",
 'retain the whole current four-tool and full generic-build relationship',body_steps)
ast.parse(body);compile(body,'PAGE_STACK_PROBE_RUNNER_BODY.py','exec')
write(W/'PAGE_STACK_PROBE_RUNNER_BODY.py',body)

before=(W/'PREPARE_COPY_PHASE64_PROBE_CHAIN.py').read_bytes();source=before;steps=[]
edits=[
 ("O=Path('/tmp/heptatorch-copy-phase64-probe-chain-prepared-v1')","O=Path('/tmp/heptatorch-page-stack-probe-chain-prepared-v1')",'fresh local output'),
 ("C=H+'/r54-smallint-copy-phase64-probe-controls-v1'","C=H+'/r54-page-stack-probe-controls-v1'",'fresh H controls identity'),
 ("current_expected=Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v2/EXPECTED_SOURCE.json').read_bytes()","current_expected=Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1/EXPECTED_SOURCE.json').read_bytes()",'whole actual current cold expected endpoint'),
 ("current_cold=json.loads(Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v2/NATIVE_REQUEST.ready.json').read_bytes())['cold']","current_cold=json.loads(Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1/NATIVE_REQUEST.ready.json').read_bytes())['cold']",'actual da4398 native and supervised65 only'),
 ("asset('helpers/current_build.py',(W/'native-original/current_build.original.py').read_bytes())", "asset('helpers/current_build.py',(W/'native-original/current_build.original.py').read_bytes())\nasset('helpers/page_stack_current_build.py',Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1/current_build.py').read_bytes())\nasset('endpoints/current/PAGE_STACK_BUILD_BINDING.py',Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1/PAGE_STACK_BUILD_BINDING.py').read_bytes())",'complete current helpers added; entire legacy helper stays unchanged'),
 ("output=H+'/r54-copy-phase64-'+key+'-v1'","output=H+'/r54-page-stack-'+key+'-v1'",'fresh reference output identities'),
 ("endpoint=endpoint,client='source',reference_role=family+'-torch',output=H+'/r54-copy-phase64-'+key+'-v1')", "endpoint=endpoint,client='source',reference_role=family+'-torch',output=H+'/r54-page-stack-'+key+'-v1')",'fresh native output identities'),
 ("output=H+'/r54-copy-phase64-copy112-matching-v1'","output=H+'/r54-page-stack-copy112-matching-v1'",'fresh separately merged client output'),
 ("machine_raw=(W/'machine-actual-v1/REPORT.json').read_bytes()","machine_raw=(W/'page-stack-machine-actual-v1/REPORT.json').read_bytes()",'genuine new machine full report'),
 ("machine=row(H+'/r54-smallint-copy-phase64-machine-readback-actual-v1/REPORT.json',machine_raw)","machine=row(H+'/r54-page-stack-machine-readback-actual-v1/REPORT.json',machine_raw)",'exact actual current machine path'),
 ("(W/'COPY_PHASE64_PROBE_RUNNER_BODY.py').read_bytes()","(W/'PAGE_STACK_PROBE_RUNNER_BODY.py').read_bytes()",'complete explicitly derived runner body'),
 ("put('PROBE_RUNNER_BODY.py',(W/'COPY_PHASE64_PROBE_RUNNER_BODY.py').read_bytes())","put('PROBE_RUNNER_BODY.py',(W/'PAGE_STACK_PROBE_RUNNER_BODY.py').read_bytes())",'full current body evidence'),
 ("idempotency_key='r54-copy-phase64-probe-'+key+'-1'","idempotency_key='r54-page-stack-probe-'+key+'-1'",'unique fresh actual role keys'),
 ("matching+copy client on the same a124 image; current and legacy fixed208.","matching+copy client on the same actual da4398 image; current and legacy fixed208.",'truthful new image scope'),
 ("Current machine/stack evidence is explicitly bound.","Current machine/stack evidence is explicitly bound. The full current page-stack\ntoolchain helper verifies the original53 four-tool build files, both complete\nimages and the four startup immediates, then derives only the two physical path\nclassifiers in the full original generic build function. All other build globals\nand predicates remain exact; the legacy endpoint still uses its original helper.",'complete explicit tool provenance statement'),
 ("idempotency_key='r54-copy-phase64-probe-controls-install-1'","idempotency_key='r54-page-stack-probe-controls-install-1'",'unique fresh materialization key')]
# Two earlier expressions deliberately occur twice; replace the first occurrence
# with the full enclosing statement to keep every recorded edit unambiguous.
edits[5]=("reference_role=None,output=H+'/r54-copy-phase64-'+key+'-v1')","reference_role=None,output=H+'/r54-page-stack-'+key+'-v1')",edits[5][2])
edits[10]=("new_main=(\"K=json.loads(\"+repr(enc(K).decode())+\")\\n\").encode()+(W/'COPY_PHASE64_PROBE_RUNNER_BODY.py').read_bytes()", "new_main=(\"K=json.loads(\"+repr(enc(K).decode())+\")\\n\").encode()+(W/'PAGE_STACK_PROBE_RUNNER_BODY.py').read_bytes()",edits[10][2])
for old,new,label in edits:source=change(source,old,new,label,steps)
ast.parse(source);compile(source,'PREPARE_PAGE_STACK_PROBES_FROZEN.py','exec')
write(W/'PREPARE_PAGE_STACK_PROBES_FROZEN.py',source)
runpy.run_path(str(W/'PREPARE_PAGE_STACK_PROBES_FROZEN.py'),run_name='__main__')

for name,raw in {
 'PROBE_RUNNER_BODY_WHOLE_INVERSE.json':enc(inverse(body_before,body,'two explicit current toolchain dispatch edits',body_steps)),
 'PREPARER_WHOLE_INVERSE.json':enc(inverse(before,source,'complete prior preparation logic and all resource budgets',steps)),
 'PREVIOUS_PREPARER.py':before,
 'PREVIOUS_RUNNER_BODY.py':body_before,
 'PREVIOUS_RUNNER.py':(B/'payload/RUN_PROBE.py').read_bytes(),
 'PREVIOUS_INSTALLER.py':(B/'INSTALL_PROBES.py').read_bytes(),
 'PREVIOUS_FIXED_BINDINGS.json':(B/'FIXED_BINDINGS.json').read_bytes(),
 'PREVIOUS_INSTALL_REQUEST.json':(B/'INSTALL_REQUEST.json').read_bytes(),
 'PREVIOUS_INSTALL_LAUNCH.json':(B/'INSTALL_LAUNCH.json').read_bytes(),
 'CURRENT_BUILD_WHOLE_INVERSE.json':(T/'CURRENT_BUILD_WHOLE_INVERSE.json').read_bytes(),
 'COMPLETE_BUILD_DERIVATION.json':(T/'COMPLETE_BUILD_DERIVATION.json').read_bytes(),
 'LOCAL_MAPPING_CHECKS.json':(T/'LOCAL_MAPPING_CHECKS.json').read_bytes(),
 'ORIGINAL_GENERIC_VERIFY.py':(T/'ORIGINAL_GENERIC_VERIFY.py').read_bytes(),
 'ORIGINAL_GENERIC_FROZEN.json':(T/'ORIGINAL_GENERIC_FROZEN.json').read_bytes(),
 'ACTUAL_MACHINE_REPORT.json':(W/'page-stack-machine-actual-v1/REPORT.json').read_bytes(),
 'ACTUAL_SUPERVISED65_REPORT.json':(W/'page-stack-supervised65-actual-v1/REPORT.json').read_bytes(),
 'PREPARE_PAGE_STACK_PROBE_CHAIN.py':Path(__file__).read_bytes(),
}.items():write(N/name,raw)
for title,old,new in(
 ('RUNNER',(B/'payload/RUN_PROBE.py'),N/'payload/RUN_PROBE.py'),
 ('INSTALLER',B/'INSTALL_PROBES.py',N/'INSTALL_PROBES.py'),
 ('FIXED_BINDINGS',B/'FIXED_BINDINGS.json',N/'FIXED_BINDINGS.json'),
 ('INSTALL_REQUEST',B/'INSTALL_REQUEST.json',N/'INSTALL_REQUEST.json'),
 ('INSTALL_LAUNCH',B/'INSTALL_LAUNCH.json',N/'INSTALL_LAUNCH.json')):
 write(N/(title+'_PREVIOUS_WHOLE_INVERSE.json'),enc(inverse(old.read_bytes(),new.read_bytes(),'whole previously prepared '+title+' retained'))) 
print(json.dumps(dict(output=str(N),new_controls='r54-page-stack-probe-controls-v1',new_runner=pin((N/'payload/RUN_PROBE.py').read_bytes()),H_execution=None,numerical_qualification=None),sort_keys=True))
