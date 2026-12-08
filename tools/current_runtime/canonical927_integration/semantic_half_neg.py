"""Ten exact historical Half unary controls, with actual Torch expected bytes.

The owner/lifetime comparator is mechanically derived from the prior ReLU
successor. All original371 negation cases, their expected bytes, and all46
control positions stay in the original runner.
"""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def require(ok,message):
    if not ok:raise ValueError(message)

def module(path,name,inputs,expected=None):
    inputs.bind(path,expected)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    require(Path(value.__file__).resolve(strict=True)==path.resolve(strict=True),'actual bound successor file')
    return value

def expected(reference,value):
    return {key:reference['blob'](item) if key in ('logical','storage') else item
            for key,item in value.items() if key not in ('tensor_identity','storage_identity')}

def read_reference(root,inputs):
    root=Path(root).resolve(strict=True)
    this=inputs.bind(Path(__file__).resolve())
    proof=json.loads(inputs.bind(HERE/'half-neg-comparator-derivation.json'))
    require(proof['whole_function_inverse_exact'] is True and proof['numeric_expected_values_computed'] is False,
            'explicit unchanged-owner comparator derivation')
    donor_path=root/proof['donor_path']
    actual_donor=inputs.bind(donor_path)
    if sha(actual_donor)==proof['donor_file_sha256']:
        donor=actual_donor
        donor_inverse=dict(schema='heptatorch.canonical933.unchanged-comparator-donor.v1',
            actual_source_sha256=sha(actual_donor),original_sha256=sha(donor),
            whole_file_inverse_exact=True,stages=0,native_execution_performed=False)
    else:
        admission=module(root/'tools/current_runtime/canonical933_admission/runtime.py',
            'half_neg_comparator_donor_current_admission',inputs)
        donor,donor_inverse=admission.restore_observer(proof['donor_path'],actual_donor,inputs.bind)
        require(donor_inverse['whole_file_inverse_exact'] is True
            and donor_inverse['native_execution_performed'] is False,
            'complete registered actual-to-original donor metadata inverse without numerical credit')
    require(sha(donor)==proof['donor_file_sha256'],
        'immutable original complete comparator donor after explicit metadata restoration')
    def body(raw):
        node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=='compare')
        return b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    original,derived=body(donor),body(this)
    require(body(actual_donor)==original,
        'the actual current donor comparator body is byte-identical; only its metadata may change')
    require(sha(original)==proof['donor_function_sha256'] and sha(derived)==proof['derived_function_sha256'],
            'actual comparator and donor bytes equal their retained derivation')
    restored=derived
    for change in reversed(proof['unique_replacements']):
        before,after=change['before'].encode(),change['after'].encode()
        require(restored.count(after)==change['count'],'exact comparator inverse site count')
        restored=restored.replace(after,before)
    require(restored==original,'every original owner assertion and release statement restored byte for byte')
    reader=module(HERE/'semantic_reference_reader.py','half_neg_semantic_reference_reader',inputs)
    reference=reader.read_locator(root,inputs)
    cases=module(root/'tests/half_neg/cases.py','half_neg_semantic_old_cases',inputs,
                 '643da7cd50f0b9364444bac11a091b99b1fd6670b91979dca40e3227ee07cd69')
    require(len(cases.CASES)==371 and [i for i,spec in enumerate(cases.CASES) if spec.get('controls')]==[369,370],
            'all original371 recipes and exact two original control rows')
    controls={};labels=[]
    for index,dtype in ((369,5),(370,6)):
        for operation in (11,12,13,14,15):
            row=reference['half_neg'][index,operation];literal=row['spec'];original=cases.CASES[index]
            require(original['name']=='successor-unsupported-half%d-neg'%dtype
                and original['operation']=='neg' and original['input']['dtype']==dtype
                and original['input']['shape']==[2] and original['input']['strides'] is None
                and original['input']['storage_count']==2 and original['input']['offset']==0
                and original['input']['words']==literal['words']
                and cases.raw_input(original['input'])==reference['blob'](row['input']['logical']),
                'whole old operand, bit pattern and unary opcode maps to its independently observed successor')
            mapping=dict(group='half_neg',label=literal['label'],original_case_index=index,
                original_case_name=original['name'],reference_case_index=row['index'],opcode=3,
                operation=operation,native_dtype=dtype,shape=[2],strides=None,storage_offset=0,
                storage_count=2,element_size=2,raw_input_bytes=4,
                raw_input_sha256=sha(cases.raw_input(original['input'])),
                original_recipe_sha256=sha((json.dumps(original,sort_keys=True,separators=(',',':'))+'\n').encode()))
            controls[index,operation]=dict(original_spec=original,row=row,mapping=mapping);labels.append(literal['label'])
    require(len(controls)==10,'all and only ten original unary slots')
    return dict(reference,controls=controls,labels=labels,comparator_derivation=proof,
        comparator_donor_source_inverse=donor_inverse,
        actual_comparator_donor_sha256=sha(actual_donor))

def compare(n, row, source, negation, generator, reference, operation):
    """Execute the original request and observe its explicit numerical successor."""
    from numeric_predicates.native import Memory
    require((row['index'], operation) in reference['controls'], 'only an admitted original Half unary control')
    selected = reference['controls'][row['index'], operation]
    require(row['spec'] == selected['original_spec'], 'complete original negation recipe identity')
    successor, mapping = selected['row'], selected['mapping']
    original, _ = n.tensor(source)
    negated, _ = n.tensor(negation)
    n.check('original selected-unary operand equals actual independent Torch Half unary input',
            original, expected(reference, successor['input']))
    n.check('the same input also equals the original Torch negation input', original, n.expected(row['input']))
    rng = n.one(63, generator)['payload']
    n.check('complete Generator bytes before the original Half unary control', len(rng), 5056)
    request = n.wire.packet([(3, operation, source)])
    exact = b'HTORCH03'+struct.pack('<3Q', 1, 96, 0)+struct.pack('<8Q', 3, operation, source, 0, 0, 0, 0, 0)
    n.check('complete original selected-unary request envelope, capability and padding', request, exact)
    status, records, before, after = n.issue(request)
    n.check('original unary-selected-unary refusal now matches actual Torch Half unary success', status, 0)
    n.check('the original Half unary request returns one matching opcode', [item['opcode'] for item in records], [3])
    before_memory, after_memory = Memory(before['bytes']), Memory(after['bytes'])
    source_node, negation_node = before_memory.node(source), before_memory.node(negation)
    n.check('Half unary preserves all84 original source descriptor words', after_memory.node(source), source_node)
    n.check('Half unary preserves all84 live negation descriptor words', after_memory.node(negation), negation_node)
    n.check('Half unary allocates only one fresh Tensor, Storage and Version',
            [new-old for old, new in zip(before_memory.live_counts(), after_memory.live_counts())],
            [1, 1, 1, 0, 0, 0, 0, 0])
    result = records[0]['value']
    actual, node = n.tensor(result)
    n.check('all original-control Half unary bytes and metadata equal actual Torch',
            actual, expected(reference, successor['result']))
    n.check('Half unary owns fresh Tensor Storage Version identities independent of both live tensors',
            [result not in (source, negation), node[27] not in (source_node[27], negation_node[27]),
             node[28] not in (source_node[28], negation_node[28])], [True]*3)
    no_edges = (32, 40, 48, 56, 72, 80, 88, 176, 184, 248, 280, 288, 296, 312, 360,
                384, 392, 400, 408, 584, 592, 600, 608, 616, 624, 640, 648, 656, 664)
    n.check('Half unary retains no AD Saved input or view edges',
            [node[offset//8] for offset in no_edges], [0]*len(no_edges))
    n.one(41, result)
    released = Memory(n.s.owner()['bytes'])
    n.check('Half unary-result release restores every original live object count',
            released.live_counts(), before_memory.live_counts())
    n.check('Half unary-result release preserves all84 original source words', released.node(source), source_node)
    n.check('Half unary-result release preserves all84 original negation words', released.node(negation), negation_node)
    n.check('both complete original tensors survive Half unary-result release',
            [n.tensor(source)[0], n.tensor(negation)[0]], [original, negated])
    n.check('all complete Generator bytes survive Half unary and result release', n.one(63, generator)['payload'], rng)
    n.check('original owner audit after releasing the Half unary successor', n.one(53)['value'], 1)
    return dict(mapping, original_expected_status=7, actual_status=status,
        original_request_bytes=len(request), original_request_sha256=sha(request),
        original_request_hex=request.hex(), actual_source_capability=source,
        reference_sha256=reference['report_sha256'], elements=actual['numel'],
        result_logical_bytes=len(actual['logical']), result_logical_sha256=sha(actual['logical']),
        result_storage_bytes=len(actual['storage']), result_storage_sha256=sha(actual['storage']),
        fresh_tensor_storage_version=True, complete_source_and_negation_preserved=True,
        complete_generator_preserved=True, result_released=True,
        all_other_original_control_slots_retained=True, host_expected_values_computed=False)



def qualify_successors(reference,records):
    require([record['label'] for record in records]==reference['labels'] and len(records)==10,
            'all ten exact old unary requests physically replayed in original order')
    for record,key in zip(records,reference['controls']):
        mapping=reference['controls'][key]['mapping']
        require(all(record[name]==value for name,value in mapping.items())
            and record['original_expected_status']==7 and record['actual_status']==0
            and record['elements']==2 and record['reference_sha256']==reference['report_sha256'],
            'each full literal/request mapping and actual expected observation remains bound')
    return dict(original_cases=371,original_control_slots=46,new_explicit_numerical_successors=10,
        previous_explicit_relu_successors=2,retained_other_slots=34,bitwise_elements=20,
        planned_added_native_frames=190,planned_added_owner_reads=60,records=records,
        reference_sha256=reference['report_sha256'],reference_locator_sha256=reference['locator_sha256'],
        reference_case_sha256=reference['case_sha256'],reference_admission=reference['admission'],
        comparator_donor_source_inverse=reference['comparator_donor_source_inverse'],
        actual_comparator_donor_sha256=reference['actual_comparator_donor_sha256'],
        original_inputs_and_wire_requests_preserved=True,all_original_EOF_checks_retained=True,
        all_original371_numerical_expected_results_preserved=True,physical_replay=True,
        host_expected_values_computed=False)
