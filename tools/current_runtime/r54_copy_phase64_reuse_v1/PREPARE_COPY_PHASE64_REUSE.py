"""Reuse an exactly identical HIA phase body; preserve the copy-version repair."""
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import time
import types
import zlib

WORK = Path('/workspace/scratch/d5c0a953b5f8')
BASE = Path('/tmp/heptatorch-numeric-copy-entry-v1/candidate')
OUT = WORK / 'root-copy-phase64-reuse-v1'
RELATION = WORK / 'root_copy_entry_complete110.json'
RUNTIME = 'source82/tools/current_runtime/source/runtime.hepta'
MANIFEST = 'source82/tools/current_runtime/source/manifest.json'
BUILDER = 'source82/tools/current_runtime/build.py'
UNIT = 'source82/tools/current_runtime/source/units/hardswish_inplace_math_r46_v1.hepta'
NAME = 'hardswish_inplace_phase64_r46_v1'
CALLEE = 'native_parameterized_leaky_phase'

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def stamp(s):
    return tuple(getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns'))

def read(path, expected):
    need(not path.is_symlink(), 'no symlink source')
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and stamp(before) == stamp(after) == stamp(path.stat()), 'stable complete regular source')
    need(pin(raw) == expected, 'whole source pin: ' + str(path))
    return raw

def edits(raw, changes):
    before = raw
    records = []
    for old, new in changes:
        need(raw.count(old) == 1, 'one complete edited span')
        offset = raw.index(old)
        updated = raw[:offset] + new + raw[offset+len(old):]
        records.append(dict(offset=offset, before_utf8=old.decode(), after_utf8=new.decode(), input=pin(raw), output=pin(updated)))
        raw = updated
    restored = raw
    for record in reversed(records):
        old, new = record['before_utf8'].encode(), record['after_utf8'].encode()
        offset = record['offset']
        need(pin(restored) == record['output'] and restored[offset:offset+len(new)] == new, 'whole reverse output')
        restored = restored[:offset] + old + restored[offset+len(new):]
        need(pin(restored) == record['input'], 'whole reverse input')
    need(restored == before, 'complete reverse equals original file')
    return raw, dict(before=pin(before), after=pin(raw), edits=records, complete_reverse_equals_original=True)

def main():
    started = time.monotonic()
    relation_raw = read(RELATION, dict(bytes=138589, sha256='9317e4b957c7be216e2f791bc784cd3804b1e437e1a75ce4bd1fa8f18a78b38e'))
    relation = json.loads(relation_raw)
    need(len(relation['all110_after']) == 110, 'full input closure')
    table = {name: read(BASE/name, row) for name,row in relation['all110_after'].items()}
    need(pin(table[BUILDER]) == dict(bytes=18797, sha256='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'), 'original build source')
    B = types.ModuleType('fixed_original_runtime_build')
    B.__file__ = str(BASE/BUILDER)
    exec(compile(table[BUILDER], B.__file__, 'exec'), B.__dict__)
    need(B.LIMITS == relation['limits'] and len(B.LIMITS) == 14, 'all original fourteen limits')
    manifest = json.loads(table[MANIFEST])
    need(set(manifest) == {'name','runtime','schema','units'}, 'exact manifest roles')
    source_root = BASE/'source82/tools/current_runtime/source'
    def check(values, spec):
        reads = []
        def bind(path, expected):
            name = str(path.relative_to(BASE))
            raw = values[name]
            need(pin(raw)['sha256'] == expected, 'complete bound original build source')
            reads.append(name)
            return raw
        result = B.check_sources(spec, source_root, bind)
        need(len(reads) == 65 and len(set(reads)) == 65, 'complete original64 plus runtime source reads')
        return result, reads
    (runtime, old_units, old_summary), old_reads = check(table, manifest)
    need(old_summary == relation['after_summary'], 'exact copy-version candidate baseline')
    parsed = B.parse_source(runtime)
    old_function = parsed['definitions'][NAME]
    callee = parsed['definitions'][CALLEE]
    need(old_function.replace(('fn '+NAME+'(').encode(), ('fn '+CALLEE+'(').encode(), 1) == callee, 'entire two phase bodies identical except function name')
    need(parsed['signatures'][NAME] == parsed['signatures'][CALLEE], 'all parameter result effect types equal')
    need(NAME not in parsed['calls'][CALLEE] and CALLEE not in parsed['calls'][CALLEE], 'no introduced direct recursion')
    new_function = (
        'fn '+NAME+'(s:mutbuf,p:u64,index:u64,left:u64,right:u64) -> (u64) effects(read,write,trap) entry(start)\n'
        'block start(s:mutbuf,p:u64,index:u64,left:u64,right:u64)\n'
        '  reused_f64:u64 = call(s,p,index,left,right) {"function":"'+CALLEE+'"}\n'
        '  ret(reused_f64)\nend\n'
    ).encode()
    old_unit = B.parse_source(table[UNIT], unit=True)
    need(CALLEE not in old_unit['signatures'] and old_unit['definitions'][NAME] == old_function, 'one new exact external callee')
    declaration = callee.splitlines(keepends=True)[0].replace(b'entry(start)', b'external()')
    need(declaration.endswith(b'external()\n'), 'exact declaration of actual provider')
    headers = [m for m in B.HEADER.finditer(table[UNIT]) if m[5] != b'external()']
    first_header = headers[0][0]
    after = dict(table)
    after[RUNTIME], runtime_inverse = edits(runtime, [(old_function, new_function)])
    after[UNIT], unit_inverse = edits(table[UNIT], [(old_function,new_function), (first_header,declaration+first_header)])
    updated_runtime = B.parse_source(after[RUNTIME])
    need(set(parsed['definitions']) == set(updated_runtime['definitions']) and len(parsed['definitions']) == 4470, 'exact complete function set')
    changed_functions = [n for n in parsed['definitions'] if parsed['definitions'][n] != updated_runtime['definitions'][n]]
    need(changed_functions == [NAME], 'only one complete HIA function body changed')
    need(updated_runtime['definitions'][CALLEE] == callee, 'shared implementation unchanged')
    new_manifest = json.loads(table[MANIFEST])
    new_manifest['name'] = 'heptatorch-r54-smallint-copy-entry-phase64-reuse-v1'
    for k in ('functions','blocks','instructions'):
        new_manifest['runtime'][k] = updated_runtime[k]
    new_manifest['runtime']['sha256'] = pin(after[RUNTIME])['sha256']
    matches = [e for e in new_manifest['units'] if e['path'] == 'units/hardswish_inplace_math_r46_v1.hepta']
    need(len(matches) == 1, 'one exact changed unit')
    matches[0]['sha256'] = pin(after[UNIT])['sha256']
    after[MANIFEST] = enc(new_manifest)
    (_, new_units, new_summary), new_reads = check(after, new_manifest)
    need(new_summary['module_dependencies'] == old_summary['module_dependencies'], 'original whole module dependency graph unchanged')
    need(new_summary['functions'] == 4470 and new_summary['blocks'] == old_summary['blocks']-5 and new_summary['instructions'] == old_summary['instructions']-54, 'exact whole source counts')
    abi = []
    for (old_entry, _, old_view), (new_entry, _, new_view) in zip(old_units,new_units):
        need(old_entry['name'] == new_entry['name'] and old_view['exports'] == new_view['exports'], 'all64 export order retained')
        need(all(old_view['signatures'][n] == new_view['signatures'][n] for n in old_view['exports']), 'all64 exported ABI retained')
        abi.append(dict(unit=old_entry['name'], exports=old_view['exports'], all_exported_signatures_equal=True))
    changed_files = sorted(k for k in table if table[k] != after[k])
    need(changed_files == sorted([RUNTIME,MANIFEST,UNIT]), 'only three complete source members changed')
    need(all(table[k] == after[k] for k in table if k.startswith(('client14/','canonical-client14/'))), 'all28 public client members unchanged')
    for name,row in relation['all110_after'].items():
        need(read(BASE/name,row) == table[name], 'complete baseline readback')
    output = {
        'FUNCTION_BEFORE.hepta': old_function,
        'FUNCTION_CALLEE.hepta': callee,
        'FUNCTION_AFTER.hepta': new_function,
        'RUNTIME_WHOLE_EDIT.json': enc(runtime_inverse),
        'UNIT_WHOLE_INVERSE.json': enc(dict(unit_inverse, complete_before_utf8=table[UNIT].decode(), complete_after_utf8=after[UNIT].decode())),
        'MANIFEST_WHOLE_INVERSE.json': enc(dict(before=dict(pin=pin(table[MANIFEST]),whole_utf8=table[MANIFEST].decode()), after=dict(pin=pin(after[MANIFEST]),whole_utf8=after[MANIFEST].decode()))),
        'hardswish_inplace_math_r46_v1.after.hepta': after[UNIT],
        'manifest.after.json': after[MANIFEST],
    }
    compressed = zlib.compress(after[RUNTIME], 9)
    decoder = zlib.decompressobj()
    restored = decoder.decompress(compressed,len(after[RUNTIME])+1)
    need(restored == after[RUNTIME] and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoder.flush() == b'', 'entire runtime transport inverse')
    output['runtime.after.zlib-base64.json'] = enc(dict(compressed=pin(compressed), decoded=pin(after[RUNTIME]), data_base64=base64.b64encode(compressed).decode()))
    proof = dict(schema='heptatorch.r54.copy-entry-phase64-reuse.v1', status='PASS_COMPLETE_SOURCE_RELATION_ONLY', base_relation=pin(relation_raw), all110_before={k:pin(v) for k,v in table.items()}, all110_after={k:pin(v) for k,v in after.items()}, changed_files=changed_files, changed_functions=changed_functions, original_complete_bodies_equal_after_name_substitution=True, original_shared_function_unchanged=True, original_limits=B.LIMITS, old_summary=old_summary, new_summary=new_summary, original_reads=old_reads, candidate_reads=new_reads, all64_export_ABI=abi, retained_other_HIA_functions=4469, retained_public_client_members=28, original_image_bytes=16777216, candidate_image_bytes=None, machine_stack_qualification=None, native_numerical_qualification=None, full_SOURCE_admission=None, copy_version_checks_preserved=True, elapsed_seconds=time.monotonic()-started)
    output['COMPLETE110_RELATION.json'] = enc(proof)
    OUT.mkdir(mode=0o700, exist_ok=False)
    for name, contents in output.items():
        with (OUT/name).open('xb') as stream:
            stream.write(contents)
        need((OUT/name).read_bytes() == contents, 'complete durable artifact readback')
    ledger = dict(schema='heptatorch.r54.copy-phase64-reuse-delivery.v1', files=[dict(name=n,path=str(OUT/n),**pin(v),git_blob_sha1=hashlib.sha1(('blob '+str(len(v))+'\0').encode()+v).hexdigest()) for n,v in output.items()], full_SOURCE_admission=None, native_qualification=None)
    (OUT/'DELIVERY_LEDGER.json').write_bytes(enc(ledger))
    print(json.dumps(dict(status=proof['status'], output=str(OUT), files=len(output), bytes=sum(map(len,output.values())), source_counts={k:new_summary[k] for k in ('functions','blocks','instructions')}, changed_files=changed_files, runtime=pin(after[RUNTIME]), qualification=None),sort_keys=True))

if __name__ == '__main__':
    main()
