#!/usr/bin/env python3
"""Derive a read-only Saved reference census from the complete current audit."""
import argparse, hashlib, json, re
from pathlib import Path

PARENT = {'bytes': 12576479, 'sha256': '59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec'}
MAX = 18446744073709551615
HERE = Path(__file__).resolve().parent

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def functions(raw):
    pairs = list(re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {m[1].decode(): m[0] for m in pairs}
    assert len(result) == len(pairs) == raw.count(b'\nfn ')
    return result

def exact(text, before, after, edits):
    assert text.count(before) == 1, before
    changed = text.replace(before, after)
    assert changed.count(after) == 1 and changed.replace(after, before) == text
    edits.append({'before': before, 'after': after})
    return changed

def saved_reader(original):
    """Keep every identity predicate; replace only scratch mutation and result."""
    lines = original.splitlines(keepends=True)
    out = []
    block = None
    skip = False
    for line in lines:
        if line.startswith('fn '):
            out.append(line.replace('binary_saved_audit(v0:mutbuf,v1:u64)',
                                    'f32savedfill3840_saved_refs(v0:mutbuf,v1:u64,target_b0:u64)'))
            continue
        match = re.match(r'block (b\d+)\((.*)\)\n$', line)
        if match:
            block = match[1]
            suffix = ',target_' + block + ':u64'
            if block != 'b0': suffix += ',matched_' + block + ':u64'
            out.append('block ' + block + '(' + match[2] + suffix + ')\n')
            if block == 'b0': out.append('  matched_b0:u64 = const() {"value":0}\n')
            continue
        if block == 'b31' and line.startswith('  v347:'):
            out.extend([
                '  v350:u64 = const() {"value":1}\n',
                '  matches_b31:bool = compare.eq(v344,target_b31)\n',
                '  no_match_b31:u64 = const() {"value":0}\n',
                '  delta_b31:u64 = select(matches_b31,v350,no_match_b31)\n',
                '  next_matched_b31:u64 = int.add.wrap(matched_b31,delta_b31)\n',
            ])
            skip = True
            continue
        if skip:
            if not line.startswith('  v353:'): continue
            skip = False
        line = line.replace('{"value":9}', '{"value":' + str(MAX) + '}')
        if block == 'b13': line = line.replace('select(v366,v367,v365)', 'select(v366,v367,matched_b13)')
        if line.lstrip().startswith(('branch ', 'jump ')):
            count = 'next_matched_b31' if block == 'b31' else 'matched_' + block
            line = re.sub(r'\b(b\d+)\(([^)]*)\)',
                          lambda m: m[1] + '(' + m[2] + ',target_' + block + ',' + count + ')', line)
        out.append(line)
    changed = ''.join(out)
    assert '"function":"putw"' not in changed
    assert '{"value":616}' not in changed
    assert changed.count('target_b0:u64') == 2
    return changed

def incoming(original):
    edits = []
    before = ('  v8:u64 = const() {"value":0}\n'
              '  v9:bool = compare.eq(v7,v4)\n'
              '  v10:u64 = const() {"value":4294967295}\n'
              '  v11:bool = compare.le(v4,v10)\n'
              '  v12:bool = bool.and(v9,v11)\n'
              '  branch v12 start_scan(start_s,start_node,v4) zero()\n')
    after = ('  v8:u64 = const() {"value":0}\n'
             '  held_offset:u64 = const() {"value":600}\n'
             '  held_at:u64 = int.add.wrap(v1,held_offset)\n'
             '  held:u64 = call(start_s,held_at) {"function":"getw"}\n'
             '  combined:u64 = int.add.wrap(v7,held)\n'
             '  v9:bool = compare.eq(combined,v4)\n'
             '  v10:u64 = const() {"value":4294967295}\n'
             '  v11:bool = compare.le(v4,v10)\n'
             '  graph_bounded:bool = compare.le(v7,v4)\n'
             '  held_bounded:bool = compare.le(held,v4)\n'
             '  each_bounded:bool = bool.and(graph_bounded,held_bounded)\n'
             '  sum_bounded:bool = bool.and(v11,each_bounded)\n'
             '  v12:bool = bool.and(v9,sum_bounded)\n'
             '  branch v12 start_scan(start_s,start_node,v7) zero()\n')
    return exact(original, before, after, edits), edits

def metadata(original):
    edits = []
    before = ('  no_retained_views:bool = compare.eq(retained,count_zero)\n'
              '  exact_retains:bool = bool.and(exact_incoming,no_retained_views)\n')
    after = ('  saved_retained:u64 = call(co_s,co_node) {"function":"f32savedfill3840_retained_valid"}\n'
             '  exact_saved_retains:bool = compare.eq(saved_retained,count_one)\n'
             '  exact_retains:bool = bool.and(exact_incoming,exact_saved_retains)\n')
    changed = exact(original, before, after, edits)
    changed = exact(changed, '  flattened:bool = compare.eq(children,vs_zero)\n',
                    '  view_saved_retained:u64 = call(vs_s,vs_node) {"function":"f32savedfill3840_retained_valid"}\n'
                    '  flattened:bool = compare.eq(view_saved_retained,one)\n', edits)
    return changed, edits

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream: stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes() == raw

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--parent', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    parent = args.parent.read_bytes()
    assert pin(parent) == PARENT and not args.output.exists()
    old = functions(parent)
    assert len(old) == 3838
    replacements = {}; derivations = {}
    for name, fn in [('f32savedfill3838_incoming_valid', incoming), ('f32savedfill3836_metadata', metadata)]:
        text, edits = fn(old[name].decode())
        replacements[name] = text.encode(); derivations[name] = edits
    added = {
        'f32savedfill3840_saved_refs': saved_reader(old['binary_saved_audit'].decode()).encode(),
        'f32savedfill3840_retained_valid': (HERE/'retained_valid.hepta').read_bytes(),
    }
    assert not set(added) & set(old)
    candidate = parent
    for name, new in replacements.items():
        assert candidate.count(old[name]) == 1
        candidate = candidate.replace(old[name], new)
    suffix = b'\n'.join(added.values())
    candidate += suffix
    current = functions(candidate)
    assert len(current) == 3840
    for name in set(old) - set(replacements): assert current[name] == old[name]
    restored = candidate[:-len(suffix)]
    for name, new in reversed(list(replacements.items())):
        assert restored.count(new) == 1
        restored = restored.replace(new, old[name])
    assert restored == parent
    args.output.mkdir(parents=True)
    for name, raw in {**replacements, **added}.items(): save(args.output/'functions'/(name+'.hepta'), raw)
    for name in [*replacements, 'binary_saved_audit']:
        save(args.output/'originals'/(name+'.hepta'), old[name])
    save(args.output/'aggregate.hepta', candidate)
    report = {'schema':'heptatorch.f32-saved-binary-retains3840.preparation.v1',
              'status':'SOURCE_DERIVED_NOT_QUALIFIED', 'parent':PARENT, 'source':pin(candidate),
              'functions':3840, 'unchanged':3836, 'changed':{n:dict(before=pin(old[n]),after=pin(b)) for n,b in replacements.items()},
              'added':{n:pin(b) for n,b in added.items()}, 'edits':derivations,
              'saved_reader_whole_inverse':{'before':old['binary_saved_audit'].decode(),'after':added['f32savedfill3840_saved_refs'].decode()},
              'whole_parent_inverse_equal':True,'native_executed':False,'reference_reexecuted':False}
    save(args.output/'preparation.json', (json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in report.items() if k not in ('edits','saved_reader_whole_inverse')},sort_keys=True))

if __name__ == '__main__': main()
