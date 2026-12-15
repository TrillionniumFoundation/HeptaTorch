"""Exact joint2350 admission; no tensor values or reference outcomes are computed."""
from pathlib import Path
import hashlib
import json
import stat
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CHECKER=ROOT/'tools/current_runtime/triangle_write_with_views_v1/recheck.py'
CHECKER_SHA='cbbf0104cfa9f2474470d5b14d65e82d5c0fb3b382fe89c5ff5d3aa86708b905'
_CONFIG=None
_PRODUCERS=()

def need(value,message):
    if not value:
        raise ValueError(message)

def identity(path):
    path=Path(path)
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode),'ordinary complete admitted file: '+str(path))
    h=hashlib.sha256()
    count=0
    with path.open('rb') as source:
        while data:=source.read(1<<20):
            h.update(data)
            count+=len(data)
    after=path.lstat()
    keys=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(count==before.st_size and all(getattr(before,k)==getattr(after,k) for k in keys),
         'stable entire admitted file: '+str(path))
    return dict(bytes=count,sha256=h.hexdigest())

def arguments(parser):
    parser.add_argument('--source-sha256',required=True)
    parser.add_argument('--native-sha256',required=True)

def configure(args):
    global _CONFIG
    expected=dict(source_sha256=args.source_sha256,native_sha256=args.native_sha256)
    need(all(len(value)==64 and all(c in '0123456789abcdef' for c in value)
             for value in expected.values()),'two explicit complete joint2350 identities')
    need(_CONFIG is None or _CONFIG==expected,'immutable new-image admission within this reader')
    _CONFIG=expected

def commandline():
    need(_CONFIG is not None,'new-image admission explicitly configured')
    return ['--source-sha256',_CONFIG['source_sha256'],'--native-sha256',_CONFIG['native_sha256']]

def producer_paths():
    need(_CONFIG is not None and _PRODUCERS,'complete joint build was admitted before producer census')
    return list(_PRODUCERS)

def bind(binary,report_path):
    global _PRODUCERS
    need(_CONFIG is not None,'new-image admission explicitly configured')
    binary=Path(binary).resolve(strict=True)
    report_path=Path(report_path).resolve(strict=True)
    checker_before=identity(CHECKER)
    need(checker_before['sha256']==CHECKER_SHA,'entire frozen joint2350 complete reader')
    top_identity=identity(report_path)
    top=json.loads(report_path.read_bytes())
    mode=top['parent_mode']
    need(mode in ('provided_exact_2330','reconstructed_and_cold_built_2330'),'explicit complete parent route')
    need(top['status']=='PASS_TRIANGLE_WRITE_WITH_VIEWS_PAIRED_COLD_BUILD_ONLY'
         and top['functions']==2350 and top['complete_products_identical']
         and top['all_inputs_unchanged'] and top['complete_parent_inverse']
         and top['source']['sha256']==_CONFIG['source_sha256']
         and top['native_sha256']==_CONFIG['native_sha256'],
         'complete actual joint2350 paired build with declared identities')
    with tempfile.TemporaryDirectory(prefix='triangle-overlap-full-build-') as directory:
        output=Path(directory)/'recheck.json'
        argv=[sys.executable,'-I','-S','-B',str(CHECKER),'--build-report',str(report_path),
              *commandline(),'--output',str(output)]
        child=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE,timeout=1800,check=False)
        need(child.returncode==0 and not child.stderr,
             ('complete original joint build/source reader',child.stdout.decode(),child.stderr.decode()))
        proof=json.loads(output.read_bytes())
    need(proof['status']=='PASS_COMPLETE_TRIANGLE_WRITE_WITH_VIEWS_BUILD_RECORD_RECHECK'
         and proof['source_sha256']==_CONFIG['source_sha256']
         and proof['native_sha256']==_CONFIG['native_sha256']
         and proof['source_inverse_regenerated'] is True
         and proof['original_reports_modified'] is False
         and proof['native_executed'] is False and proof['torch_executed'] is False
         and proof['parent_mode']==mode,'complete independent joint source and product proof')
    need(proof['complete_files_rechecked']==len(proof['inputs'])
         and proof['complete_reports_rechecked']==len(proof['reports'])
         and set(proof['reports'])<=set(proof['inputs']),
         'entire actual input/report census without provided-parent constants')
    for filename,expected in proof['inputs'].items():
        need(identity(filename)==expected,'every whole bound input and product: '+filename)
    for filename,expected in proof['reports'].items():
        need(proof['inputs'][filename]==expected,'every whole original report is bound')
    need(proof['counts']==dict(native_products=266,native_processes=86,
         coordinator_processes=4 if mode=='provided_exact_2330' else 5),
         'all original top-level cold products and processes')
    need((proof['parent_result'] is None) is (mode=='provided_exact_2330'),
         'complete reconstructed ancestor proof is retained when required')
    first=Path(top['builds']['native-first']['path'])
    need(binary==(first/'heptatorch').resolve(strict=True)
         and identity(binary)['sha256']==_CONFIG['native_sha256']
         and identity(first/'runtime.hepta')==top['source'],
         'exact first cold ELF and every emitted runtime byte')
    for label in ('native-first','native-second'):
        original=json.loads((Path(top['builds'][label]['path'])/'build.json').read_bytes())
        need(original['units_planned']==42 and len(original['units'])==42
             and len(original['processes'])==43,'complete original cold unit census')
    need(identity(CHECKER)==checker_before and identity(report_path)==top_identity,
         'whole admitted reader and original build report remain unchanged')
    producers={CHECKER}
    for filename in proof['inputs']:
        path=Path(filename).resolve(strict=True)
        if path.is_relative_to(ROOT):
            relative=path.relative_to(ROOT)
            if relative.parts and relative.parts[0] in ('tools','tests','compatibility','validation'):
                producers.add(path)
    _PRODUCERS=tuple(sorted(producers))
    return dict(functions=2350,native_sha256=proof['native_sha256'],
        source_sha256=proof['source_sha256'],paired_build_report=top_identity,
        source_inverse_regenerated=True,complete_files_rechecked=proof['complete_files_rechecked'],
        counts=proof['counts'],complete_build_proof=proof)
