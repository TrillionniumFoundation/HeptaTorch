#!/usr/bin/env python3
"""Read every saved Half-log byte without running native code or Torch."""
from pathlib import Path
import collections
import hashlib
import importlib.util
import itertools
import json
import math
import struct
import sys

ROOT = Path('/tmp/heptatorch-4686-half-log-v1')
REPO = Path('/workspace/scratch/4686c79e6ecf/HeptaTorch')
QUAL = ROOT / 'qualification'
READS = {}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    path = Path(path)
    assert path.is_file() and not path.is_symlink(), path
    raw = path.read_bytes()
    digest = sha(raw)
    if str(path) in READS:
        assert READS[str(path)] == {'bytes': len(raw), 'sha256': digest}
    READS[str(path)] = {'bytes': len(raw), 'sha256': digest}
    return raw

def doc(path):
    return json.loads(read(path))

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def captured_frames(raw):
    frames, pos = {}, 0
    while pos < len(raw):
        assert pos + 8 <= len(raw)
        n, = struct.unpack_from('<Q', raw, pos)
        assert n <= 1 << 24 and pos + 8 + n <= len(raw)
        frames[pos] = raw[pos + 8:pos + 8 + n]
        pos += 8 + n
    assert pos == len(raw)
    return frames

def protocol_frames(raw, magic):
    frames, pos = [], 0
    while pos < len(raw):
        assert pos + 16 <= len(raw)
        tag, n = struct.unpack_from('<8sQ', raw, pos)
        assert tag == magic and 32 <= n <= 1 << 20 and pos + 16 + n <= len(raw)
        frames.append(raw[pos + 16:pos + 16 + n])
        pos += 16 + n
    assert pos == len(raw)
    return frames

def response(raw):
    tag, version, count, status = struct.unpack_from('<8s3Q', raw)
    assert tag == b'HTORSP03' and version == 3
    if status:
        assert count == 0 and len(raw) == 32
        return status, []
    rows, pos = [], 32
    for _ in range(count):
        assert pos + 32 <= len(raw)
        op, error, value, n = struct.unpack_from('<4Q', raw, pos)
        pos += 32
        assert error == 0 and pos + n <= len(raw)
        rows.append((op, value, raw[pos:pos+n]))
        pos += n
    assert pos == len(raw)
    return status, rows

def gather(raw, shape, strides, offset, width=2):
    n = math.prod(shape)
    if not n:
        return b''
    out = bytearray()
    for index in itertools.product(*(range(d) for d in shape)):
        at = (offset + sum(i * s for i, s in zip(index, strides, strict=True))) * width
        assert 0 <= at <= len(raw) - width
        out += raw[at:at+width]
    assert len(out) == n * width
    return bytes(out)

ci, result = doc(ROOT / 'ci.json'), doc(QUAL / 'result.json')
assert ci['status'] == 'PASS' and result['status'] == 'SCOPED_PASS'
assert sha(read(QUAL / 'result.json')) == ci['qualification_sha256']
assert result['case_count'] == len(result['cases']) == len(result['inputs']) == 976
assert result['elements'] == 972666 and result['mathematical_reference_checked'] == 744908
assert not result['minimal'] and not result['canonical_credit'] and not result['full_pytorch_rewrite_complete']
for path, digest in ci['source_inputs'].items():
    assert sha(read(path)) == digest, path
for path, digest in result['executed_observer_sha256'].items():
    assert sha(read(REPO / path)) == digest, path
assert ci['processes'] == doc(ROOT / 'processes.json')
for row in ci['processes']:
    assert row['exit_code'] == 0 and row['stdout_EOF'] and row['stderr_EOF']
    assert sha(read(ROOT / (row['name'] + '.stdout'))) == row['stdout_sha256']
    assert read(ROOT / (row['name'] + '.stderr')) == b''
    assert row['stderr_sha256'] == sha(b'')

# Re-run the existing complete pure build admission, then independently bind
# every source, object, tool and link transcript and compare both cold images.
admit = module(REPO / 'tools/current_runtime/unified_cpu/qualify.py', 'half_log_readback_build')
builds = {}
for name in ('predecessor', 'first', 'second'):
    directory = ROOT / name / 'native'
    built, bound = admit.admit_build(REPO, directory)
    for path, raw in bound.items():
        assert read(path) == raw
    assert len(built['units']) == 16 and len(built['processes']) == 17
    for path, identity in built['inputs'].items():
        raw = read(path)
        assert len(raw) == identity['bytes'] and sha(raw) == identity['sha256']
    builds[name] = built
assert builds['first']['units'] == builds['second']['units']
for leaf in ['runtime.hepta', 'heptatorch', 'link.request.bin'] + [u['name'] + '.o' for u in builds['first']['units']]:
    assert read(ROOT / 'first/native' / leaf) == read(ROOT / 'second/native' / leaf)
assert builds['first']['source_sha256'] == builds['second']['source_sha256'] == result['source_sha256']
assert builds['first']['native_sha256'] == builds['second']['native_sha256'] == result['native_sha256']
assert sha(read(ROOT / 'first/native/build.json')) == result['build_receipt_sha256']
assert {u['name']+'.o': u['object_sha256'] for u in builds['first']['units']} == result['objects']

frames, used = {}, {}
for name, digest in result['streams'].items():
    raw = read(QUAL / (name + '.frames.bin'))
    assert sha(raw) == digest
    frames[name], used[name] = captured_frames(raw), set()

def capture(name, binding):
    raw = frames[name][binding['offset']]
    assert len(raw) == binding['bytes'] and sha(raw) == binding['sha256']
    used[name].add(binding['offset'])
    return raw

fixture = module(REPO / 'tools/current_runtime/half_log/cases.py', 'half_log_readback_cases')
reference = module(REPO / 'tools/current_runtime/half_log/reference.py', 'half_log_readback_reference')
expected_cases = [(code, json.loads(json.dumps(geometry))) for code in (5,6) for geometry in fixture.geometries(code)]
assert len(expected_cases) == 976
case_output = {5: [], 6: []}
encoding_visits = {(code, name): [0] * 65536 for code in (5,6) for name in
                   ('all-encodings-vector','all-encodings-scalar','all-encodings-31-element-tails')}
elements = math_count = math_differences = 0
math_words = collections.Counter()
for row, input_row, (code, geometry) in zip(result['cases'], result['inputs'], expected_cases, strict=True):
    assert row['dtype'] == input_row['dtype'] == code and row['geometry'] == input_row['geometry'] == geometry
    assert row['operation'] == 13 and row['status'] == 'PASS' and row['differences'] == {}
    assert row['input_frame'] == input_row['frame']
    raw = capture('oracle-inputs', row['input_frame'])
    words = fixture.input_words(geometry, code)
    assert raw == struct.pack('<' + 'H' * len(words), *words)
    input_logical = gather(raw, geometry['shape'], geometry['strides'], geometry['offset'])
    oracle_physical = capture('oracle-outputs', row['torch_physical'])
    native_physical = capture('native-physical', row['native_physical'])
    native_logical = capture('native-logical', row['native_logical'])
    oracle_logical = gather(oracle_physical, geometry['shape'], row['output_strides'], 0)
    assert native_physical == oracle_physical and native_logical == oracle_logical
    assert len(native_logical) == 2 * row['elements'] == 2 * math.prod(geometry['shape'])
    checked, differences = reference.check_output(input_logical, oracle_logical, code)
    assert checked == row['mathematical_reference_checked']
    assert differences == row['torch_mathematical_differences']
    for d in differences:
        math_words[(code,d['input'],d['torch'],d['correctly_rounded'])] += 1
    math_count += checked
    math_differences += len(differences)
    elements += row['elements']
    key = (code,geometry['name'])
    if key in encoding_visits:
        census = input_logical[:131072] if geometry.get('all_words_tail_rows') else input_logical
        for word, in struct.iter_unpack('<H',census):
            encoding_visits[key][word] += 1
    case_output[code].append((row, native_logical))
assert elements == result['elements'] == 972666
assert math_count == result['mathematical_reference_checked'] == 744908
assert math_differences == result['torch_mathematical_difference_count'] == 294
for visits in encoding_visits.values():
    assert visits == [1] * 65536
assert reference.self_check() == result['mathematical_self_checks']

for row in result['legacy_cases']:
    capture('oracle-inputs', row['input'])
    capture('oracle-outputs', row['expected_output'])
    assert row['accepted'] is False and row['native_status'] == 7
for row in result['mutation_controls']:
    capture('oracle-inputs',row['input']);capture('oracle-inputs',row['mutated_input'])
    capture('oracle-outputs',row['old_output']);capture('oracle-outputs',row['new_output'])
for row in result['resource_controls']:
    capture('oracle-inputs',row['input']);capture('oracle-outputs',row['output'])
    assert row['native_status'] == 3 and row['identical_request_recovered'] and row['owner_unchanged']
for row in result['non_half_fallbacks']:
    if 'input' in row: capture('oracle-inputs',row['input'])
    if 'output' in row: capture('oracle-outputs',row['output'])
for name in frames:
    assert set(frames[name]) == used[name], (name,'unreferenced frames',set(frames[name])-used[name])

# Independently link the logical byte captures to the actual native transport
# responses and validate every complete wire frame and metadata record.
session_reports = []
output_checks = total_frames = 0
for transport in result['transports']:
    name = transport['name']
    receipt = doc(QUAL / name / 'transport.json')
    assert sha(read(QUAL / name / 'transport.json')) == transport['receipt_sha256']
    assert receipt['exit_code'] == 0 and receipt['responses_before_stdin_eof']
    image = builds['predecessor' if name.startswith('legacy-') else 'first']['native_sha256']
    assert receipt['executable_sha256'] == image
    requests = protocol_frames(read(QUAL/name/'requests.frames.bin'),b'HTOWNR01')
    responses = protocol_frames(read(QUAL/name/'responses.frames.bin'),b'HTOWNS01')
    assert len(requests) == len(responses) == receipt['frames'] == transport['frames'] == len(receipt['rows'])
    roots, views, outputs, metas, reads, drops = {}, {}, [], {}, collections.defaultdict(list), {}
    statuses, failed = collections.Counter(), []
    for index,(req,res,wire_row) in enumerate(zip(requests,responses,receipt['rows'],strict=True),1):
        tag,count,size,reserved = struct.unpack_from('<8s3Q',req)
        assert tag == b'HTORCH03' and size == len(req) and reserved == 0 and 32+64*count <= len(req)
        commands = [struct.unpack_from('<8Q',req,32+64*i) for i in range(count)]
        status,records = response(res)
        statuses[status] += 1
        assert wire_row['frame'] == index and wire_row['pid'] == receipt['pid'] and wire_row['stdin_open']
        assert wire_row['response_bytes'] == len(res)
        if status:
            failed.append((index,status,req,commands))
            continue
        assert len(records) == count
        for command,(op,value,payload) in zip(commands,records,strict=True):
            assert command[0] == op
            if op == 97:
                cfg=struct.unpack_from('<8Q',req,command[2]);rank,requires=cfg[:2]
                assert rank <= 4
                roots[value]={'dtype':command[1],'shape':list(cfg[2:2+rank]),'requires':requires,
                              'raw':req[cfg[6]:cfg[6]+cfg[7]],'frame':index}
                assert len(roots[value]['raw']) == cfg[7]
            elif op == 111:
                cfg=struct.unpack_from('<10Q',req,command[2]);rank=cfg[0]
                assert rank <= 4 and command[3] == 80
                views[value]={'base':command[1],'shape':list(cfg[1:1+rank]),'strides':list(cfg[5:5+rank]),
                              'offset':cfg[9],'frame':index}
            elif op == 3 and command[1] == 13:
                outputs.append({'token':value,'input':command[2],'frame':index,'request':req})
            elif op == 13:
                assert len(payload) == 128
                vals=struct.unpack('<16Q',payload);rank=vals[0]
                assert rank <= 4
                metas[command[1]]={'rank':rank,'count':vals[1],'requires':vals[2],
                                   'shape':list(vals[3:3+rank]),'strides':list(vals[7:7+rank]),
                                   'storage':vals[11],'version_owner':vals[12],'version':vals[13],
                                   'offset':vals[14],'bytes':vals[15],'frame':index}
            elif op == 98:
                assert value == command[3]
                reads[command[1]].append((index,command[2],command[3],payload))
            elif op == 41:
                drops[command[1]]=index
    if name.startswith('native-'):
        code=int(name.split('-')[1]);expected=case_output[code]
        assert len(outputs)==len(expected)+2
        for output,(row,logical) in zip(outputs[:len(expected)],expected,strict=True):
            token,view=output['token'],views[output['input']]
            root=roots[view['base']];meta=metas[token]
            assert view['shape']==row['geometry']['shape'] and view['strides']==row['geometry']['strides']
            assert view['offset']==row['geometry']['offset'] and root['dtype']==code
            assert root['raw']==capture('oracle-inputs',row['input_frame'])
            assert meta['shape']==view['shape'] and meta['strides']==row['output_strides']
            assert meta['count']==row['elements'] and meta['requires']==meta['offset']==meta['version']==0
            assert meta['bytes']==row['native_physical']['bytes']
            for parent_token in (view['base'],output['input']):
                assert meta['storage']!=metas[parent_token]['storage']
                assert meta['version_owner']!=metas[parent_token]['version_owner']
            assert metas[view['base']]['storage']==metas[output['input']]['storage']
            assert metas[view['base']]['version_owner']==metas[output['input']]['version_owner']
            pos=0;wire_bytes=bytearray()
            for event,start,n,payload in reads[token]:
                assert start==pos and len(payload)==2*n
                assert event>drops[view['base']] and event>drops[output['input']]
                wire_bytes+=payload;pos+=n
            assert pos==row['elements'] and bytes(wire_bytes)==logical
            output_checks+=1
    if name.startswith('legacy-'):
        expected=[r for r in result['legacy_cases'] if r['dtype']==int(name.split('-')[1])]
        assert len(expected)==36
        original=[x for x in failed if len(x[3])==1 and x[3][0][0]==3]
        assert len(original)==36 and all(x[1]==7 for x in original)
        assert [sha(x[2]) for x in original]==[x['request_sha256'] for x in expected]
        assert len([x for x in failed if len(x[3])==2 and x[3][0][0]==12 and x[3][1][0]==3 and x[1]==7])==36
    if name.startswith('resource-'):
        row=next(r for r in result['resource_controls'] if r['dtype']==int(name.split('-')[1]))
        failures=[x for x in failed if x[1]==3 and sha(x[2])==row['request_sha256']]
        assert len(failures)==1 and any(o['request']==failures[0][2] and o['frame']>failures[0][0] for o in outputs)
    terminal=transport['terminal']
    assert terminal['valid_descriptors']==0 and terminal['valid_descriptors_by_dtype']=={}
    pages=len(terminal['descriptor_pages'])
    assert terminal['live_objects']==[0,pages,0,0,0,pages,0,0]
    assert [p['page'] for p in terminal['descriptor_pages']]==list(range(pages))
    assert all(p['storage_bytes']==172032 for p in terminal['descriptor_pages'])
    session_reports.append({'name':name,'frames':len(requests),'statuses':dict(statuses),
                            'image_sha256':image,'complete_streams_and_receipt_bound':True})
    total_frames+=len(requests)
assert total_frames==result['protocol_frames']==20145 and output_checks==976
assert len(result['oracle_checks'])==11 and all(result['oracle_checks'].values())
report={
    'schema':'heptatorch.independent-half-log-readback.v1',
    'status':'PASS_SCOPED_PHYSICAL_READBACK',
    'source_sha256':result['source_sha256'],'native_sha256':result['native_sha256'],
    'qualification_sha256':sha(read(QUAL/'result.json')),
    'cases':976,'elements_compared_logical_and_physical':elements,
    'case_outputs_bound_to_native_wire_responses':output_checks,
    'mathematical_reference_checked':math_count,'torch_mathematical_differences':math_differences,
    'mathematical_difference_words':[{'dtype':k[0],'input':k[1],'torch':k[2],'rne':k[3],'count':v} for k,v in math_words.items()],
    'complete_encoding_paths':6,'encodings_per_path':65536,
    'protocol_frames':total_frames,'sessions':session_reports,
    'capture_streams':{k:{'frames':len(v),'bytes':READS[str(QUAL/(k+'.frames.bin'))]['bytes']} for k,v in frames.items()},
    'cold_builds':2,'builds_read_including_predecessor':3,'objects_per_build':16,
    'compile_and_link_process_receipts':51,'driver_process_receipts':len(ci['processes']),
    'controls':{'legacy_refusals':72,'mutation':2,'resource_failure_and_identical_retry':2,'constructor_budget':2,'fallbacks':2},
    'limitations':['Complete Owner memory snapshots were compared during the live observer but were not saved; this pure reader cannot re-evaluate full-Owner byte equality.',
                   'The recorded eleven oracle provenance expressions and their source/install inputs were bound; this reader does not re-execute Torch or claim additional installation provenance.',
                   'This is the standalone 864-function Half log CPU profile; no 901 shared-image qualification, native autograd, general PyTorch contract or canonical runtime credit.'],
    'native_or_torch_execution_performed':False,
    'full_pytorch_rewrite_complete':False,
    'read_files':READS,
}
output=Path('/workspace/scratch/4686c79e6ecf/half_log_independent_readback.json')
output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='read_files'},indent=2,sort_keys=True))
