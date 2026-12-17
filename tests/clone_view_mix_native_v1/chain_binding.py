"""Bind exact2667 cold products, immutable transport and whole actual references."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COMMON = Path('/data/heptatorch-26f138-clone720-common2662-v1/source/tests/rankn_clone_retain_grad_common_v1')
sys.path.insert(0, str(COMMON))
import binding as original_binding
import engine as shared_engine

CANDIDATE = Path('/data/heptatorch-26f138-clone-view-mix2691-candidate02')
SOURCE_PACKAGE = CANDIDATE / 'source/tools/current_runtime/clone_view_mix_v1'
BINARY = CANDIDATE / 'paired-v1/native-first/heptatorch'
SOURCE = 'a5dea7254198ccba4726ef3c3d7351a8b9090b7aa82e309de956580e333c739d'
NATIVE = '406a4ed8112a3170a35b4b0a811be385e2ae1cb79abaefc0a7d7b6c4e7c8c2b9'
READER = CANDIDATE / 'source/tests/clone_view_mix_build_v1/recheck.py'
READER_SHA = '446d0a45d32195ba70141f4027aa97fa8dc0b5e96e875b717709c445564bbe86'
need, identity, save = original_binding.need, original_binding.identity, original_binding.save


def load(path, name, expected=None):
    path = Path(path)
    raw = path.read_bytes()
    need(expected is None or hashlib.sha256(raw).hexdigest() == expected, 'entire fixed module source')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, 'entire source unchanged during import')
    return module


def inventory(root):
    result = {}
    for path in sorted(Path(root).rglob('*')):
        need(not path.is_symlink(), 'ordinary complete source or evidence tree')
        if path.is_file():
            result[path.relative_to(root).as_posix()] = identity(path)
    return result


def configure(actual, kind):
    old, replay, _, _, _, _, _, proof, sources = original_binding.configure()
    if kind == 'probe2':
        case_path = Path('/data/heptatorch-26f138-clone-chain-probe-v1/source/tests/clone_chain_probe_v1/cases.py')
        status, count = 'PASS_COMPLETE_PRIVATE_ACTUAL_CLONE_CHAIN_PROBE', 2
    else:
        need(kind == 'mixed40', 'explicit fixed reference population')
        case_path = Path('/data/heptatorch-26f138-clone-view-clone40-reference-v1/source/tests/clone_view_clone_gate_v1/cases.py')
        status, count = 'PASS_COMPLETE_PRIVATE_ACTUAL_CLONE_VIEW_CLONE_GATE', 40
    cases = load(case_path, 'chain_fixed_actual_case_population')
    recipes = cases.cases()
    raw_files = inventory(actual)
    document = json.loads((actual / 'report.json').read_bytes())
    need(document['status'] == status and document['population_sha256'] == cases.digest(recipes)
         and len(recipes) == count and document['private_before'] == document['private_after']
         and document['private_before']['status'] == 'PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
         and document['private_before']['installation_files'] == 17482
         and document['private_before']['wheel_members'] == 12567
         and document['actual_reference']['counts'] == document['complete_reference_readback']['counts']
         and document['actual_reference']['counts']['cases'] == count,
         'entire private official Torch reference and fresh whole observation reader')
    for path, pin in document['inputs'].items():
        need(identity(path) == pin, 'every original actual-reference source input')
    for name, pin in document['actual_reference']['artifacts'].items():
        need(identity(actual / 'actual' / name) == pin, 'every entire actual original artifact')
    with gzip.open(actual / 'actual/cases.jsonl.gz', 'rb') as stream:
        rows = [json.loads(line) for line in stream]
        need(stream.read() == b'', 'entire actual case stream to CRC and EOF')
    need(len(rows) == count and all(row['recipe'] == recipe for row, recipe in zip(rows, recipes)),
         'all whole ordered actual case rows')
    for path in sorted(HERE.rglob('*')):
        if path.is_file():
            sources[str(path)] = identity(path)
    for path in sorted(READER.parent.iterdir()):
        if path.is_file():
            sources[str(path)] = identity(path)
    sources[str(case_path)] = identity(case_path)
    need(identity(BINARY)['sha256'] == NATIVE and identity(READER)['sha256'] == READER_SHA,
         'exact new native2691 image and complete independent reader')
    reference = dict(root=str(actual), report=identity(actual / 'report.json'), files=raw_files,
                     population_sha256=cases.digest(recipes), kind=kind, cases=count)
    return old, replay, cases, recipes, rows, reference, proof, sources


def recheck(output):
    reader = load(READER, 'chain_complete2667_source_product_reader', READER_SHA)
    proof = reader.recheck(CANDIDATE / 'paired-v1/report.json', SOURCE_PACKAGE)
    need(proof['source_sha256'] == SOURCE and proof['native_sha256'] == NATIVE
         and proof['source_inverse_regenerated']
         and proof['counts'] == dict(native_products=332, native_processes=108, coordinator_processes=4),
         'whole2691 source and both actual53-unit166-product cold builds')
    save(output, proof)
    return dict(image='clonemix2691', source_sha256=SOURCE, native_sha256=NATIVE,
                route=dict(clone=60020, retained=60025), complete_build_recheck=proof)
