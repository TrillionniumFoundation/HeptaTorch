"""Independent whole-byte Core147 review. No model, SOURCE, subprocess or H execution."""
import argparse, ast, base64, copy, hashlib, json, re, resource, signal, time, types, zlib
from pathlib import Path

def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def ident(v):
    return {k:v[k] for k in ('bytes','sha256')}
def git(b):
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):
    return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
    if not v: raise AssertionError(m)
def stable_read(p):
    def version(s): return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    a=version(p.stat()); b=p.read_bytes()
    need(a==version(p.stat()),'stable complete input '+str(p))
    return b
def source_definitions(raw,methods=False):
    text=raw.decode(); result={}
    for n in ast.parse(raw).body:
        if isinstance(n,ast.FunctionDef) or not methods and isinstance(n,ast.ClassDef):
            result[n.name]=ast.get_source_segment(text,n).encode()
        if methods and isinstance(n,ast.ClassDef):
            for f in n.body:
                if isinstance(f,ast.FunctionDef): result[n.name+'.'+f.name]=ast.get_source_segment(text,f).encode()
    return result
def constants(raw):
    out={}
    for n in ast.parse(raw).body:
        if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
            try: out[n.targets[0].id]=ast.literal_eval(n.value)
            except (ValueError,TypeError): pass
    return out
def rows(v):
    out={}
    def walk(x):
        if type(x) is dict:
            if {'path','bytes','sha256'} <= set(x):
                r=dict(path=x['path'],**ident(x))
                need(r['path'] not in out or out[r['path']]==r,'one exact identity for each path')
                out[r['path']]=r
            for y in x.values(): walk(y)
        elif type(x) is list:
            for y in x: walk(y)
    walk(v); return out
def decode_single(raw,expected):
    d=zlib.decompressobj(); b=d.decompress(raw,expected['bytes']+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail,'one bounded complete zlib member')
    b+=d.flush(); need(pin(b)==ident(expected),'whole decoded pin'); b.decode('utf-8','strict')
    return b

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--review-root',required=True);ap.add_argument('--semantic-root',required=True);ap.add_argument('--output',required=True)
    args=ap.parse_args();root=Path(args.review_root);p=root/'inputs'/'prepared';snapshot=root/'inputs';out=Path(args.output)
    need(not out.exists(),'create-only independent report')
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
    clock=time.monotonic();cpu=time.process_time();checks=[];rejections=[];replays=[]
    def check(name,value,detail=None):
        need(value,name);r=dict(name=name,status='PASS')
        if detail is not None:r['detail']=detail
        checks.append(r)
    def reject(name,call,message):
        try:call()
        except (AssertionError,KeyError) as e:
            need(message in str(e),name+' rejected by exact intended guard')
            rejections.append(dict(name=name,type=type(e).__name__,message=str(e)))
        else: raise AssertionError(name+' accepted')
    L=json.loads(stable_read(root/'INPUT_LEDGER.json'));R=json.loads(stable_read(root/'WHOLE_GIT_READBACK.json'))
    check('fixed input ledger whole identity',pin((root/'INPUT_LEDGER.json').read_bytes())==dict(bytes=9057,sha256='c2265a7cd929212a40c758b47301800d34d69a4eadb37217482dfdcff726e497'))
    check('complete immutable snapshot count and byte total',len(L['files'])==29 and sum(r['bytes']for r in L['files'])==1013526)
    loaded={}
    for r in L['files']:
        b=stable_read(snapshot/r['name']);need(pin(b)==ident(r)and git(b)==r['git_sha'],'complete immutable input '+r['name']);loaded[r['name']]=b
    check('all29 full Git identities equal independent local bytes',len(loaded)==29 and len(R['files'])==29 and [{k:r[k]for k in('name','bytes','sha256','git_sha')}for r in R['files']]==[{k:r[k]for k in('name','bytes','sha256','git_sha')}for r in L['files']])
    def replay(name,expected_steps,after_name=None):
        d=json.loads(loaded[name]);a=d['before']['whole_utf8'].encode();b=d['after']['whole_utf8'].encode()
        need(pin(a)==ident(d['before']) and pin(b)==ident(d['after']),'entire inverse endpoint pins '+name)
        need(len(d['edits'])==expected_steps,'exact inverse step count '+name)
        x=a;trace=[]
        for i,e in enumerate(d['edits']):
            before=e['before_utf8'].encode();after=e['after_utf8'].encode();need(pin(x)==e['whole_before'],'whole stage preimage '+name)
            if 'offset'in e:at=e['offset'];need(x[at:at+len(before)]==before,'exact recorded occurrence '+name)
            else:need(x.count(before)==1,'one unique whole source edit '+name);at=x.index(before)
            x=x[:at]+after+x[at+len(before):];need(pin(x)==e['whole_after'],'whole stage result '+name)
            trace.append(dict(index=i,offset=at,before=pin(before),after=pin(after),whole_before=e['whole_before'],whole_after=e['whole_after']))
        need(x==b,'complete forward source '+name)
        for e,t in reversed(list(zip(d['edits'],trace))):
            before=e['before_utf8'].encode();after=e['after_utf8'].encode();at=t['offset'];need(pin(x)==e['whole_after'] and x[at:at+len(after)]==after,'exact reverse occurrence '+name)
            x=x[:at]+before+x[at+len(after):];need(pin(x)==e['whole_before'],'whole reverse stage '+name)
        need(x==a,'entire reverse source '+name)
        if after_name:need(b==loaded[after_name],'after equals published source '+name)
        replays.append(dict(name=name,steps=trace,before=pin(a),after=pin(b),whole_forward=True,whole_reverse=True))
        return a,b,d
    old_core,core,core_inv=replay('prepared/CORE_WHOLE_SOURCE_INVERSE.json',22,'prepared/FULL_SEMANTIC_CORE_CURRENT.py')
    old_task,task,task_inv=replay('prepared/TASK_WHOLE_SOURCE_INVERSE.json',7,'prepared/CORE_GROUP_TASK_CURRENT.py')
    for name,n,target in [('CORE_PRODUCER_SCOPE_FIX_INVERSE.json',2,'DERIVE_CORE147_BINDING.py'),('TASK_PRODUCER_TWO_GUARDS_FIX_INVERSE.json',11,'DERIVE_CORE147_TASK.py'),('VALIDATION_FIXTURE_ORDER_FIX_INVERSE.json',9,'VERIFY_CORE147_PREPARED.py')]:
        replay('prepared/'+name,n,'controllers/'+target)
    check('whole Core22 Task7 and all three development-fix inverses',len(replays)==5)
    md=json.loads(loaded['prepared/MANIFEST_WHOLE_INVERSE.json']);a=md['before']['whole_utf8'].encode();b=md['after']['whole_utf8'].encode();old_manifest=json.loads(a);manifest=json.loads(b)
    need(pin(a)==ident(md['before'])and pin(b)==ident(md['after'])and enc(old_manifest)==a and enc(manifest)==b,'canonical whole manifest endpoints')
    x=copy.deepcopy(old_manifest);mtrace=[]
    for e in md['edits']:
        need(pin(enc(x))==e['whole_before'],'whole manifest preimage');v=x
        for k in e['path'][:-1]:v=v[k]
        k=e['path'][-1];need((k in v)==e['existed'],'exact manifest field presence')
        if e['existed']:need(v[k]==e['before_value'],'exact manifest field preimage')
        v[k]=copy.deepcopy(e['after_value']);need(pin(enc(x))==e['whole_after'],'whole manifest stage');mtrace.append(dict(path=e['path'],whole_before=e['whole_before'],whole_after=e['whole_after']))
    need(enc(x)==b==loaded['prepared/CURRENT_ASSETS.json'],'complete manifest forward')
    for e in reversed(md['edits']):
        need(pin(enc(x))==e['whole_after'],'whole manifest reverse preimage');v=x
        for k in e['path'][:-1]:v=v[k]
        k=e['path'][-1];need(v[k]==e['after_value'],'exact reverse manifest field')
        if e['existed']:v[k]=copy.deepcopy(e['before_value'])
        else:del v[k]
        need(pin(enc(x))==e['whole_before'],'whole manifest reverse stage')
    check('all6 manifest edits exact bidirectional reconstruction',len(md['edits'])==6 and enc(x)==a,mtrace)
    C0=source_definitions(old_core);C1=source_definitions(core);T0=source_definitions(old_task,True);T1=source_definitions(task,True)
    need(set(C0)==set(C1)and set(T0)==set(T1),'no removed or added original source definitions')
    cchanged=sorted(n for n in C0 if C0[n]!=C1[n]);tchanged=sorted(n for n in T0 if T0[n]!=T1[n])
    check('exact four changed Core definitions',cchanged==['_verify','bind_current','positioned_union_inverse','three_original_groups'])
    check('exact two changed Task methods',tchanged==['CoreGroupTask._complete_original','CoreGroupTask.child'])
    preserved_core=[dict(name=n,**pin(C1[n]))for n in C1 if C0[n]==C1[n]];preserved_task=[dict(name=n,**pin(T1[n]))for n in T1 if T0[n]==T1[n]]
    dr=json.loads(loaded['prepared/DERIVATION_REPORT.json']);tr=json.loads(loaded['prepared/TASK_DERIVATION_REPORT.json'])
    check('all19 Core complete definitions independently equal',len(preserved_core)==19 and preserved_core==dr['all_other_complete_functions'])
    check('all29 Task complete functions and methods independently equal',len(preserved_task)==29 and preserved_task==tr['unchanged_functions_and_methods'])
    check('whole original supervision collection cleanup and Graph/ThreeGroup bodies retained',all(C0[n]==C1[n]for n in('source_cgroup','source_memory','GraphTask','ThreeGroupTask','verify'))and all(T0['CoreGroupTask.'+n]==T1['CoreGroupTask.'+n]for n in('__init__','authorize','group_members','wait','collection_plan','complete','cleanup')))
    cc=constants(core);tc=constants(task);getter=cc['CURRENT_GETTER_CONTRACT_TEXT'].encode();gc=constants(getter)
    check('whole embedded Getter55543 exact identity and original26969 prefix',pin(getter)==cc['CURRENT_GETTER_CONTRACT_PIN']==dict(bytes=55543,sha256='ea1ac61cc43275f4e2380ff13ab3b1fd6bdc9af0f293597afb7fa837a72d2016')and pin(getter[:26969])==gc['CI147_PINS']['original_contract'])
    check('same exact source unit and manifest in both modules',cc['CURRENT_UNIT']==tc['UNIT']==manifest['source_unit']=='heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service'and cc['CURRENT_MANIFEST']==tc['CURRENT_MANIFEST']==pin(b))
    task_resource=next(n.value for n in ast.parse(task).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='RESOURCE'for t in n.targets))
    task_resource=eval(compile(ast.Expression(task_resource),'<literal resource>','eval'),{'dict':dict})
    check('original180 seconds and2GiB unchanged resource expression',task_resource==manifest['resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648))
    allrows=rows(manifest);priorrows=rows(old_manifest['owner'])
    check('complete53 unique input rows 149567882bytes and138roles',len(allrows)==53 and sum(r['bytes']for r in allrows.values())==149567882 and 85+len(allrows)==138)
    check('all prior Owner files decoded identities and130/134 layer data unchanged',all(manifest['owner'][k]==old_manifest['owner'][k]for k in('files','decoded','current_layer','current134_layer'))and all(allrows[k]==v for k,v in priorrows.items()))
    check('entire original client metadata remains unchanged',manifest['client']==old_manifest['client'])
    mapped=json.loads(loaded['prepared/EXACT_NEW_ASSET_ROWS.json']);newraw={};newread=[]
    for r in mapped['rows']:
        raw=stable_read(Path(r['local_path']));need(pin(raw)==ident(r['virtual']),'whole new declared asset '+r['role']);newraw[r['role']]=raw;newread.append(dict(role=r['role'],virtual=r['virtual'],actual_local_path=r['local_path'],**pin(raw)))
    check('all10 explicitly mapped new asset bytes independently read',len(newraw)==10,newread)
    layer=manifest['owner']['current147_layer'];need(set(layer)=={'relation','semantic','union','current','difference','source_relation','previous_physical'},'exact seven current147 inputs')
    for role,key in [('OWNER147_CHAIN_RELATION.py','relation'),('CURRENT_SEMANTIC_VIEW.hepta','semantic'),('OWNER147_UNION_SPEC.json','union'),('COMPLETE_SOURCE_RELATION.json','source_relation'),('PREVIOUS_PHYSICAL_1cf8.hepta','previous_physical')]:need(pin(newraw[role])==ident(layer[key]),'same current147 asset roles '+role)
    for role,key in [('COMPLETE_OWNER147_RETURNED.json','current'),('COMPLETE_OWNER134_TO147_DIFFERENCE.json','difference')]:
        packed=newraw[role+'.zlib'];need(pin(packed)==ident(layer[key]['compressed']),'whole compressed asset');decoded=decode_single(packed,layer[key]['decoded']);need(decoded==newraw[role],'exact decoded original bytes')
    envelope=json.loads(loaded['prepared/COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib.exact-envelope.json']);packed=base64.b64decode(envelope['data_base64'],validate=True)
    check('full21102 binary envelope and184034 decoded difference exact',packed==newraw['COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib']and pin(packed)==ident(envelope['source'])and envelope['original_historical_compression_claimed']is False)
    check('same semantic source in Getter Owner and Adjoint',pin(newraw['CURRENT_SEMANTIC_VIEW.hepta'])==gc['CI147_PINS']['semantic']==ident(manifest['adjoint']['inputs']['current_semantic_runtime']))
    ac=constants(newraw['ADJOINT_CURRENT147_RELATION.py']);av=eval(compile(ast.Expression(next(n.value for n in ast.parse(newraw['ADJOINT_CURRENT147_RELATION.py']).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='CURRENT_SEMANTIC'for t in n.targets))),'<adjoint pin>','eval'),{'dict':dict})
    check('Adjoint constant binds same full semantic bytes',av==pin(newraw['CURRENT_SEMANTIC_VIEW.hepta'])and pin(newraw['ADJOINT_CURRENT147_RELATION.py'])==ident(manifest['adjoint']['relation']))
    # Recompute the entire position-sensitive inverse independently from the byte streams.
    semantic=newraw['CURRENT_SEMANTIC_VIEW.hepta'];union=json.loads(newraw['OWNER147_UNION_SPEC.json']);baseline=stable_read(Path(args.semantic_root)/'original-owner-inputs-v2/OWNER_BASELINE.original.hepta')
    expected=json.loads(loaded['prepared/COMPLETE147_POSITIONAL_SOURCE_PROOF.json']);need(pin(baseline)==expected['whole_before']and pin(semantic)==expected['whole_after'],'full original/current source endpoints')
    need(len(union['functions'])==147 and len(union['new_helpers'])==14,'complete147+14 union')
    x=semantic;steps=[]
    for name,r in union['functions'].items():
        a=r['before']['text'].encode();b=r['after']['text'].encode();need(pin(a)==ident(r['before'])and pin(b)==ident(r['after'])and x.count(b)==1,'entire function occurrence '+name)
        at=x.index(b);nxt=x[:at]+a+x[at+len(b):];steps.append(dict(kind='function',name=name,offset=at,before=pin(x),after=pin(nxt),removed=pin(b),inserted=pin(a)));x=nxt
    helper_positions=[]
    for name,r in union['new_helpers'].items():
        body=r['text'].encode();need(pin(body)==ident(r)and x.count(body)==1,'entire helper occurrence '+name);helper_positions.append((x.index(body),name,body))
    for at,name,body in sorted(helper_positions,reverse=True):
        need(x[at:at+len(body)]==body,'real original helper position');nxt=x[:at]+x[at+len(body):];steps.append(dict(kind='helper',name=name,offset=at,before=pin(x),after=pin(nxt),removed=pin(body)));x=nxt
    need(x==baseline,'every entire byte reverses to original4456 baseline')
    for s in reversed(steps):
        need(pin(x)==s['after'],'whole reverse replay stage');at=s['offset'];name=s['name']
        if s['kind']=='helper': body=union['new_helpers'][name]['text'].encode();x=x[:at]+body+x[at:]
        else:
            a=union['functions'][name]['before']['text'].encode();b=union['functions'][name]['after']['text'].encode();need(x[at:at+len(a)]==a,'exact full replay function');x=x[:at]+b+x[at+len(a):]
        need(pin(x)==s['before'],'whole replay stage identity')
    actual=dict(steps=steps,whole_before=pin(baseline),whole_after=pin(semantic),full_forward_inverse=True,helper_positions_not_assumed_to_be_at_tail=True)
    check('all161 positional source steps and full15713632byte forward replay exactly equal published proof',x==semantic and actual==expected and enc(actual)==loaded['prepared/COMPLETE147_POSITIONAL_SOURCE_PROOF.json'])
    # Evaluate only the exact production Boolean guards, with clearly synthetic records.
    guards={}
    for n in ast.walk(ast.parse(task)):
        if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='need'and len(n.args)==2 and isinstance(n.args[1],ast.Constant):
            label=n.args[1].value
            if label in ('complete current original-population model contract','complete actual current Core endpoint and population','complete additional current getter population and exact bounded-contract controllers'):guards[label]=n.args[0]
    need(len(guards)==3,'both current population and Getter guards')
    controller=pin(getter);vm_model_pin={'bytes':3219,'sha256':'7041e448e70922055981fc4507dc8845319bf95730435c890ab26571cd662cf1'}
    sample=dict(status='PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS',all_original_populations_retained=True,all_original_population_results_compared=True,all_verifier_callables_original=False,original_owner_adjoint_getter_graph_callables_unchanged=True,owner_function_rows=147,owner_helper_rows=14,current_function_count=4470,physical_runtime=manifest['physical_runtime'],exact32_projected_runtime=pin(semantic),integer_getter=dict(current_states=4640,current_mutations=3,current_helper_bounded_contract_explicit=True,current_copy54_bounded_states=2640,current_copy54_guard_rejections=15,current_checked_intrinsic_rejections=5,whole_getter_readonly_claimed=False,current_contract_controller=controller,current_derived_verifier=vm_model_pin))
    self=types.SimpleNamespace(expected_core_physical=manifest['physical_runtime'],expected_semantic=pin(semantic))
    def admits(label,obj):return eval(compile(ast.Expression(guards[label]),'<unaltered production guard>','eval'),{'core':obj,'self':self})
    for label in guards:check('production guard synthetic positive: '+label,admits(label,sample)is True)
    negative_guards=[]
    for label in list(guards)[:]:
        if 'getter' in label:variants=[('current_states',4639),('current_mutations',2),('current_helper_bounded_contract_explicit',False),('current_copy54_bounded_states',2639),('current_copy54_guard_rejections',14),('current_checked_intrinsic_rejections',4),('whole_getter_readonly_claimed',True),('current_contract_controller',dict(controller,sha256='0'*64)),('current_derived_verifier',dict(vm_model_pin,sha256='0'*64))]
        else:variants=[('owner_function_rows',134),('owner_function_rows',146),('owner_function_rows',148),('owner_helper_rows',13),('owner_helper_rows',15),('current_function_count',4469)]
        for key,value in variants:
            c=copy.deepcopy(sample);target=c['integer_getter']if 'getter'in label else c;target[key]=value
            need(admits(label,c)is False,'exact production guard negative '+label+' '+key);negative_guards.append(dict(label=label,key=key,replacement=value,rejected=True))
    check('independent child and parent reject wrong147/14 counts and every bounded Getter scope mutation',len(negative_guards)==21,negative_guards)
    gcalls={n.name:{x.func.id for x in ast.walk(n)if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)}for n in ast.parse(getter).body if isinstance(n,ast.FunctionDef)}
    check('current Getter calls full prior verify current matrix trace comparison copy54 and checked intrinsic controls',{'verify','ci_trace_relation','ci_copy54_controls','ci_checked_intrinsic_controls'}<=gcalls['verify_current147'])
    need(b'whole_getter_readonly_claimed=False' in getter and b'publication_or_acquisition_heap_effects_not_claimed=True' in getter,'explicit bounded cut scope')
    check('copy54 is excluded from claimed read-only closure and retains publish/acquire cuts',b'graph_gradient_and_reference_callees_are_opaque=True'in getter and b'new_copy54_body_equated_with_old_fallback=False'in getter and b'valid_Owner_heap_reachability_not_claimed=True'in getter)
    contract=json.loads(loaded['prepared/COMPONENT_CONTRACT.json']);observed=json.loads(loaded['prepared/ACTUAL_PURE_VALIDATION_REPORT.json'])
    check('prepared-only and no execution qualification in both reports',contract['Core_bind_current_executed']is False and contract['full_SOURCE_admission']is None and contract['original32_admission']is None and contract['native_execution']is False and observed['original_model_executed']is False and observed['Core_bind_current_executed']is False and observed['H_started']is False and observed['terminal_predicate_fixtures_are_synthetic']is True)
    check('published prior pure result retains all114 checks and exact report binding',observed['check_count']==len(observed['checks'])==114 and contract['actual_pure_validation']==pin(loaded['prepared/ACTUAL_PURE_VALIDATION_REPORT.json'])and all(c['status']in('PASS','PASS_REJECTED')for c in observed['checks']))
    report=dict(schema='heptatorch.core147.independent-whole-source-review.v1',status='PASS_INDEPENDENT_PREPARED_BYTES_AND_PURE_BOUNDARIES_ONLY',source_ledger=dict(git_sha='a6878e5541b6217a463a34b070dcb1296e2096da',**pin((root/'INPUT_LEDGER.json').read_bytes())),input_files=L['files'],all29_git_local_bytes_equal=True,checks=checks,check_count=len(checks),whole_source_replays=replays,manifest_replay=mtrace,preserved19_core_definitions=preserved_core,preserved29_task_methods=preserved_task,whole_current147_positional_proof=pin(enc(actual)),position_steps=len(steps),all_input_asset_rows=[allrows[k]for k in sorted(allrows)],synthetic_terminal_guards=True,negative_guard_count=len(negative_guards),core_bind_current_executed=False,original_model_executed=False,source_executed=False,H_calls=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None,remaining_integration=contract['pending'],review_local_limits=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),original_source_resources=contract['original_SOURCE'],elapsed_seconds=time.monotonic()-clock,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    with out.open('xb')as f:f.write(enc(report))
    print(json.dumps({k:report[k]for k in('status','check_count','position_steps','negative_guard_count','elapsed_seconds','cpu_seconds','maxrss_kib')},sort_keys=True),flush=True)

if __name__=='__main__':main()
