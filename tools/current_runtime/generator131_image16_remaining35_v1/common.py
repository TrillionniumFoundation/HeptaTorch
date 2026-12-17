"""Explicit source and one-link bindings for the original Generator24+11 scope."""
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys

HERE = Path(__file__).resolve().parent
SOURCE = 'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'
IMAGE = 'adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'
LINKER = '02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33'
MANIFEST = 'e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f'
ABI = '6bfd8a8bd62e76ad68c42dd525214d88833b5af45fe52593c50f5b319cbabc10'
TORCH_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
TORCH_COMMON = 'a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
TORCH_CUSTODY = '80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189'
BASIS = {
 'reference_trace.py': 'b2eaced846ef5147b112ddcca9b5b462e728399c15cd1e1a566932827b3b833c',
 'native_trace.py': '16a487b6491dfa577daf434e092299028c44fe639d2373efe409679104881c1e',
 'native11_pure.py': '8ab88c6a97e4573612f6f402ced8616554e752eb57b5865711b0447c27f1fb6c',
 'native_common.py': 'e4429c3c3be2a5ebc6b154621324bc780b6e8ff6374e286ce5e2c35e8249250c',
 'pure59.py': '2c7c4f78c49eb3c4e0b7d1c1422a2f649451f0474a3bd992568ed04e8597d9e6',
 'raw_reader.py': 'aa62ed395d9b7744f9779e859d9f930f28d7072bc841f4de9c880fd62dfadec8',
 'supervisor.py': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
}

def need(ok, message):
    if not ok: raise ValueError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()
def pin(raw): return dict(bytes=len(raw), sha256=sha(raw))
def encoded(value): return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
def same(left, right): return encoded(left) == encoded(right)

def save(path, value):
    path = Path(path)
    with path.open('x') as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n'); stream.flush(); os.fsync(stream.fileno())

def safe_name(name):
    p = PurePosixPath(name)
    need(type(name) is str and name and str(p) == name and not p.is_absolute()
         and '..' not in p.parts and '\\' not in name, 'canonical contained name')
    return p

def physical(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, 'canonical nonsymlink file: '+str(path))
    before = path.lstat(); h = hashlib.sha256(); size = 0
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'one ordinary physical input')
    with path.open('rb') as stream:
        while block := stream.read(1 << 20): h.update(block); size += len(block)
    after = path.lstat(); fields = ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
    need(all(getattr(before,k) == getattr(after,k) for k in fields) and size == after.st_size,
         'complete physical read through EOF')
    return dict(bytes=size, sha256=h.hexdigest(), mode=stat.S_IMODE(after.st_mode),
                physical={k:getattr(after,k) for k in fields}, nlink=after.st_nlink)

class Inputs:
    def __init__(self): self.rows = {}
    def bind(self, path, expected=None):
        path = Path(path).absolute(); row = physical(path)
        need(expected is None or row['sha256'] == expected, 'fixed entire input: '+str(path))
        need(self.rows.setdefault(str(path),row) == row, 'input changed: '+str(path))
        raw = path.read_bytes()
        need(pin(raw) == {k:row[k] for k in ('bytes','sha256')} and physical(path) == row,
             'source bytes match whole physical identity')
        return raw
    def finish(self):
        need(self.rows and all(physical(name) == row for name,row in self.rows.items()),
             'every bound input unchanged through final EOF')
        return dict(self.rows)

def module(path, name, inputs, expected=None):
    raw = inputs.bind(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result

def rebind(rows, inputs):
    for name,row in rows.items():
        inputs.bind(name,row['sha256'])
        need(inputs.rows[str(Path(name).absolute())] == row, 'whole prior physical input equality')

def flags():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         'assertion-enabled Python -I -S -B')

def pure_audit(event, args):
    if event in {'subprocess.Popen','os.system','os.exec','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn'}:
        raise RuntimeError('independent replay refuses execution: '+event)
    if event == 'import' and args and isinstance(args[0],str) and (args[0] == 'torch' or args[0].startswith('torch.')):
        raise RuntimeError('independent replay refuses Torch')
    if event == 'open' and args and isinstance(args[0],str) and args[0].startswith('/proc/'):
        raise RuntimeError('independent replay refuses live proc observations')

def inventory(root, inputs):
    root = Path(root).resolve(strict=True); paths = list(root.rglob('*'))
    need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths), 'complete ordinary evidence tree')
    out = {}
    for p in sorted(paths):
        if p.is_file():
            inputs.bind(p); out[p.relative_to(root).as_posix()] = inputs.rows[str(p)]
    return out

def load_prepared(root, expected, inputs):
    root = Path(root).resolve(strict=True)
    value = json.loads(inputs.bind(root/'source-admission.json', expected))
    need(value['status'] == 'PASS_ALL62_SOURCE_INVERSES_PREPARED_NOT_EXECUTED'
         and value['native_executed'] is False and value['Torch_executed'] is False
         and value['original_cases'] == dict(oracle24=24,native11=11), 'exact source-only preparation scope')
    prepare = module(HERE/'prepare.py','generator35_prepare_reader',inputs,value['producer_sha256'])
    original = Path(value['original_source'])
    files,modes,proof = prepare.derive_sources(original,inputs)
    need(same(proof,value['source_inverse']), 'entire original source inverse is recomputed')
    actual = {p.relative_to(root/'active').as_posix() for p in (root/'active').rglob('*') if p.is_file()}
    need(actual == set(files), 'all and only prepared complete files')
    for name,raw in files.items():
        p = root/'active'/name
        need(inputs.bind(p) == raw and stat.S_IMODE(p.stat().st_mode) == modes[name], 'entire prepared byte inverse and mode')
    rebind(value['inputs'],inputs)
    return value

@contextlib.contextmanager
def originals(prepared, inputs):
    active = Path(prepared)/'active'; names = ('admission','observe','processes','client','reference','generator35_common')
    previous = {n:sys.modules.get(n) for n in names}; result = {}
    try:
        sys.modules['generator35_common'] = sys.modules[__name__]
        for name in names[:3]:
            result[name] = sys.modules[name] = module(active/(name+'.py'), name, inputs)
        result['run'] = module(active/'run.py','unchanged_original_generator24_11',inputs)
        # This is the original complete package and all original frozen numeric inverses.
        result['run'].package(inputs)
        yield result
    finally:
        for name,old in previous.items():
            if old is None: sys.modules.pop(name,None)
            else: sys.modules[name] = old

def one_link(cold, abi_reader, inputs):
    cold = Path(cold).resolve(strict=True)
    audit = module(abi_reader,'complete_generator35_entry_abi',inputs,ABI)
    proof = audit.audit(cold)
    need(proof['source']['sha256'] == SOURCE and proof['native']['sha256'] == IMAGE
         and proof['objects_count'] == 54 and proof['relocations_recomputed'] == 25737,
         'complete54 original objects and every recomputed relocation')
    for name,row in proof['inputs_before'].items(): inputs.bind(name,row['sha256'])
    build_raw = inputs.bind(cold/'native/build.json'); build = json.loads(build_raw)
    link = json.loads(inputs.bind(cold/'production-link.json'))
    check_link_records(build,link)
    inputs.bind(cold/'native/toolchain/stack-linker-session',LINKER)
    inputs.bind(cold/'native/heptatorch',IMAGE)
    inputs.bind(cold/'native/runtime.hepta',SOURCE)
    return dict(complete_entry_abi=proof, new_link_record=pin(build_raw),
                complete_cold_build_qualified=False, actual_compile_processes=0,
                reused_original_objects=54, actual_native_link_processes=1)

def check_link_records(build, link):
    need(build['schema'] == 'heptatorch.generator131-image16.new-link-record.v1'
         and build['status'] == 'PASS_NEW_54_OBJECT_LINK_ONLY'
         and build['linker_sha256'] == LINKER and build['native_sha256'] == IMAGE
         and type(build['actual_compile_processes']) is int and build['actual_compile_processes'] == 0
         and type(build['reused_original_objects']) is int and build['reused_original_objects'] == 54
         and type(build['actual_native_link_processes']) is int and build['actual_native_link_processes'] == 1
         and build['complete_cold_build_qualified'] is False, 'explicit one-link record, never a substituted cold build')
    need(link['status'] == 'PASS_NEW_FIXED2831_LINK_AND_COMPLETE_ENTRY_ABI'
         and link['all_original_inputs_unchanged'] is True
         and type(link['actual_native_link_processes']) is int and link['actual_native_link_processes'] == 1
         and len(link['processes']) == 1, 'all actual new-link processes')
    p = link['processes'][0]
    need(p['started'] is True and p['actual_executable_observed'] is True
         and p['tool']['sha256'] == LINKER and type(p['exit_code']) is int and p['exit_code'] == 0
         and p['timed_out'] is False and p['stdout_EOF'] is True and p['stderr_EOF'] is True
         and p['stdout']['sha256'] == IMAGE and p['stderr']['bytes'] == 0
         and p['deadline_seconds'] == 30 and 0 <= p['elapsed_seconds'] <= 30,
         'actual exact one-link output under the original30-second deadline')

def torch_binding(directory, environment_path, environment_sha, inputs):
    directory = Path(directory).resolve(strict=True)
    common = module(directory/'common.py','generator35_fixed_torch_common',inputs,TORCH_COMMON)
    producers = common.source_manifest(directory,TORCH_MANIFEST)
    for name,row in producers.items(): inputs.bind(name,row['sha256'])
    pins = common.load_pins(directory)
    custody = module(directory/'custody.py','generator35_complete_torch_custody',inputs,TORCH_CUSTODY)
    raw = inputs.bind(environment_path,environment_sha); env = json.loads(raw)
    root = Path(env['root']).resolve(strict=True); prefix = Path(env['private_prefix']).resolve(strict=True)
    need(Path(environment_path).resolve(strict=True) == root/'environment.json'
         and prefix == root/'private' and Path(env['reference_repository']).resolve(strict=True) == root/'reference-repository'
         and env['schema'] == 'heptatorch.fixed215.complete-CI-physical-environment.v2'
         and env['source_manifest_sha256'] == TORCH_MANIFEST
         and env['private_files'] == 17467 and env['official_installed_members'] == 12567,
         'complete real fixed environment, without historical path aliases')
    return common,custody,pins,env,producers
