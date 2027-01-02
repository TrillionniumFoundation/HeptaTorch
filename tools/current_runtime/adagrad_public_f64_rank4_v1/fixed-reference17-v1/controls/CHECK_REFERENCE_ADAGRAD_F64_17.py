#!/usr/bin/env python3
"""One fixed lawful F64 Adagrad17 reference with the original nine-stage algorithm and complete site audit."""
import argparse, hashlib, importlib.util, json, os, platform, struct, sys, time, traceback, warnings
from pathlib import Path

def load(q, name):
    row = next(r for r in q['control_inputs'] if Path(r['path']).name == name)
    p = Path(row['path']); b = p.read_bytes()
    assert len(b) == row['content']['bytes'] and hashlib.sha256(b).hexdigest() == row['content']['sha256']
    sp = importlib.util.spec_from_file_location('rankn_leaf_seed_' + name.replace('.', '_'), p)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

def site_audit(C, site, manifest, raw):
    C.need({str(p.relative_to(site)) for p in site.rglob('*') if p.is_file()} == set(manifest), 'complete installed site population')
    for name, want in manifest.items():
        p = site / name; s = p.stat()
        C.need(not p.is_symlink() and s.st_size == want['bytes'] and C.physical(p) == want['physical_decimal_strings'], 'exact localized site physical identity')
        with p.open('rb') as f: digest = hashlib.file_digest(f, 'sha256').hexdigest()
        C.need(digest == want['sha256'] and p.stat() == s, 'whole stable installed bytes')
    return dict(files=len(manifest), bytes=sum(x['bytes'] for x in manifest.values()), manifest=C.pin(raw), whole_population=True)

def run_case(C, torch, S, spec, out, deadline, report):
    row = dict(case=spec['case'], name=spec['name'], spec=spec, status='FAIL', stages=[], warnings=[])
    report['cases'].append(row)
    previous = torch.get_default_dtype()
    caught = []
    class Backend:
        @staticmethod
        def make(words, shape, strides, offset, requires, keep):
            literal = bytearray(S.packed(words))
            base = (torch.frombuffer(literal, dtype=torch.float64) if words
                    else torch.empty((0,), dtype=torch.float64))
            view = base.as_strided(shape, strides, offset)
            value = view.detach().requires_grad_(requires)
            keep.extend((literal, base, view, value))
            return value
        @staticmethod
        def optimizer(groups, constructor):
            return torch.optim.Adagrad(groups, **constructor)
        @staticmethod
        def grad_enabled():
            return torch.is_grad_enabled()
        @staticmethod
        def close_optimizer(optimizer):
            return None
        @staticmethod
        def storage_identity(value):
            return value.untyped_storage()._cdata
        @staticmethod
        def tensor_snapshot(value):
            C.need(isinstance(value, torch.Tensor) and value.dtype in (torch.float32, torch.float64), 'actual floating parameter/state tensor')
            snap = C.snapshot(torch, value, False)
            width = 4 if snap['dtype'] == 0 else 8
            return dict(dtype=snap['dtype'], rank=snap['rank'], count=snap['count'],
                shape=snap['shape'], strides=snap['strides'], storage_offset=snap['storage_offset'],
                storage_nbytes=snap['storage_nbytes'], logical_bits=S.bits(bytes.fromhex(snap['logical_hex']), width),
                storage_words=S.bits(bytes.fromhex(snap['storage_hex']), width),
                requires_grad=snap['requires_grad'], is_leaf=snap['is_leaf'], version=snap['version'])
    try:
        C.guard(deadline)
        C.need(spec['default_scalar_dtype'] in ('F32', 'F64'), 'fixed default scalar dtype')
        torch.set_default_dtype(torch.float32 if spec['default_scalar_dtype'] == 'F32' else torch.float64)
        row['actual_default_dtype'] = str(torch.get_default_dtype())
        def emit(case, index, stage):
            C.guard(deadline)
            C.need(case == spec['case'] and index == len(row['stages']) and stage['stage'] == S.STAGES[index], 'whole ordered original nine-stage stream')
            row['stages'].append(stage)
            r = C.enc(stage)
            p = out / ('case-%02d' % case) / ('stage-%02d.json' % index)
            C.put(p, r)
            row.setdefault('stage_custody', []).append(dict(case=case, stage=index, path=p.relative_to(out).as_posix(), content=C.pin(r)))
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            result = S.run_case(spec, Backend(), emit)
        C.need(result['stages'] == row['stages'] and result['stages_observed'] == 9 and len(row['stage_custody']) == 9, 'complete original nine-stage return')
        row['ordinary_return'] = {k:v for k,v in result.items() if k != 'stages'}
        failures = [dict(stage=x['stage'], operation=i, exception=o['exception'])
                    for x in row['stages'] for i,o in enumerate(x['operations']) if o['exception'] is not None]
        row['ordinary_operation_exceptions'] = failures
        C.need(not failures, 'all declared ordinary optimizer operations completed')
        for stage in row['stages']:
            obs = stage['observed']
            C.need(len(obs['parameters']) == len(spec['parameters']) == len(obs['state']), 'complete parameter and state population')
            for p, state in zip(obs['parameters'], obs['state']):
                C.need(p['parameter']['dtype'] == 4 and p['parameter']['rank'] <= 4, 'actual F64 lowrank parameters')
                C.need(p['gradient'] is None or p['gradient']['dtype'] == 4, 'actual F64 gradient or None')
                fields = {x['key']:x['tensor'] for x in state}
                C.need(set(fields) == {'step','sum'} and fields['sum']['dtype'] == 4, 'complete eager F64 sum and scalar step state')
                C.need(fields['step']['rank'] == 0 and fields['step']['count'] == 1 and fields['step']['dtype'] in (0,4), 'actual scalar state step observation')
        row['status'] = 'PASS_COMPLETE_REFERENCE_CASE'
    except BaseException as e:
        row['failure'] = dict(type=type(e).__name__, message=str(e), traceback=traceback.format_exc())
    finally:
        row['warnings'] = [dict(category=x.category.__name__, message=str(x.message), filename=x.filename, lineno=x.lineno) for x in caught]
        torch.set_default_dtype(previous)
        row['default_dtype_restored'] = torch.get_default_dtype() is previous
        C.need(row['default_dtype_restored'], 'restore actual prior scalar dtype')
        C.put(out / ('case-%02d.RESULT.json' % spec['case']), C.enc(row))
        print(json.dumps(dict(case=spec['case'], status=row['status'], stages=len(row['stages']), warnings=len(row['warnings']), failure=row.get('failure'))), flush=True)
    C.guard(deadline)

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--request', type=Path, required=True); ap.add_argument('--request-sha256', required=True)
    a = ap.parse_args(); raw = a.request.read_bytes(); assert hashlib.sha256(raw).hexdigest() == a.request_sha256
    q = json.loads(raw); C = load(q, 'SUM_COMMON.py'); start = C.configure(); deadline = start[0] + 120
    out = Path(q['output']); out.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.adagrad-f64-rank4.actual-reference17.v1', status='FAIL', cases=[],
        Torch_executed=False, native_HIA_executed=False, source_VM_executed=False,
        ordinary_public_API_only=True, damaged_Owner_or_malformed_wire_tests=False,
        aggregate_cgroup_qualification=False, whole_Owner_qualification=False, limits=C.LIMITS)
    bound = []
    try:
        C.need(q['schema'] == 'heptatorch.adagrad-f64-rank4.reference-request17.v1' and q['limits'] == C.LIMITS and q['cohort'] == dict(cases=17, stages=153), 'fixed lawful cohort and original bounds')
        bound = [C.binding(a.request), C.binding(Path(q['worker']['path']), q['worker']['content'])] + [C.binding(Path(r['path']), r['content']) for r in q['control_inputs']]
        report['input_bindings_before'] = bound
        plan = json.loads(Path(q['plan']['path']).read_bytes())
        S = load(q, 'ADAGRAD_F64_SCENARIO.py')
        C.need(plan['schema'] == 'heptatorch.adagrad.f64-rank0-4.predeclared17.v1' and plan['expected_cases'] == 17 and plan['expected_stages'] == 153 and len(plan['cases']) == 17 and [x['case'] for x in plan['cases']] == list(range(17)) and plan['stages'] == list(S.STAGES), 'complete frozen17/nine-stage plan')
        C.need(all(p['dtype_code'] == 4 and len(p['shape']) <= 4 for x in plan['cases'] for p in x['parameters']), 'exact F64 rank0..4 parameter domain')
        site = Path(q['site']); mr = Path(q['site_manifest']['path']).read_bytes(); manifest = json.loads(mr)
        C.need(len(manifest) == 15400 and sum(x['bytes'] for x in manifest.values()) == 794430212, 'exact original wheel site population')
        report['site_before'] = site_audit(C, site, manifest, mr)
        for name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ[name] = '1'
        os.environ['ATEN_CPU_CAPABILITY'] = 'avx2'; sys.path.insert(0, str(site)); import torch
        C.need(torch.__version__ == '2.15.0+cpu' and torch.version.git_version == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e', 'exact fixed Torch source identity')
        C.need(platform.system() == 'Linux' and platform.machine() == 'x86_64' and sys.version_info[:2] == (3,12), 'new Linux CP312 execution identity')
        C.need(Path(torch.__file__).resolve().is_relative_to(site.resolve()), 'actual Torch import from complete fixed site')
        C.need(torch.get_default_dtype() is torch.float32, 'initial ordinary default F32 scalar dtype')
        torch.set_num_threads(1); torch.set_num_interop_threads(1)
        C.need(torch.get_num_threads() == torch.get_num_interop_threads() == 1, 'actual one-thread reference')
        C.need(torch._C._get_cpu_capability() == 'AVX2', 'actual AVX2 reference')
        report.update(Torch_executed=True, reference=dict(version=torch.__version__, git=torch.version.git_version,
            capability=torch._C._get_cpu_capability(), threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(), python=sys.version, executable=sys.executable))
        for spec in plan['cases']: run_case(C, torch, S, spec, out, deadline, report)
        report['site_after'] = site_audit(C, site, manifest, mr)
        C.need(report['site_before'] == report['site_after'], 'complete site before/after')
        report['input_bindings_after'] = [C.binding(Path(x['path'])) for x in bound]
        C.need(report['input_bindings_after'] == bound, 'all complete control bytes unchanged'); C.guard(deadline)
        report['completed_cases'] = len(report['cases']); report['passed_cases'] = sum(x['status'] == 'PASS_COMPLETE_REFERENCE_CASE' for x in report['cases'])
        report['completed_stages'] = sum(len(x['stages']) for x in report['cases'])
        report['status'] = 'PASS_COMPLETE_FIXED_TORCH_ADAGRAD_F64_17_153' if report['completed_cases'] == report['passed_cases'] == 17 and report['completed_stages'] == 153 else 'FAIL_COMPLETE_REFERENCE_COHORT'
    except BaseException as e: report['failure'] = dict(type=type(e).__name__, message=str(e), traceback=traceback.format_exc())
    finally:
        C.finish(report, start); rb = C.enc(report); C.put(out / 'REPORT.json', rb); C.put(Path(q['persistent_report']), rb)
        print(json.dumps({k:report.get(k) for k in ('status','completed_cases','passed_cases','completed_stages','aggregate_CPU_seconds','wall_seconds','failure')}), flush=True)
    return 0 if report['status'] == 'PASS_COMPLETE_FIXED_TORCH_ADAGRAD_F64_17_153' else 1
if __name__ == '__main__': raise SystemExit(main())
