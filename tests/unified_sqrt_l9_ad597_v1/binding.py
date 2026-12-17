"""Whole frozen observer, AD597 reference, and paired2474 source admission."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = '7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE = '631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
OBSERVER_BINDING = '36e9c8911da66e2278bbfee770a9ce1b5ec9c75aa96baec3c44a8218b8f6ab5d'
CONTRACT = '107340cbecbbf68eb1abe0c1af9ca0559eecae6ce8fb0e3fc83c7e4e96b7d5a1'
COMPARE = '4666ec0af1285a8d119acdf5287cd976a5c01b629321487ac86ef3b8001b83ad'
ADMISSION = '8bdcc6348ce83f20a40f93b9e5232a20db3c692f07abbce29c13298d462456a8'
BASE = None

def need(condition, message):
    if not condition:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def save(path, value):
    with Path(path).open('xb') as stream:
        stream.write(json_bytes(value))

def module(path, name, inputs=None, expected=None):
    path = Path(path).resolve(strict=True)
    raw = inputs.bind(path, expected) if inputs is not None else path.read_bytes()
    need(expected is None or identity(raw)['sha256'] == expected, 'whole fixed module: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), 'exec'), value.__dict__)
    return value

def initialize(observer_source):
    global BASE
    BASE = module(Path(observer_source) / 'binding.py', 'f64ad2474_frozen_observer_binding', expected=OBSERVER_BINDING)
    return BASE.Inputs()

def census(directory, inputs):
    return BASE.census(directory, inputs)

def configure(args, inputs):
    verifier=module(HERE/'unified_derivation.py','unified_l9_ad597_whole_gate_inverse',inputs)
    source_proof=verifier.verify()
    for name,pin in source_proof['inputs'].items():
        need(identity(inputs.bind(HERE/name,pin['sha256']))==pin,'complete original AD gate inverse')
    repository = args.repository.resolve(strict=True)
    observer = args.observer_source.resolve(strict=True)
    reference_source = args.reference_source.resolve(strict=True)
    BASE.bind_sources(repository, inputs)
    for directory in (HERE, reference_source):
        for path in sorted(directory.iterdir()):
            need(path.is_file() and not path.is_symlink(), 'complete flat frozen source directory')
            inputs.bind(path)
    original = BASE.native_module(repository, inputs)
    # The original EveryFrame wrapper only calls binding.identity; its entire
    # frozen body is loaded, including original Live/Replay inheritance.
    population = module(reference_source / 'population.py', 'f64ad597_frozen_population', inputs)
    compare = module(reference_source / 'compare.py', 'compare', inputs, COMPARE)
    original_engine = module(observer / 'engine.py', 'f64ad2474_frozen_every_frame', inputs)
    contract = json.loads(inputs.bind(reference_source / 'contract.json', CONTRACT))
    fixed = population.read()
    need(population.summary(fixed)['cases'] == 597, 'complete frozen 597 population')
    reader = module(HERE / 'admission.py', 'f64ad2474_complete_build_reader', inputs, ADMISSION)
    build, proof = admit(args.build_report, args.source_package, reader, inputs)
    return dict(original=original, sessions=original_engine.session_classes(original), population=population,
                fixed=fixed, compare=compare, contract=contract, reader=reader, build=build, proof=proof,
                repository=repository, observer_source=observer, reference_source=reference_source)

def admit(build_report, source_package, reader, inputs):
    proof = reader.recheck(Path(build_report), Path(source_package))
    need(proof['status'] == 'PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK'
         and proof['source_sha256'] == SOURCE and proof['native_sha256'] == IMAGE
         and proof['counts'] == dict(native_products=320, native_processes=104, coordinator_processes=4),
         'entire exact paired2474 cold build and parent inverse')
    for path, pin in proof['inputs'].items():
        need(identity(inputs.bind(path, pin['sha256'])) == {k: pin[k] for k in ('bytes', 'sha256')},
             'whole bound build input')
    top = json.loads(inputs.bind(build_report))
    need(top['parent_mode'] == 'provided_exact_source_only_2632', 'exact provided2474 parent')
    build = Path(top['builds']['native-first']['path']).resolve(strict=True)
    native = json.loads(inputs.bind(build / 'build.json'))
    need(native['functions'] == 2662 and len(native['units']) == 51
         and native['source_sha256'] == SOURCE and native['native_sha256'] == IMAGE,
         'same actual image2474 metadata')
    inputs.bind(build / 'heptatorch', IMAGE)
    return build, proof
