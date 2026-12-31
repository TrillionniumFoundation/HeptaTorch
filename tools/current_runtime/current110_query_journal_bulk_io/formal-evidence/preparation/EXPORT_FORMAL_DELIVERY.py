#!/usr/bin/env python3
"""Export exact install targets and full source-only preparation custody."""
import base64,gzip,hashlib,json
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-bulk-formal-v3')
PREPARED=Path('/tmp/heptatorch-owner-bulk-formal-v3/formal-v10')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    out=ROOT/'delivery';assert not out.exists();out.mkdir();rows=[]
    def put(name,b,target=None,encoding='utf-8',target_identity=None):
        b.decode('utf-8');p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert p.read_bytes()==b
        row=dict(name=name,**pin(b),git_sha=gitsha(b),encoding=encoding)
        if target:row['target']=target
        if target_identity:row['target_identity']=target_identity
        rows.append(row)
    report=json.loads((PREPARED/'REPORT.json').read_bytes())
    for row in report['files']:
        path=row['path'];b=(PREPARED/'package'/path).read_bytes();assert pin(b)=={k:row[k]for k in ('bytes','sha256')}
        if path.endswith('.gz'):
            decoded=gzip.decompress(b);assert len(decoded)<16000000
            envelope=enc({'schema':'heptatorch.query-journal.binary-envelope.v1','encoding':'base64','target':path,'binary':pin(b),'decoded':pin(decoded),'data_base64':base64.b64encode(b).decode()})
            put('COMPLETE_OVERLAY_INVERSES.json.gz.envelope.json',envelope,path,'binary-envelope',pin(b))
        else:put('package/'+path,b,path)
    target='tests/current110_query_journal_bulk_io/CHECK_FORMAL.py';put('package/'+target,(PREPARED/'package'/target).read_bytes(),target)
    for name in ('PREPARE_FORMAL_QUERY_JOURNAL_BULK_IO.py','FINALIZE_FORMAL_QUERY_JOURNAL_BULK_IO.py','CHECK_FORMAL_BULK_IO.template.py','COMPLETE_PREPARATION_INVERSES.json','PREPARATION_INPUTS.json','ADD_COMPLETE_LOCAL_BASELINE.py','LOCAL_BASELINE_REPORT.json','EXACT_ORIGINAL23_RESTORATION.json','RUN_LOCAL_BRIDGE_CHECKS.py'):
        put('preparation/'+name,(ROOT/name).read_bytes())
    put('actual/PREPARATION_REPORT.json',(PREPARED/'REPORT.json').read_bytes())
    put('actual/SOURCE_PREFLIGHT.json',(ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes())
    for name in ('PROCESS.json','stdout.log','stderr.log'):put('actual/original-bridge/'+name,(ROOT/'actual-original-bridge-checks'/name).read_bytes())
    for name in ('DELIVERY_LEDGER.original.json','OWNER_IO_COMPLETE_INVERSE.json','BUILD_COMPLETE_INVERSES.json','CHECK_QUERY_JOURNAL_BULK_IO.py','CHECKER_COMPLETE_INVERSE.json','ROOT_MODEL_REPORT.json','actual-model/REPORT.json'):
        put('published-bulk-io/'+name,(ROOT/'inputs'/name).read_bytes())
    old=Path('/workspace/heptatorch-query-journal-bulk-formal-v1')
    for name in ('PREPARE_BULK_IO_FORMAL.py','PREPARE_BULK_IO_FORMAL.v2.py','PREPARE_BULK_IO_FORMAL.v3.py','PREPARER_V1_TO_V2_COMPLETE_INVERSE.json','PREPARER_V2_TO_V3_COMPLETE_INVERSE.json','PREPARER_REPLACEMENT_REGRESSION.json'):
        put('preparation-history/'+name,(old/name).read_bytes())
    put('preparation-history/FAILED_GENERATED_LOCAL_ROOT.v1.py',(old/'PREPARE_FORMAL_QUERY_JOURNAL_BULK_IO.py').read_bytes())
    old2=Path('/workspace/heptatorch-query-journal-bulk-formal-v2')
    put('preparation-history/FAILED_GENERATED_LOCAL_ROOT.v2.py',(old2/'PREPARE_FORMAL_QUERY_JOURNAL_BULK_IO.py').read_bytes())
    put('preparation-history/FAILED_MISSING_INSPECTOR.v3.py',(ROOT/'PREPARE_FORMAL_LOCAL_BASELINE.before.py').read_bytes())
    notes={'schema':'heptatorch.owner-bulk-formal.local-preparation-history.v1','failed_before_production_execution':[{'attempt':1,'error':'Local-root namespace replacement matched its own inserted text repeatedly.'},{'attempt':2,'error':'A correct single production namespace replacement also changed the preparation-local root.'},{'attempt':3,'error':'Original canonical110-only input did not contain the separate pinned stack inspector.'},{'attempt':'first-preflight-input-copy','error':'Three newline-free original text members gained one LF during tool staging; full pins rejected them before source preflight. Exact fixed Git bytes were restored.'}],'all_original_attempt_sources_retained':True,'resolved_by_complete_inverse_and_exact_inputs':True,'formal_CI_executed':False,'native_or_original3043_qualification':None}
    put('preparation-history/NOTES.json',enc(notes))
    assert len([x for x in rows if 'target'in x])==20
    doc={'schema':'heptatorch.owner-bulk-io.formal-local-delivery.v1','files':rows,'install_targets':20,'local_root':str(out),'source_preflight':pin((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes()),'original_bridge_actual':pin((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes()),'formal_native_qualification':None}
    (out/'LOCAL_DELIVERY.json').write_bytes(enc(doc));print(json.dumps({'files':len(rows),'install_targets':20,'total_bytes':sum(x['bytes']for x in rows),'ledger':pin(enc(doc))},sort_keys=True))
if __name__=='__main__':main()
