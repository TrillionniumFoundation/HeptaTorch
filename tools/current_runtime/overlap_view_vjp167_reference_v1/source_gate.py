#!/usr/bin/env python3
"""Single SOURCE-only endpoint after create-only installation of the fixed48 package."""
from pathlib import Path
import json, sys
import overlap_vjp167_admission as ad

def main(root, output, stage_paths):
    root=Path(root).absolute();output=Path(output).absolute()
    raw,cmeta=ad.stable(root/'reference-contract.json',{'mode':0o600})
    c=ad.contract(json.loads(raw))
    ad.need(str(root)==c['paths']['package'] and str(output)==c['paths']['source_output'],
            'exact SOURCE package and independent output namespace')
    r=c['source_request']
    ad.need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
            and sys.flags.dont_write_bytecode and not sys.flags.optimize and
            str(Path.cwd().resolve())==r['cwd'] and list(sys.orig_argv)==[r['executable'],*r['args']],
            'original isolated unoptimized SOURCE interpreter/argv boundary')
    ad.need('torch' not in sys.modules,'no Torch before source gate')
    ad.need(not output.exists() and not output.is_symlink(),'fresh SOURCE-only output')
    before=ad.source_manifest(root,c)
    _,interpreter=ad.stable(sys.executable)
    for path in stage_paths:
        _,meta=ad.stable(path,{'mode':0o600});before[str(Path(path).absolute())]=meta
    controls=ad.load(root/'source_controls.py','overlap_vjp167_source_controls',
                     c['local_inputs']['source_controls.py'])
    result=controls.run(root,c)
    ad.recheck(before)
    output.mkdir(parents=True,exist_ok=False)
    snapshots=output/'source-inputs';snapshots.mkdir()
    for path,record in before.items():
        body,_=ad.stable(path,record);target=snapshots/(record['sha256']+'.bin')
        if target.exists():ad.need(target.read_bytes()==body,'same SHA exact source snapshot')
        else:ad.write(target,body,0o400)
    controls_raw=ad.encode(result);ad.write(output/'source-controls.json',controls_raw)
    manifest_raw=ad.encode(before);ad.write(output/'source-input-manifest.json',manifest_raw)
    proof=dict(schema='heptatorch.overlap-vjp167.reference-source-proof.v1',
        source_contract=ad.identity(raw),source_manifest=ad.identity(manifest_raw),
        source_controls=ad.identity(controls_raw),source_interpreter=interpreter,whole_observer_inverse=True,
        all_sources_unchanged=True,local_sources=len(c['local_inputs']),
        external_sources=len(c['external_sources']),complete_source_input_count=len(before),
        original_HIA_model_replayed=False,Torch_executed=False,
        compiler_executed=False,native_executed=False,HIA_executed=False)
    proof_raw=ad.encode(proof);ad.write(output/'source-input-proof.json',proof_raw)
    ad.recheck(before)
    ad.need(ad.stable(sys.executable,interpreter)[1]==interpreter,'actual SOURCE interpreter unchanged')
    report=dict(schema='heptatorch.overlap-vjp167.reference-source-report.v1',
        status='PASS_REFERENCE_SOURCE_ONLY',source_contract=ad.identity(raw),
        source_manifest=ad.identity(manifest_raw),source_proof=ad.identity(proof_raw),
        source_controls=ad.identity(controls_raw),fixed_cases=48,recipes=c['recipes'],
        source_rejections=result['rejection_count'],complete_source_input_count=len(before),
        local_sources=len(c['local_inputs']),external_sources=len(c['external_sources']),
        source_interpreter=interpreter,process=dict(argv=list(sys.orig_argv),python=str(Path(sys.executable).resolve()),
            version=list(sys.version_info),cwd=str(Path.cwd().resolve())),
        Torch_executed=False,native_executed=False,HIA_executed=False,compiler_executed=False,
        actual_reference_result=None,root_SOURCE_review=None)
    ad.write(output/'report.json',ad.encode(report))
    ad.need('torch' not in sys.modules,'no Torch after complete SOURCE')
    print(ad.encode(report,compact=True).decode(),end='',flush=True)
    return report
