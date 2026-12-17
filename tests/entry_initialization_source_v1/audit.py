#!/usr/bin/env python3
"""Read-only source/ELF initialization diagnosis; no native qualification."""
import argparse
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

SOURCE = 'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'
ELF = 'adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'
OWNERS = 'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'

def identity(path):
    b = path.read_bytes()
    return {'path': str(path), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def functions(raw):
    return {m.group(1): m.group(0) for m in re.finditer(
        r'^fn (\w+)\([^\n]*entry\([^\n]*\n[\s\S]*?^end\n', raw, re.M)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--build', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    src = a.build / 'aggregate.hepta'
    owners = a.build / 'native/owners.hepta'
    binary = a.build / 'native/heptatorch'
    initial = [identity(x) for x in (src, owners, binary)]
    assert [x['sha256'] for x in initial] == [SOURCE, OWNERS, ELF]
    fs = functions(src.read_text())
    fs.update(functions(owners.read_text()))
    names = ['step', 'tensor_step', 'step_impl', 'make_trial', 'object_size',
             'init_state', 'so_state_size', 'so_data_base', 'so_state_init',
             'so_uput', 'putw', 'object_address', 'getw', 'clone_state',
             'state_header', 'entry']
    rows = {}
    for n in names:
        body = fs[n]
        (a.output / (n + '.hepta')).write_text(body)
        rows[n] = {'bytes': len(body.encode()), 'sha256': hashlib.sha256(body.encode()).hexdigest()}
    assert 'call(st7,slots7,pool7) {"function":"make_trial"}' in fs['step_impl']
    assert fs['step_impl'].index('"function":"make_trial"') < fs['step_impl'].index('"function":"entry"')
    assert 'branch empty initialize(s1,t1,slots1,pool1) clone(s1,t1,slots1,pool1)' in fs['make_trial']
    assert 'call(m2,slots2,pool2) {"function":"init_state"}' in fs['make_trial']
    assert 'slots5:u64 = const() {"value":64}' in fs['step_impl']
    assert 'pool5:u64 = const() {"value":131072}' in fs['step_impl']
    assert 'v8:bool = compare.ne(v4,v7)' in fs['init_state']
    assert 'buffer.fill_range(v12,v19,v20,v21)' in fs['init_state']
    assert 'v16:u64 = const() {"value":0}' in fs['init_state']
    assert 'v17:usize = buffer.len(v12)' in fs['init_state']
    assert fs['init_state'].index('buffer.fill_range') < fs['init_state'].index('"function":"so_state_init"')
    assert re.findall(r'"function":"([^"]+)"', fs['init_state']) == ['so_state_size', 'so_state_init', 'putw', 'putw']
    assert set(re.findall(r'"function":"([^"]+)"', fs['so_state_init'])) == {'so_uput'}
    assert 'v18:u64 = const() {"value":139264}' in fs['so_uput']
    assert 'v19:u64 = int.add.wrap(v18,v11)' in fs['so_uput']
    assert 'v1:u64 = const() {"value":552}' in fs['so_data_base']
    assert 'v3:u64 = const() {"value":144}' in fs['so_data_base']
    assert 'v23:u64 = const() {"value":8}' in fs['init_state']
    assert 'v26:u64 = const() {"value":64}' in fs['init_state']
    assert 'v34:u64 = const() {"value":139264}' in fs['clone_state']
    assert 'buffer.copy_range(v25,v24,v35,v35,v36)' in fs['clone_state']
    assert 'buffer.copy_range(v21,v20,v31,v31,v32)' in fs['clone_state']
    cap = 139264 + 552 * 64 + 144 + 131072
    assert cap == 305808 and cap >= 4096
    manifest = json.loads((a.build / 'native/manifest.json').read_text())
    owner_rows = [r for r in manifest['units'] if r['name'] == 'owners']
    assert len(owner_rows) == 1 and owner_rows[0]['sha256'] == OWNERS
    b = binary.read_bytes()
    assert b[:6] == b'\x7fELF\x02\x01'
    e_type, machine = struct.unpack_from('<HH', b, 16)
    entry, phoff = struct.unpack_from('<QQ', b, 24)
    phentsize, phnum = struct.unpack_from('<HH', b, 54)
    assert (e_type, machine, entry, phentsize, phnum) == (2, 62, 0x4000b0, 56, 2)
    phdrs = [dict(zip(('type','flags','offset','vaddr','paddr','filesz','memsz','align'),
                     struct.unpack_from('<IIQQQQQQ', b, phoff + i * phentsize))) for i in range(phnum)]
    startup = subprocess.run(['objdump','-D','-b','binary','-m','i386:x86-64',
        '--adjust-vma=0x400000','--start-address=0x4000b0','--stop-address=0x400380',str(binary)],
        check=True, capture_output=True)
    assert not startup.stderr
    (a.output / 'startup-disassembly.txt').write_bytes(startup.stdout)
    assert b[0xbb:0xde].hex() == '31ffbe00102000ba0300000041ba2200000049c7c0ffffffff4531c9b8090000000f05'
    assert b[0x36a] == 0xe8
    destination = 0x40036f + struct.unpack_from('<i', b, 0x36b)[0]
    assert destination == 0xe2c2cb
    final = [identity(x) for x in (src, owners, binary)]
    assert initial == final
    report = {
        'schema': 'heptatorch.source-diagnosis.entry-initialization.v1',
        'status': 'PASS_FIXED_SOURCE_INITIAL_STATE_CHAIN_AND_ACTUAL_STARTUP_READ',
        'scope': 'Source diagnosis and exact existing ELF read only; no new native execution or full35 qualification.',
        'inputs': initial, 'inputs_unchanged': initial == final,
        'functions': rows, 'owners_manifest_row': owner_rows[0],
        'initial_state': {'slots':64, 'pool':131072, 'bytes':cap,
            'formula':'139264 + (552*64 + 144 + 131072)',
            'explicit_full_buffer_zero_fill_before_entry':True,
            'family_offset':4088, 'family_initial_word':0,
            'later_init_writes':'core [8,16), [64,72); backing writes at >=139264',
            'existing_state_copy':'same capacity copies full source; migration copies complete first139264 core bytes, including family'},
        'caller_chain':['step.tensor','tensor_step.execute','step_impl.initial/attempt','make_trial.initialize','init_state','step_impl.execute','entry'],
        'actual_elf':{'entry':entry, 'program_headers':phdrs, 'initial_syscall':
            {'number':9,'address':0,'length':0x201000,'prot':3,'flags':0x22,'fd':-1,'offset':0},
            'step_call':{'instruction':0x40036a,'target':destination},
            'workspace_is_not_HIA_state':True,
            'initial_empty_owner_source':'Startup workspace +0x20/+0x28 is copied as owner pointer/length into argument +0x20/+0x28; inspect exact startup disassembly.',
            'kernel_semantics_dependency':'The fixed mmap syscall uses Linux MAP_PRIVATE|MAP_ANONYMOUS. Zeroed initial owner words rely on documented anonymous mmap semantics; HIA state clearing itself is explicit source.'},
        'not_claimed':['Legacy command0..119 family noninterference proof (separate reviewer task).','A new numerical run.','Whole PyTorch rewrite completion.']}
    (a.output / 'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'initial_state_bytes':cap,'functions':len(names)},sort_keys=True))

if __name__ == '__main__':
    main()
