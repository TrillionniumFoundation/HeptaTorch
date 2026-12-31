from pathlib import Path
import ast,hashlib,json,shutil
P=Path(__file__).resolve().parent
before=(P/'inputs/test_sgd_lifecycle.py').read_text()
old="""                self.assertEqual(complete_extension(b,current,outer[key]),current)
"""
new="""                intermediate=outer[key]['after']['whole_utf8'].encode()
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
"""
assert before.count(old)==1
value=before.replace(old,new)
anchor="def complete_extension(before,after,relation):\n"
insert="CHILD_SHADOW_FIX_PIN={'bytes':141091,'sha256':'9e6392b9993510330da0870b669484127e0fecd4175e118fff8fcc24b9e04648'}\n"
assert value.count(anchor)==1
value=value.replace(anchor,insert+anchor)
extra=r'''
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
'''
end="if __name__=='__main__':unittest.main()\n"
assert value.count(end)==1
value=value.replace(end,extra+end)
ast.parse(value);compile(value,'test_sgd_lifecycle.py','exec',dont_inherit=True)
(P/'prepared/test_sgd_lifecycle.py').write_text(value)
def funcs(text):
    lines=text.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in ast.walk(ast.parse(text))if isinstance(n,ast.FunctionDef)and n.name.startswith('test_')}
a,b=funcs(before),funcs(value)
assert len(a)==13 and len(b)==16
for key in a:
    if key!='test_11_complete_driver_and_readback_inverses':assert a[key]==b[key],key
assert a['test_13_complete_extension_identity_and_edit_refusals']==b['test_13_complete_extension_identity_and_edit_refusals']
repo=P/'repo'
for source,target in [('current110_ci.py','tools/current_runtime/current110_ci.py'),('test_sgd_lifecycle.py','tests/current110_entry/test_sgd_lifecycle.py'),('CHILD_SHADOW_WHOLE_INVERSE.json','tests/current110_original3043/CHILD_SHADOW_WHOLE_INVERSE.json')]:
    dst=repo/target;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(P/'prepared'/source,dst)
profile=Path('/workspace/heptatorch-r56-baseline/runtime/current110/PROFILE.json').read_bytes()
assert len(profile)==21724 and hashlib.sha256(profile).hexdigest()=='f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'
f=repo/'runtime/current110/PROFILE.json';f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(profile)
print(json.dumps({'test_bytes':len(value.encode()),'test_sha256':hashlib.sha256(value.encode()).hexdigest(),'unchanged_original_test_bodies':12,'new_fixture_tests':3}))
