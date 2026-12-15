def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def jbytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()

def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(mode)
    need(path.read_bytes() == raw, ('complete exclusive materialization', str(path)))

def literals(text):
    out = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except (TypeError, ValueError):
                pass
    return out

def block(text, name):
    lines = text.splitlines(keepends=True)
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ''.join(lines[node.lineno - 1:node.end_lineno]) + ('\n' if not lines[node.end_lineno - 1].endswith('\n') else '')

def assign(text, name, value):
    lines = text.splitlines(keepends=True)
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.Assign)
                and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)
    before = ''.join(lines[node.lineno - 1:node.end_lineno])
    after = name + ' = ' + repr(value) + '\n'
    need(text.count(before) == 1, ('one whole assignment', name))
    return text.replace(before, after, 1)

def delete_assign(text, name):
    lines = text.splitlines(keepends=True)
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.Assign)
                and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)
    before = ''.join(lines[node.lineno - 1:node.end_lineno])
    need(text.count(before) == 1, ('one obsolete ancestor-specific assignment', name))
    return text.replace(before, '', 1)

def complete_inverse(name, before, after):
    import difflib
    sm = difflib.SequenceMatcher(a=before.splitlines(keepends=True), b=after.splitlines(keepends=True), autojunk=False)
    old, new = before.splitlines(keepends=True), after.splitlines(keepends=True)
    edits = [dict(before_start=i, before_end=j, after_start=k, after_end=l,
                  before=''.join(old[i:j]), after=''.join(new[k:l]))
             for tag, i, j, k, l in sm.get_opcodes() if tag != 'equal']
    restored = list(new)
    for e in reversed(edits):
        need(''.join(restored[e['after_start']:e['after_end']]) == e['after'], ('whole inverse current segment', name))
        restored[e['after_start']:e['after_end']] = e['before'].splitlines(keepends=True)
    need(''.join(restored) == before, ('whole module inverse', name))
    forward = list(old)
    for e in reversed(edits):
        need(''.join(forward[e['before_start']:e['before_end']]) == e['before'], ('whole forward old segment', name))
        forward[e['before_start']:e['before_end']] = e['after'].splitlines(keepends=True)
    need(''.join(forward) == after, ('whole module forward', name))
    DERIVATIONS.append(dict(path=name, before=before, after=after, before_pin=pin(before.encode()),
                            after_pin=pin(after.encode()), edits=edits,
                            full_forward_and_inverse_byte_equality=True))

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


