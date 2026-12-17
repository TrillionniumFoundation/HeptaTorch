#!/usr/bin/env python3
"""Collect independent real fixed-Torch results for all original100 clone/view requests."""
import sys
AUDIT = dict(process_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('actual clone/view collector cannot launch a process: ' + event)
sys.addaudithook(audit)

import argparse
import gc
import gzip
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import traceback
import weakref

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON_SHA = 'a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
OBSERVE_SHA = 'c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd'

def need(value, message):
    if not value:
        raise AssertionError(message)

def load(path, name, expected):
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == expected, 'complete fixed imported producer')
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(Path(result.__file__).resolve(strict=True) == path.resolve(strict=True),
         'every producer keeps its real physical file')
    return result

common = load(FIXED / 'common.py', 'cloneview100_fixed_common', COMMON_SHA)

class Blobs:
    def __init__(self, root):
        self.root = root
        self.directory = root / 'blobs'
        self.directory.mkdir()
        self.rows = {}
    def put(self, raw):
        need(isinstance(raw, bytes), 'actual complete raw observation bytes')
        pin = common.bytes_pin(raw)
        name = pin['sha256']
        path = self.directory / (name + '.bin')
        if name not in self.rows:
            with path.open('xb') as stream:
                stream.write(raw)
            self.rows[name] = dict(**pin, path='blobs/' + name + '.bin')
        need(common.read(path, pin) == raw, 'each full raw observed blob reread')
        return self.rows[name]

class Snapshots:
    def __init__(self, torch, blobs):
        self.torch = torch
        self.blobs = blobs
        self.count = 0
    def tensor(self, value):
        torch = self.torch
        storage = value.untyped_storage()
        logical = bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
        physical = bytes(storage)
        base = value._base
        result = dict(dtype=str(value.dtype), device=str(value.device), element_size=value.element_size(),
            shape=list(value.shape), strides=list(value.stride()), numel=value.numel(),
            storage_offset=value.storage_offset(), storage_bytes=storage.nbytes(),
            version=value._version, requires_grad=value.requires_grad, is_leaf=value.is_leaf,
            is_view=value._is_view(), retains_grad=value.retains_grad,
            history_present=value.grad_fn is not None, grad_is_none=value.grad is None,
            tensor_identity=str(value._cdata), storage_identity=str(storage._cdata),
            base_tensor_identity=None if base is None else str(base._cdata),
            logical=self.blobs.put(logical), storage=self.blobs.put(physical))
        need(result['dtype'] in ('torch.float16', 'torch.bfloat16')
             and result['device'] == 'cpu' and result['element_size'] == 2
             and len(result['shape']) in (5, 64) and len(result['strides']) == len(result['shape'])
             and result['numel'] == math.prod(result['shape'])
             and 0 <= result['numel'] <= 6 and len(logical) == 2 * result['numel']
             and len(physical) == result['storage_bytes'] <= 12
             and all(v >= 0 for v in result['shape'] + result['strides'])
             and result['storage_offset'] >= 0,
             'complete bounded actual Half/BF16 logical and physical storage observation')
        self.count += 1
        return result

def rng_bytes(torch):
    return bytes(torch.get_rng_state().tolist())

def literal_tensor(torch, dtype, shape, hex_bytes):
    raw = bytes.fromhex(hex_bytes)
    if raw:
        value = torch.frombuffer(bytearray(raw), dtype=dtype).reshape(shape).clone().detach()
    else:
        value = torch.empty(shape, dtype=dtype)
    need(value._base is None and not value.requires_grad and value._version == 0,
         'fresh actual standalone literal input before enabling differentiation')
    return value

def one(torch, case, blobs):
    dtype = {5: torch.float16, 6: torch.bfloat16}[case['dtype']]
    snap = Snapshots(torch, blobs)
    initial_rng = rng_bytes(torch)
    nodes = [literal_tensor(torch, dtype, case['leaf_shape'], case['leaf_literal_hex']).requires_grad_(True)]
    node_refs = [weakref.ref(nodes[0])]
    forward = [dict(label='leaf', nodes=[snap.tensor(nodes[0])])]
    need(common.read(blobs.root / forward[0]['nodes'][0]['logical']['path']).hex() == case['leaf_literal_hex'],
         'literal leaf bytes unchanged before the first requested operation')
    for step in case['steps']:
        if step['operation'] == 'C':
            nodes.append(nodes[-1].clone())
        else:
            nodes.append(torch.as_strided(nodes[-1], size=tuple(step['output_shape']),
                         stride=tuple(step['strides']), storage_offset=step['storage_offset']))
        nodes[-1].retain_grad()
        need(nodes[-1].retains_grad and nodes[-1].requires_grad and not nodes[-1].is_leaf,
             'actual public retain_grad succeeds on each new graph node')
        node_refs.append(weakref.ref(nodes[-1]))
        forward.append(dict(label='step-%d' % step['edge'], request=step,
                            nodes=[snap.tensor(value) for value in nodes]))
    seed = literal_tensor(torch, dtype, case['seed_shape'], case['seed_literal_hex'])
    seed_snapshot = snap.tensor(seed)
    need(common.read(blobs.root / seed_snapshot['logical']['path']).hex() == case['seed_literal_hex'],
         'literal backward seed bytes are observed before each actual backward')
    held = []
    gradient_refs = []
    cycles = []
    clear = []
    for cycle in range(2):
        nodes[-1].backward(seed, retain_graph=True)
        group = []
        for index in range(len(nodes)):
            need(nodes[index].grad is not None, 'every actual leaf and retained nonleaf gradient is bound')
            held.append(nodes[index].grad)
            gradient_refs.append(weakref.ref(held[-1]))
            group.append(snap.tensor(held[-1]))
            if cycle:
                need(held[-1]._cdata != held[index]._cdata,
                     'new gradient binding after clear is distinct from the still-held original gradient')
        cycles.append(dict(cycle=cycle, nodes=[snap.tensor(value) for value in nodes],
                           gradients=group, held_all=[snap.tensor(value) for value in held]))
        if cycle == 0:
            for index in range(len(nodes)):
                nodes[index].grad = None
                need(nodes[index].grad is None, 'ordinary public gradient clear removes each binding')
                clear.append(dict(index=index, node=snap.tensor(nodes[index]),
                                  held_all=[snap.tensor(value) for value in held]))
    held_final = [snap.tensor(value) for value in held]
    need(all(held_final[i] == cycles[0]['gradients'][i] for i in range(len(nodes)))
         and all(held_final[i + len(nodes)] == cycles[1]['gradients'][i] for i in range(len(nodes))),
         'all held gradient Tensor metadata, identities and complete bytes survive clear and rebind')
    held.clear()
    releases = []
    for index in case['graph_release_order']:
        nodes[index] = None
        gc.collect()
        releases.append(dict(index=index, tracked_node_wrapper_alive=[r() is not None for r in node_refs],
                             tracked_gradient_wrapper_alive=[r() is not None for r in gradient_refs]))
    del nodes
    del seed
    gc.collect()
    final = dict(tracked_node_wrapper_alive=[r() is not None for r in node_refs],
                 tracked_gradient_wrapper_alive=[r() is not None for r in gradient_refs])
    # These are actual Python wrapper observations. No native heap-release claim
    # is derived from wrapper liveness.
    need(not any(final['tracked_node_wrapper_alive']) and not any(final['tracked_gradient_wrapper_alive']),
         'all explicitly tracked Tensor wrappers are released at the final endpoint')
    final_rng = rng_bytes(torch)
    need(initial_rng == final_rng, 'all actual per-case RNG bytes remain unchanged')
    return dict(index=case['index'], spec=case,
        status='OBSERVED_COMPLETE_REAL_TORCH_CLONE_VIEW_CHAIN',
        forward=forward, seed=seed_snapshot, cycles=cycles, clears=clear,
        held_final=held_final, releases=releases, final=final,
        actual_backward_calls=2, tensor_snapshots=snap.count,
        RNG_unchanged=True, rng=dict(before=blobs.put(initial_rng), after=blobs.put(final_rng)),
        expected_outputs_computed_on_host=False, numerical_values_from_actual_Torch=True,
        native_owner_or_heap_release_claimed=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    result = dict(schema='heptatorch.clone-view-original100.actual-fixed215.v1',
        status='RUNNING', rows=[], failures=[], native_executed=False,
        previous_reference_raw_or_PASS_transferred=False,
        expected_outputs_computed_on_host=False, full_PyTorch_qualified=False)
    source_inputs = common.source_manifest(FIXED, FIXED_MANIFEST)
    own_manifest = common.read(HERE / 'source-manifest.json')
    own_sha = common.bytes_pin(own_manifest)['sha256']
    source_inputs.update(common.source_manifest(HERE, own_sha))
    source_inputs[str(args.environment.resolve(strict=True))] = common.identity(args.environment)
    population = common.module(HERE / 'population.py', 'cloneview100_literal_requests')
    def bind(path, expected, size):
        raw = common.read(path, dict(bytes=size, sha256=expected))
        source_inputs[str(path.resolve(strict=True))] = common.identity(path)
        return raw
    cases, source_proof = population.population(bind)
    # This is the unmodified original main in this same actual PID and argv.
    observe = load(FIXED / 'observe.py', 'cloneview100_unchanged_original_eleven', OBSERVE_SHA)
    rc = observe.main()
    try:
        need(rc == 0, 'complete original eleven-predicate child observation passed')
        provenance_raw = common.read(output / 'report.json')
        provenance = json.loads(provenance_raw)
        need(provenance['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
             and provenance['actual_process']['argv'] == list(sys.orig_argv)
             and provenance['actual_process']['pid'] == os.getpid(),
             'unmodified full original provenance belongs to this actual numerical process')
        torch = sys.modules['torch']
        numeric = output / 'hundred'
        numeric.mkdir()
        blobs = Blobs(numeric)
        rng_before = rng_bytes(torch)
        for case in cases:
            try:
                row = one(torch, case, blobs)
            except BaseException as error:
                row = dict(index=case['index'], spec=case, status='FAIL_ACTUAL_TORCH_CASE',
                           error=dict(type=type(error).__name__, message=str(error),
                                      traceback=traceback.format_exc()))
                result['failures'].append(dict(index=case['index'], error=row['error']))
            raw = common.encode(row)
            compressed = gzip.compress(raw, mtime=0)
            name = 'case-%03d.json.gz' % case['index']
            with (numeric / name).open('xb') as stream:
                stream.write(compressed)
            need(gzip.decompress(common.read(numeric / name)) == raw,
                 'entire original actual case record preserved without omission')
            result['rows'].append(dict(index=case['index'], path=name, status=row['status'],
                uncompressed=common.bytes_pin(raw), compressed=common.bytes_pin(compressed),
                tensor_snapshots=row.get('tensor_snapshots', 0)))
            print(json.dumps(dict(index=case['index'], status=row['status'])), flush=True)
        rng_after = rng_bytes(torch)
        need(len(result['rows']) == len(cases) == 100 and not result['failures']
             and rng_before == rng_after and AUDIT == dict(process_attempts=0)
             and observe.AUDIT == dict(process_attempts=0),
             'all100 literal cases complete and both earliest process audits')
        common.unchanged(source_inputs)
        common.unchanged(provenance['inputs'])
        result.update(status='OBSERVED_ALL100_ORIGINAL_CLONE_VIEW_REQUESTS_AND_GRADIENT_LIFECYCLES',
            actual_process=provenance['actual_process'], actual_torch_module=provenance['actual_torch_module'],
            original_provenance_report=common.bytes_pin(provenance_raw),
            oracle_provenance=provenance['oracle_provenance'], environment=provenance['environment'],
            environment_path=provenance['environment_path'], source_manifest_sha256=own_sha,
            original_input_source_proof=source_proof, cases=cases, cases_observed=100,
            tensor_snapshots=sum(row['tensor_snapshots'] for row in result['rows']),
            actual_backward_calls=200, actual_original_view_requests=140,
            new_physical_reference_environment=False, existing_qualified_physical_environment_reused=True,
            Torch_executed=True,
            requested_cpu_capability='avx2', actual_cpu_capability='AVX2', torch_threads=1,
            input_sources=source_inputs, original_provenance_inputs=provenance['inputs'],
            all_complete_inputs_unchanged=True, audit=AUDIT,
            rng=dict(before=blobs.put(rng_before), after=blobs.put(rng_after)),
            all_observed_blobs=blobs.rows)
    except BaseException as error:
        result.update(status='FAIL_ACTUAL_CLONE_VIEW100_REFERENCE_OBSERVATION',
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            audit=AUDIT)
    need(output.is_dir(), 'the original provenance main created its actual output directory')
    common.save(output / 'hundred-report.json', result)
    print(json.dumps({key: result.get(key) for key in
        ('status', 'cases_observed', 'tensor_snapshots', 'actual_backward_calls', 'audit', 'error')}), flush=True)
    return 0 if result['status'] == 'OBSERVED_ALL100_ORIGINAL_CLONE_VIEW_REQUESTS_AND_GRADIENT_LIFECYCLES' else 1

if __name__ == '__main__':
    raise SystemExit(main())
