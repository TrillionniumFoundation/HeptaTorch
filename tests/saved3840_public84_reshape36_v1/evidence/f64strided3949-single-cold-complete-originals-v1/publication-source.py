"""Prepare complete C original84/36 source, custody and pure-replay publication."""
from pathlib import Path
import base64,hashlib,json,os,stat
J=Path(__file__).resolve().parent
G=Path('/run/heptatorch-f64-strided-ad84-reshape36-v1')
R=Path('/run/heptatorch-f64-strided-independent-v1')
I=Path('/run/heptatorch-f64-strided-independent-products-archive-v1')
O=Path('/run/heptatorch-f64-strided-original84-36-publication-v1')
N='tests/saved3840_public84_reshape36_v1/evidence/f64strided3949-single-cold-complete-originals-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def whole(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();t=p.lstat();assert(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns);return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644);assert whole(p)==b
def main():
 os.umask(0o022);O.mkdir(exist_ok=False);T=O/'journal-transport';(T/'parts').mkdir(parents=True)
 journal=whole(J/'c84-reshape36-reserved-v1.hcj');assert pin(journal)==dict(bytes=49895220,sha256='e35fc0a867be81a20a83ffd6b4b5b821f778c889ff33532ffa1f9746a0314f4a');parts=[]
 for index,offset in enumerate(range(0,len(journal),49152)):
  raw=journal[offset:offset+49152];name='parts/part-%06d.json'%index;stored=enc(dict(schema='f64strided3949.original84-36.journal-part.v1',index=index,offset=offset,raw=pin(raw),data_base64=base64.b64encode(raw).decode()));put(T/name,stored);parts.append(dict(path=name,offset=offset,raw=pin(raw),stored=pin(stored)))
 index=dict(schema='f64strided3949.original84-36.complete-journal-transport.v1',journal=pin(journal),chunk_bytes=49152,parts_count=len(parts),parts=parts);put(T/'index.json',enc(index))
 rows=[];names=set()
 def add(p,n):
  b=whole(p);b.decode('utf-8');n=N+'/'+n;assert n not in names;names.add(n);rows.append(dict(path=n,source=str(p),mode='100644',**pin(b),git_blob=git(b)))
 def tree(root,label,exclude=()):
  for p in sorted(root.rglob('*')):
   if p.is_file()and p.relative_to(root).as_posix()not in exclude:add(p,label+'/'+p.relative_to(root).as_posix())
 tree(G/'package','package');tree(G/'source-inputs','actual/source-inputs')
 for label in('preparation','source','native84','compare84','native36','compare36'):tree(G/(label+'-control'),'actual/'+label+'-control')
 tree(G/'collection-v1','actual/collection-v1')
 for name in('collect.py','phase-runner.py','supervisor.py','preparation.json','preflight-source-check.json','preflight-current-witness.json','custody-ready.json','actual-phase-receipts.json','phases-through-current.json','source-actual-v1/report.json','input-custody/manifest.json','input-custody/report.json'):
  add(G/name,'actual/'+name)
 for short in('84','36'):
  for name in('report.json','single-cold-before.json','single-cold-after.json'):add(G/('native'+short+'-v1')/name,'actual/native'+short+'-v1/'+name)
  for name in('report.json','original-strict-result.json'):add(G/('compare'+short+'-v1')/name,'actual/compare'+short+'-v1/'+name)
 tree(J/'c84-independent-source-v1','independent/source');tree(R/'reports','independent/reports',('restored-ledger.json',));tree(R/'control','independent/control');tree(R/'sdk','independent/sdk');tree(I,'independent/complete-products')
 tree(J/'c84-publication-source-v1','transport-reader');tree(J/'c84-recovered-inputs-retirement-v1','duplicate-retirement')
 add(J/'retire-C-recovered-inputs-v1.py','duplicate-retirement/source.py');add(Path(__file__),'publication-source.py');tree(T,'journal-transport')
 final=json.loads(whole(R/'reports/report.json'));actual=json.loads(whole(G/'actual-phase-receipts.json'));binding=json.loads(whole(G/'package/binding.json'));proof=json.loads(whole(I/'report.json'))
 assert actual['status']=='PASS_C_SINGLE_COLD_ORIGINAL84_AND_RESHAPE36'and final['status']=='PASS_COMPLETE_C_ORIGINAL84_RESHAPE36_RECOVERY_AND_PURE_REPLAY'and proof['status']=='PASS_COMPLETE_C_INDEPENDENT_PRODUCTS_ARCHIVE'
 doc='''# Original84 and reshape36 on the F64 strided AD single cold

This packet records actual execution of the unchanged original 84 AD cases
and original 36 reshape cases on the C single-cold image:
`ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626`.
The actual image has 13,770,752 bytes and comes from the completed 31-unit,
32-tool cold build. The source contains 3949 full functions, 3745 projected
functions and 32,334 external calls. All 14 original limits remain unchanged.

All 84 AD cases passed: 3,198 frames, 504 snapshots, 7,056 compared fields,
zero differences and 18 negative controls. All 36 reshape cases passed:
942 frames, 179 snapshots, 2,240 fields, zero differences and 21 controls.
The 12 original exact reshape refusals remain part of the 36-case population.
The frozen Torch archives are reused byte-for-byte; Torch was not rerun.

The 297-file source closure keeps the original 150-file wrapper basis and all
141 original consumer files. The explicit whole-source inverses change only the
new current-source provenance hook and current image location. The numerical
reader functions, cases, references, comparators and controls remain unchanged.
The original 78/38 source gates also ran in full. All six original phases keep
their 1200-second limits; there is no additional total 1200 deadline.

Before observation, the collector reserved persistent storage and fsynced all
555 complete input records. Each original case's seven raw files was then durably
committed. The sealed 49,895,220-byte journal contains 1,342 complete DATA files
and 1,466 records, including all observations, frames, terminals, source and input
custody. The input capsule contains 304 unique blobs and 162,089,319 logical bytes.

Independent recovery actually passed in 23.038669037003274 seconds. It restored
every complete journal payload and input with its original mode, reconstructed
the whole 31-object link, checked all 32 completed tool records and reran the
unchanged original frame replay and strict comparisons. All 120 cases and 39
controls passed again. Native/process, Torch and network audit counts are zero.
New restoration identities are recorded separately; historical identities do
not become current physical admission. The complete 172-file independent proof
archive includes all pure products, source, reports, control streams and its full
new-identity ledger. Only redundant recovered inputs were retired afterward,
after a second whole-byte/mode/identity check against the persistent journal.

## Reproduce the independent recovery

From this packet directory, choose fresh absolute output locations:

```sh
python3 -I -S -B transport-reader/restore-journal.py \\
  --index journal-transport/index.json --output /absolute/fresh/actual.hcj
python3 -I -S -B independent/source/recover.py \\
  --journal /absolute/fresh/actual.hcj \\
  --output /absolute/fresh/restored --reports /absolute/fresh/reports
```

The original full outputs are recovered into `restored/files`. The input
capsule restores all inputs independently of the original absolute paths.
`independent/complete-products/transport-index.json` covers every raw base64
part of the original independent proof archive. Its tar contains the complete
manifest and content-addressed blobs; original logical modes are in the manifest.

Scope is strictly `SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED`.
This evidence does not transfer qualification to the later public D product or
any other physical image, even when executable bytes match. It does not grant
paired/public, original35, production, or full-PyTorch-rewrite qualification.
The 3844 default remains unchanged and all 17 project gates remain HOLD.
'''
 put(O/'README.md',doc.encode());add(O/'README.md','README.md')
 manifest=dict(schema='f64strided3949.original84-36.complete-publication.v1',status='PASS_ORIGINAL84_RESHAPE36_COMPLETE_CUSTODY_AND_INDEPENDENT_REPLAY',namespace=N,scope=actual['scope'],image=binding['image'],source=binding['source'],projected=binding['projected'],source_report=binding['source_report'],first_build=binding['first_build'],cases=120,populations=dict(ad84=84,reshape36=36),frames=4140,snapshots=683,fields=9296,differences=0,negative_controls=39,actual_units=31,actual_tools=32,original_source_gate_files=78,original_parent_source_gate_files=38,closed_source_files=297,original_consumer_files=141,original14_limits_unchanged=True,original_phase_timeout_seconds=1200,additional_outer_timeout_seconds=None,journal=pin(journal),journal_transport_index=pin(whole(T/'index.json')),journal_parts=len(parts),journal_files=final['data_files'],journal_records=final['records'],pre_native_input_records=555,pre_native_unique_blobs=304,pre_native_input_logical_bytes=162089319,independent_recovery=pin(whole(R/'reports/report.json')),independent_products_archive=proof['archive'],independent_products_manifest=proof['manifest'],independent_products_files=proof['files'],independent_products_parts=proof['parts'],paired_qualification_granted=False,public_entry_qualification_granted=False,old_physical_qualification_transferred=False,Torch_executed=False,original35_qualified=False,production_qualification_granted=False,full_PyTorch_rewrite_complete=False,default_runtime_changed=False,project_gates_remain_HOLD=17,files=[{k:r[k]for k in('path','mode','bytes','sha256','git_blob')}for r in rows])
 put(O/'publication-manifest.json',enc(manifest));add(O/'publication-manifest.json','publication-manifest.json');put(O/'prepared-rows.json',enc(rows));receipt=dict(root=str(O),namespace=N,rows=len(rows),logical_bytes=sum(r['bytes']for r in rows),prepared_rows=pin(enc(rows)),manifest=pin(enc(manifest)),manifest_blob=git(enc(manifest)),journal=pin(journal));put(J/'c84-publication-prepared-v1.json',enc(receipt));print(json.dumps(receipt,sort_keys=True))
if __name__=='__main__':main()
