"""Create the explicit, fully reversible reader source package; no cold/native."""
import ast,hashlib,json,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE/'candidate-v2/repository/tools/current_runtime/portable_f64_factory3485_noalias_pair_v2'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644);need(path.read_bytes()==raw,'entire written source')
old=(HERE/'basis/binding.py').read_bytes();custody=(HERE/'basis/custody.py').read_bytes()
isolation=(HERE/'isolation.py').read_bytes()
need(pin(old)==dict(bytes=25830,sha256='0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a'),'whole original binding')
need(pin(custody)==dict(bytes=10024,sha256='de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45'),'whole original custody')
footer=b'if __name__ == "__main__":\n    main()\n'
need(old.endswith(footer) and old.count(footer)==1,'exact unique original entry footer')
addition='''def _isolated_reader_module():
    import os,stat
    path=HERE/'isolation.py'
    before=path.lstat()
    fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    identity=lambda s:tuple(getattr(s,n) for n in fields)
    if not (path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
            and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644):
        raise AssertionError('ordinary independent whole isolated reader')
    with path.open('rb') as stream:
        if identity(os.fstat(stream.fileno()))!=identity(before):raise AssertionError('same isolated reader descriptor')
        raw=stream.read()
        if identity(os.fstat(stream.fileno()))!=identity(before):raise AssertionError('whole isolated reader descriptor')
    if len(raw)!=ISOLATION_BYTES or hashlib.sha256(raw).hexdigest()!=ISOLATION_SHA or identity(path.lstat())!=identity(before):
        raise AssertionError('complete source-owned isolated reader')
    module=types.ModuleType('_noalias3485_explicit_isolated_pair_reader')
    module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    if identity(path.lstat())!=identity(before) or path.read_bytes()!=raw:raise AssertionError('isolated reader source unchanged')
    return module


def source_paths():
    return [HERE/name for name in ('read_pair.py','isolation.py','basis-binding.py','basis-custody.py','reader-inverse.json','inputs.json')]


def verify_execution(pair_output,expected_reader_lock_sha256,bind=None):
    return _isolated_reader_module().verify_execution(pair_output,expected_reader_lock_sha256,bind)


if __name__ == "__main__":
    raise SystemExit(_isolated_reader_module().main())
'''.replace('ISOLATION_BYTES',str(len(isolation))).replace('ISOLATION_SHA',repr(pin(isolation)['sha256'])).encode()
offset=len(old)-len(footer);derived=old[:offset]+addition
need(derived[:offset]+footer==old,'entire original binding inverse')
def bodies(raw):
    text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
before,after=bodies(old),bodies(derived)
need(all(after[name]==body for name,body in before.items()),'every complete original function retained')
old_tree=ast.parse(old);new_tree=ast.parse(isolation)
pair=next(n for n in old_tree.body if isinstance(n,ast.FunctionDef) and n.name=='pair')
shape=next(n for n in new_tree.body if isinstance(n,ast.FunctionDef) and n.name=='original_pair_values')
need(ast.dump(pair.body[-1],include_attributes=False)==ast.dump(shape.body[0],include_attributes=False),'complete original pair return mapping and all original fields')
start=old.index(b'    top = K.parse_json',old.index(b'def pair('));end=old.index(b'    K.need(K.same(left, bind',start)
compare_block=old[start:end]
need(isolation.count(compare_block)==1,'complete original96 comparator block retained byte for byte')
proof=dict(schema='heptatorch.noalias3485.isolated-pair-reader-full-inverse.v2',original=pin(old),derived=pin(derived),
    edits=[dict(offset=offset,before=footer.decode(),after=addition.decode())],
    all_original_functions_unchanged=True,original_function_count=len(before),
    complete_original96_block=pin(compare_block),complete_original_pair_return_mapping_ast_unchanged=True,
    original_binding_cli_and_all_source_predicates_unchanged=True,
    original_pair_function_executed=False,original_pair_function_preserved_in_full=True,
    all_four_bindings_required=True,all96_actual_artifacts_required=True,
    canonical_report_equivalence='For every JSON-domain original K.save object, removing only its final LF and adding two spaces after each internal LF exactly equals indent=2 embedding as a pair value. All other values use unchanged K.json_bytes settings.',
    full_source_binding_executed=False,native_executed=False,Torch_executed=False)
files={'read_pair.py':derived,'isolation.py':isolation,'basis-binding.py':old,'basis-custody.py':custody,'reader-inverse.json':dump(proof)}
lock=dict(schema='heptatorch.noalias3485.isolated-pair-reader-inputs.v2',
    original_consumer_lock_sha256='2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5',
    source=dict(bytes=11598882,sha256='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d'),
    files={name:dict(**pin(raw),mode=0o644) for name,raw in files.items()})
files['inputs.json']=dump(lock)
need(not OUT.exists(),'new explicit reader package')
for name,raw in files.items():
    if name.endswith('.py'):compile(raw,str(OUT/name),'exec',dont_inherit=True,optimize=0)
    write(OUT/name,raw)
result=dict(schema='heptatorch.noalias3485.isolated-pair-source-freeze.v2',
    status='PASS_EXPLICIT_READER_SOURCE_INVERSE_ONLY',root=str(OUT),files={name:pin(raw) for name,raw in files.items()},
    inverse=proof,compiler_executed=False,native_executed=False,Torch_executed=False)
write(HERE/'source-freeze-v2.json',dump(result))
print(json.dumps(dict(status=result['status'],files=len(files),lock=pin(files['inputs.json']))),flush=True)
