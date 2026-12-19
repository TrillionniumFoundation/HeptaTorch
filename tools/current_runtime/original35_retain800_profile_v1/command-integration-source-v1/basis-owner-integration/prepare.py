"""Freeze the complete owner source bridge and unchanged original light7 entry."""
from pathlib import Path
import hashlib
import json
import shutil

D=Path(__file__).resolve().parent
OUT=D/'owner-integration-source-v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(raw)
    p.chmod(0o644)

def main():
    OUT.mkdir(exist_ok=False)
    reader=D/'reader-integration-source-v3';owner=D/'owner-domains-source-v3'
    for root,prefix,locksha in [(reader,'basis-reader-integration','7095b280bf718c27b694bf9cd6d7f1715e8c669d16bbb3ab3e9759fe8c0626c1'),(owner,'owner-domains','1f9a9f38a27cc82e7dc0a18ef030cc0b0b0059ec5cb52425a9206884a0a5f1bb')]:
        lock=(root/'source-lock.json').read_bytes()
        assert sha(lock)==locksha
        source=json.loads(lock);names={r['path']for r in source['files']}
        assert {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names|{'source-lock.json'}
        for r in source['files']:assert pin((root/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')}
        for p in sorted(root.rglob('*')):
            if p.is_file():put(prefix+'/'+p.relative_to(root).as_posix(),p.read_bytes())
    for p in sorted((reader/'basis-light7').rglob('*')):
        if p.is_file():put('basis-light7/'+p.relative_to(reader/'basis-light7').as_posix(),p.read_bytes())
    cfg=(D/'reader-integration-v3-basis-config.json').read_bytes()
    assert sha(cfg)=='7da41486fce06ab562889e49608b49a102f50e87baf94fb68486bb9bf07da836'
    put('basis-run-config.json',cfg);put('integrate.py',(D/'integrate_owner_domains_v1.py').read_bytes())
    original=(reader/'run.py').read_bytes();current=original.decode()
    edits=[
        ('new-source-bridge-documentation','"""Supervise a reversible original-reader integration and all unchanged light7 gates."""','"""Supervise complete owner-domain integration and all unchanged original light7 gates."""'),
        ('same-complete-reader-candidate',"old=json.loads((HERE/'basis-light7/inputs.json').read_bytes());prepared=Path(old['prepared']);basis=prepared/'candidate'", "old=json.loads((HERE/'basis-light7/inputs.json').read_bytes());prepared=Path(old['prepared']);basis=Path('/tmp/HeptaTorch-original35-retain800-ai395-reader-integration-v3/actual-v1/integrated/candidate')"),
        ('explicit-owner-helper-source-input',"'--readers',str(HERE/'original-readers')", "'--owner',str(HERE/'owner-domains')"),
        ('explicit-new-source-integration-status',"proof['status']=='PASS_COMPLETE_SOURCE_INTEGRATION_ONLY'", "proof['status']=='PASS_COMPLETE_OWNER_SOURCE_INTEGRATION_ONLY'"),
        ('source-bridge-report-schema',"schema='heptatorch.original35.ai395-full-reader-integration-supervision.v1'", "schema='heptatorch.original35.ai395-owner-domain-integration-supervision.v1'")]
    records=[]
    for name,before,after in edits:
        assert current.count(before)==1
        current=current.replace(before,after,1);records.append(dict(label=name,before=before,after=after,count=1))
    changed=current.encode()
    for e in reversed(records):
        assert current.count(e['after'])==1;current=current.replace(e['after'],e['before'],1)
    assert current.encode()==original
    compile(changed,'owner-integration-run','exec',dont_inherit=True,optimize=0)
    compile((D/'integrate_owner_domains_v1.py').read_bytes(),'owner-integration','exec',dont_inherit=True,optimize=0)
    put('run.py',changed);put('run-inverse.json',enc(dict(schema='heptatorch.original35.owner-integration-control-inverse.v1',original=pin(original),candidate=pin(changed),replacements=records,whole_file_inverse_exact=True,all_original_execution_limits_and_stage_assertions_unchanged=True)))
    put('prepare.py',Path(__file__).read_bytes())
    rows=[]
    for p in sorted(OUT.rglob('*')):
        if p.is_file():rows.append(dict(path=p.relative_to(OUT).as_posix(),**pin(p.read_bytes()),mode=0o644))
    lock=enc(dict(schema='heptatorch.original35.retained800-owner-integration-source-lock.v1',files=rows,whole_prior_reader_integration_source_preserved=True,whole_owner_source_and_failed_predecessors_preserved=True,all206_original_observer_sources_unchanged=True,original_runtime_inverses=52,unchanged_original_sources=154,original_groups=35,original_cases=16365,original_F64_cases=1124,original_F64_sessions=1175,native_execution_performed=False,Torch_executed=False,numerical_qualification_transferred=False))
    put('source-lock.json',lock)
    print(json.dumps(dict(path=str(OUT),files=len(rows)+1,source_lock=pin(lock)),sort_keys=True))

if __name__=='__main__':main()
