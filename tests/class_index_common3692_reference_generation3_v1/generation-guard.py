import hashlib, importlib.util, json, os, stat, sys
from pathlib import Path
ROOT = Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1')
ARGV = ['/usr/bin/python3.12', '-I', '-S', '-B', '/data/heptatorch-fixed215-r33-gh-transport-v4/source/execute.py', '--fixed-producer', '/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2', '--repository', '/data/heptatorch-fixed215-r33-gh-transport-v4/repository', '--transport-config', '/data/heptatorch-fixed215-r33-gh-transport-v4/gh-stage-v5-bounded006/transport-config.json', '--transport-sha256', 'cda8e4bba32638f880b23f62cecc6f6d597288f18631832db01c42851820d152', '--source-manifest-sha256', 'b7348f93d1332ed10191bf9cd38f307843762a02777eecd31a7c420265f76cb6', '--output', '/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1']
FIXED = Path('/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2')
TRANSPORT = Path('/data/heptatorch-fixed215-r33-gh-transport-v4/source')
FIXED_SHA = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
TRANSPORT_SHA = 'b7348f93d1332ed10191bf9cd38f307843762a02777eecd31a7c420265f76cb6'
def need(ok, message):
    if not ok:
        raise ValueError(message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), 'complete ordinary single-link original input')
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')), 'complete source stable through EOF')
    return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'original isolated new-generation guard')
need(ROOT.parent.resolve(strict=True) == ROOT.parent and ROOT.parent.is_dir() and not ROOT.parent.is_symlink(), 'existing explicit project parent')
need(not ROOT.exists() and not ROOT.is_symlink(), 'independent never-used project generation')
need(pin(read(FIXED / 'common.py')) == dict(bytes=4977, sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'), 'entire original common source')
spec = importlib.util.spec_from_file_location('nd192_generation3_original_common', FIXED / 'common.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
inputs = C.source_manifest(FIXED, FIXED_SHA)
inputs.update(C.source_manifest(TRANSPORT, TRANSPORT_SHA))
need(len(inputs) == 25, 'all eleven fixed and fourteen transport sources')
need(pin(read(Path(ARGV[4]))) == dict(bytes=6747, sha256='e7983b6fa24acf45764356d1221ff7b976d188e12403f02030b6670353ab0f16'), 'whole original execute coordinator unchanged')
config = Path(ARGV[ARGV.index('--transport-config') + 1])
need(pin(read(config)) == dict(bytes=638123, sha256='cda8e4bba32638f880b23f62cecc6f6d597288f18631832db01c42851820d152'), 'whole existing cache transport configuration without printing its contents')
inputs[str(config)] = C.identity(config)
need(ARGV[0] == '/usr/bin/python3.12' and ARGV[1:4] == ['-I','-S','-B'] and ARGV[-2:] == ['--output', str(ROOT / 'environment-v1')], 'original executable and flags, explicit new output only')
ROOT.mkdir()
C.save(ROOT / 'generation-intent.json', dict(
    schema='heptatorch.nd192.independent-fixed215-project-generation.v1',
    actual_execution_argv=ARGV, original_restoration_timeout_seconds=3600,
    original_fixed_source_manifest_sha256=FIXED_SHA, original_transport_source_manifest_sha256=TRANSPORT_SHA,
    original_producer_modified=False, old_reference_recollected=False, old_native_reexecuted=False,
    old_physical_identity_recreated=False, old_manifest_modified=False,
    previous_complete_diagnostic=dict(job_id='1a28c25c2ed-774e-702e', bytes=573076, sha256='2b53e94998af2c0916dd13bf24e95a75a266fed3199445ac6c7e5a01c5caf6de', matching=498, declared=499),
    previous_custody_failure_retained=True, current_custody_qualification_granted=False,
    complete_original_source_inputs=inputs))
C.unchanged(inputs)
need(not (ROOT / 'environment-v1').exists(), 'actual restoration output remains fresh immediately before unchanged producer')
os.execv(ARGV[0], ARGV)
