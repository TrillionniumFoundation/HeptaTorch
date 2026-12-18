"""Derive the complete original object/entry ABI reader for the actual I64 image.

This preparation reads every native object and recomputes every relocation.
It does not execute a native image, attach to a process, or qualify a test.
"""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys
import types

OLD_READER = "6bfd8a8bd62e76ad68c42dd525214d88833b5af45fe52593c50f5b319cbabc10"
SOURCE = "0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad"
IMAGE = "cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5"
BUILD = "677d8cb57a9c66b1bc8cdc502f7f48e1763dcdebaf6063733a7e2cc4373658c9"
MANIFEST = "c69265f392eaf0a3889392627a5718be293c857383be73662f204546fed8197d"
OWNERS = "7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"
BASE_PROFILE = "bde1b00c10c9158ea298a77442df413f636672e56d300935a1632298be029528"
FIELDS = ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def derive(raw):
    need(identity(raw) == dict(bytes=15384, sha256=OLD_READER), 'whole original ABI reader')
    current = raw.decode()
    edits = []

    def change(label, before, after):
        nonlocal current
        need(before != after and current.count(before) == 1 and after not in current,
             'one complete ABI adaptation anchor: ' + label)
        current = current.replace(before, after, 1)
        edits.append(dict(label=label, before=before, after=after, count=1))

    change('actual source SHA',
           'SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"',
           'SOURCE = "' + SOURCE + '"')
    change('actual image SHA',
           'NATIVE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"',
           'NATIVE = "' + IMAGE + '"')
    change('actual native-first physical directory', '    native = cold / "native"\n',
           '    native = cold / "native-first"\n')
    change('whole actual aggregate physical path',
           '             native / "runtime.hepta", cold / "aggregate.hepta"]',
           '             native / "runtime.hepta", cold / "partition" / "runtime.hepta"]')
    change('read whole actual aggregate from partition',
           '    aggregate = (cold / "aggregate.hepta").read_bytes()',
           '    aggregate = (cold / "partition" / "runtime.hepta").read_bytes()')
    change('complete actual 29 manifest units',
           '    need(len(manifest["units"]) == 54, "54 manifest units")',
           '    need(len(manifest["units"]) == 29, "all actual 29 manifest units")')
    change('complete actual 29 object census',
           '    need(len(set(unit_names)) == 54 and set(unit_names) == {p.stem for p in native.glob("*.o")},',
           '    need(len(set(unit_names)) == 29 and set(unit_names) == {p.stem for p in native.glob("*.o")},')
    change('whole actual executable byte count',
           '    need(identity(elf) == {"bytes": 10674176, "sha256": NATIVE}, "fixed actual ELF")',
           '    need(identity(elf) == {"bytes": 12525568, "sha256": NATIVE}, "fixed actual ELF")')
    change('whole actual aggregate byte count',
           '    need(identity(aggregate) == {"bytes": 9255978, "sha256": SOURCE}, "fixed actual source")',
           '    need(identity(aggregate) == {"bytes": 11118177, "sha256": SOURCE}, "fixed actual source")')
    change('actual whole build census',
           '         and build["functions"] == 2831 and len(build["units"]) == build["units_planned"] == 54,',
           '         and build["functions"] == 3395 and len(build["units"]) == build["units_planned"] == 29,')
    change('all actual linked global exports',
           '    need(len(symbols) == build["global_exports"] == 2842, "all 2842 exported functions")',
           '    need(len(symbols) == build["global_exports"] == 3406, "all actual 3406 exported functions")')
    change('exact current entry symbol is bound to its complete unchanged source and actual object',
           '    need(entry["object"] == "hiatypedseed2831_45" and entry["value"] == 0x68801\n'
           '         and entry["size"] == 3509 and entry["address"] == 0xd5b381, "fixed entry symbol")',
           '    entry_source_units = [name for name in unit_names if\n'
           '        re.search(rb"(?m)^fn entry\\([^\\n]* entry\\(", (native / (name + ".hepta")).read_bytes())]\n'
           '    need(entry_source_units == [entry["object"]] and entry["size"] == 3509\n'
           '         and identity(source_function(aggregate, "entry")) == dict(bytes=2343,\n'
           '             sha256="59decba7e1d8b9f73c89ea3597718a467bec98482170f0872e8d8b5ec306ddb0"),\n'
           '         "unique complete current entry source, original full body and compiler function size")')
    change('exact current unique caller is derived from complete owners relocations',
           '    need(call["relocation_offset"] == 0x1753 and call["return_address"] == 0xe28937,\n'
           '         "exact original owners call and return")',
           '    need(call["relocation_offset"] >= 127\n'
           '         and call["return_address"] == owners["address"] + call["relocation_offset"] + 4\n'
           '         and call["entry_address"] == entry["address"],\n'
           '         "unique current owners relocation, exact call target and return instruction")')
    change('full original caller packet at the actual single call',
           '    need(owners["text"][0x16d4:0x1752] == packet, "all caller packet stores and RDI/RSI setup")',
           '    need(owners["text"][call["relocation_offset"]-127:call["relocation_offset"]-1] == packet,\n'
           '         "all original caller packet stores and RDI/RSI setup at actual unique call")')
    change('full original result load at actual return',
           '    need(owners["text"][0x1757:0x175e] == result_load, "caller reads result area after return")',
           '    need(owners["text"][call["relocation_offset"]+4:call["relocation_offset"]+11] == result_load,\n'
           '         "caller reads the unchanged result area at actual return")')
    change('entire actual caller packet stack area',
           '        packet += b"\\x48\\x89\\x85" + struct.pack("<i", -0xbf0 + i * 8)\n'
           '    packet += b"\\x48\\x8d\\xbd" + struct.pack("<i", -0xbf0)\n'
           '    packet += b"\\x48\\x8d\\xb5" + struct.pack("<i", -0x9f0)',
           '        packet += b"\\x48\\x89\\x85" + struct.pack("<i", -0xd20 + i * 8)\n'
           '    packet += b"\\x48\\x8d\\xbd" + struct.pack("<i", -0xd20)\n'
           '    packet += b"\\x48\\x8d\\xb5" + struct.pack("<i", -0xb20)')
    change('actual result packet stack slot',
           '    result_load = b"\\x48\\x8b\\x85" + struct.pack("<i", -0x9f0)',
           '    result_load = b"\\x48\\x8b\\x85" + struct.pack("<i", -0xb20)')
    result = current.encode()
    inverse = current
    for row in reversed(edits):
        need(inverse.count(row['after']) == 1, 'unique complete inverse anchor')
        inverse = inverse.replace(row['after'], row['before'], 1)
    need(inverse.encode() == raw, 'complete original ABI source byte inverse')
    a = {n.name:ast.dump(n, include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
    b = {n.name:ast.dump(n, include_attributes=False) for n in ast.parse(result).body if isinstance(n,ast.FunctionDef)}
    need(set(a) == set(b) and [n for n in a if a[n] != b[n]] == ['audit'],
         'only complete audit input/layout binding changes; all parsers and helpers exact')
    compile(result, '<whole-current-entry-audit>', 'exec')
    return result, dict(original=identity(raw), derived=identity(result), edits=edits,
                       whole_file_inverse_exact=True, unchanged_definitions=sorted(n for n in a if a[n] == b[n]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('basis','base-profile','cold','output'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'original isolated assertion-enabled source-only execution')
    need(not a.output.exists() and a.output.is_absolute(), 'fresh independent output')
    mem = dict(line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())
    need(int(mem['MemAvailable'].split()[0])*1024 >= 2*1024**3, 'original 2 GiB memory startup reserve')
    need(shutil.disk_usage(a.output.parent).free >= 2*1024**3, 'original 2 GiB disk startup reserve')
    a.output.mkdir(parents=True)
    records, identities = {}, {}
    def bind(path, pin=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, 'literal canonical physical input')
        before = path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'single-link input')
        raw = path.read_bytes();after = path.lstat()
        fields = tuple(getattr(after,k) for k in FIELDS)
        need(tuple(getattr(before,k) for k in FIELDS) == fields, 'full stable physical read')
        need(pin is None or sha(raw) == pin, 'full physical input SHA')
        rec = dict(**identity(raw),mode=stat.S_IMODE(after.st_mode))
        need(records.setdefault(str(path),rec) == rec and identities.setdefault(str(path),fields) == fields,
             'all repeated physical inputs unchanged')
        return raw
    raw = bind(a.basis,OLD_READER)
    base = json.loads(bind(a.base_profile,BASE_PROFILE))
    bind(a.cold/'native-first/build.json',BUILD)
    bind(a.cold/'native-first/manifest.json',MANIFEST)
    bind(a.cold/'native-first/owners.hepta',OWNERS)
    effective, inverse = derive(raw)
    path = a.output/'effective-entry-abi.py';path.write_bytes(effective)
    (a.output/'whole-reader-inverse.json').write_bytes(encoded(inverse))
    m = types.ModuleType('actual_I64_complete_entry_abi');m.__file__=str(path)
    exec(compile(effective,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    report = m.audit(a.cold)
    need(report['objects_count'] == 29 and report['exports_resolved'] == 3406
         and report['all_inputs_unchanged'] is True and len(report['entry_calls']) == 1,
         'complete current object ABI gate executed')
    # The actual current owners object moves each packet area by 38 stack words. All
    # original source argument slots, eight packet slots, registers and widths
    # remain bound. Only the two packet areas move by those exact 304 bytes.
    import struct
    expected_abi = dict(base['argument_convention'])
    original_packet = bytes.fromhex(expected_abi['caller_packet']['hex'])
    packet = bytearray(original_packet)
    for offset, old_value, new_value in [(i*14+10, -0xbf0+i*8, -0xd20+i*8) for i in range(8)] + [(115,-0xbf0,-0xd20),(122,-0x9f0,-0xb20)]:
        need(struct.unpack_from('<i',packet,offset)[0] == old_value, 'complete original packet field')
        struct.pack_into('<i',packet,offset,new_value)
    expected_abi['caller_packet'] = dict(**identity(bytes(packet)),hex=bytes(packet).hex())
    need(report['packed_abi'] == expected_abi, 'entire original four-buffer ABI with explicit current stack locations')
    for input_path,row in report['inputs_before'].items():
        need(identity(bind(Path(input_path),row['sha256'])) == row, 'full original ABI physical inputs re-read')
    complete = encoded(report)
    (a.output/'complete-entry-abi.json').write_bytes(complete)
    (a.output/'complete-entry-abi.json.gz').write_bytes(gzip.compress(complete,mtime=0))
    profile = dict(base)
    profile.update(schema='heptatorch.actual-I64-3395.source-bound-family-watchpoint-profile.v1',
                   native_sha256=IMAGE,native_bytes=12525568,entry_address=report['entry']['address'],
                   argument_convention=report['packed_abi'],
                   expected_return_address=report['entry_calls'][0]['return_address'],
                   complete_object_relocation_binding=dict(objects=29,relocations=report['relocations_recomputed'],
                                                          report_sha256=sha(complete)))
    profile_raw = encoded(profile);(a.output/'profile.json').write_bytes(profile_raw)
    for input_path,row in list(records.items()):
        bind(Path(input_path),row['sha256'])
    result = dict(status='PASS_ACTUAL_COMPLETE_CURRENT_ENTRY_ABI_ONLY',source_sha256=SOURCE,native_sha256=IMAGE,
                  complete_report=identity(complete),profile=identity(profile_raw),source_inverse=inverse,
                  inputs=records,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,
                  family_observation_performed=False,numerical_qualification_transferred=False)
    (a.output/'report.json').write_bytes(encoded(result))
    print(json.dumps({k:result[k] for k in ('status','complete_report','profile','native_executed','Torch_executed')},sort_keys=True))


if __name__ == '__main__':
    main()
