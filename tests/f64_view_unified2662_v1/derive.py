"""Explicit current-image version of original F64 view1124 admission and controls."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_PATH='tests/f64_view_unified2662_v1/entry.py'
FAMILY='f64_view'
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def functions(raw):
    source=raw.decode();lines=source.splitlines(keepends=True)
    return {node.name:''.join(lines[node.lineno-1:node.end_lineno]).encode() for node in ast.parse(source).body
        if isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))}
def apply(raw,changes):
    source=raw.decode()
    for before,after,count in changes:
        need(before and after and before!=after and source.count(before)==count and after not in source,
             'whole counted source substitution')
        source=source.replace(before,after)
    inverse=source
    for before,after,count in reversed(changes):
        need(inverse.count(after)==count,'whole source inverse cardinality')
        inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,'complete original source recovered')
    derived=source.encode();ast.parse(derived)
    return derived,dict(original=identity(raw),derived=identity(derived),whole_inverse_equal=True,
        edits=[dict(before=a,after=b,count=n) for a,b,n in changes])
def derive():
    lock=json.loads((HERE/'source-lock.json').read_bytes());result={};proof={}
    for role in ('run','native'):
        raw=(HERE/('basis-'+role+'.py')).read_bytes()
        need(identity(raw)==lock['basis'][role],'whole frozen original F64 view source')
        original=functions(raw)
        if role=='run':
            changes=[
                (original['profile'].decode(),'def profile(repository,build,build_sha,inputs):\n    return EXACT_BUILD_PROFILE(repository,build,build_sha,inputs)',1),
                ("SOURCE = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'","SOURCE = EXACT_SOURCE",1),
                ("IMAGE = '083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5'","IMAGE = EXACT_IMAGE",1),
                ('heptatorch.public-f64-view.native.v1','heptatorch.public-f64-view.unified2662.native.v1',2),
                ('heptatorch.public-f64-view.physical.v1','heptatorch.public-f64-view.unified2662.physical.v1',1),
                ('process = custody.supervise(supervisor, argv, execution, 300, ROOT, inputs.bind)',
                 'process = EXACT_REFERENCE_LEASE(custody, supervisor, argv, execution, 300, ROOT, inputs.bind)',1),
                ('rank_capacity=4, no_AD_only=True,',
                 'rank_capacity=4, no_AD_tensor_cases_only=True, AD_factory_control_is_native_structure_only=True,',1)]
            allowed={'profile','qualify','main'}
        else:
            old="""    cfg = struct.pack('<8Q', 1, 1, 2, 0, 0, 0, 160, 16)
    refused(n.wire.packet([(97, 4, n.wire.Payload(cfg + raw_input(spec['base'])))]),
            5, 'original public F64 requires-grad refusal retained')"""
            new="""    cfg = struct.pack('<8Q', 1, 1, 2, 0, 0, 0, 160, 16)
    actual, records, _, _ = n.issue(n.wire.packet([(97, 4, n.wire.Payload(cfg + raw_input(spec['base'])))]))
    n.check('explicit current-image F64 AD factory structural acceptance', actual, 0)
    n.check('one actual public AD leaf capability', [record['opcode'] for record in records], [97])
    leaf = records[0]['value']
    n.check('complete AD leaf metadata and literal original input words',
            n.tensor(leaf)[0], dict(n.expected(row['stages'][0]['tensors']['root']), requires_grad=True))
    n.one(41, leaf)
    n.check('independent view-control input unchanged after AD leaf release', n.tensor(root)[0], before)
    controls += 1"""
            half_old="""    for dtype in (5, 6):
        reduced = n.create(dtype, [1], b'\\0\\0')
        refused(view_packet(n.wire, reduced, dict(shape=[1], strides=[1], offset=0)),
                7, 'original Half/BF16 direct-view refusal retained')
        n.one(41, reduced)"""
            half_new="""    for dtype in (5, 6):
        reduced = n.create(dtype, [1], b'\\0\\0')
        reduced_before, reduced_node = n.tensor(reduced)
        literal = dict(dtype='torch.float16' if dtype == 5 else 'torch.bfloat16',
                       element_size=2, shape=[1], strides=[1], numel=1,
                       storage_bytes=2, storage_offset=0, version=0,
                       requires_grad=False, is_leaf=True, is_view=False,
                       history_present=False, retains_grad=False, logical=b'\\0\\0', storage=b'\\0\\0')
        n.check('entire literal Half/BF16 native structural input', reduced_before, literal)
        actual, records, _, _ = n.issue(view_packet(n.wire, reduced, dict(shape=[1], strides=[1], offset=0)))
        n.check('current Half/BF16 direct-view structural acceptance', actual, 0)
        n.check('one matching typed direct-view capability', [record['opcode'] for record in records], [111])
        view = records[0]['value']
        observed, view_node = n.tensor(view)
        n.check('whole typed-view geometry and literal raw bytes', observed, dict(literal, is_view=True))
        n.check('same live Storage and Version objects', view_node[27:29], reduced_node[27:29])
        n.one(41, reduced)
        observed_after, node_after = n.tensor(view)
        n.check('whole view metadata and bytes survive public base release', observed_after, observed)
        n.check('all84 view descriptor words unchanged after base release', node_after, view_node)
        n.one(41, view)
        controls += 1"""
            changes=[
                (half_old,half_new,1),
                ("struct.pack('<8Q', 125, wire.reference(2), 0, 0, 0, 0, 0, 0)",
                 "struct.pack('<8Q', 18446744073709551615, wire.reference(2), 0, 0, 0, 0, 0, 0)",1),
                ('(125, root)','(18446744073709551615, root)',1),
                (old,new,1),
                ('return dict(controls=controls, complete_owner_rollback=True, complete_mapping_rollback=True,\n'
                 '                F64_command69_and_AD_refusals_retained=True, private3_Half_BF16_refusals_retained=True,',
                 'return dict(controls=controls, refused_controls_have_complete_owner_rollback=True, complete_mapping_rollback=True,\n'
                 '                F64_command69_refusal_retained=True, current_AD_factory_structural_acceptance=True,\n'
                 '                AD_factory_control_is_native_structure_only=True, private3_refusal_retained=True,\n'
                 '                Half_BF16_direct_view_structural_acceptance=True, Half_BF16_control_is_native_structure_only=True,',1)]
            allowed={'factory_view_packet','packet_controls'}
        cooked,row=apply(raw,changes);after=functions(cooked)
        need(set(after)==set(original),'entire original function population retained')
        changed=[n for n in original if original[n]!=after[n]]
        need(set(changed)==allowed,'only declared admission and control functions changed')
        for name in ('compare','known_incompatibility','OwnerModel','allocation_control','audit_fault_control','recipes','references','execute_plan'):
            if name in original:need(original[name]==after[name],'unchanged whole numerical/Owner/lifetime function '+name)
        row.update(changed_functions=changed,all_other_functions_byte_identical=[n for n in original if original[n]==after[n]])
        result[role]=cooked;proof[role]=row
    proof.update(schema='heptatorch.f64-view.unified2662.whole-source-inverse.v1',family=FAMILY,
        cases=1124,sessions=1175,original_cases=188,empty_cases=841,wide_cases=20,offset_cases=75,
        original_unknown_opcode=125,new_unknown_opcode=(1<<64)-1,unknown_error4_unchanged=True,
        original_AD_factory_expected_status=5,current_AD_factory_expected_status=0,
        AD_factory_scope='native structural metadata/input-bit control only; not an additional Torch comparison',
        Half_BF16_original_expected_status=7,Half_BF16_current_expected_status=0,
        Half_BF16_scope='two native structural alias/lifetime controls; not additional Torch comparisons',
        protocol_refusals=16,protocol_structural_successes=3,
        original_tensor_populations_and_predicates_unchanged=True,original_Owner_lifetime_resource_predicates_unchanged=True,
        original_reference_producers_unchanged=True,original_failure_records_unchanged=True,
        old_controls_reclassified=False,prior_image_qualification_transferred=False)
    return result,proof
def derive_custody():
    lock=json.loads((HERE/'source-lock.json').read_bytes());raw=(HERE/'basis-custody.py').read_bytes()
    need(identity(raw)==lock['custody'],'whole original fixed reference custody source')
    changes=[
        ("signbit=script_relative=='tests/signbit/reference.py'",
         "signbit=script_relative=='tests/signbit/reference.py'\n    require(script_relative==EXACT_REFERENCE_PATH and allow is False and report['production_oracle_qualified'] is True,'exact strict F64 view reference role')",1),
        ("parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))",
         'parent_script==bind(repo/EXACT_PARENT_PATH)',1),
        ("parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))",
         "parent['script']['path']==paths['repository']+'/'+EXACT_PARENT_PATH and EXACT_PARENT_VERIFY(parent,repo,bind)",1)]
    cooked,proof=apply(raw,changes);before=functions(raw);after=functions(cooked)
    need(set(before)==set(after) and [n for n in before if before[n]!=after[n]]==['read'],'only original parent-role adapter changes')
    need(before['read_reference']==after['read_reference'],'all eleven normalized reference predicates unchanged')
    proof.update(changed_functions=['read'],normalized_core_reader_byte_identical=True,
        actual_reference_producer_and_helper_unchanged=True,exact_parent_source_argv_pid_flags_checked=True)
    return cooked,proof
