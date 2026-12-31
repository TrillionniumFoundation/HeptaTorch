#!/usr/bin/env python3
"""Pure complete-byte and real-main dispatch verification; never runs a native tool."""
import ast,contextlib,copy,difflib,hashlib,importlib.util,io,json,symtable,types,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
R=P/'repo'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def full(raw):return dict(**pin(raw),whole_utf8=raw.decode())
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def funcs(raw):
    ls=raw.decode().splitlines(keepends=True)
    return {n.name:''.join(ls[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def testfuncs(raw):
    ls=raw.decode().splitlines(keepends=True)
    return {n.name:''.join(ls[n.lineno-1:n.end_lineno]).encode()for n in ast.walk(ast.parse(raw))if isinstance(n,ast.FunctionDef)and n.name.startswith('test_')}
def complete(before,after,relation):
    for key,raw in [('before',before),('after',after)]:
        need(relation[key]['whole_utf8'].encode()==raw,key+' complete bytes')
        need({k:relation[key][k]for k in('bytes','sha256')}==pin(raw),key+' complete identity')
    value=before
    for e in relation['edits']:
        at=e['offset'];a=e['before_utf8'].encode();b=e['after_utf8'].encode()
        need(type(at)is int and 0<=at<=len(value)and value[at:at+len(a)]==a,'forward exact span')
        if 'complete_before'in e:need(pin(value)==e['complete_before'],'intermediate before identity')
        value=value[:at]+b+value[at+len(a):]
        if 'complete_after'in e:need(pin(value)==e['complete_after'],'intermediate after identity')
    need(value==after,'complete forward')
    for e in reversed(relation['edits']):
        at=e['offset'];a=e['before_utf8'].encode();b=e['after_utf8'].encode()
        need(value[at:at+len(b)]==b,'reverse exact span');value=value[:at]+a+value[at+len(b):]
    need(value==before,'complete reverse')
def original(p):
    a=p['before']['whole_utf8'].encode();b=p['after']['whole_utf8'].encode();v=a
    for e in p['steps']:
        old=e['removed'].encode();new=e['inserted'].encode();at=e['offset']
        need(pin(v)==e['before']and v.count(old)==1 and v.index(old)==at,'original step before')
        v=v[:at]+new+v[at+len(old):];need(pin(v)==e['after'],'original step after')
    need(v==b,'original complete forward')
    for e in reversed(p['steps']):
        old=e['removed'].encode();new=e['inserted'].encode();at=e['offset'];need(v[at:at+len(new)]==new,'original reverse span');v=v[:at]+old+v[at+len(new):];need(pin(v)==e['before'],'original reverse identity')
    need(v==a,'original complete reverse');return b
before=(P/'inputs/current110_ci.py').read_bytes();after=(P/'prepared/current110_ci.py').read_bytes()
relation=json.loads((P/'prepared/CHILD_SHADOW_WHOLE_INVERSE.json').read_bytes())
need(pin(before)=={'bytes':66097,'sha256':'ff5cc4426972d9c9ff9fb01280dfc25750ad4dbcab7c9beccdcc0eef10936796'},'fixed original driver')
need(pin(after)=={'bytes':66111,'sha256':'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'},'fixed new driver')
need(len(relation['edits'])==2,'only two renamed token spans');complete(before,after,relation)
f0,f1=funcs(before),funcs(after);need(set(f0)==set(f1),'no added or removed functions')
unchanged=[]
for name in f0:
    if name!='main':need(f0[name]==f1[name],'unchanged helper '+name);unchanged.append(name)
newtree=ast.parse(f1['main']);oldtree=ast.parse(f0['main'])
class UndoName(ast.NodeTransformer):
    def visit_Name(self,node):
        if node.id=='native_child':node.id='child'
        return node
need(ast.dump(UndoName().visit(newtree),include_attributes=False)==ast.dump(oldtree,include_attributes=False),'main AST differs only by the two local name uses')
def scope(raw):return next(t for t in symtable.symtable(raw.decode(),'current110_ci.py','exec').get_children()if t.get_name()=='main')
need(scope(before).lookup('child').is_local(),'old shadow actually local')
need(scope(after).lookup('child').is_global()and not scope(after).lookup('child').is_local(),'new global dispatch')
outer_raw=(R/'tests/current110_original3043/OUTER_WHOLE_INVERSE.json').read_bytes();need(pin(outer_raw)=={'bytes':174830,'sha256':'a1ac66caf436c84ff6359fc76ec1a0950329b3b7279fe6265079fc593468eeaa'},'unmodified original3043 7/1 relation')
outer=json.loads(outer_raw);chains=[]
for kind,name,steps in [('driver','DRIVER_WHOLE_INVERSE.json',8),('readback','READBACK_WHOLE_INVERSE.json',1)]:
    raw=(R/'tools/current_runtime/current110_sgd_lifecycle'/name).read_bytes();p=json.loads(raw);need(len(p['steps'])==steps,'original SGD steps');middle=original(p)
    extend=outer[kind];end=extend['after']['whole_utf8'].encode();need(len(extend['edits'])==(7 if kind=='driver'else 1),'original3043 steps');complete(middle,end,extend)
    if kind=='driver':need(end==before,'original3043 ends at actual failed driver');complete(end,after,relation)
    else:need(end==(R/'tools/current_runtime/current110_ci_readback.py').read_bytes(),'readback remains original3043 exact endpoint')
    chains.append(dict(kind=kind,original_sgd_steps=steps,original_sgd_relation=pin(raw),original3043_steps=len(extend['edits']),new_fix_steps=2 if kind=='driver'else 0))
oldtest=(P/'inputs/test_sgd_lifecycle.py').read_bytes();newtest=(P/'prepared/test_sgd_lifecycle.py').read_bytes();a,b=testfuncs(oldtest),testfuncs(newtest)
need(len(a)==13 and len(b)==16,'original13 plus three tests')
kept=[]
for name in a:
    if name!='test_11_complete_driver_and_readback_inverses':need(a[name]==b[name],'unchanged original test '+name);kept.append(name)
need(a['test_13_complete_extension_identity_and_edit_refusals']==b['test_13_complete_extension_identity_and_edit_refusals'],'all original18 extension negatives remain')
suffix=b'            v=a\n'
need(a['test_11_complete_driver_and_readback_inverses'].split(suffix,1)[1]==b['test_11_complete_driver_and_readback_inverses'].split(suffix,1)[1],'entire old test_11 verification suffix unchanged')
need(funcs(oldtest)['complete_extension']==funcs(newtest)['complete_extension'],'extension pure predicate unchanged')
# Test-source complete relation; no redefinition of any original history relation.
ls0=oldtest.decode().splitlines(keepends=True);ls1=newtest.decode().splitlines(keepends=True);value=oldtest;delta=0;edits=[]
for tag,i0,i1,j0,j1 in difflib.SequenceMatcher(a=ls0,b=ls1,autojunk=False).get_opcodes():
    if tag=='equal':continue
    at=len(''.join(ls0[:i0]).encode())+delta;old=''.join(ls0[i0:i1]).encode();new=''.join(ls1[j0:j1]).encode();need(value[at:at+len(old)]==old,'test edit old span')
    start=pin(value);value=value[:at]+new+value[at+len(old):];edits.append(dict(offset=at,before_utf8=old.decode(),after_utf8=new.decode(),complete_before=start,complete_after=pin(value)));delta+=len(new)-len(old)
need(value==newtest and len(edits)==3,'exact three test-source changes')
test_relation=dict(schema='heptatorch.current110.sgd-child-shadow-tests.whole-inverse.v1',before=full(oldtest),after=full(newtest),edits=edits)
complete(oldtest,newtest,test_relation);(P/'prepared/TEST_SOURCE_WHOLE_INVERSE.json').write_bytes(enc(test_relation))
# The original resource expressions are evaluated unchanged for all ten stages.
resources={}
for name,raw in [('before',before),('after',after)]:
    calls=[n for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='observe_limits'];need(len(calls)==1,'one complete resource call')
    rows={}
    for stage in ['source','toolchain','native','machine','api112','copy112','fixed208','sgd-lifecycle','original3043-matching','original3043-canonical']:
        g=dict(MEMORY_MAX=4294967296,WALL_SECONDS=600,args=types.SimpleNamespace(stage=stage));rows[stage]=[eval(compile(ast.Expression(x),'<original-limits>','eval'),g)for x in calls[0].args[1:]]
    resources[name]=rows
need(resources['before']==resources['after'],'all ten resources unchanged')
# Capture the real complete-main fixture's original result before its temp tree is removed.
spec=importlib.util.spec_from_file_location('_capture_child_shadow_tests',R/'tests/current110_entry/test_sgd_lifecycle.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
oldload=m.load;captures=[]
def loader(path,name):
    d=oldload(path,name)
    if name.startswith('_whole_main_dispatch_fixture_'):
        original_main=d.main
        def captured(argv):
            rc=original_main(argv);out=Path(argv[argv.index('--output')+1]);raw=(out/'REPORT.json').read_bytes();captures.append(dict(case=name.rsplit('_',1)[-1],returncode=rc,report=pin(raw),whole_utf8=raw.decode(),fixture_only=True,native_qualification=None));return rc
        d.main=captured
    return d
m.load=loader
suite=unittest.TestSuite([m.Original164Tests('test_15_real_main_source_dispatch_fixture')]);log=io.StringIO();result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
need(result.wasSuccessful()and len(captures)==2,'real full-main source fixture results')
(P/'LOCAL_MAIN_SOURCE_FIXTURES.json').write_bytes(enc(dict(schema='heptatorch.current110.main-source-name-binding.fixtures.v1',fixture_only=True,actual_native_processes=0,source_qualification=None,native_qualification=None,cases=captures,test_output=log.getvalue())))
# Retain the real CI failure, not a reconstructed report.
failure=Path('/workspace/heptatorch-r56-native975-failure-52878527761/native-root/source/REPORT.json').read_bytes()
need(pin(failure)=={'bytes':4677,'sha256':'09dc7ef423327cf9c6b9f4ab0b49dcf7df4485b1966875d737a0d5aa08e1daf1'},'actual CI failure byte identity')
fp=json.loads(failure);need(fp['head']=='2f7cb934996242b17ee60fbf602fc3e6431465c5'and fp['input_files'][0]['sha256']==pin(before)['sha256']and'UnboundLocalError'in fp['error'],'actual failure binds exact parent source')
(P/'ACTUAL_CI_SOURCE_FAILURE.json').write_bytes(failure)
process=json.loads((P/'LOCAL_TEST_PROCESS.json').read_bytes());need(process['exit_code']==0 and process['tests_run']==16,'entire unittest actual success')
for key in ('stdout','stderr'):need(pin((P/('LOCAL_TESTS.'+key)).read_bytes())==process[key],'original local test stream '+key)
inputs=[]
for base in [P/'inputs',R]:
    for path in sorted(base.rglob('*')):
        if not path.is_file()or'__pycache__'in path.parts:continue
        raw=path.read_bytes();inputs.append(dict(path=str(path.relative_to(P)),**pin(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
(P/'COMPLETE_INPUT_MANIFEST.json').write_bytes(enc(dict(schema='heptatorch.current110.child-shadow-fix.exact-local-inputs.v1',fixed_parent_head=relation['fixed_parent_head'],inputs=inputs)))
report=dict(schema='heptatorch.current110.child-shadow-fix.complete-local-review.v1',status='PASS_COMPLETE_LOCAL_NAME_BINDING_FIX_AND_ORIGINAL_CONTROLS',original_driver=pin(before),fixed_driver=pin(after),actual_ci_failure=pin(failure),driver_edits=2,driver_helpers_unchanged=sorted(unchanged),main_AST_equal_after_explicit_local_name_inverse=True,original_test_functions_unchanged=sorted(kept),old_test_11_full_original_suffix_preserved=True,old_18_extension_refusals_preserved=True,new_fix_refusals=9,old_sgd_and3043_relations_unmodified=True,complete_chains=chains,all_ten_original_stage_resources=resources['after'],symtable=dict(before_child_local=True,after_child_global=True,after_child_local=False),full_main_fixture_cases=2,full_main_fixture_result=pin((P/'LOCAL_MAIN_SOURCE_FIXTURES.json').read_bytes()),local_unittest_process=process,whole_test_source_inverse=pin(enc(test_relation)),source_qualification=None,native_qualification=None,numerical_or_native_executed=False,actual_native_processes=0,root_checkout_modified=False,git_refs_modified=False,initial_fixture_test_failure=dict(record='LOCAL_TESTS.attempt1.stderr',reported_failures=2,cause='test mock initially replaced the process-wide subprocess.check_output; fixed to an isolated driver-local subprocess proxy',production_driver_changed_by_fixture_correction=False))
(P/'COMPLETE_LOCAL_REVIEW.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],report=pin(enc(report)),tests=16,whole_driver_edits=2,whole_test_edits=3,main_fixture_cases=2)))
