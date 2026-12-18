#!/usr/bin/env python3
"""Read-only diagnosis of already captured low-rank 57/58 after-free events.

This does not run a native image or Torch and does not alter an expectation.
All original inputs are pinned before and after the read. Complete Owner bytes,
raw requests/responses, and complete source bodies remain the evidence.
"""
import ast
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys
import time
import traceback
import zlib

CAPTURE = Path('/tmp/HeptaTorch-lowrank-f32-double3395-native24-v2')
ACTUAL = CAPTURE / 'native-lowrank24/actual'
SOURCE = Path('/tmp/HeptaTorch-f32-double3395-native-H-v1/build/composed/aggregate.hepta')
IMAGE = Path('/tmp/HeptaTorch-f32-double3395-native-H-v1/build/native-first/heptatorch')
ORIGINAL = Path('/tmp/HeptaTorch-lowrank-f32-double3395-baseline24-source-v3/prepared/native/observer-basis/original')
OUTPUT = Path('/tmp/HeptaTorch-lowrank24-afterfree-readback-v1')
SOURCE_PIN = {'bytes':11117974,'sha256':'efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890'}
IMAGE_PIN = {'bytes':12525568,'sha256':'692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3'}
REPORT_PIN = {'bytes':3356514,'sha256':'2cf70047db05825e3603b55b966093b215da711aaf3a8dac974e72c54138d828'}
ORIGINAL_PINS = {
 'protocol.py':'7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9',
 'owner_client.py':'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b',
 'memory.py':'b667dcc5b3537372621acc4b88ccc3f4c61c0bf8b8fe8f489c3bcce754b6f9c3',
 'basis-half-native.py':'9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f',
}
ROOTS = ['backward_command','ranknf64suffix_previous_backward_command',
 'ranknmmad3128_previous_backward_command','view_previous_backward_command',
 'partial_command','partial_execute','dist_partial_command',
 'ranknf64partial_previous_partial_command','ranknf64prefix_previous_partial_command',
 'ranknmmad3128_previous_partial_command','f64partial2850_previous_partial_command',
 'view_previous_partial_command','dtype_original_backward_execute',
 'gradient_clear_marks','history_original_release_backward_scratch','record_body']
INPUTS = {}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, expected=None):
    path = Path(path)
    raw = path.read_bytes()
    identity = pin(raw)
    if isinstance(expected, str):
        need(identity['sha256'] == expected, 'complete input SHA: ' + str(path))
    elif expected is not None:
        need(identity == expected, 'complete input identity: ' + str(path))
    previous = INPUTS.setdefault(str(path), identity)
    need(previous == identity, 'input stayed unchanged during read: ' + str(path))
    return raw

def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with path.open('xb') as stream:
        stream.write(raw)
    return pin(raw)

def save_raw(path, raw):
    with Path(path).open('xb') as stream:
        stream.write(raw)
    return pin(raw)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def frames(raw, magic):
    result, at = [], 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'complete framed header')
        actual, size = struct.unpack_from('<8sQ', raw, at)
        need(actual == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw),
             'complete framed extent and magic')
        result.append(raw[at+16:at+16+size])
        at += 16 + size
    need(at == len(raw), 'complete framed EOF')
    return result

def commands(raw):
    magic, count, size, reserved = struct.unpack_from('<8s3Q', raw)
    need(magic == b'HTORCH03' and reserved == 0 and size == len(raw) and
         32 + 64 * count <= len(raw), 'complete original request packet')
    return [list(struct.unpack_from('<8Q', raw, 32 + 64*i)) for i in range(count)]

def source_functions(raw):
    text = raw.decode()
    found = list(re.finditer(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', text, re.M))
    bodies = {m[1]:m[0] for m in found}
    need(len(found) == len(bodies) == len(re.findall(r'^fn ', text, re.M)) == 3395,
         'all current source function bodies, no duplicate or partial match')
    calls = {}
    for name, body in bodies.items():
        called = set()
        for line in body.splitlines():
            if '"function"' in line:
                tail = line[line.find('{'):]
                value = json.loads(tail)
                need(isinstance(value.get('function'), str), 'explicit complete call metadata')
                called.add(value['function'])
        calls[name] = sorted(called)
    need(all(name in bodies for row in calls.values() for name in row), 'complete source call endpoints')
    todo, closure = list(ROOTS), set()
    while todo:
        name = todo.pop()
        need(name in bodies, 'actual complete requested source body: ' + name)
        if name not in closure:
            closure.add(name)
            todo.extend(calls[name])
    return bodies, calls, closure

def owner(record, directory, cache):
    archive = record['archive']
    path = Path(archive['path'])
    if not path.is_absolute():
        path = directory / path
    need(path.is_relative_to(CAPTURE), 'Owner archive is inside the existing original capture')
    key = (str(path), record['raw']['sha256'])
    if key not in cache:
        packed = read(path, {'bytes':archive['bytes'],'sha256':archive['sha256']})
        decoder = zlib.decompressobj(31)
        raw = decoder.decompress(packed, (64 << 20) + 1)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and
             len(raw) <= 64 << 20 and pin(raw) == record['raw'], 'whole Owner gzip CRC, EOF and raw SHA')
        cache[key] = raw
    raw = cache[key]
    need(len(raw) == record['length'] and record['live'] == 1, 'complete original live Owner extent')
    return raw

def differences(before, after, memory):
    need(len(before) == len(after), 'exact after-free Owner extent remains directly comparable')
    left, right = memory.Memory(before), memory.Memory(after)
    changed_bytes = [i for i, (a,b) in enumerate(zip(before, after)) if a != b]
    word_offsets = sorted({i // 8 * 8 for i in changed_bytes})
    page_ranges = []
    for side, model in [('before',left),('after',right)]:
        for page in range(512):
            address = model.q(4096 + page*8)
            if address:
                need(address >> 63 == 1, 'actual relative descriptor page')
                start = model.start + (address & ((1 << 63)-1))
                need(start + 672*256 <= len(model.raw), 'whole actual descriptor page extent')
                page_ranges.append((side,page,start,start+672*256))
    descriptor_indices = set()
    rows = []
    for offset in word_offsets:
        item = dict(offset=offset, before=left.q(offset), after=right.q(offset), locations=[])
        if offset < memory.BASE:
            item['locations'].append(dict(region='header-or-header-array', byte_offset=offset))
        for side, model in [('before',left),('after',right)]:
            relative = offset-(memory.BASE+128)
            if 0 <= relative < 8*model.slots*64:
                kind = relative//(model.slots*64)+1
                slot = (relative//64)%model.slots+1
                item['locations'].append(dict(side=side,region='Owner-object-table',kind=kind,slot=slot,word=(relative%64)//8))
        for side,page,start,end in page_ranges:
            if start <= offset < end:
                index = page*256+(offset-start)//672
                word = ((offset-start)%672)//8
                item['locations'].append(dict(side=side,region='descriptor',index=index,word=word))
                descriptor_indices.add((side,index,start+(index%256)*672))
        rows.append(item)
    descriptors = []
    for side,index,at in sorted(descriptor_indices):
        raw = before if side == 'before' else after
        descriptors.append(dict(side=side,index=index,offset=at,words=list(struct.unpack_from('<84Q',raw,at))))
    return dict(before=pin(before),after=pin(after),byte_offsets=changed_bytes,
                changed_bytes=len(changed_bytes),changed_words=rows,complete_changed_descriptors=descriptors,
                before_live_counts=left.live_counts(),after_live_counts=right.live_counts(),
                before_header_words=list(struct.unpack_from('<64Q',before)),
                after_header_words=list(struct.unpack_from('<64Q',after)))

def main():
    started = time.monotonic()
    OUTPUT.mkdir(exist_ok=False)
    def audit(event, args):
        if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.exec','ctypes.dlopen') or event.startswith('socket.'):
            raise RuntimeError('diagnostic cannot execute native/Torch, dynamic libraries or network: ' + event)
        if event == 'open':
            path, mode, flags = args
            if isinstance(path,(str,bytes)) and (flags & 3 or flags & 64 or flags & 512 or flags & 1024):
                need(Path(path).is_relative_to(OUTPUT), 'all writes stay in the new diagnosis output')
    sys.addaudithook(audit)
    for name, expected in ORIGINAL_PINS.items():
        read(ORIGINAL/name, expected)
    wire = load(ORIGINAL/'protocol.py','lowrank_original_wire_readonly')
    memory = load(ORIGINAL/'memory.py','lowrank_original_complete_memory_readonly')
    source = read(SOURCE,SOURCE_PIN)
    read(IMAGE,IMAGE_PIN)
    bodies,calls,closure = source_functions(source)
    selected = {name:dict(body=bodies[name],**pin(bodies[name].encode()),calls=calls[name]) for name in sorted(closure)}
    source_proof = dict(schema='heptatorch.lowrank24.afterfree.complete-source.v1',source=SOURCE_PIN,
                        roots=ROOTS,all_functions=3395,closure_count=len(closure),functions=selected)
    source_pin = save(OUTPUT/'complete-source-functions.json',source_proof)
    source_gzip_pin = save_raw(OUTPUT/'complete-source-functions.json.gz',gzip.compress((OUTPUT/'complete-source-functions.json').read_bytes(),compresslevel=9,mtime=0))
    aggregate_raw = read(ACTUAL/'report.json',REPORT_PIN)
    aggregate = json.loads(aggregate_raw)
    need(aggregate['cases']==24 and aggregate['frames']==1860 and aggregate['complete_Owner_endpoints']==3720 and
         aggregate['status']=='FAIL_OBSERVATION' and aggregate['functionality_incomplete']==[], 'unaltered actual failed baseline24 report')
    aggregate_gzip_pin = save_raw(OUTPUT/'original-aggregate-report.json.gz',gzip.compress(aggregate_raw,compresslevel=9,mtime=0))
    result = []
    frame_count = owner_count = 0
    for index, row in enumerate(aggregate['rows']):
        directory = ACTUAL/('%03d'%index)
        original_row = json.loads(read(directory/'report.json'))
        need(original_row==row, 'complete original aggregate row equality')
        ledger = json.loads(read(directory/'frames.json'))
        requests = frames(read(directory/'raw/requests.frames.bin'), b'HTOWNR01')
        responses = frames(read(directory/'raw/responses.frames.bin'), b'HTOWNS01')
        transport = json.loads(read(directory/'raw/transport.json'))
        need(isinstance(ledger,list) and len(ledger)==len(requests)==len(responses)==row['frames']==transport['frames'], 'whole per-case frame census')
        need(transport['exit_code']==row['native_exit_code']==0 and transport['pid']==row['actual_pid'] and
             transport['executable_sha256']==IMAGE_PIN['sha256'] and transport['responses_before_stdin_eof'] is True,
             'actual original process identity and complete transport finish')
        cache, events = {}, []
        for at,(entry,request,response,tr) in enumerate(zip(ledger,requests,responses,transport['rows'])):
            need(entry['frame']==at+1==tr['frame'] and tr['pid']==row['actual_pid'] and tr['stdin_open'] is True and
                 tr['response_bytes']==len(response), 'original PID and request/response order')
            need(pin(request)==entry['request'] and pin(response)==entry['response'], 'complete framed bytes match original ledger')
            command = commands(request)
            status,records = wire.parse(response)
            need(status==entry['status'], 'original actual parsed status')
            before = owner(entry['before'],directory,cache)
            after = owner(entry['after'],directory,cache)
            if entry['label']=='after-freed-backward':
                need(len(command)==1 and command[0][0]==row['spec']['backward_opcode'], 'exact original after-free command')
                event = dict(frame=entry['frame'],label=entry['label'],commands=command,status=status,
                    records=[dict(opcode=r['opcode'],value=r['value'],payload_hex=r['payload'].hex(),
                                  payload_words=list(struct.unpack('<%dQ'%(len(r['payload'])//8),r['payload'])) if len(r['payload'])%8==0 else None) for r in records],
                    request=entry['request'],response=entry['response'],original_owner_before=entry['before'],original_owner_after=entry['after'],
                    difference=differences(before,after,memory))
                events.append(event)
            frame_count += 1
            owner_count += 2
        need(len(events)==1, 'one original after-free event in every failed case')
        result.append(dict(index=index,name=row['name'],opcode=row['spec']['backward_opcode'],
                           original_error=row['error'],after_free=events[0],frames=len(ledger)))
    need(frame_count==1860 and owner_count==3720 and len(result)==24, 'all original raw frames and Owners independently read')
    unchanged = {}
    for name,expected in INPUTS.items():
        observed=pin(Path(name).read_bytes())
        need(observed==expected,'whole input reread unchanged: '+name)
        unchanged[name]=observed
    report = dict(schema='heptatorch.lowrank24.afterfree.raw-readback.v1',status='PASS_COMPLETE_READBACK_ONLY',
                  numerical_qualification=False,original_observation_status='FAIL_OBSERVATION',native_executed=False,Torch_executed=False,
                  cases=24,frames=frame_count,complete_Owner_endpoints=owner_count,rows=result,
                  source_functions=source_pin,source_functions_gzip=source_gzip_pin,original_aggregate=REPORT_PIN,
                  original_aggregate_gzip=aggregate_gzip_pin,complete_inputs=unchanged,
                  elapsed_seconds=time.monotonic()-started)
    report_pin=save(OUTPUT/'report.json',report)
    summary=dict(schema=report['schema'],status=report['status'],original_observation_status=report['original_observation_status'],
                 numerical_qualification=False,report=report_pin,source_functions=source_pin,source_functions_gzip=source_gzip_pin,
                 original_aggregate_gzip=aggregate_gzip_pin,cases=24,frames=frame_count,complete_Owner_endpoints=owner_count,
                 rows=[dict(index=r['index'],name=r['name'],opcode=r['opcode'],status=r['after_free']['status'],records=r['after_free']['records'],
                            changed_bytes=r['after_free']['difference']['changed_bytes'],changed_words=r['after_free']['difference']['changed_words']) for r in result],
                 elapsed_seconds=report['elapsed_seconds'])
    save(OUTPUT/'summary.json',summary)
    print(json.dumps({k:v for k,v in summary.items() if k!='rows'},sort_keys=True),flush=True)

if __name__=='__main__':
    try:
        main()
    except BaseException:
        if OUTPUT.exists() and not (OUTPUT/'failure.json').exists():
            save(OUTPUT/'failure.json',dict(status='FAIL_READBACK',error=traceback.format_exc(),inputs=INPUTS,
                 numerical_qualification=False,native_executed=False,Torch_executed=False))
        raise
