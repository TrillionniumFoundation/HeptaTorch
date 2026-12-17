"""Two explicit sqrt successes for the exact original Half-negation control inputs.
The reference retains the original input recipe and identifies its observed
operation separately. Every expected output byte is read from real Torch.
"""
import hashlib
import json
from pathlib import Path
import stat
import struct
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from half_neg.cases import CASES as ORIGINAL_CASES,DTYPES,raw_input,overwrite_words
ORIGINAL_CONTROL_INDICES=(369,370)
assert len(ORIGINAL_CASES)==371 and [i for i,c in enumerate(ORIGINAL_CASES) if c.get('controls')]==list(ORIGINAL_CONTROL_INDICES)
CASES=[ORIGINAL_CASES[i] for i in ORIGINAL_CONTROL_INDICES]
CASE_SHA256=hashlib.sha256((json.dumps(CASES,sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def require(ok,message):
    if not ok:raise ValueError(message)

def read_reference(directory,execution,inputs):
    directory,execution=Path(directory).resolve(strict=True),Path(execution).resolve(strict=True)
    inputs.bind(Path(__file__).resolve())
    report=json.loads(inputs.bind(directory/'report.json'))
    process=json.loads(inputs.bind(execution/'process.json'))
    require(report['schema']=='heptatorch.half-neg.two-sqrt-controls.reference.v1' and report['status']=='OBSERVED_HALF_NEG_TWO_SQRT_CONTROLS'
        and report['cases']==report['expected_cases']==len(report['rows'])==len(CASES)==2
        and report['case_sha256']==CASE_SHA256 and not report['failures']
        and report['observed_operation']=='sqrt' and report['original_control_indices']==[369,370]
        and report['Torch_executed'] is True and report['native_executed'] is False
        and report['host_expected_values_computed'] is False and report['inputs_unchanged'] is True
        and report['rng_unchanged'] is True and report['cpu_capability']=='AVX2'
        and report['requested_cpu_capability']=='avx2' and report['cpu_environment']=='avx2'
        and report['torch_threads']==1,
        'complete fixed-wheel Half negation observation')
    provenance=report['oracle_provenance']
    require(provenance['status']=='PASS' and len(provenance['checks'])==11
        and all(value is True for value in provenance['checks'].values()),'eleven original fixed-wheel checks')
    require(process['started'] is True and process['exit_code']==0
        and process['stdout_EOF'] is True and process['stderr_EOF'] is True
        and process['forced_cleanup'] is False and not process.get('timed_out')
        and not process.get('error') and not process.get('execution_error')
        and not process['cleanup_errors'] and not process['running_descendants_after_cleanup']
        and not process['terminated_process_groups'],'actual clean reference process completion')
    argv=process['argv']
    require(argv[1:]==['-B',str(ROOT/'tests/triangle_write_views_halfneg371_successor_v1/sqrt_reference.py'),'--output',str(directory)]
        and report['actual_process']['argv']==argv and report['actual_process']['pid']==process['pid'],
        'actual reference process argument and PID binding')
    interpreter=Path(argv[0]).resolve(strict=True)
    for channel in ('stdout','stderr'):
        stream=inputs.bind(execution/('runner.'+channel),process[channel+'_sha256'])
        require(len(stream)==process[channel+'_bytes'],'complete reference stream')
    require(inputs.bind(execution/'runner.stderr')==b'','clean reference stderr')
    require(json.loads(inputs.bind(execution/'runner.stdout'))==dict(status='OBSERVED_HALF_NEG_TWO_SQRT_CONTROLS',
        cases=2,expected_cases=2,error=None),'complete actual reference stdout')
    expected_files={str(p.resolve()) for p in [ROOT/'tests/triangle_write_views_halfneg371_successor_v1/sqrt_reference.py',ROOT/'tests/half_neg/__init__.py',
        ROOT/'tests/half_neg/cases.py',ROOT/'tests/numeric_predicates/reference.py',ROOT/'tests/numeric_predicates/cases.py',
        ROOT/'tests/numeric_predicates/__init__.py',ROOT/'tests/pytorch_oracle.py',ROOT/'compatibility/pytorch-oracle-lock.json',
        ROOT/'compatibility/upstream-lock.json',ROOT/'build/pytorch-install.json',interpreter]}
    require(set(report['inputs'])==expected_files,'exact full reference input inventory')
    for path,record in report['inputs'].items():
        raw=inputs.bind(path,record['sha256'])
        require(record==dict(path=str(Path(path).resolve()),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode)),
            'original reference input bytes and mode')
    require(report['actual_process']['python']==report['inputs'][str(interpreter)],'exact interpreter identity')
    def blob(item):
        require(set(item)=={'path','bytes','sha256'} and item['path']=='blobs/'+item['sha256']+'.bin','canonical observed blob')
        raw=inputs.bind(directory/item['path'],item['sha256']);require(len(raw)==item['bytes'],'complete observed blob')
        return raw
    for index,(row,spec) in enumerate(zip(report['rows'],CASES)):
        require(row==json.loads(inputs.bind(directory/('case-%03d.json'%index))) and row['index']==index
            and row['spec']==spec and row['input_unchanged'] is True and row['rng_unchanged'] is True
            and row['accepted'] is True and row['observed_operation']=='sqrt',
            'exact literal input and independently retained operation outcome')
        require(row['fresh_tensor'] is True and row['fresh_storage'] is True,'independent output ownership')
        values=[row['input'],row['result']]
        for value in values:blob(value['logical']);blob(value['storage'])

    controls={};mappings=[]
    for index,original_index in enumerate(ORIGINAL_CONTROL_INDICES):
        original=ORIGINAL_CASES[original_index];row=report['rows'][index];source=original['input']
        require(row['spec']==original and original.get('controls') is True and original['operation']=='neg'
            and source['dtype']==(5,6)[index] and source['shape']==[2] and source['strides'] is None
            and source['offset']==0 and source['storage_count']==2,
            'exact complete original two negation control recipes')
        literal=b''.join(word.to_bytes(2,'little') for word in source['words'])
        require(raw_input(source)==literal and len(literal)==4 and blob(row['input']['logical'])==literal
            and blob(row['input']['storage'])==literal,'every original input bit equals independently observed Torch input')
        mapping=dict(group='half_neg',label=original['name']+':unary-11',original_case_index=original_index,
            original_case_name=original['name'],reference_case_index=index,reference_case_name=row['spec']['name'],
            opcode=3,operation=11,native_dtype=source['dtype'],shape=source['shape'],strides=source['strides'],
            storage_offset=source['offset'],storage_count=source['storage_count'],element_size=2,
            raw_input_bytes=len(literal),raw_input_sha256=sha(literal),
            original_recipe_sha256=sha((json.dumps(original,sort_keys=True,separators=(',',':'))+'\n').encode()),
            reference_recipe_sha256=sha((json.dumps(row['spec'],sort_keys=True,separators=(',',':'))+'\n').encode()))
        controls['half_neg',original_index]=dict(original_spec=original,row=row,mapping=mapping);mappings.append(mapping)
    report_sha=sha(inputs.bind(directory/'report.json'))
    admission=dict(schema='heptatorch.half-neg.two-sqrt-controls.admission.v1',
        reference_directory=str(directory),reference_process_directory=str(execution),reference_sha256=report_sha,
        reference_process_sha256=sha(inputs.bind(execution/'process.json')),reference_case_sha256=CASE_SHA256,
        reference_cases=2,actual_reference_pid=report['actual_process']['pid'],original_control_mappings=mappings,
        original_control_indices=list(ORIGINAL_CONTROL_INDICES),observed_operation='sqrt',
        host_expected_values_computed=False,native_executed_by_reader=False,Torch_executed_by_reader=False)
    return dict(report=report,blob=blob,report_sha256=report_sha,controls=controls,admission=admission)


def expected(reference, value):
    return {key: reference['blob'](item) if key in ('logical', 'storage') else item
            for key, item in value.items() if key not in ('tensor_identity', 'storage_identity')}


def compare(n, row, source, negation, generator, reference, group):
    """Execute the original request and observe its explicit numerical successor."""
    from numeric_predicates.native import Memory
    require((group, row['index']) in reference['controls'], 'only an admitted original sqrt control')
    selected = reference['controls'][group, row['index']]
    require(row['spec'] == selected['original_spec'], 'complete original negation recipe identity')
    successor, mapping = selected['row'], selected['mapping']
    original, _ = n.tensor(source)
    negated, _ = n.tensor(negation)
    n.check('original op11 operand equals actual independent Torch sqrt input',
            original, expected(reference, successor['input']))
    n.check('the same input also equals the original Torch negation input', original, n.expected(row['input']))
    rng = n.one(63, generator)['payload']
    n.check('complete Generator bytes before the original sqrt control', len(rng), 5056)
    request = n.wire.packet([(3, 11, source)])
    exact = b'HTORCH03'+struct.pack('<3Q', 1, 96, 0)+struct.pack('<8Q', 3, 11, source, 0, 0, 0, 0, 0)
    n.check('complete original op11 request envelope, capability and padding', request, exact)
    status, records, before, after = n.issue(request)
    n.check('original unary-op11 refusal now matches actual Torch sqrt success', status, 0)
    n.check('the original sqrt request returns one matching opcode', [item['opcode'] for item in records], [3])
    before_memory, after_memory = Memory(before['bytes']), Memory(after['bytes'])
    source_node, negation_node = before_memory.node(source), before_memory.node(negation)
    n.check('sqrt preserves all84 original source descriptor words', after_memory.node(source), source_node)
    n.check('sqrt preserves all84 live negation descriptor words', after_memory.node(negation), negation_node)
    n.check('sqrt allocates only one fresh Tensor, Storage and Version',
            [new-old for old, new in zip(before_memory.live_counts(), after_memory.live_counts())],
            [1, 1, 1, 0, 0, 0, 0, 0])
    result = records[0]['value']
    actual, node = n.tensor(result)
    n.check('all original-control sqrt bytes and metadata equal actual Torch',
            actual, expected(reference, successor['result']))
    n.check('sqrt owns fresh Tensor Storage Version identities independent of both live tensors',
            [result not in (source, negation), node[27] not in (source_node[27], negation_node[27]),
             node[28] not in (source_node[28], negation_node[28])], [True]*3)
    no_edges = (32, 40, 48, 56, 72, 80, 88, 176, 184, 248, 280, 288, 296, 312, 360,
                384, 392, 400, 408, 584, 592, 600, 608, 616, 624, 640, 648, 656, 664)
    n.check('sqrt retains no AD Saved input or view edges',
            [node[offset//8] for offset in no_edges], [0]*len(no_edges))
    n.one(41, result)
    released = Memory(n.s.owner()['bytes'])
    n.check('sqrt-result release restores every original live object count',
            released.live_counts(), before_memory.live_counts())
    n.check('sqrt-result release preserves all84 original source words', released.node(source), source_node)
    n.check('sqrt-result release preserves all84 original negation words', released.node(negation), negation_node)
    n.check('both complete original tensors survive sqrt-result release',
            [n.tensor(source)[0], n.tensor(negation)[0]], [original, negated])
    n.check('all complete Generator bytes survive sqrt and result release', n.one(63, generator)['payload'], rng)
    n.check('original owner audit after releasing the sqrt successor', n.one(53)['value'], 1)
    return dict(mapping, original_expected_status=7, actual_status=status,
        original_request_bytes=len(request), original_request_sha256=sha(request),
        original_request_hex=request.hex(), actual_source_capability=source,
        reference_sha256=reference['report_sha256'], elements=actual['numel'],
        result_logical_bytes=len(actual['logical']), result_logical_sha256=sha(actual['logical']),
        result_storage_bytes=len(actual['storage']), result_storage_sha256=sha(actual['storage']),
        fresh_tensor_storage_version=True, complete_source_and_negation_preserved=True,
        complete_generator_preserved=True, result_released=True,
        all_other_original_control_slots_retained=False,
        other_control_changes='explicit unknown-u64max transaction suffix successors; original failure remains preserved', host_expected_values_computed=False)


def qualify_successors(reference,records,group):
    require(group=='half_neg' and len(records)==2 and len(reference['controls'])==2
        and [row['original_case_index'] for row in records]==[369,370],
        'both and only original sqrt refusal slots physically replayed in order')
    for saved,index in zip(records,ORIGINAL_CONTROL_INDICES):
        mapping=reference['controls'][group,index]['mapping']
        require(all(saved[key]==value for key,value in mapping.items())
            and saved['reference_sha256']==reference['report_sha256']
            and saved['original_expected_status']==7 and saved['actual_status']==0 and saved['elements']==2
            and saved['fresh_tensor_storage_version'] is True and saved['complete_source_and_negation_preserved'] is True
            and saved['complete_generator_preserved'] is True and saved['result_released'] is True,
            'complete original input mapping and independently observed numerical and ownership successor')
    return dict(original_control_slots=46,explicit_numerical_successors=2,
        bitwise_elements=sum(row['elements'] for row in records),records=records,
        reference_sha256=reference['report_sha256'],
        reference_process_sha256=reference['admission']['reference_process_sha256'],
        original_inputs_and_sqrt_request_bytes_preserved=True,original_failure_reclassified=False,
        original_negation_numerical_predicates_retained=True,all_original_EOF_checks_retained=True,
        other_explicit_changes='four unknown-u64max transaction suffix controls replace now-defined opcode125',
        physical_replay=True,host_expected_values_computed=False)
