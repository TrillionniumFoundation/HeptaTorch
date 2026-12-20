"""Capture the new pair receipts as data; do not execute or inherit their gates."""
from pathlib import Path
import hashlib,json,os,stat

P=Path(__file__).resolve().parents[1]
S=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-numeric-source33-pair-v1')
NAMES=('pair-admission/actual-profile.json','pair-admission/report.json',
       'pair-admission/pair-products.json','native-first/build.json','native-second/build.json',
       'candidate/tools/current_runtime/source/manifest.json','manifest-inverse.json')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def v(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
captured=[];contents={}
for name in NAMES:
    source=S/name;before=source.lstat();raw=source.read_bytes();after=source.lstat()
    assert stat.S_ISREG(before.st_mode)and not source.is_symlink()and v(before)==v(after)
    target=P/'followup-pair'/name;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as out:out.write(raw);out.flush();os.fsync(out.fileno())
    target.chmod(0o644);assert target.read_bytes()==raw
    contents[name]=json.loads(raw)
    captured.append(dict(source=str(source),path='followup-pair/'+name,bytes=len(raw),sha256=sha(raw),source_mode=stat.S_IMODE(before.st_mode),source_physical_version=v(before),source_unchanged_during_read=True))
profile=contents['pair-admission/actual-profile.json'];report=contents['pair-admission/report.json']
assert sha((P/'followup-pair/pair-admission/actual-profile.json').read_bytes())=='7d59db27dbd5951b9042528422ea612ff5c02fcb682d697adeec6a2175614157'
assert report['status']=='PASS_ORIGINAL_STRICT_READER_AND_66_COMPLETE_PRODUCT_PAIRS_ONLY'
assert report['actual_compiler_linker_processes']==64 and report['complete_equal_product_pairs']==66
assert report['source33_qualified']is False and report['canonical800_inverse_qualified']is False
assert profile['manifest_sha256']=='909931b2fcb111a87ceabab1b7dce4b19f1101d629e1d751e9dc15db5a1bfdc5'
for label,key in (('native-first','build_sha256'),('native-second','second_build_sha256')):
    raw=(P/'followup-pair'/label/'build.json').read_bytes()
    assert sha(raw)==profile[key]
for row in captured:assert v(Path(row['source']).lstat())==row['source_physical_version']and sha(Path(row['source']).read_bytes())==row['sha256']
summary=dict(schema='heptatorch.source33.subsequent-pair-readonly-capture.v1',
    status='COMPLETE_PAIR_RECEIPTS_CAPTURED_AS_DATA',producer_pair_status=report['status'],
    producer_pair_profile=next(r for r in captured if r['path'].endswith('/actual-profile.json')),
    current_source=profile['source_sha256'],current_native=profile['native_sha256'],
    strict_manifest_sha256=profile['manifest_sha256'],files=captured,
    all_source_entities_reread_unchanged=True,compiler_executed_by_this_review=False,
    strict_build_reader_executed_by_this_review=False,paired_products_reread_by_this_review=False,
    source33_executed=False,native_executed=False,Torch_executed=False,
    source33_qualification_transferred=False,
    scope='The producer reports a new complete strict pair. This reviewer captures complete report bytes only; the original a43d/c0cb capture remains unchanged.')
(P/'PAIR_FOLLOWUP.json').write_bytes(enc(summary))
review=json.loads((P/'REVIEW.json').read_bytes());review['subsequent_pair_followup']=summary
review['reproduction_sequence'][1]='Use the new producer strict pair and profile7d59db27 after its explicit physical/input binding; original a43d/c0cb remain unmodified. The complete new-source inverse is still required.'
(P/'REVIEW.json').write_bytes(enc(review))
print(json.dumps({'status':summary['status'],'captured_files':len(captured),'profile':profile['source_sha256'],'source33_executed':False}))
