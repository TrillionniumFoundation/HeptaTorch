#!/usr/bin/env python3
"""Verify this selected publication; no raw-archive or numerical replay claim."""
from pathlib import Path
import argparse,hashlib,json

def need(v,m):
    if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    a=argparse.ArgumentParser();a.add_argument('--root',type=Path,required=True);a.add_argument('--manifest',type=Path,required=True);a.add_argument('--output',type=Path,required=True);a=a.parse_args()
    raw=a.manifest.read_bytes();need(sha(raw)=='def7721f330ccc1e77a8d1a7644daa29677724c4871d280fdda3b7c3e14fa352','complete original selected manifest')
    m=json.loads(raw);need(len(m['files'])==m['files_count']==51,'exact selected file count');seen=set();total=0;python=0
    for row in m['files']:
        rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts and str(rel) not in seen,'unique safe relative path');seen.add(str(rel));p=a.root/rel
        need(p.is_file() and not p.is_symlink() and p.stat().st_nlink==1,'regular private selected file');b=p.read_bytes();total+=len(b)
        need(len(b)==row['bytes'] and sha(b)==row['sha256'],'entire selected file bytes')
        need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob_sha1'],'actual Git blob bytes')
        if p.suffix=='.py':compile(b,str(p),'exec',dont_inherit=True,optimize=0);python+=1
    need(total==m['total_bytes']==1014833,'exact selected byte count')
    V=a.root/'tools/current_runtime/empty_saved_view_lifetime/validation';E=V.parent/'evidence/descriptor-page-cleanup-20261209'
    c=json.loads((V/'threshold_successor_contract_v2.json').read_bytes());proofs=[]
    for name,new in [('tail','threshold_tail_v2.py'),('wrapper','threshold_successor_v2.py')]:
        q=c[name+'_predecessor'];old=(V/q['path']).read_bytes();newraw=(V/new).read_bytes();need(len(old)==q['bytes'] and sha(old)==q['sha256'],'complete predecessor source identity');s=old
        for e in q['changes']:
            before=e['before'].encode();after=e['after'].encode();need(s.count(before)==1,'one explicit forward source replacement');s=s.replace(before,after,1)
        need(s==newraw,'entire declared successor source');s=newraw
        for e in reversed(q['changes']):
            before=e['before'].encode();after=e['after'].encode();need(s.count(after)==1,'one explicit inverse source replacement');s=s.replace(after,before,1)
        need(s==old,'entire predecessor source restored')
        proofs.append(dict(role=name,edits=len(q['changes']),original_sha256=sha(old),successor_sha256=sha(newraw),complete_original_bytes_restored=True))
    d=json.loads((V/'threshold_tail_readback_v2_derivation.json').read_bytes());edits=json.loads((V/'threshold_tail_readback_v2_edits.json').read_bytes());need(d['edits']==edits,'reader edits exact')
    old=(V/'threshold_tail_readback.py').read_bytes();new=(V/'threshold_tail_readback_v2.py').read_bytes();need(sha(old)==d['predecessor_sha256'] and len(new)==d['bytes'] and sha(new)==d['sha256'],'complete reader source identities');s=old
    for e in edits:
        b=e['before'].encode();n=e['after'].encode();need(s.count(b)==1,'one reader forward replacement');s=s.replace(b,n,1)
    need(s==new,'entire reader successor source');s=new
    for e in reversed(edits):
        b=e['before'].encode();n=e['after'].encode();need(s.count(n)==1,'one reader inverse replacement');s=s.replace(n,b,1)
    need(s==old,'entire original reader restored');proofs.append(dict(role='physical-tail-reader',edits=len(edits),original_sha256=sha(old),successor_sha256=sha(new),complete_original_bytes_restored=True))
    need(sha((V/'descriptor_page_cleanup.py').read_bytes())==c['cleanup_sha256']=='6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3','full cleanup source')
    terminals=[]
    for p in sorted((E/'metadata').glob('*/terminal-status.json')):
        t=json.loads(p.read_bytes());failed=p.parent.name=='threshold-empty-successor-full-v1-meta';need(t['state']==('failed' if failed else 'succeeded') and t['exit_code']==(1 if failed else 0),'authoritative preserved terminal outcome');need(t['output_complete'] and t['output_durable'] and t['terminal_publication_confirmed'],'complete durable terminal evidence')
        for stream in ['stdout','stderr']:
            b=(p.parent/stream).read_bytes();need(len(b)==t['log_bytes'][stream]['seen']==t['log_bytes'][stream]['stored'],'complete actual terminal streams');need(t['log_synced'][stream] and not t['log_truncated'][stream] and t['log_errors'][stream] is None,'untruncated stored streams')
        terminals.append(dict(job_id=t['job_id'],state=t['state'],exit_code=t['exit_code'],output_complete=True,output_durable=True))
    need(len(terminals)==6,'all six selected terminal receipts')
    scope=json.loads((E/'scope.json').read_bytes());need(not scope['complete_archive_verified'] and not scope['complete_original9680_qualification_claimed'] and not scope['raw_capture_archive_uploaded_by_this_portion'],'selected publication boundary retained')
    for rel in ['receipts/threshold-descriptor-page-boundary-readback-v1/report.json','receipts/threshold-empty-successor-tail-readback-v2/report.json']:
        q=json.loads((E/rel).read_bytes());need(not q['complete_archive_verified'],'physical reader does not assert publication archive completeness')
    result=dict(schema='heptatorch.root-selected-threshold-publication-readback.v1',status='PASS_ALL_SELECTED_BYTES_AND_THREE_FULL_SOURCE_INVERSES',files=51,bytes=total,python_sources_compiled=python,selected_manifest_sha256=sha(raw),source_inverse_checks=proofs,terminal_receipts=terminals,complete_archive_verified=False,raw_owner_replayed_by_this_reader=False,native_or_Torch_executed_by_this_reader=False,complete_original9680_qualification_claimed=False)
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:result[k] for k in ['status','files','bytes','complete_archive_verified']},sort_keys=True))
if __name__=='__main__':main()
