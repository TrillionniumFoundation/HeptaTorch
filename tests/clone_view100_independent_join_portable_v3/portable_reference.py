"""Portable replay of the original physical214 reference evidence.

The original numerical validator is copied byte for byte.  Current physical
custody of the 1.14GB interpreter is explicitly outside this portable replay;
both complete original custody records and their prior actual replay are bound.
"""
import base64
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import stat
import struct
HERE=Path(__file__).resolve().parent
READ_SHA='1ac250edf2ab5d4ce56ffb86914b7e1aca2548a71e124dd7bb4d73dc77936441'
ENV_SHA='0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0'
OWN_SHA='a30801deb55aa4731337e4c8309f2eecf8922ab5523e3ac22ac8953bd9899fad'
FIXED_SHA='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
CHECKS={'python_matches','platform_matches','version_backend_matches',
        'git_matches_oracle_build_pin','distribution_version_matches','direct_url_matches',
        'direct_url_archive_sha256_matches','pip_report_url_matches',
        'pip_report_archive_sha256_matches','pip_report_version_matches','pip_report_requested'}
TENSOR_FIELDS = {'dtype', 'device', 'element_size', 'shape', 'strides', 'numel',
                 'storage_offset', 'storage_bytes', 'version', 'requires_grad', 'is_leaf',
                 'is_view', 'retains_grad', 'history_present', 'grad_is_none',
                 'tensor_identity', 'storage_identity', 'base_tensor_identity', 'logical', 'storage'}
def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git_pin(raw):
    return dict(**pin(raw),blob=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest())
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    need(Path(m.__file__).resolve(strict=True)==Path(path).resolve(strict=True),'real portable source path')
    return m
def historical(row):
    return {**{k:row[k] for k in ('bytes','sha256','mode','identity','nlink')},'path':row['original_path']}
class Bind:
    def __init__(self,inputs):self.inputs=inputs
    def bind(self,path,expected=None,size=None):
        if isinstance(expected,str):expected=dict(bytes=size,sha256=expected)
        return self.inputs.read(path,expected)
def verify(cfg,inputs):
    root=Path(cfg['reference_archive_root']).resolve(strict=True)
    package=Path(cfg['reference_archive_package']).resolve(strict=True)
    packet_raw=inputs.read(package/'packet.json',cfg['reference_packet_pin'])
    packet=json.loads(packet_raw)
    manifest_raw=inputs.read(package/'files.json',packet['files'])
    need(git_pin(manifest_raw)==packet['files'],'entire captured214 manifest Git identity')
    manifest=json.loads(manifest_raw)
    need(manifest['file_count']==packet['file_count']==214 and
         packet['logical_bytes']==29049046,'all original214 physical files, including both complete custody records')
    original=manifest['original_root']
    need(original=='/data/heptatorch-clone-view100-fixed215-reference-v1','exact original source/actual lineage')
    rows={row['path']:row for row in manifest['files']}
    old={row['original_path']:row for row in manifest['files']}
    need(len(rows)==len(old)==214 and
         {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(rows),
         'all and only complete ordinary214 reference copies')
    need(all(not p.is_symlink() and (p.is_dir() or p.is_file()) for p in root.rglob('*')),
         'no substituted link or special file in reference copies')
    for name,row in rows.items():
        need(row['original_path']==original+'/'+name and row['nlink']==1 and
             row['identity'][2]==row['bytes'] and stat.S_ISREG(row['identity'][3]) and
             stat.S_IMODE(row['identity'][3])==row['mode'],
             'complete original capture identities and modes')
        data=inputs.read(root/name,row)
        need(git_pin(data)=={k:row[k] for k in ('bytes','sha256','blob')} and
             stat.S_IMODE((root/name).stat().st_mode)==row['mode'],
             'every byte and original mode of each of214 ordinary copies')
    archive=bytearray()
    for row in packet['parts']:
        raw=inputs.read(package/row['path'],row)
        need(git_pin(raw)=={k:row[k] for k in ('bytes','sha256','blob')},'every original encoded transport byte')
        decoded=base64.b64decode(b''.join(raw.split()),validate=True)
        need(git_pin(decoded)==row['raw'],'complete decoded transport segment')
        archive.extend(decoded)
    need(git_pin(archive)==packet['archive'],'whole original archive after complete part reassembly')
    del archive
    actual_root=root/'actual-v1-supervised/reference100'
    source=root/'repository/tests/clone_view100_fixed215_v1'
    fixed=root/'repository/tests/fixed_torch_ci_v2'
    need(inputs.read(source/'read.py',READ_SHA)==inputs.read(HERE/'basis-reference-read.py',READ_SHA),
         'whole original reference reader is retained without any edit')
    common=module(fixed/'common.py','portable_original100_unchanged_common')
    need(pin(inputs.read(fixed/'common.py'))==dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'),
         'entire unchanged physical common reader')
    own=common.source_manifest(source,OWN_SHA)
    fixed_source=common.source_manifest(fixed,FIXED_SHA)
    for path,row in {**own,**fixed_source}.items():inputs.read(path,row)
    pure_raw=inputs.read(root/'actual-v1-supervised/pure100/report.json',
       dict(bytes=656510,sha256='8ddbc7330ebdbe14acc94ceff1923b06b17c51a350e7d65db39f8bd08601b90b'))
    pure=json.loads(pure_raw)
    need(pure['status']=='PASS_ALL100_ACTUAL_REFERENCES_LAYOUTS_GRADIENTS_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS' and
         pure['cases']==100 and pure['tensor_snapshots']==7240 and pure['actual_backward_calls']==200 and
         pure['original_case_denominator']==100 and pure['original_view_request_denominator']==140 and
         pure['audit']==dict(process_attempts=0,Torch_import_attempts=0),
         'complete original successful physical-custody replay is retained as historical evidence')
    outer_raw=inputs.read(actual_root/'report.json',dict(bytes=18340,sha256='6c10499fcc2470712b596f4975195b8a30c6f52cb577548734d496214aa625a9'))
    outer=json.loads(outer_raw)
    before_raw=inputs.read(actual_root/'complete-private-before.json',dict(bytes=12636109,sha256='0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92'))
    after_raw=inputs.read(actual_root/'complete-private-after.json',pin(before_raw))
    need(before_raw==after_raw,'all original custody bytes before and after actual100 remain identical')
    before=json.loads(before_raw)
    need(common.encode(before)==before_raw and pure['complete_current_custody']==pin(before_raw) and
         before['status']=='PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX' and
         before['files']==17467 and before['logical_bytes']==1143467578 and before['official_members']==12567 and
         before['config_sha256']==ENV_SHA and before['all_complete_inputs_unchanged'] is True and
         before['original_file_modes_and_all_single_links_checked'] is True and
         before['processes_started']==0 and before['Torch_executed'] is False,
         'entire original custody population and independent replay pin')
    for suffix,key in [('before','complete_before'),('after','complete_after')]:
        row=old[original+'/actual-v1-supervised/reference100/complete-private-'+suffix+'.json']
        need(outer[key]==historical(row),'original custody report physical identity is the captured original identity')
    installation=before['whole_private_installation']
    official=before['whole_official_member_comparisons']
    need(len(installation)==17467 and len(official)==12567 and
         sum(row['bytes'] for row in installation.values())==1143467578,
         'every historical private-file and official-member record is consumed')
    prefix=before['private_prefix']
    seen_inodes=set()
    for name,row in installation.items():
        need(row['path']==prefix+'/'+name and row['nlink']==1 and row['bytes']==row['identity'][2] and
             stat.S_ISREG(row['identity'][3]) and stat.S_IMODE(row['identity'][3])==row['mode'] and
             len(row['sha256'])==64 and all(x in '0123456789abcdef' for x in row['sha256']) and
             tuple(row['identity'][:2]) not in seen_inodes,'every complete historical17467 identity remains internally coherent')
        seen_inodes.add(tuple(row['identity'][:2]))
    for name,row in official.items():
        installed=installation['lib/python3.12/site-packages/'+name]
        need(common.simple(row)==common.simple(installed) and
             row['installed_original_CI_mode']==installed['mode'],
             'every original12567 whole member comparison joins the complete recorded installation')
    base_raw=inputs.read(actual_root/'reference/report.json',outer['original_provenance_report'])
    base=json.loads(base_raw)
    actual_raw=inputs.read(actual_root/'reference/hundred-report.json',outer['actual_hundred_report'])
    actual=json.loads(actual_raw)
    need(base['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES' and
         base['oracle_provenance']['status']=='PASS' and
         set(base['oracle_provenance']['checks'])==CHECKS and all(v is True for v in base['oracle_provenance']['checks'].values()) and
         base['oracle_provenance']['lock_sha256']=='ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944' and
         actual['oracle_provenance']==base['oracle_provenance'] and
         actual['original_provenance_report']==pin(base_raw),
         'all eleven unchanged original predicate records belong to the same actual100 producer')
    command=[prefix+'/bin/python3.12','-B',original+'/repository/tests/clone_view100_fixed215_v1/collect.py',
             '--environment',before['config_path'],'--environment-sha256',ENV_SHA,
             '--output',original+'/actual-v1-supervised/reference100/reference']
    receipt=json.loads(inputs.read(actual_root/'process/runner.json'))
    intent=json.loads(inputs.read(actual_root/'process/request-intent.json'))
    need(receipt==outer['process'] and common.complete_receipt(receipt,command) and
         intent==outer['request_intent']==dict(argv=command,cwd=before['reference_repository']),
         'real original61700 process, exact argv/cwd, clean terminal and both original EOF')
    for channel in ('stdout','stderr'):
        inputs.read(actual_root/('process/runner.'+channel),
                    dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']))
    need(actual['actual_process']==base['actual_process'] and
         actual['actual_process']['pid']==receipt['pid']==61700 and
         actual['actual_process']['argv']==command and
         actual['actual_process']['cwd']==before['reference_repository'] and
         actual['actual_process']['flags']==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0) and
         actual['actual_process']['python']==installation['bin/python3.12'] and
         actual['actual_torch_module']==base['actual_torch_module']==installation['lib/python3.12/site-packages/torch/__init__.py'],
         'original physical interpreter and Torch identities are joined to all original custody records')
    need(actual['environment']==base['environment']==outer['environment']==dict(bytes=1744,sha256=ENV_SHA) and
         actual['environment_path']==base['environment_path']==outer['environment_path']==before['config_path'] and
         actual['source_manifest_sha256']==OWN_SHA and outer['source_manifest_sha256']==OWN_SHA and
         actual['audit']==base['audit']==dict(process_attempts=0) and
         actual['requested_cpu_capability']==actual['actual_cpu_capability'].lower()=='avx2' and
         actual['torch_threads']==1 and actual['Torch_executed'] is True and
         actual['native_executed'] is False and actual['expected_outputs_computed_on_host'] is False and
         actual['previous_reference_raw_or_PASS_transferred'] is False and
         actual['full_PyTorch_qualified'] is False,
         'entire original physical environment, CPU profile and finite observed scope')
    need(outer['status']=='PASS_ALL100_ACTUAL_REFERENCE_PROCESS_AND_COMPLETE17467_12567_CUSTODY' and
         outer['entire_before_after_custody_equal'] is True and outer['native_executed'] is False and
         outer['full_PyTorch_qualified'] is False,'original actual outer completed scope')
    by_old={row['path']:row for row in installation.values()}
    historical_only={}
    for collection in (outer['input_sources'],actual['input_sources'],actual['original_provenance_inputs'],base['inputs']):
        for path,row in collection.items():
            need(pure['inputs'].get(path)==row,'every original source/provenance identity joins the completed full original pure')
            if path in old:
                need(historical(old[path])==row,'every captured original producer identity exact')
            elif path in by_old:
                need(by_old[path]==row,'every original installed provenance input joins complete recorded custody')
            else:
                historical_only[path]=row
    population=common.module(source/'population.py','portable_original100_literal_population')
    cases,source_proof=population.population(Bind(inputs).bind)
    need(actual['cases']==cases and actual['original_input_source_proof']==source_proof and
         actual['cases_observed']==len(actual['rows'])==len(cases)==100 and
         actual['actual_backward_calls']==200 and actual['actual_original_view_requests']==140 and
         actual['failures']==[],'all original100 and140 unchanged literal requests')
    numeric_proof=replay_numerical(actual_root,actual,cases,Bind(inputs),common)
    need(numeric_proof['proofs']==pure['proofs'] and
         numeric_proof['all_snapshots']==pure['tensor_snapshots']==7240 and
         numeric_proof['complete_numerical_files']==pure['complete_numerical_files'] and
         numeric_proof['complete_observed_blobs']==pure['complete_observed_blobs'],
         'every original complete numerical proof recomputes byte-for-byte equivalent structured values')
    need(pure['original_actual_hundred_report']==pin(actual_raw) and
         pure['original_actual_provenance_report']==pin(base_raw) and
         pure['original_actual_supervisor']==pin(outer_raw),'whole original pure binds exactly these actual records')
    return dict(schema='heptatorch.original100.portable-recorded-reference-replay.v1',
        status='PASS_COMPLETE_ARCHIVED100_NUMERICAL_REPLAY_AND_ORIGINAL_PROVENANCE_JOIN',
        original_actual_process=actual['actual_process'],original_pure=pin(pure_raw),
        original_custody=pin(before_raw),original_packet=git_pin(packet_raw),
        complete_original_files=214,complete_original_numerical_proofs_recomputed=True,
        all7240_snapshots_read=True,all11_original_predicate_records_retained=True,
        whole17467_and12567_original_custody_records_joined=True,
        current17467_physical_custody_recomputed=False,
        original_environment_impersonated=False,new_Torch_process=False,
        historical_provenance_inputs_without_current_file_bytes=historical_only,
        proofs=numeric_proof['proofs'],inputs=dict(inputs.rows))
def replay_numerical(actual_root,actual,cases,inputs,common):
    numeric = actual_root / 'reference/hundred'
    all_files = common.physical_files(numeric)
    recorded_blobs = actual['all_observed_blobs']
    expected_names = {'case-%03d.json.gz' % row['index'] for row in cases}
    expected_names |= {'blobs/' + digest + '.bin' for digest in recorded_blobs}
    need(set(all_files) == expected_names, 'all and only complete original100 case files and raw blobs')
    blobs = {}
    for digest, entry in recorded_blobs.items():
        need(set(entry) == {'bytes', 'sha256', 'path'} and entry['sha256'] == digest
             and entry['path'] == 'blobs/' + digest + '.bin', 'canonical complete actual raw blob')
        blobs[digest] = inputs.bind(numeric / entry['path'], common.simple(entry))
    used = set()
    def blob(entry):
        need(set(entry) == {'bytes', 'sha256', 'path'} and entry == recorded_blobs.get(entry['sha256']),
             'whole raw blob belongs to this exact actual process')
        used.add(entry['sha256'])
        raw = blobs[entry['sha256']]
        need(common.bytes_pin(raw) == common.simple(entry), 'every complete logical/storage byte')
        return raw
    def addresses(value):
        return [value['storage_offset'] + sum(i * stride for i, stride in zip(index, value['strides']))
                for index in itertools.product(*(range(size) for size in value['shape']))]
    def check_tensor(value, case):
        need(set(value) == TENSOR_FIELDS
             and value['dtype'] == {5: 'torch.float16', 6: 'torch.bfloat16'}[case['dtype']]
             and value['device'] == 'cpu' and value['element_size'] == 2
             and len(value['shape']) == len(value['strides']) == case['rank']
             and all(type(x) is int and x >= 0 for x in value['shape'] + value['strides'])
             and type(value['storage_offset']) is int and value['storage_offset'] >= 0
             and value['numel'] == math.prod(value['shape']) and 0 <= value['numel'] <= 6
             and type(value['version']) is int and value['version'] >= 0
             and all(type(value[key]) is bool for key in
                 ('requires_grad', 'is_leaf', 'is_view', 'retains_grad', 'history_present', 'grad_is_none'))
             and value['tensor_identity'].isdigit() and int(value['tensor_identity']) > 0
             and value['storage_identity'].isdigit() and int(value['storage_identity']) > 0
             and (value['base_tensor_identity'] is None or
                  (value['base_tensor_identity'].isdigit() and int(value['base_tensor_identity']) > 0)),
             'all complete observed Tensor geometry, flags and actual identities')
        logical, physical = blob(value['logical']), blob(value['storage'])
        at = addresses(value)
        need(len(logical) == 2 * value['numel']
             and len(physical) == value['storage_bytes'] <= 12 and len(physical) % 2 == 0
             and all(0 <= i < len(physical) // 2 for i in at)
             and logical == b''.join(physical[2*i:2*i+2] for i in at),
             'complete actual logical bits exactly select the recorded entire Storage')
    def walk(value, case):
        if isinstance(value, dict) and set(value) == TENSOR_FIELDS:
            check_tensor(value, case)
            return 1
        if isinstance(value, dict):
            return sum(walk(v, case) for v in value.values())
        if isinstance(value, list):
            return sum(walk(v, case) for v in value)
        return 0
    def decode_integer(raw, dtype):
        need(len(raw) % 2 == 0, 'whole actual gradient words')
        values = []
        for index in range(0, len(raw), 2):
            if dtype == 5:
                value = struct.unpack('<e', raw[index:index+2])[0]
            else:
                value = struct.unpack('<f', b'\0\0' + raw[index:index+2])[0]
            need(math.isfinite(value) and value.is_integer() and abs(value) <= 256,
                 'actual observed gradient is an exactly represented bounded integer')
            values.append(int(value))
        return values
    proofs = []
    all_snapshots = 0
    for index, case in enumerate(cases):
        record = actual['rows'][index]
        need(set(record) == {'index', 'path', 'status', 'uncompressed', 'compressed', 'tensor_snapshots'}
             and record['index'] == index and record['path'] == 'case-%03d.json.gz' % index
             and record['status'] == 'OBSERVED_COMPLETE_REAL_TORCH_CLONE_VIEW_CHAIN',
             'exact complete actual case census')
        compressed = inputs.bind(numeric / record['path'], record['compressed'])
        raw = gzip.decompress(compressed)
        need(common.bytes_pin(raw) == record['uncompressed'], 'all uncompressed original actual case bytes')
        row = json.loads(raw)
        need(row['index'] == index and row['spec'] == case and row['status'] == record['status']
             and row['expected_outputs_computed_on_host'] is False
             and row['numerical_values_from_actual_Torch'] is True
             and row['native_owner_or_heap_release_claimed'] is False
             and row['actual_backward_calls'] == 2 and row['RNG_unchanged'] is True,
             'literal request identity, original actual provenance and finite scope')
        count = walk(row, case)
        need(count == record['tensor_snapshots'] == row['tensor_snapshots'],
             'every actual Tensor snapshot was independently read')
        all_snapshots += count
        forward = row['forward']
        n = len(case['steps']) + 1
        need(len(forward) == n and forward[0]['label'] == 'leaf'
             and len(forward[0]['nodes']) == 1,
             'every requested construction has its complete ordered forward endpoint')
        leaf = forward[0]['nodes'][0]
        need(leaf['shape'] == case['leaf_shape'] and leaf['strides'] == case['leaf_strides']
             and leaf['storage_offset'] == 0 and leaf['storage_bytes'] == 12
             and leaf['version'] == 0 and leaf['is_leaf'] is True and leaf['requires_grad'] is True
             and leaf['history_present'] is False and leaf['retains_grad'] is False
             and leaf['is_view'] is False and leaf['base_tensor_identity'] is None
             and leaf['grad_is_none'] is True
             and blob(leaf['logical']).hex() == blob(leaf['storage']).hex() == case['leaf_literal_hex'],
             'complete exact original leaf bits, shape, Storage and flags')
        mappings = []
        for edge, step in enumerate(case['steps']):
            mark = forward[edge+1]
            need(mark['label'] == 'step-%d' % edge and mark['request'] == step
                 and len(mark['nodes']) == edge+2 and mark['nodes'][:-1] == forward[edge]['nodes'],
                 'all existing parent forward values/metadata remain unchanged at each construction')
            parent, current = mark['nodes'][-2:]
            need(current['shape'] == step['output_shape'] and current['storage_offset'] == 0
                 and current['requires_grad'] is True and current['retains_grad'] is True
                 and current['is_leaf'] is False and current['history_present'] is True
                 and current['grad_is_none'] is True and current['version'] == 0
                 and current['tensor_identity'] not in
                     [item['tensor_identity'] for item in mark['nodes'][:-1]],
                 'each actual new retained graph Tensor is distinct and has the requested shape')
            parent_addresses = addresses(parent)
            if step['operation'] == 'C':
                need(current['is_view'] is False and current['base_tensor_identity'] is None
                     and current['storage_identity'] != parent['storage_identity']
                     and blob(current['logical']) == blob(parent['logical'])
                     and current['storage_bytes'] == 2 * current['numel']
                     and sorted(addresses(current)) == list(range(current['numel'])),
                     'actual clone preserves every logical bit in a new dense nonoverlapping Storage')
                if sorted(parent_addresses) == list(range(parent['numel'])):
                    need(current['strides'] == parent['strides'],
                         'actual default preserve-format clone retains a dense nonoverlapping parent layout')
                mapping = list(range(parent['numel']))
            else:
                need(parent['is_view'] is False and len(set(parent_addresses)) == parent['numel']
                     and current['strides'] == step['strides']
                     and current['storage_offset'] == step['storage_offset']
                     and current['storage_bytes'] == parent['storage_bytes']
                     == 2 * step['native_requested_storage_elements']
                     and current['storage_identity'] == parent['storage_identity']
                     and current['is_view'] is True
                     and current['base_tensor_identity'] == parent['tensor_identity']
                     and blob(current['storage']) == blob(parent['storage']),
                     'entire original literal view geometry and actual parent Storage/base identity')
                inverse = {address: logical for logical, address in enumerate(parent_addresses)}
                need(all(at in inverse for at in addresses(current)), 'every view address belongs to its complete parent')
                mapping = [inverse[at] for at in addresses(current)]
            mappings.append(mapping)
        nodes = forward[-1]['nodes']
        seed = row['seed']
        need(seed['shape'] == case['seed_shape'] and seed['storage_offset'] == 0
             and seed['requires_grad'] is False and seed['history_present'] is False
             and seed['is_leaf'] is True and seed['grad_is_none'] is True
             and blob(seed['logical']).hex() == case['seed_literal_hex']
             and decode_integer(blob(seed['logical']), case['dtype']) == case['seed_literal_integers'],
             'all actual seed bytes match the original literal input')
        derivatives = [None] * n
        derivatives[-1] = list(case['seed_literal_integers'])
        for edge in reversed(range(n-1)):
            values = [0] * nodes[edge]['numel']
            need(len(derivatives[edge+1]) == len(mappings[edge]), 'complete independent observed-address edge')
            for value, target in zip(derivatives[edge+1], mappings[edge]):
                values[target] += value
            derivatives[edge] = values
        cycles = row['cycles']
        need(len(cycles) == 2 and len(row['clears']) == n and len(row['held_final']) == 2*n,
             'both backward cycles and every clear/held endpoint are preserved')
        for cycle in range(2):
            item = cycles[cycle]
            need(item['cycle'] == cycle and len(item['nodes']) == len(item['gradients']) == n
                 and len(item['held_all']) == n*(cycle+1), 'all actual nodes and gradient bindings after backward')
            for i in range(n):
                need(item['nodes'][i] == dict(nodes[i], grad_is_none=False),
                     'all graph Tensor forward bits and metadata are preserved by backward')
                gradient = item['gradients'][i]
                need(gradient['shape'] == nodes[i]['shape'] and gradient['requires_grad'] is False
                     and gradient['is_leaf'] is True and gradient['history_present'] is False
                     and gradient['grad_is_none'] is True
                     and decode_integer(blob(gradient['logical']), case['dtype']) == derivatives[i]
                     and gradient['tensor_identity'] not in [node['tensor_identity'] for node in nodes],
                     'every actual node gradient equals the independent exact observed-address pullback')
                if cycle:
                    need(gradient['tensor_identity'] != cycles[0]['gradients'][i]['tensor_identity'],
                         'actual new binding after clear differs from the still-held original gradient')
            need(item['held_all'] == cycles[0]['gradients'] + (item['gradients'] if cycle else []),
                 'complete held old gradients remain unchanged through the next backward')
        for i, item in enumerate(row['clears']):
            need(item['index'] == i and item['node'] == dict(nodes[i], grad_is_none=True)
                 and item['held_all'] == cycles[0]['gradients'],
                 'actual public clear removes binding and preserves each held old Tensor bit and metadata')
        need(row['held_final'] == cycles[0]['gradients'] + cycles[1]['gradients'],
             'all old and rebound gradient bytes survive until the recorded final hold endpoint')
        need([item['index'] for item in row['releases']] == case['graph_release_order'],
             'original alternating ascending/reverse public release order retained')
        before_node, before_grad = [True]*n, [True]*(2*n)
        for release in row['releases'] + [row['final']]:
            now_node, now_grad = release['tracked_node_wrapper_alive'], release['tracked_gradient_wrapper_alive']
            need(len(now_node) == n and len(now_grad) == 2*n
                 and all(type(value) is bool for value in now_node+now_grad)
                 and all(old or not new for old,new in zip(before_node,now_node))
                 and all(old or not new for old,new in zip(before_grad,now_grad)),
                 'all tracked actual wrapper lifetimes are complete and monotone')
            before_node, before_grad = now_node, now_grad
        need(not any(before_node+before_grad), 'all explicitly tracked Tensor wrappers end released')
        need(blob(row['rng']['before']) == blob(row['rng']['after']), 'all actual case RNG bytes remain unchanged')
        proofs.append(dict(index=index, case_id=case['case_id'], tensor_snapshots=count,
            actual_backward_calls=2, full_forward_nodes=n, every_node_gradient_checked=True,
            original_literal_view_requests_preserved=True, all_held_bytes_preserved=True,
            tracked_wrapper_release_only_not_native_heap_release=True,
            independent_exact_integer_pullback_from_actual_layouts=True,
            actual_forward_layouts=[dict(shape=value['shape'],strides=value['strides'],
                storage_offset=value['storage_offset'],storage_bytes=value['storage_bytes'])
                for value in nodes]))
    need(blob(actual['rng']['before']) == blob(actual['rng']['after'])
         and used == set(blobs) and all_snapshots == actual['tensor_snapshots'] == 7240,
         'all actual RNG/numerical blobs and all7240 Tensor snapshots consumed without omission')
    return dict(proofs=proofs,all_snapshots=all_snapshots,complete_numerical_files=len(all_files),complete_observed_blobs=len(blobs))
