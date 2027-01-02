#!/usr/bin/env python3
"""One new reference identity after the preserved original process -9."""
import hashlib, importlib.util, json, sys, traceback
from pathlib import Path
D=Path('/workspace/library-files/heptatorch-execution-cp175/precision/f32-nonleaf-seed-cast-v1')
def load_file(path, name):
    sp=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
    old=(D/'REQUEST_REFERENCE12.v1.json').read_bytes()
    assert len(old)==3828 and hashlib.sha256(old).hexdigest()=='0c9d4bfc8a63fdf8e6cc92a6ddf995f1405e61e57eec778c242fa1df46e719bb'
    q=json.loads(old)
    wb=Path(q['worker']['path']).read_bytes()
    assert len(wb)==9262 and hashlib.sha256(wb).hexdigest()=='057f6f7fe860021e021999f408cebdedca73e149ffb17193ab56e22654d65e35'
    C=load_file(D/'SUM_COMMON.py','nonleaf_common_v2')
    assert C.pin((D/'SUM_COMMON.py').read_bytes())==next(x['content'] for x in q['control_inputs'] if x['path'].endswith('/SUM_COMMON.py'))
    start=C.configure();deadline=start[0]+120
    out=D/'reference12-v2-preparation';out.mkdir(exist_ok=False)
    report=dict(schema='heptatorch.nonleaf-seed.reference12-v2.new-identity-preparation.v1',status='FAIL',Torch_executed=False,native_executed=False,old_identity_replayed=False,limits=C.LIMITS)
    try:
        C.need(q['limits']==C.LIMITS,'unchanged original limits')
        before=[C.binding(D/'REQUEST_REFERENCE12.v1.json')]+[C.binding(Path(x['path']),x['content']) for x in q['control_inputs']]+[C.binding(Path(q['worker']['path']),q['worker']['content'])]
        tr=(D/'reference12-v1/process/TERMINAL.json').read_bytes()
        C.need(len(tr)==2693 and hashlib.sha256(tr).hexdigest()=='20de2d44c590f29d9f97a0b13a8c8b3ccabfd1d30db2a417e7b7a1e89cc5b3b9','preserved exact original terminal')
        report['original_terminal']=C.pin(tr)
        report['input_bindings_before']=before
        W=load_file(Path(q['worker']['path']),'nonleaf_reference_v1')
        mr=Path(q['site_manifest']['path']).read_bytes();manifest=json.loads(mr)
        C.need(C.pin(mr)==q['site_manifest']['content'],'exact fixed site manifest')
        C.need(len(manifest)==15400 and sum(x['bytes'] for x in manifest.values())==794430212,'complete fixed site population')
        report['site']=W.site_audit(C,Path(q['site']),manifest,mr)
        C.guard(deadline)
        new=json.loads(old);new['output']=str(D/'reference12-v2/result')
        new['persistent_report']=str(D/'original-reports/reference12-v2/REPORT.json')
        new['worker_report_path']=str(D/'reference12-v2/result/REPORT.json')
        changed=[k for k in q if q[k]!=new[k]]
        C.need(changed==['output','persistent_report','worker_report_path'],'only three output identity fields')
        for p in (Path(new['output']),Path(new['persistent_report']),D/'reference12-v2/process'):
            C.need(not p.exists(),'fresh distinct output path')
        nr=C.enc(new);C.put(D/'REQUEST_REFERENCE12.v2.json',nr)
        inverse=dict(schema='heptatorch.reference12.request.complete-literal-inverse.v1',before_raw=old.decode(),after_raw=nr.decode(),before=C.pin(old),after=C.pin(nr),only_changed_fields=changed)
        back=json.loads(nr)
        for k in changed:back[k]=q[k]
        C.need(back==q and C.enc(back)==old,'full reverse byte equality')
        C.put(out/'REQUEST_COMPLETE_INVERSE.json',C.enc(inverse))
        after=[C.binding(Path(x['path'])) for x in before]
        C.need(before==after,'all original controls and physical identities unchanged')
        report['input_bindings_after']=after;report['new_request']=C.binding(D/'REQUEST_REFERENCE12.v2.json')
        report['status']='PASS_COMPLETE_NEW_IDENTITY_AND_FIXED_SITE'
    except BaseException as e:
        report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        C.finish(report,start);C.put(out/'REPORT.json',C.enc(report))
        print(json.dumps({k:report.get(k) for k in ('status','site','new_request','CPU_seconds','wall_seconds','failure')}),flush=True)
    return 0 if report['status']=='PASS_COMPLETE_NEW_IDENTITY_AND_FIXED_SITE' else 1
if __name__=='__main__':raise SystemExit(main())
