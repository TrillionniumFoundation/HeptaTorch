"""Whole immutable inputs and exact paired2504 admission for rank0..64 execution."""
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rankn_math_original_binding',HERE/'basis-binding.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
need,identity,json_bytes,save,Inputs,module,census=[getattr(base,name) for name in
    ('need','identity','json_bytes','save','Inputs','module','census')]
SOURCE='f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b'
IMAGE='f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386'

def bind_sources(repository,inputs):
    repository=Path(repository).resolve(strict=True)
    fixed=json.loads(inputs.bind(HERE/'fixed-inputs.json'))
    for name,pin in fixed['basis_sources'].items():
        need(identity(inputs.bind(HERE/name,pin['sha256']))==pin,'whole retained original basis: '+name)
    for relative,pin in fixed['original_sources'].items():
        need(identity(inputs.bind(repository/relative,pin['sha256']))==pin,'complete fixed original helper: '+relative)
    for path in sorted(HERE.iterdir()):
        need(path.is_file() and not path.is_symlink(),'flat frozen producer package')
        inputs.bind(path)
    for relative in ('compatibility/upstream-lock.json','build/pytorch-install.json'):
        inputs.bind(repository/relative)
    inputs.bind(Path(sys.executable).resolve(strict=True))
    return fixed

def population_sha():
    return json.loads((HERE/'fixed-inputs.json').read_bytes())['population_sha256']

POPULATION=population_sha()

def admit(repository,build_report,source_package,inputs):
    bind_sources(repository,inputs)
    reader=module(HERE/'admission.py','rankn_math_full2504_reader',inputs)
    proof=reader.recheck(Path(build_report),Path(source_package))
    need(proof['status']=='PASS_COMPLETE_F64_AUTOGRAD_RETAINED2504_BUILD_RECORD_RECHECK'
        and proof['source_sha256']==SOURCE and proof['native_sha256']==IMAGE
        and proof['source_inverse_regenerated'] is True
        and proof['counts']==dict(native_products=290,native_processes=94,coordinator_processes=4),
        'whole2504 paired products, processes and full2479 and2474 inverses')
    for path,pin in proof['inputs'].items():
        need(identity(inputs.bind(path,pin['sha256']))=={k:pin[k] for k in ('bytes','sha256')},'every original build input')
    top=json.loads(inputs.bind(build_report))
    need(top['parent_mode']=='provided_exact_2479','whole exact2479 parent mode')
    build=Path(top['builds']['native-first']['path']).resolve(strict=True)
    native=json.loads(inputs.bind(build/'build.json'))
    need(native['functions']==2504 and len(native['units'])==46 and native['source_sha256']==SOURCE
        and native['native_sha256']==IMAGE,'same complete new2504 cold image')
    inputs.bind(build/'heptatorch',IMAGE)
    return build,proof

def helpers(repository,inputs):
    repository=Path(repository).resolve(strict=True)
    bind_sources(repository,inputs)
    support=module(repository/'tests/rankn_index_views/support.py','rankn_math_original_support',inputs)
    support.pin_helpers()
    observer=support.load('tests/rankn_views/observer.py','rankn_math_original_owner')
    cas=support.load('tests/rankn_views/owner_cas.py','rankn_math_original_cas')
    wire=support.load('tests/differentiable_view_native_review/protocol.py','rankn_math_original_wire')
    replay=module(repository/'tests/rankn_shape_views/native_replay.py','rankn_math_original_replay',inputs)
    native=module(repository/'tests/rankn_float_unary_v1/native.py','rankn_math_original_unary',inputs)
    return support,observer,cas,wire,replay,native
