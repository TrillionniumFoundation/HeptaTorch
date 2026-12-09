"""Pure ELF-byte inventory of the fixed official Torch hard-activation kernels."""
import hashlib
import json
import mmap
from pathlib import Path
import shutil
import stat
import struct
import sys

B = Path('/home/qq/heptatorch-cbbf7222-20261208')
OUT = B / 'hard-activations-libcpu-research-v2'
LIB = B / 'strict-oracle-v1/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so'
SHA = 'afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170'


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()
    with path.open('xb') as stream:
        stream.write(raw)
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    assert sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize
    OUT.mkdir(exist_ok=False)
    before = LIB.stat()
    assert stat.S_ISREG(before.st_mode) and before.st_size == 440280512
    with LIB.open('rb') as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as raw:
        assert hashlib.sha256(raw).hexdigest() == SHA
        header = struct.unpack_from('<16sHHIQQQIHHHHHH', raw)
        assert header[0][:6] == b'\x7fELF\x02\x01' and header[2] == 62
        shoff, shentsize, shnum, shstrndx = header[6], header[11], header[12], header[13]
        assert shentsize == 64
        sections = [struct.unpack_from('<IIQQQQIIQQ', raw, shoff + shentsize*i) for i in range(shnum)]
        st = sections[shstrndx]
        names = raw[st[4]:st[4]+st[5]]
        def zstring(data, start):
            return data[start:data.index(b'\0', start)].decode('utf-8')
        inventory = [dict(name=zstring(names, row[0]), type=row[1], flags=row[2], address=row[3],
                          offset=row[4], bytes=row[5], link=row[6], entry_bytes=row[9]) for row in sections]
        hits = []
        for section in inventory:
            if section['type'] not in (2, 11):
                continue
            table = sections[section['link']]
            strings = raw[table[4]:table[4]+table[5]]
            assert section['entry_bytes'] == 24
            for offset in range(section['offset'], section['offset']+section['bytes'], 24):
                name, info, other, shndx, address, size = struct.unpack_from('<IBBHQQ', raw, offset)
                name = zstring(strings, name)
                if ('hardswish' not in name and 'hardsigmoid' not in name) or not size or (info & 15) != 2:
                    continue
                if shndx >= len(sections):
                    continue
                body_section = sections[shndx]
                file_offset = body_section[4] + address - body_section[3]
                body = raw[file_offset:file_offset+size]
                hits.append(dict(symbol=name, table=section['name'], address=address, bytes=size,
                                 file_offset=file_offset, sha256=hashlib.sha256(body).hexdigest(),
                                 code_hex=body.hex()))
        report = dict(schema='heptatorch.hard-activations.actual-fixed-torch-ELF-inventory.v1',
            status='PASS_ACTUAL_ELF_BYTES_READ_ONLY', library_path=str(LIB), library_realpath=str(LIB.resolve()),
            library_bytes=len(raw), library_sha256=SHA, sections=inventory, functions=hits,
            Torch_imported=False, Torch_kernels_executed=False, native_HeptaTorch_executed=False,
            objdump_path=shutil.which('objdump'), numerical_qualification_performed=False)
    after = LIB.stat()
    assert (before.st_dev,before.st_ino,before.st_size,before.st_mode,before.st_mtime_ns,before.st_ctime_ns) == (after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns,after.st_ctime_ns)
    record = save(OUT / 'symbols.json', report)
    progress = {}
    for name in ('preflight.json', 'oracle-lock.waiting.json', 'oracle-lock.acquired.json', 'oracle-lock.released.json', 'ci.json'):
        path = B / 'f64-final972-original279-v1' / name
        progress[name] = json.loads(path.read_bytes()) if path.is_file() else None
    if progress.get('preflight.json'):
        progress['preflight.json'] = {k:v for k,v in progress['preflight.json'].items() if k != 'built'}
    save(OUT / 'f64-progress-observed.json', progress)
    compact = [{k:v for k,v in row.items() if k != 'code_hex'} for row in hits]
    save(OUT / 'symbols-index.json', compact)
    candidates = [row for row in compact if 'AVX2' in row['symbol'] and 'kernel' in row['symbol']]
    print(json.dumps(dict(report=record, functions=len(hits), avx2_functions=len(candidates),
        first_avx2_functions=[dict(symbol=x['symbol'][:160],address=x['address'],bytes=x['bytes']) for x in candidates[:12]], objdump_path=report['objdump_path'],
        f64_progress=progress), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
