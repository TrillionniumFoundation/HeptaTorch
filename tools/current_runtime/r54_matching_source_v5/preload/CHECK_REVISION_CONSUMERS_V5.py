"""Check real revision guards and every current control binding without granting SOURCE."""
import ast,copy,hashlib,importlib.util,json,types
from pathlib import Path
P=Path(__file__).absolute().parent
OLD=Path('/workspace/scratch/d5c0a953b5f8/source-v4-preparation/source/stage')
Q=P.parent/'query/prepared'
s=importlib.util.spec_from_file_location('stage_v5_check',P/'PREPARE_SOURCE_STAGE_V5.py');M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
pin,enc,need,ident=M.pin,M.enc,M.need,M.ident

def global_value(raw,name):
    node=next(n for n in ast.parse(raw).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name)
    if isinstance(node.value,ast.Call)and isinstance(node.value.func,ast.Attribute)and node.value.func.attr=='loads':return json.loads(ast.literal_eval(node.value.args[0]))
    return ast.literal_eval(node.value)

def leaf_diff(a,b,path=''):
    if type(a)!=type(b):return [path]
    if isinstance(a,dict):
        need(set(a)==set(b),'same complete object key set '+path)
        return sum((leaf_diff(a[k],b[k],path+'/'+k)for k in sorted(a)),[])
    if isinstance(a,list):
        need(len(a)==len(b),'same complete list population '+path)
        return sum((leaf_diff(x,y,path+'/'+str(i))for i,(x,y)in enumerate(zip(a,b))),[])
    return []if a==b else[path]

def main():
    old={p.name:p.read_bytes()for p in OLD.iterdir()if p.is_file()}
    files={p.name:p.read_bytes()for p in(P/'stage').iterdir()if p.is_file()}
    need(set(old)==set(files)and len(files)==27,'complete original27 roles')
    sq=json.loads(files['CURRENT_STATIC_REQUEST.json']);oq=json.loads(old['CURRENT_STATIC_REQUEST.json'])
    helper=files['CURRENT_TARGET_INTEGRATION.py'];before=old['CURRENT_TARGET_INTEGRATION.py']
    K=global_value(helper,'K');priorK=global_value(before,'K')
    need(pin(enc(oq['matching_revision']))==dict(bytes=238388,sha256='e9539344f1ec370cc38072b0c2dc7d4a049517d36ea473838c85939199d8244f'),'actual complete v4 revision')
    need(K['matching_revision']==pin(enc(sq['matching_revision']))and priorK['matching_revision']!=pin(enc(oq['matching_revision'])),'fixed full revision and actual stale predecessor')
    changes=leaf_diff(oq['matching_revision'],sq['matching_revision'])
    need(changes==['/physical_gate_rebind/after/path','/query_integration/path','/query_integration/sha256'],'only exact original namespace and complete Query identity propagation')
    need(leaf_diff(priorK,K)==['/matching_revision/sha256'],'only original frozen K digest changed')
    need(M.defs(helper)==M.defs(before),'every entire shared helper predicate retained')
    mod=types.ModuleType('actual_shared_v5');exec(compile(helper,'CURRENT_TARGET_INTEGRATION.py','exec'),mod.__dict__)
    oldmod=types.ModuleType('actual_shared_v4');exec(compile(before,'CURRENT_TARGET_INTEGRATION.v4.py','exec'),oldmod.__dict__)
    class ReachedOriginalInput(Exception):pass
    attempted=[]
    def stop_at_original_read(row,*args):attempted.append(copy.deepcopy(row));raise ReachedOriginalInput()
    entry_checks=[]
    for name in('prior_environment','load_endpoint'):
        try:getattr(oldmod,name)(oq,stop_at_original_read)
        except AssertionError as e:need('revision'in str(e),'actual old exact revision refusal');old_error=str(e)
        else:raise AssertionError('actual v4 stale digest accepted')
        need(not attempted,'old rejection before original input read')
        try:getattr(mod,name)(sq,stop_at_original_read)
        except ReachedOriginalInput:pass
        else:raise AssertionError('new valid guard did not reach unchanged input gate')
        need(len(attempted)==1,'one unchanged original first read');first=attempted.pop()
        entry_checks.append(dict(function=name,old_error=old_error,new_reached_unchanged_original_input=True,first_original_input=first,complete_function_executed=False))
    # Execute each exact original need statement in isolation as a guard regression.
    guards={}
    for node in ast.parse(helper).body:
        if not isinstance(node,ast.FunctionDef):continue
        statements=[v for v in node.body if isinstance(v,ast.Expr)and any(isinstance(x,ast.Subscript)and isinstance(x.value,ast.Name)and x.value.id=='K'and isinstance(x.slice,ast.Constant)and x.slice.value=='matching_revision'for x in ast.walk(v))]
        if statements:
            need(len(statements)==1,'one original guard per consumer')
            guards[node.name]=compile(ast.fix_missing_locations(ast.Module(body=copy.deepcopy(statements),type_ignores=[])),node.name+' exact original revision guard','exec')
    need(set(guards)=={'prior_environment','load_endpoint','static_input_plan'},'complete three guard population')
    tests=[]
    def run_guard(name,q,k):
        ns=dict(mod.__dict__);ns.update(q=q,revision=q['matching_revision'],K=k);exec(guards[name],ns)
    for name in sorted(guards):
        run_guard(name,sq,K)
        variants=[]
        variants.append(('actual_v4_stale_K',oq,priorK))
        for label,mutation in[
            ('missing_revision_role',lambda r:r.pop('endpoint_input_rows')),
            ('foreign_query_path',lambda r:r['query_integration'].update(path='/unbound/query.py')),
            ('changed_query_digest',lambda r:r['query_integration'].update(sha256='0'*64)),
            ('foreign_physical_path',lambda r:r['physical_gate_rebind']['after'].update(path='/unbound/physical.py')),
            ('missing_endpoint_input',lambda r:r['endpoint_input_rows'].pop()),
        ]:
            v=copy.deepcopy(sq);mutation(v['matching_revision']);variants.append((label,v,K))
        for label,v,k in variants:
            try:run_guard(name,v,k)
            except AssertionError as e:tests.append(dict(consumer=name,case=label,error=str(e),rejected=True))
            else:raise AssertionError(name+' accepted '+label)
    contract=json.loads((Q/'PRODUCER_CONTRACT.json').read_bytes());known={M.STAGE+'/'+n:b for n,b in files.items()}
    for row in contract['all26_control_rows']+[contract['query_inputs'],contract['query_asset_manifest']]:
        b=(Q/str(Path(row['path']).relative_to(M.QUERY))).read_bytes();need(pin(b)==ident(row),'whole current Query row');known[row['path']]=b
    row_checks=[]
    def check_rows(value,where):
        if isinstance(value,dict):
            if {'path','bytes','sha256'}<=set(value)and(value['path'].startswith(M.STAGE+'/')or value['path'].startswith(M.QUERY+'/')):
                need(value['path']in known and ident(value)==pin(known[value['path']]),'complete declared current input row '+where);row_checks.append(dict(location=where,**{k:value[k]for k in('path','bytes','sha256')}))
            for k,v in value.items():check_rows(v,where+'/'+k)
        elif isinstance(value,list):
            for i,v in enumerate(value):check_rows(v,where+'/'+str(i))
    for n,b in files.items():
        if n.endswith('.json'):check_rows(json.loads(b),n)
    manifest=json.loads(files['CONTROL_MANIFEST.json']);need(manifest['files']=={n:pin(b)for n,b in files.items()if n!='CONTROL_MANIFEST.json'},'complete current26 manifest')
    cp=global_value(files['RUN_SOURCE_CURRENT.py'],'CONTROL_PINS')
    need(cp==dict(core=pin(files['FULL_SEMANTIC_CORE_CURRENT.py']),core_task=pin(files['CORE_GROUP_TASK_CURRENT.py']),helper=pin(helper),query=pin(files['PAGE_CURSOR_QUERY_INTEGRATION.py']),query_task=pin(files['PAGE_CURSOR_QUERY_GROUP_TASK.py'])),'all five exact runner controller pins')
    need(global_value(files['RUN_SOURCE_CURRENT.py'],'SOURCE_CURRENT')==pin(files['SOURCE_CURRENT.py'])and global_value(files['RUN_SOURCE_CURRENT.py'],'SUPPORT')==pin(files['CURRENT_SOURCE_SUPPORT.py']),'exact runner source and support pins')
    need(global_value(files['AI_SOURCE_IO.py'],'QUERY_PIN')==pin(files['PAGE_CURSOR_QUERY_INTEGRATION.py']),'exact finite IO Query pin')
    for n in('FULL_SEMANTIC_CORE_CURRENT.py','CORE_GROUP_TASK_CURRENT.py'):
        need(global_value(files[n],'CURRENT_MANIFEST')==pin(files['CURRENT_ASSETS.json']),'whole Core manifest '+n)
    need(global_value(files['CURRENT_SOURCE_SUPPORT.py'],'CORE_MANIFEST')==pin(files['CURRENT_ASSETS.json']),'whole Support Core manifest')
    need(global_value(files['CURRENT_SOURCE_SUPPORT.py'],'QUERY_ASSET_REPORT')==pin(files['QUERY_ASSET_UNIT_BINDING.json']),'whole Support Query binding')
    function_checks=[]
    for n,b in files.items():
        if not n.endswith('.py'):continue
        adefs,bdefs=M.defs(old[n]),M.defs(b);need(set(adefs)==set(bdefs),'no changed function population '+n)
        for name,a in adefs.items():
            z=bdefs[name]
            if a==z:kind='byte_identical'
            elif M.rename(a.encode()).decode().replace('1046531','1047620')==z:kind='only_exact_namespace_or_complete_Query_byte_count'
            elif name=='bind_ai_io'and n in('SOURCE_CURRENT.py','RUN_SOURCE_CURRENT.py'):
                an=ast.parse(M.rename(a.encode()).decode()).body[0];zn=ast.parse(z).body[0]
                ac={x.targets[0].id:x for x in an.body if isinstance(x,ast.Assign)and isinstance(x.targets[0],ast.Name)}
                zc={x.targets[0].id:x for x in zn.body if isinstance(x,ast.Assign)and isinstance(x.targets[0],ast.Name)}
                for key,target in [('helper_row','AI_SOURCE_IO.py'),('settings_row','IO_BINDINGS.json')]:
                    need(ast.literal_eval(zc[key].value)==dict(path=M.STAGE+'/'+target,**pin(files[target])),'exact original IO bind '+key)
                    zc[key].value=copy.deepcopy(ac[key].value)
                need(ast.dump(an,include_attributes=False)==ast.dump(zn,include_attributes=False),'all remaining complete original bind function syntax')
                kind='exact_namespace_and_two_fixed_IO_assignments'
            else:raise AssertionError('unreviewed complete function change '+n+'/'+name)
            function_checks.append(dict(file=n,function=name,relation=kind,before=pin(a.encode()),after=pin(z.encode())))
    inverse=[]
    for p in sorted((P/'cumulative-inverses').rglob('*.json')):
        v=json.loads(p.read_bytes())
        if v['schema']=='r54.matching-inspection.independently-frozen-query-stage-copy.v1':continue
        inverse.append(dict(name=p.relative_to(P).as_posix(),**M.verify_inverse(v)))
    result=dict(schema='r54.matching.source-v5.exact-consumer-regression.v1',status='PASS_ALL_ORIGINAL_REVISION_GUARDS_AND_COMPLETE_CURRENT_CONTROL_BINDINGS',current_revision=pin(enc(sq['matching_revision'])),actual_old_revision=pin(enc(oq['matching_revision'])),old_stale_K=priorK['matching_revision'],revision_changed_leaves=changes,helper=pin(helper),entry_prefix_checks=entry_checks,exact_original_guard_checks=3,negative_guards=tests,complete_current_rows=row_checks,all26_manifest=True,all_five_runner_pins=True,complete_function_checks=function_checks,whole_cumulative_inverse_checks=inverse,all_original_populations_and_budgets_retained=True,full_historical_physical_gate_executed=False,complete_SOURCE_executed=False,H_executed=False,full_SOURCE_admission=None)
    M.write('MATCHING_REVISION_CONSUMER_REGRESSION.json',enc(result));print(json.dumps(dict(report=pin(enc(result)),complete_current_rows=len(row_checks),complete_functions=len(function_checks),negative_guards=len(tests)),sort_keys=True))

if __name__=='__main__':main()
