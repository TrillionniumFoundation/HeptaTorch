"""Apply an exact whole-function delta to the frozen materializer output."""
import argparse, hashlib, json, pathlib, re, shutil
BASE = 'd6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def require(ok, why):
    if not ok:
        raise ValueError(why)

def unique_blocks(text):
    matches = list(re.finditer('^block [^\\n]+\\n', text, re.M))
    if not matches:
        return text
    out = []
    first_map = None
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        block = text[m.start():end]
        names = set(re.findall('\\b([A-Za-z_][A-Za-z0-9_]*):(?:u64|bool|mutbuf)\\b', block))
        mapping = {n: 'b' + str(i) + '_' + n for n in names}
        if i == 0:
            first_map = mapping
        chunks = re.split('("(?:[^"\\\\]|\\\\.)*")', block)
        out.append(''.join((c if j % 2 else re.sub('\\b[A-Za-z_][A-Za-z0-9_]*\\b', lambda w: mapping.get(w.group(0), w.group(0)), c) for j, c in enumerate(chunks))))
    prefix = re.sub('\\b[A-Za-z_][A-Za-z0-9_]*\\b', lambda w: first_map.get(w.group(0), w.group(0)), text[:matches[0].start()])
    return prefix + ''.join(out)

def unique_functions(text):
    return re.sub('^fn [^\\n]+\\n.*?^end\\n', lambda m: unique_blocks(m.group(0)), text, flags=re.M | re.S)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--base-source', type=pathlib.Path, required=True)
    p.add_argument('--output', type=pathlib.Path, required=True)
    a = p.parse_args()
    home = pathlib.Path(__file__).resolve().parent
    base = a.base_source.resolve()
    rb = base / 'tools/current_runtime/source'
    source = (rb / 'runtime.hepta').read_text()
    require(sha(source.encode()) == BASE, 'frozen runtime identity mismatch')
    m = json.loads((rb / 'manifest.json').read_text())
    for u in m['units']:
        require(sha((rb / u['path']).read_bytes()) == u['sha256'], 'unit identity mismatch: ' + u['name'])
    old = (home / 'old_f64binary.hepta').read_text()
    helpers = ''.join((line for line in (home / 'sum_helpers.hepta').read_text().splitlines(True) if line.strip()))
    ready = unique_blocks((home / 'ready.hepta').read_text())
    helpers = unique_functions(helpers)
    require(source.count(old) == 1, 'old function body mismatch')
    new = old.replace('  direct:bool = compare.eq(total,parent_count)\n', '  matching_shape:u64 = call(fs,fnode,parent) {"function":"gradient_shape_matches"}\n  matching_one:u64 = const() {"value":1}\n  direct:bool = compare.eq(matching_shape,matching_one)\n')
    new = new.replace('ready(zs,zn,zg,zt,zy,zl,zr,zo,zc,zside,zdirect)', 'ready(zs,zn,zg,zt,zy,zl,zr,zo,zc,zside,zdirect,zcount)')
    new, n = re.subn('^block ready\\([^\\n]*\\n.*?(?=^block loop\\()', lambda _: ready, new, flags=re.M | re.S)
    require(n == 1, 'ready block mismatch')
    text = source.replace(old, new).rstrip() + '\n' + helpers
    counts = {'functions': '^fn ', 'blocks': '^block ', 'instructions': '^  [^\\n]* = '}
    for k, pattern in counts.items():
        require(len(re.findall(pattern, source, re.M)) == m['runtime'][k], 'base ' + k + ' count rule mismatch')
        m['runtime'][k] = len(re.findall(pattern, text, re.M))
    require(not a.output.exists(), 'output must be a new path')
    shutil.copytree(base, a.output)
    root = a.output / 'tools/current_runtime/source'
    (root / 'runtime.hepta').write_text(text)
    changed = []
    for u in m['units']:
        p = root / u['path']
        t = p.read_text()
        if old not in t:
            continue
        require(t.count(old) == 1, 'unit body multiplicity')
        t = t.replace(old, new)
        if not re.search('^fn is_dense\\(', t, re.M):
            header = re.search('^fn is_dense\\([^\\n]+', source, re.M).group(0)
            external = re.sub('entry\\([^)]*\\)$', 'external()', header)
            t = t.replace('\nfn ', '\n' + external + '\nfn ', 1)
        names = re.findall('^fn ([^(]+)\\(', helpers, re.M)
        t = re.sub('^exports\\(([^\\n]*)\\)$', lambda e: 'exports(' + e.group(1) + ',' + ','.join(names) + ')', t, flags=re.M)
        t = t.rstrip() + '\n' + helpers
        p.write_text(t)
        u['sha256'] = sha(t.encode())
        u.pop('expected_object_sha256', None)
        changed.append(u['name'])
    require(len(changed) == 1, 'expected exactly one changed unit')
    m['runtime']['sha256'] = sha(text.encode())
    m['name'] += '-f64-scalar-broadcast-vjp-v1'
    (root / 'manifest.json').write_text(json.dumps(m, indent=2, sort_keys=True) + '\n')
    record = {'schema': 'heptatorch.f64-scalar-broadcast-vjp-source-delta.v1', 'base_runtime_sha256': BASE, 'base_functions': 3847, 'runtime': m['runtime'], 'changed_functions': {'f64binary_broadcast_vjp_v1': {'before': sha(old.encode()), 'after': sha(new.encode())}}, 'added_functions': re.findall('^fn ([^(]+)\\(', helpers, re.M), 'changed_units': changed, 'unit_count': len(m['units']), 'native_image_executed': False}
    (a.output.parent / 'source-delta.json').write_text(json.dumps(record, indent=2, sort_keys=True) + '\n')
    (a.output.parent / 'new_f64binary.hepta').write_text(new)
    print(json.dumps(record, sort_keys=True))
if __name__ == '__main__':
    main()
