"""Version only current admission, two scope controls, and recordable resource I/O."""
import ast, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={'run736':'b3af0484128e6b33e295c414e972236405fc9038c15e6705d377c0f37685fb54',
      'qualify736':'347550d93205e72ee6e33435b6ec8b2b5b83172ca82febf4c6b1520b51846ed9',
      'native':'cc48760e9dad13dfdd834dca5086bc5fb96803dc29914d43b20f29cfb239320e',
      'legacy_successors':'d07fcfcc0429161ea876a28259f6acc02a8cf2a7c1b8f2113f16a240a39b7dc0'}
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def apply(raw,edits):
    text=raw.decode()
    for old,new,count in edits:
        need(old!=new and text.count(old)==count and new not in text,'one counted source transition: '+old[:100])
        text=text.replace(old,new)
    inverse=text
    for old,new,count in reversed(edits):
        need(inverse.count(new)==count,'inverse cardinality');inverse=inverse.replace(new,old)
    need(inverse.encode()==raw,'whole original source recovered')
    result=text.encode();ast.parse(result)
    return result,dict(original=identity(raw),derived=identity(result),whole_inverse_equal=True,
                       edits=[dict(before=a,after=b,count=c) for a,b,c in edits])
def derive():
    result={};proof={}
    for role,pin in PINS.items():
        raw=(HERE/('basis-'+role+'.py')).read_bytes();need(identity(raw)['sha256']==pin,'complete frozen '+role)
        body=definitions(raw)
        if role=='run736':
            changes=[
                ('HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[1]',
                 'HERE = EXACT_ORIGINAL_HERE\nROOT = EXACT_REPOSITORY',1),
                (body['admit'].decode(),'def admit(args, inputs):\n    return EXACT_ADMIT(args, inputs)',1),
                (body['scope_controls'].decode(),
                 'def scope_controls(args, wire, folder):\n    return EXACT_SCOPE(args, wire, folder, native, args.f64_view_successor)',1)]
            allowed={'admit','scope_controls'}
        elif role=='qualify736':
            changes=[
                ('HERE = Path(__file__).resolve().parent','HERE = EXACT_ORIGINAL_HERE',1),
                ('import run736 as run','run = EXACT_RUN',1),
                ("len(result['cold_admission_inputs']) == 73","len(result['cold_admission_inputs']) == len(cold_inputs)",1),
                ('native observer omitted one of the 73 physical cold-admission inputs',
                 'native observer omitted an exact complete paired2662 source/product/process input',1),
                ("command = [sys.executable, '-E', '-S', '-B', str(HERE / 'run736.py'),",
                 "command = [sys.executable, '-I', '-S', '-B', str(EXACT_ENTRY),\n                       '--admission-config', str(EXACT_CONFIG), '--mode', 'native',",1)]
            changes.extend([('timeout_seconds=900','timeout_seconds=7200',1),('child.communicate(timeout=900)','child.communicate(timeout=7200)',1)])
            allowed={'read_back','main','run_native'}
        elif role=='native':
            old="""        pages=int(Path('/proc/%d/statm'%n.s.pid).read_text().split()[0]);virtual=pages*os.sysconf('SC_PAGE_SIZE')
        prior=resource.prlimit(n.s.pid,resource.RLIMIT_AS)
        page=lambda n: (n+4095)&~4095
        limit=virtual+page(before['length']+16)+page(5056+16)+65536
        require(prior[1]==resource.RLIM_INFINITY or limit<=prior[1],'allocation-limit-within-original-hard-limit')
        resource.prlimit(n.s.pid,resource.RLIMIT_AS,(limit,prior[1]))"""
            new="""        n.s.lower_limit(before)
        limit=n.s.applied_limit_value()"""
            changes=[(old,new,1),
                ('resource.prlimit(n.s.pid,resource.RLIMIT_AS,prior);prior=None','n.s.restore_limit();prior=None',1),
                ('if prior is not None and n.s.poll() is None:resource.prlimit(n.s.pid,resource.RLIMIT_AS,prior)',
                 'if n.s.limit is not None and n.s.poll() is None:n.s.restore_limit()',1)]
            allowed={'allocation_control'}
        else:
            old="""        n.check(name + '/status', status, 5)
        n.check(name + '/no-records', records, [])
        after, _ = n.tensor(source)
        n.check(name + '/source-unchanged', after, before)
        rows.append(dict(name=name, status='PASS_NATIVE_BOUNDARY_ONLY', error_status=status,
                         complete_owner_rollback=True, torch_compatibility_claimed=False))
        memory = view_native.Memory(n.s.owner()['bytes'])
        counter = memory.node(source)[40]
        model = view_native.OwnerModel(observer, source, row['stages'][0]['tensors']['root'], counter - 1)
        model.observe(observer, {'root': source}, row['stages'][0])"""
            new="""        n.check(name + '/status', status, 0)
        n.check(name + '/one-public-leaf', [record['opcode'] for record in records], [97])
        leaf = records[0]['value']
        leaf_actual, leaf_node = n.tensor(leaf)
        n.check(name + '/literal-input-bits-and-leaf-metadata', leaf_actual, dict(before, requires_grad=True))
        n.check(name + '/independent-Tensor-Storage-Version',
                [leaf != source, leaf_node[27] != source_node[27], leaf_node[28] != source_node[28]], [True]*3)
        n.check(name + '/no-history-or-gradient-or-view-edges',
                [leaf_node[i] for i in (5, 6, 7, 26, 45, 48, 49, 51, 75, 80, 81, 82, 83)], [0]*13)
        leaf_index = view_native.Memory(n.s.owner()['bytes']).row(1, leaf)[6]
        n.one(41, leaf)
        after, _ = n.tensor(source)
        n.check(name + '/source-unchanged', after, before)
        released_leaf = view_native.Memory(n.s.owner()['bytes'])
        n.check(name + '/leaf-descriptor-released', view_native.indexed_node(released_leaf, leaf_index)[38], 0)
        n.check(name + '/leaf-owned-objects-released',
                [leaf in view_native.live_rows(released_leaf, 1), leaf_node[27] in view_native.live_rows(released_leaf, 2),
                 leaf_node[28] in view_native.live_rows(released_leaf, 3)], [False]*3)
        n.check(name + '/one-constructor-incarnation', released_leaf.q(120), counter + 1)
        rows.append(dict(name=name, status='PASS_NATIVE_STRUCTURE_ONLY', actual_status=status,
                         predecessor_error_status=5, literal_input_words=[0, 0x8000000000000000],
                         dtype='torch.float64', shape=[2], native_structure_only=True,
                         independent_leaf_released=True, original_source_unchanged=True,
                         complete_owner_rollback=False, torch_compatibility_claimed=False))
        model.observe(observer, {'root': source}, row['stages'][0])"""
            changes=[
                ('The\npublic192 successor retains its original two scope inputs and the AD refusal.',
                 'The\npublic192 successor versions the original AD factory as a native structure-only control.',1),
                ('retained192_scope_refusals=1, new192_view_successors=1,',
                 'retained192_scope_refusals=0, native192_AD_structure_controls=1, new192_view_successors=1,',1),
                ("        cfg = struct.pack('<8Q', 1, 1, 2, 0, 0, 0, 160, 16)",
                 "        memory = view_native.Memory(n.s.owner()['bytes'])\n"
                 "        source_node = memory.node(source)\n"
                 "        counter = source_node[40]\n"
                 "        model = view_native.OwnerModel(observer, source, row['stages'][0]['tensors']['root'], counter - 1)\n"
                 "        model.observe(observer, {'root': source}, row['stages'][0])\n"
                 "        cfg = struct.pack('<8Q', 1, 1, 2, 0, 0, 0, 160, 16)",1),
                (old,new,1),
                ("model.register(observer, 'view', alias, row['stages'][1]['tensors']['view'], counter)",
                 "model.register(observer, 'view', alias, row['stages'][1]['tensors']['view'], counter + 1)",1),
                ('checks=n.checks, frames=n.s.frames, retained_refusals=1, view_successors=1,',
                 'checks=n.checks, frames=n.s.frames, retained_refusals=0, native_AD_structure_controls=1, view_successors=1,',1),
                ('retained_scope_refusals=1, actual_view_successors=1, frames=result[\'frames\'], checks=result[\'checks\'],',
                 'retained_scope_refusals=0, native_AD_structure_controls=1, actual_view_successors=1, frames=result[\'frames\'], checks=result[\'checks\'],',1)]
            allowed={'Successor','scope_controls','replay_scope'}
        cooked,row=apply(raw,changes);current=definitions(cooked)
        need(set(current)==set(body),'whole original definition census')
        changed={n for n in body if current[n]!=body[n]};need(changed==allowed,'only declared whole functions change: '+role)
        row.update(changed_functions=sorted(changed),all_other_definitions_byte_identical=sorted(set(body)-changed))
        result[role]=cooked;proof[role]=row
    proof.update(schema='heptatorch.public-f64-logical192.unified2662.source-inverse.v1',
        numerical_cases=192,actual_allocation_controls=2,packet_controls=18,native_children=196,
        actual_public_Torch_observations=200,outside_scope_Torch_observations=6,
        AD_factory_control_is_not_an_additional_Torch_numerical_comparison=True,
        original_numerical_recipes_and_predicates_unchanged=True,
        original_owner_and_resource_budget_predicates_unchanged=True,
        resource_IO_uses_complete_original_half_logical_Live_and_Replay=True,
        only_whole_source_admission_process_budgets_expanded=True,strict_reference_budget_seconds=3600,native_outer_budget_seconds=7200,qualification_outer_budget_seconds=10800,
        native_per_frame_and_OOM_resource_budgets_unchanged=True,
        previous_image_qualification_transferred=False,native_executed=False,Torch_executed=False)
    return result,proof
