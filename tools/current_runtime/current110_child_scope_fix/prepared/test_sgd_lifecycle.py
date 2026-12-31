#!/usr/bin/env python3
"""Pure controls for complete SGD112/lifecycle52 CI population and source relation."""
import ast,copy,hashlib,importlib.util,json,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ENTRY=ROOT/'tools/current_runtime/current110_sgd_lifecycle.py'
DATA=ENTRY.with_suffix('')
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
M=load(ENTRY,'_sgd_lifecycle_test')
B=load(DATA/'CI_BRIDGE.py','_sgd_lifecycle_bridge_test')
def read_json(path):return json.loads(path.read_bytes())
ORIGINAL3043_OUTER_PIN={'bytes':174830,'sha256':'a1ac66caf436c84ff6359fc76ec1a0950329b3b7279fe6265079fc593468eeaa'}
CHILD_SHADOW_FIX_PIN={'bytes':141091,'sha256':'9e6392b9993510330da0870b669484127e0fecd4175e118fff8fcc24b9e04648'}
def complete_extension(before,after,relation):
    for name,raw in [('before',before),('after',after)]:
        row=relation[name]
        M.need(row['whole_utf8'].encode()==raw,'complete extension '+name+' bytes')
        M.need(M.pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete extension '+name+' identity')
    value=before
    for edit in relation['edits']:
        at=edit['offset'];old=edit['before_utf8'].encode();new=edit['after_utf8'].encode()
        M.need(type(at)is int and 0<=at<=len(value),'exact extension offset')
        M.need(value[at:at+len(old)]==old,'exact extension removed bytes')
        value=value[:at]+new+value[at+len(old):]
    M.need(value==after,'complete extension forward equality')
    for edit in reversed(relation['edits']):
        at=edit['offset'];old=edit['before_utf8'].encode();new=edit['after_utf8'].encode()
        M.need(value[at:at+len(new)]==new,'exact extension inserted bytes')
        value=value[:at]+old+value[at+len(new):]
    M.need(value==before,'complete extension inverse equality')
    return after
class Original164Tests(unittest.TestCase):
    def test_01_complete_twentyone_original_assets(self):
        self.assertEqual(len(M.FIXED['original_files']),21)
        self.assertEqual(sum(x['bytes']for x in M.FIXED['original_files'].values()),355514)
        for name,identity in M.FIXED['original_files'].items():
            self.assertEqual(M.pin((DATA/'original'/name).read_bytes()),identity)
        for name,key in [('CI_BRIDGE.py','bridge'),('SGD_RUN.py','worker'),('SGD_RUN_WHOLE_INVERSE.json','inverse')]:
            self.assertEqual(M.pin((DATA/name).read_bytes()),M.FIXED[key])
    def test_02_full_source_forward_reverse(self):
        p=read_json(DATA/'SGD_RUN_WHOLE_INVERSE.json')
        before=(DATA/'original/tests/integrated_sgd_names_r54_v1/run.py').read_bytes()
        after=(DATA/'SGD_RUN.py').read_bytes()
        result=M.whole_inverse(p,before,after)
        self.assertEqual(result['edits'],4)
        for key in('before','after'):
            broken=copy.deepcopy(p);broken[key]['whole_utf8']+='\n'
            with self.assertRaises(ValueError):M.whole_inverse(broken,before,after)
        for i in range(4):
            broken=copy.deepcopy(p);broken['steps'][i]['offset']+=1
            with self.assertRaises(ValueError):M.whole_inverse(broken,before,after)
    def test_03_original_helpers_exact(self):
        before=(DATA/'original/tests/integrated_sgd_names_r54_v1/run.py').read_text()
        after=(DATA/'SGD_RUN.py').read_text()
        def funcs(text):
            ls=text.splitlines(keepends=True)
            return {n.name:''.join(ls[n.lineno-1:n.end_lineno])for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
        a,b=funcs(before),funcs(after)
        self.assertEqual(set(a),{'pin','write','need','main'})
        self.assertEqual(set(b)-set(a),{'ci_build'})
        for n in('pin','write','need'):self.assertEqual(a[n],b[n])
        # Full native case loop and original exact observation comparison remain byte-identical.
        start='        for case in plan:\n'
        left=before[before.index(start,before.index('    else:\n')):before.index('        C.source_tree(candidate, custody["files"])')]
        right=after[after.index(start,after.index('    else:\n')):after.index('        C.source_tree(candidate, custody["files"])')]
        self.assertEqual(left,right)
        self.assertIn('trace_directory=trace, timeout=120',left)
    def test_04_all_fiftysix_named_cases(self):
        c=load(DATA/'original/tests/integrated_sgd_names_r54_v1/cases.py','_pure_original_named_cases')
        e=read_json(DATA/'original/tests/integrated_sgd_names_r54_v1/EXPECTED.json')
        plan=c.plan()
        self.assertEqual(len(plan),56);self.assertEqual(len({r['name']for r in plan}),56)
        self.assertEqual(plan,e['plan']);self.assertEqual([r['case']for r in e['cases']],plan)
        frozen=read_json(DATA/'original/tests/integrated_sgd_names_r54_v1/FROZEN_INPUTS.json')
        self.assertEqual(M.pin(M.enc(plan)),frozen['plan'])
        self.assertEqual(e['reference_provenance'],frozen['reference_provenance'])
    def test_05_all_twentysix_lifetime_cases(self):
        life=load(DATA/'original/tests/python_sgd_lifecycle_r52_v1/run.py','_pure_original_lifetime')
        plans=read_json(DATA/'original/tests/integrated_compat_r53_v1/FIXED_PLANS.json')['suites']
        self.assertEqual(life.plan(),plans['sgd26']);self.assertEqual(len(life.plan()),26)
        frozen=read_json(DATA/'original/tests/integrated_compat_r53_v1/FROZEN_INPUTS.json')
        spec=next(x for x in frozen['suites']if x['name']=='sgd26')
        self.assertEqual(M.pin(M.enc(life.plan())),spec['plan'])
        self.assertEqual(frozen['roles'],list(M.ROLES))
    def test_06_complete_reference_predicate_and_refusals(self):
        e=read_json(DATA/'original/tests/integrated_sgd_names_r54_v1/EXPECTED.json')
        for r in e['cases']:
            valid=dict(case=r['case'],status='PASS',matches_reference=True,native_obligations_valid=True,observation=r['observation'])
            self.assertTrue(M.validate_named_case(r['case'],valid,r['observation']))
            for key,value in [('status','FAIL'),('matches_reference',False),('native_obligations_valid',False),('observation',None)]:
                bad=copy.deepcopy(valid);bad[key]=value
                with self.assertRaises(ValueError):M.validate_named_case(r['case'],bad,r['observation'])
    def test_07_failure_does_not_skip_other_groups(self):
        visited=[]
        def execute(kind,role,count):
            visited.append((kind,role,count))
            if kind=='named':raise RuntimeError('controlled named group failure')
            return dict(kind=kind,role=role,total=count,status='PASS',native_processes=count)
        got=list(M.all_groups(execute))
        self.assertEqual(visited,[('named','client14',56),('named','canonical-client14',56),('lifecycle','client14',26),('lifecycle','canonical-client14',26)])
        self.assertEqual([x['status']for x in got],['FAIL','FAIL','PASS','PASS'])
        self.assertEqual(sum(x['total']for x in got),164)
        visited.clear()
        def execute_second(kind,role,count):
            visited.append((kind,role,count))
            if kind=='lifecycle':raise RuntimeError('controlled lifecycle failure')
            return dict(kind=kind,role=role,total=count,status='PASS',native_processes=count)
        got=list(M.all_groups(execute_second))
        self.assertEqual(visited,M.group_order());self.assertEqual([x['status']for x in got],['PASS','PASS','FAIL','FAIL'])
    def test_08_exact_declared_resources(self):
        self.assertEqual(M.ORIGINAL,dict(qualifier_seconds=900,group_seconds=600,native_session_seconds=120,child_cleanup_seconds=10,new_cpu_limit=None,new_memory_limit=None,new_outer_timeout=None))
        self.assertEqual(M.POLICY,dict(timeout_seconds=900,memory_max_bytes=4294967296,nice=19,cpu_quota=None))
        self.assertIn('C.child(command,out,name,600)',ENTRY.read_text())
        self.assertIn('trace_directory=trace, timeout=120',(DATA/'original/tests/python_sgd_lifecycle_r52_v1/run.py').read_text())
        self.assertEqual(M.FIXED['admission'],B.ADMISSION_PIN)
    def test_09_complete_copy_closure_refusals(self):
        with tempfile.TemporaryDirectory()as t:
            root=Path(t)
            files={}
            for group,count in [('source82',82),('client14',14),('canonical-client14',14)]:
                (root/group).mkdir()
                for i in range(count):
                    name=group+'/'+str(i)+'.data';data=(name+'\n').encode()
                    (root/name).write_bytes(data);files[name]=B.pin(data)
            B.WATCH.clear();self.assertEqual(B.tree(root,files),files)
            extra=root/'extra';extra.write_bytes(b'extra')
            with self.assertRaises(ValueError):B.tree(root,files)
            extra.unlink();missing=next(iter(files));raw=(root/missing).read_bytes();(root/missing).unlink()
            with self.assertRaises(ValueError):B.tree(root,files)
            (root/missing).write_bytes(raw+b'x');B.WATCH.clear()
            with self.assertRaises(ValueError):B.tree(root,files)
            B.WATCH.clear()
    def test_10_closed_endpoint_before_io(self):
        with self.assertRaises(ValueError):B.request({})
        with self.assertRaises(ValueError):B.request(dict(schema=B.REQUEST_SCHEMA,source_lock={},actual_lock={},candidate='/tmp/candidate110',bridge={},admission={},unexpected=True))
        with self.assertRaises(ValueError):B.tree(Path('/tmp'),{})
    def test_11_complete_driver_and_readback_inverses(self):
        for name,target,steps in [('DRIVER_WHOLE_INVERSE.json',ROOT/'tools/current_runtime/current110_ci.py',8),('READBACK_WHOLE_INVERSE.json',ROOT/'tools/current_runtime/current110_ci_readback.py',1)]:
            p=read_json(DATA/name);a=p['before']['whole_utf8'].encode();b=p['after']['whole_utf8'].encode()
            self.assertEqual(len(p['steps']),steps)
            current=target.read_bytes()
            if current!=b:
                raw=(ROOT/'tests/current110_original3043/OUTER_WHOLE_INVERSE.json').read_bytes()
                self.assertEqual(M.pin(raw),ORIGINAL3043_OUTER_PIN)
                outer=json.loads(raw)
                self.assertEqual(outer['schema'],'heptatorch.current110.original3043.outer-whole-inverse.v3')
                key='driver'if name.startswith('DRIVER')else'readback'
                self.assertEqual(len(outer[key]['edits']),7 if key=='driver'else 1)
                intermediate=outer[key]['after']['whole_utf8'].encode()
                self.assertEqual(complete_extension(b,intermediate,outer[key]),intermediate)
                if key=='driver':
                    fixed_raw=(ROOT/'tests/current110_original3043/CHILD_SHADOW_WHOLE_INVERSE.json').read_bytes()
                    self.assertEqual(M.pin(fixed_raw),CHILD_SHADOW_FIX_PIN)
                    fixed=json.loads(fixed_raw)
                    self.assertEqual(fixed['schema'],'heptatorch.current110.original3043.child-shadow-fix.whole-inverse.v1')
                    self.assertEqual(len(fixed['edits']),2)
                    self.assertEqual(complete_extension(intermediate,current,fixed),current)
                else:
                    self.assertEqual(intermediate,current)
            v=a
            for e in p['steps']:
                f,t=e['removed'].encode(),e['inserted'].encode()
                self.assertEqual(M.pin(v),e['before']);self.assertEqual(v.count(f),1);self.assertEqual(v.index(f),e['offset'])
                v=v[:e['offset']]+t+v[e['offset']+len(f):];self.assertEqual(M.pin(v),e['after'])
            self.assertEqual(v,b)
            for e in reversed(p['steps']):
                f,t=e['removed'].encode(),e['inserted'].encode();at=e['offset']
                self.assertEqual(v[at:at+len(t)],t);v=v[:at]+f+v[at+len(t):];self.assertEqual(M.pin(v),e['before'])
            self.assertEqual(v,a)
            def funcs(raw):
                lines=raw.decode().splitlines(keepends=True)
                return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
            before,after=funcs(a),funcs(b)
            for key in before:
                if name.startswith('DRIVER')and key in('observe_limits','main'):continue
                self.assertEqual(before[key],after[key],key)
    def test_13_complete_extension_identity_and_edit_refusals(self):
        raw=(ROOT/'tests/current110_original3043/OUTER_WHOLE_INVERSE.json').read_bytes()
        self.assertEqual(M.pin(raw),ORIGINAL3043_OUTER_PIN)
        outer=json.loads(raw)
        for key in('driver','readback'):
            relation=outer[key];before=relation['before']['whole_utf8'].encode();after=relation['after']['whole_utf8'].encode()
            self.assertEqual(complete_extension(before,after,relation),after)
            mutations=[]
            for side in('before','after'):
                bad=copy.deepcopy(relation);bad[side]['whole_utf8']+='\n';mutations.append(bad)
                bad=copy.deepcopy(relation);bad[side]['sha256']='0'*64;mutations.append(bad)
            bad=copy.deepcopy(relation);bad['edits'][0]['offset']+=1;mutations.append(bad)
            bad=copy.deepcopy(relation);bad['edits'][0]['after_utf8']+='x';mutations.append(bad)
            bad=copy.deepcopy(relation);bad['edits'].pop();mutations.append(bad)
            for bad in mutations:
                with self.assertRaises(ValueError):complete_extension(before,after,bad)
            with self.assertRaises(ValueError):complete_extension(before+b'x',after,relation)
            with self.assertRaises(ValueError):complete_extension(before,after+b'x',relation)
    def test_12_all_old_stage_resources_and_new900(self):
        import types
        raw=(ROOT/'tools/current_runtime/current110_ci.py').read_bytes();module=ast.parse(raw)
        calls=[n for n in ast.walk(module)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='observe_limits']
        self.assertEqual(len(calls),1)
        scope=dict(MEMORY_MAX=4294967296,WALL_SECONDS=600)
        expected={'source':(0,4294967296,600),'toolchain':(19,4294967296,600),'native':(0,4294967296,600),
                  'machine':(19,4294967296,600),'api112':(19,536870912,130),'copy112':(19,4294967296,420),
                  'fixed208':(19,4294967296,420),'sgd-lifecycle':(19,4294967296,900)}
        for stage,value in expected.items():
            scope['args']=types.SimpleNamespace(stage=stage)
            observed=tuple(eval(compile(ast.Expression(node),'<original-policy-expression>','eval'),scope)for node in calls[0].args[1:])
            self.assertEqual(observed,value)
        d=load(ROOT/'tools/current_runtime/current110_ci.py','_sgd_lifecycle_driver')
        self.assertEqual(d.SGD_LIFECYCLE_PIN,(len(ENTRY.read_bytes()),hashlib.sha256(ENTRY.read_bytes()).hexdigest()))
        for name,pin in d.SGD_LIFECYCLE_INPUT_PINS.items():
            raw=(DATA/name).read_bytes();self.assertEqual((len(raw),hashlib.sha256(raw).hexdigest()),pin)

    def test_14_main_child_name_resolves_global(self):
        import symtable
        fixed=read_json(ROOT/'tests/current110_original3043/CHILD_SHADOW_WHOLE_INVERSE.json')
        before=fixed['before']['whole_utf8']
        after=(ROOT/'tools/current_runtime/current110_ci.py').read_text()
        def main_scope(text):
            return next(child for child in symtable.symtable(text,'current110_ci.py','exec').get_children()if child.get_name()=='main')
        old,new=main_scope(before),main_scope(after)
        self.assertTrue(old.lookup('child').is_local())
        self.assertTrue(old.lookup('child').is_assigned())
        self.assertTrue(new.lookup('child').is_global())
        self.assertTrue(new.lookup('child').is_referenced())
        self.assertFalse(new.lookup('child').is_local())
        self.assertFalse(new.lookup('child').is_assigned())
        self.assertTrue(new.lookup('native_child').is_local())
        self.assertTrue(new.lookup('native_child').is_assigned())
        def function(text,name):
            lines=text.splitlines(keepends=True)
            node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name)
            return ''.join(lines[node.lineno-1:node.end_lineno])
        self.assertEqual(function(before,'child'),function(after,'child'))
        for name in('observe_limits','complete_machine_result','read','save'):
            self.assertEqual(function(before,name),function(after,name))

    def test_15_real_main_source_dispatch_fixture(self):
        # Execute the complete main/source function against ordinary temporary files.
        # Replace only external Git/service boundaries and the global process launcher.
        # The launcher raises a marker before creating any subprocess: both outcomes
        # are deliberately FAIL, never a source/native/resource qualification.
        import contextlib,io,types
        from unittest import mock
        fixed=read_json(ROOT/'tests/current110_original3043/CHILD_SHADOW_WHOLE_INVERSE.json')
        head=fixed['fixed_parent_head']
        for side,reached in [('before',False),('after',True)]:
            with self.subTest(side=side),tempfile.TemporaryDirectory()as temp:
                home=Path(temp);repo=home/'repo';repo.mkdir();out=home/'observed-fixture'
                script=repo/'tools/current_runtime/current110_ci.py'
                script.parent.mkdir(parents=True)
                script.write_bytes(fixed[side]['whole_utf8'].encode())
                for name in('runtime/current110/PROFILE.json','tools/current_runtime/current110.py'):
                    path=repo/name;path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_bytes((ROOT/name).read_bytes())
                d=load(script,'_whole_main_dispatch_fixture_'+side)
                calls=[];git_calls=[];limit_calls=[]
                unit='heptatorch-current110-source-1-1'
                def git(argv,**kwargs):
                    self.assertEqual(kwargs,dict(timeout=10,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'}))
                    git_calls.append(list(argv))
                    if argv==['/usr/bin/git','-C',str(repo),'rev-parse','HEAD']:
                        return(head+'\n').encode()
                    self.assertEqual(argv[:6],['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob'])
                    self.assertEqual(len(argv),7)
                    self.assertTrue(argv[6].startswith(head+':'))
                    name=argv[6][len(head)+1:]
                    self.assertIn(name,('tools/current_runtime/current110_ci.py','runtime/current110/PROFILE.json','tools/current_runtime/current110.py'))
                    return(repo/name).read_bytes()
                def limits(actual_unit,nice,memory,wall):
                    self.assertEqual((actual_unit,nice,memory,wall),(unit,0,4294967296,600))
                    limit_calls.append([actual_unit,nice,memory,wall])
                    return dict(cgroup='/fixture-only-not-an-observed-service',fixture_only=True)
                def launcher(argv,root,output,cgroup):
                    self.assertEqual(argv,[d.sys.executable,'-I','-S','-B',str(repo/'tools/current_runtime/current110.py'),'--package',str(repo/'runtime/current110'),'check'])
                    self.assertEqual((root,output,cgroup),(repo,out,'/fixture-only-not-an-observed-service'))
                    calls.append(list(argv))
                    raise RuntimeError('FIXTURE_GLOBAL_CHILD_REACHED_NO_PROCESS_LAUNCHED')
                captured_out,captured_err=io.StringIO(),io.StringIO()
                with mock.patch.object(d,'subprocess',types.SimpleNamespace(check_output=git)),mock.patch.object(d,'observe_limits',side_effect=limits),mock.patch.object(d,'child',side_effect=launcher),contextlib.redirect_stdout(captured_out),contextlib.redirect_stderr(captured_err):
                    code=d.main(['source','--unit',unit,'--repo',str(repo),'--head',head,'--output',str(out)])
                report=read_json(out/'REPORT.json')
                self.assertEqual(code,1)
                self.assertEqual(report['status'],'FAIL')
                self.assertFalse(report['runtime_qualified'])
                self.assertFalse(report['H_original_job_completed'])
                self.assertEqual(len(limit_calls),1)
                self.assertEqual(len(git_calls),4)
                self.assertEqual(len(calls),int(reached))
                if reached:
                    self.assertIn('FIXTURE_GLOBAL_CHILD_REACHED_NO_PROCESS_LAUNCHED',report['error'])
                    self.assertNotIn('UnboundLocalError',report['error'])
                else:
                    self.assertIn('UnboundLocalError',report['error'])
                    self.assertNotIn('FIXTURE_GLOBAL_CHILD_REACHED_NO_PROCESS_LAUNCHED',report['error'])
                self.assertFalse((out/'CHILD.json').exists())

    def test_16_shadow_fix_complete_inverse_refusals(self):
        raw=(ROOT/'tests/current110_original3043/CHILD_SHADOW_WHOLE_INVERSE.json').read_bytes()
        self.assertEqual(M.pin(raw),CHILD_SHADOW_FIX_PIN)
        relation=json.loads(raw)
        before=relation['before']['whole_utf8'].encode();after=relation['after']['whole_utf8'].encode()
        self.assertEqual(complete_extension(before,after,relation),after)
        mutations=[]
        for side in('before','after'):
            bad=copy.deepcopy(relation);bad[side]['whole_utf8']+='\n';mutations.append(bad)
            bad=copy.deepcopy(relation);bad[side]['sha256']='0'*64;mutations.append(bad)
        bad=copy.deepcopy(relation);bad['edits'][0]['offset']+=1;mutations.append(bad)
        bad=copy.deepcopy(relation);bad['edits'][0]['after_utf8']+='x';mutations.append(bad)
        bad=copy.deepcopy(relation);bad['edits'].pop();mutations.append(bad)
        for bad in mutations:
            with self.assertRaises(ValueError):complete_extension(before,after,bad)
        with self.assertRaises(ValueError):complete_extension(before+b'x',after,relation)
        with self.assertRaises(ValueError):complete_extension(before,after+b'x',relation)
if __name__=='__main__':unittest.main()
