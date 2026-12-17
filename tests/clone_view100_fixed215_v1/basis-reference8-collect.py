#!/usr/bin/env python3
"""Observe eight exact original Half47 alias/view inputs with actual fixed Torch."""
import sys
AUDIT = dict(process_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('actual alias/view collector cannot launch a process: ' + event)
sys.addaudithook(audit)

import argparse
import gc
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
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

common = load(FIXED / 'common.py', 'half47_reference8_fixed_common', COMMON_SHA)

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

def tensor(torch, value, blobs):
    storage = value.untyped_storage()
    # These bytes are read from actual Torch operations. No output value is
    # calculated by a host arithmetic implementation.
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
        logical=blobs.put(logical), storage=blobs.put(physical))
    need(result['device'] == 'cpu' and result['element_size'] == 2
         and result['shape'] == [2] and result['strides'] == [1]
         and result['numel'] == 2 and result['storage_bytes'] == 4
         and result['storage_offset'] == 0 and len(logical) == len(physical) == 4,
         'entire exact original rank1 two-element Half or BF16 tensor')
    return result

def rng_bytes(torch):
    return bytes(torch.get_rng_state().tolist())

def one(torch, spec, blobs):
    dtype = {5: torch.float16, 6: torch.bfloat16}[spec['dtype']]
    raw = struct.pack('<2H', *spec['words'])
    source = torch.frombuffer(bytearray(raw), dtype=dtype).clone()
    need(source._base is None and source._version == 0 and not source.requires_grad,
         'actual independent original literal input starts with no base and version0')
    initial = tensor(torch, source, blobs)
    need(common.read(blobs.root / initial['logical']['path']) == raw
         and common.read(blobs.root / initial['storage']['path']) == raw,
         'all original source bits and complete storage are observed unchanged')
    before_rng = rng_bytes(torch)
    source_ref = weakref.ref(source)
    if spec['operation'] == 'detach':
        result = source.detach()
    elif spec['operation'] == 'data':
        result = source.data
    else:
        need(spec['operation'] == 'as_strided' and spec['opcode'] == 111,
             'only the exact original explicit view111 mapping')
        result = torch.as_strided(source, size=tuple(spec['shape']),
                                  stride=tuple(spec['strides']), storage_offset=spec['offset'])
    result_ref = weakref.ref(result)
    is_view = spec['operation'] == 'as_strided'
    relation = dict(same_Tensor=source._cdata == result._cdata,
        same_Storage=source.untyped_storage()._cdata == result.untyped_storage()._cdata,
        source_base_absent=source._base is None, result_base_absent=result._base is None,
        result_base_is_source=result._base is source)
    marks = []
    def mark(label):
        marks.append(dict(label=label, source=tensor(torch, source, blobs),
                          result=tensor(torch, result, blobs)))
    mark('after-alias')
    need(marks[0]['source'] == initial, 'input completely unchanged by actual alias operation')
    result.fill_(2.0)
    mark('after-alias-write')
    source.fill_(3.0)
    mark('after-source-write')
    source_changed = marks[1]['source']['version'] != marks[0]['source']['version']
    del source
    gc.collect()
    after_release = dict(label='after-source-release', source=None,
        result=tensor(torch, result, blobs),
        source_python_object_alive=source_ref() is not None,
        result_python_object_alive=result_ref() is not None,
        base=None if result._base is None else tensor(torch, result._base, blobs))
    marks.append(after_release)
    need(relation == dict(same_Tensor=False, same_Storage=True, source_base_absent=True,
                         result_base_absent=not is_view, result_base_is_source=is_view)
         and after_release['source_python_object_alive'] == is_view
         and after_release['result_python_object_alive'] is True,
         'actual independent Tensor, shared storage, real base and source-first release')
    del result
    gc.collect()
    released = source_ref() is None and result_ref() is None
    after_rng = rng_bytes(torch)
    need(released and before_rng == after_rng,
         'both tracked source/result Python objects released and actual RNG unchanged')
    return dict(index=spec['index'], spec=spec, accepted=True, input=initial,
        result=marks[0]['result'], marks=marks, relation=relation,
        input_unchanged_after_alias=True, tracked_source_and_result_objects_released=released,
        rng_unchanged=True, rng=dict(before=blobs.put(before_rng), after=blobs.put(after_rng)),
        version_relation_inferred_from_actual_mutations=dict(
            inference_not_a_direct_Torch_Version_identity=True,
            source_changed_after_alias_write=source_changed,
            source_versions=[item['source']['version'] for item in marks[:3]],
            result_versions=[item['result']['version'] for item in marks]),
        actual_fixed_Torch=True, native_executed=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    result = dict(schema='heptatorch.Half47.actual-original-eight-alias-view-CI.v3',
        status='RUNNING', rows=[], native_executed=False,
        previous_finite8_raw_or_PASS_transferred=False, original47_qualified=False,
        original239_sequential_qualified=False, expected_outputs_computed_on_host=False)
    source_inputs = common.source_manifest(FIXED, FIXED_MANIFEST)
    own_manifest = common.read(HERE / 'source-manifest.json')
    own_sha = common.bytes_pin(own_manifest)['sha256']
    source_inputs.update(common.source_manifest(HERE, own_sha))
    source_inputs[str(args.environment.resolve(strict=True))] = common.identity(args.environment)
    cases_module = common.module(HERE / 'cases.py', 'half47_exact_original_eight_cases')
    def bind(path, expected, size):
        raw = common.read(path, dict(bytes=size, sha256=expected))
        source_inputs[str(path.resolve(strict=True))] = common.identity(path)
        return raw
    cases, source_proof = cases_module.population(bind)
    # Same actual argv, PID, executable and flags. This complete original
    # provenance main has the same three public CLI arguments as this collector.
    observe = load(FIXED / 'observe.py', 'half47_unchanged_original_eleven', OBSERVE_SHA)
    rc = observe.main()
    try:
        need(rc == 0, 'the complete original eleven-predicate child observation passed')
        provenance_raw = common.read(output / 'report.json')
        provenance = json.loads(provenance_raw)
        need(provenance['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
             and provenance['actual_process']['argv'] == list(sys.orig_argv)
             and provenance['actual_process']['pid'] == os.getpid(),
             'unmodified original full provenance belongs to this actual numerical process')
        torch = sys.modules['torch']
        numerical = output / 'eight'
        numerical.mkdir()
        blobs = Blobs(numerical)
        rng_before = rng_bytes(torch)
        for spec in cases:
            row = one(torch, spec, blobs)
            common.save(numerical / ('case-%03d.json' % spec['index']), row)
            result['rows'].append(row)
        rng_after = rng_bytes(torch)
        need(len(result['rows']) == len(cases) == 8 and rng_before == rng_after
             and AUDIT == dict(process_attempts=0) and observe.AUDIT == dict(process_attempts=0),
             'all eight exact input slots and both earliest process audits')
        common.unchanged(source_inputs)
        common.unchanged(provenance['inputs'])
        result.update(status='OBSERVED_ALL_EIGHT_ORIGINAL_ALIAS_VIEW_INPUTS_AND_ACTUAL_LIFECYCLES',
            actual_process=provenance['actual_process'], actual_torch_module=provenance['actual_torch_module'],
            original_provenance_report=common.bytes_pin(provenance_raw),
            oracle_provenance=provenance['oracle_provenance'], environment=provenance['environment'],
            environment_path=provenance['environment_path'], source_manifest_sha256=own_sha,
            original_input_source_proof=source_proof, cases=cases, cases_observed=8,
            new_physical_reference_environment=True, Torch_executed=True,
            requested_cpu_capability='avx2', actual_cpu_capability='AVX2', torch_threads=1,
            input_sources=source_inputs, original_provenance_inputs=provenance['inputs'],
            all_complete_inputs_unchanged=True, audit=AUDIT,
            rng=dict(before=blobs.put(rng_before), after=blobs.put(rng_after)),
            all_observed_blobs=blobs.rows)
    except BaseException as error:
        result.update(status='FAIL_ACTUAL_EIGHT_REFERENCE_OBSERVATION',
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            audit=AUDIT)
    need(output.is_dir(), 'the original provenance main created its actual output directory')
    common.save(output / 'eight-report.json', result)
    print(json.dumps({key: result.get(key) for key in ('status', 'cases_observed', 'audit', 'error')}), flush=True)
    return 0 if result['status'] == 'OBSERVED_ALL_EIGHT_ORIGINAL_ALIAS_VIEW_INPUTS_AND_ACTUAL_LIFECYCLES' else 1

if __name__ == '__main__':
    raise SystemExit(main())
