#!/usr/bin/env python3
"""One fixed lawful high-rank Half/BFloat16 seed reference for leaves and views; no numerical substitute."""
import argparse, hashlib, importlib.util, json, os, struct, sys, time, traceback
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

def run_case(C, torch, spec, out, deadline, report):
    row = dict(case=spec['case'], spec=spec, status='FAIL', stages=[])
    report['cases'].append(row)
    try:
        C.guard(deadline)
        raw = bytes.fromhex(spec['storage_hex'])
        seed_raw = bytes.fromhex(spec['seed_storage_hex'])
        C.need(C.pin(raw) == spec['storage_pin'] and C.pin(seed_raw) == spec['seed_storage_pin'], 'complete predetermined storage bytes')
        base = (torch.frombuffer(bytearray(raw), dtype=torch.float32).clone() if raw else torch.empty(spec['base_shape'], dtype=torch.float32))
        base = base.reshape(spec['base_shape'])
        if spec['construction'] == 'as_strided_of_leaf': base.requires_grad_(True)
        x = base.as_strided(spec['shape'], spec['strides'], spec['storage_offset'])
        if spec['construction'] == 'detached_highrank_leaf': x = x.detach().requires_grad_(True)
        if spec['retain_view_grad']: x.retain_grad()
        dtype = {5: torch.float16, 6: torch.bfloat16}[spec['seed_dtype']]
        seed_base = (torch.frombuffer(bytearray(seed_raw), dtype=dtype).clone() if seed_raw else torch.empty(spec['seed_base_shape'], dtype=dtype))
        seed_base = seed_base.reshape(spec['seed_base_shape'])
        seed = seed_base.as_strided(spec['shape'], spec['seed_strides'], spec['seed_storage_offset'])
        C.need(base.is_leaf and base.requires_grad == (spec['construction'] == 'as_strided_of_leaf') and x.is_leaf == (spec['construction'] == 'detached_highrank_leaf') and x.requires_grad and not seed.requires_grad, 'exact ordinary differentiable F32 leaf/view and untracked low precision real seed')
        retained = [base, x, seed_base, seed]
        def observe(label):
            C.guard(deadline)
            gradient = x.grad
            base_gradient = base.grad
            if gradient is not None: retained.append(gradient)
            if base_gradient is not None: retained.append(base_gradient)
            row['stages'].append(dict(
                label=label, base=C.snapshot(torch, base, False, base),
                input=C.snapshot(torch, x, False, base),
                gradient=C.snapshot(torch, gradient, False),
                base_gradient=C.snapshot(torch, base_gradient, False),
                seed_base=C.snapshot(torch, seed_base, False, seed_base),
                seed=C.snapshot(torch, seed, False, seed_base),
                input_is_leaf=x.is_leaf, input_and_base_share_storage=x.untyped_storage()._cdata == base.untyped_storage()._cdata,
                seed_is_leaf=seed.is_leaf, seed_and_base_share_storage=seed.untyped_storage()._cdata == seed_base.untyped_storage()._cdata,
                input_grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__))
        observe('initial')
        x.backward(seed, retain_graph=bool(spec['backward_retain'][0])); observe('backward_first')
        x.backward(seed, retain_graph=bool(spec['backward_retain'][1])); observe('backward_second')
        if spec['construction'] == 'as_strided_of_leaf': base.grad = None
        if spec['construction'] == 'detached_highrank_leaf' or spec['retain_view_grad']: x.grad = None
        observe('gradient_cleared')
        C.need(len(row['stages']) == 4, 'all four declared observations')
        row['status'] = 'PASS_COMPLETE_REFERENCE_CASE'
    except BaseException as e:
        row['failure'] = dict(type=type(e).__name__, message=str(e), traceback=traceback.format_exc())
    finally:
        C.put(out / ('case-%02d.RESULT.json' % spec['case']), C.enc(row))
        print(json.dumps(dict(case=spec['case'], status=row['status'], stages=len(row['stages']), failure=row.get('failure'))), flush=True)
    C.guard(deadline)

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--request', type=Path, required=True); ap.add_argument('--request-sha256', required=True)
    a = ap.parse_args(); raw = a.request.read_bytes(); assert hashlib.sha256(raw).hexdigest() == a.request_sha256
    q = json.loads(raw); C = load(q, 'SUM_COMMON.py'); start = C.configure(); deadline = start[0] + 120
    out = Path(q['output']); out.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.f32-rankn-lowp-explicit-seed-cast.actual-reference.v1', status='FAIL', cases=[],
        Torch_executed=False, native_HIA_executed=False, source_VM_executed=False,
        ordinary_public_API_only=True, damaged_Owner_or_malformed_wire_tests=False,
        aggregate_cgroup_qualification=False, whole_Owner_qualification=False, limits=C.LIMITS)
    bound = []
    try:
        C.need(q['schema'] == 'heptatorch.f32-rankn-lowp-explicit-seed-cast.reference-request.v1' and q['limits'] == C.LIMITS and q['cohort'] == dict(cases=12, stages=48), 'fixed lawful cohort and original bounds')
        bound = [C.binding(a.request), C.binding(Path(q['worker']['path']), q['worker']['content'])] + [C.binding(Path(r['path']), r['content']) for r in q['control_inputs']]
        report['input_bindings_before'] = bound
        plan = json.loads(Path(q['plan']['path']).read_bytes())
        C.need(plan['schema'] == 'heptatorch.f32-rankn-lowp-explicit-seed-cast.plan12.v1' and len(plan['cases']) == 12 and [x['case'] for x in plan['cases']] == list(range(12)), 'complete fixed plan')
        C.need(all(x['dtype'] == 0 and x['seed_dtype'] in (5, 6) and 5 <= len(x['shape']) <= 64 and x['operation'] == 'explicit_lowp_seed_backward' and x['construction'] in ('as_strided_of_leaf', 'detached_highrank_leaf') and type(x['retain_view_grad']) is bool and x['backward_retain'] in ([0,0],[1,0]) for x in plan['cases']), 'exact F32 high-rank leaf/view and real low precision same-shape seed domain')
        site = Path(q['site']); mr = Path(q['site_manifest']['path']).read_bytes(); manifest = json.loads(mr)
        C.need(len(manifest) == 15400 and sum(x['bytes'] for x in manifest.values()) == 794430212, 'exact original wheel site population')
        report['site_before'] = site_audit(C, site, manifest, mr)
        for name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ[name] = '1'
        os.environ['ATEN_CPU_CAPABILITY'] = 'avx2'; sys.path.insert(0, str(site)); import torch
        C.need(torch.__version__ == '2.15.0+cpu' and torch.version.git_version == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e', 'exact fixed Torch source identity')
        torch.set_num_threads(1); torch.set_num_interop_threads(1)
        C.need(torch._C._get_cpu_capability() == 'AVX2', 'actual AVX2 reference')
        report.update(Torch_executed=True, reference=dict(version=torch.__version__, git=torch.version.git_version,
            capability=torch._C._get_cpu_capability(), threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(), python=sys.version, executable=sys.executable))
        for spec in plan['cases']: run_case(C, torch, spec, out, deadline, report)
        report['site_after'] = site_audit(C, site, manifest, mr)
        C.need(report['site_before'] == report['site_after'], 'complete site before/after')
        report['input_bindings_after'] = [C.binding(Path(x['path'])) for x in bound]
        C.need(report['input_bindings_after'] == bound, 'all complete control bytes unchanged'); C.guard(deadline)
        report['completed_cases'] = len(report['cases']); report['passed_cases'] = sum(x['status'] == 'PASS_COMPLETE_REFERENCE_CASE' for x in report['cases'])
        report['completed_stages'] = sum(len(x['stages']) for x in report['cases'])
        report['status'] = 'PASS_COMPLETE_FIXED_TORCH_LOWP_SEED12' if report['completed_cases'] == report['passed_cases'] == 12 and report['completed_stages'] == 48 else 'FAIL_COMPLETE_REFERENCE_COHORT'
    except BaseException as e: report['failure'] = dict(type=type(e).__name__, message=str(e), traceback=traceback.format_exc())
    finally:
        C.finish(report, start); rb = C.enc(report); C.put(out / 'REPORT.json', rb); C.put(Path(q['persistent_report']), rb)
        print(json.dumps({k:report.get(k) for k in ('status','completed_cases','passed_cases','completed_stages','aggregate_CPU_seconds','wall_seconds','failure')}), flush=True)
    return 0 if report['status'] == 'PASS_COMPLETE_FIXED_TORCH_LOWP_SEED12' else 1
if __name__ == '__main__': raise SystemExit(main())
