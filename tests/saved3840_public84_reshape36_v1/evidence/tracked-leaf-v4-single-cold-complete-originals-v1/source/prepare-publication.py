"""Prepare the complete finite original84/36 evidence and independent recovery publication."""
from pathlib import Path
import hashlib,json,stat
Q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-public84-reshape36-tracked-leaf-v4')
P=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4-portable-v1')
O=Q/'complete-publication-v1'
PREFIX='tests/saved3840_public84_reshape36_v1/evidence/tracked-leaf-v4-single-cold-complete-originals-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 O.mkdir(exist_ok=False);rows=[]
 def add(p,name):
  b=p.read_bytes();b.decode('utf-8');s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1;path=PREFIX+'/'+name;assert path not in{r['path']for r in rows}
  rows.append(dict(path=path,source=str(p),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 def tree(root,name):
  assert root.is_dir()
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file()and p.suffix!='.gz':add(p,name+'/'+p.relative_to(root).as_posix())
 for p,n in [('complete-functional-archive-v1','archive'),('independent-functional-products-archive-v1','independent-products'),('functional-archive-control-v1','archive-control'),('independent-products-archive-control-v1','independent-products-control'),('independent-products-archive-sdk-v1','independent-products-sdk'),('functional-independent-recovery-report-v2','independent-recovery-reports')]:tree(Q/p,n)
 for n in('archive-functional-single-cold-v1.py','archive-independent-functional-v1.py','recover-functional-single-cold-v1.py','recover-functional-single-cold-v2.py','recover-functional-single-cold-v2-inverse.json','prepare-functional-single-cold-v1.py','prepare-functional-single-cold-v2.py','single-cold-witness-draft-v1.py','functional-controller-draft-v1.py'):add(Q/n,'source/'+n)
 add(P/'supervise-phase.py','source/supervise-phase.py');add(P/'original-supervisor-v2/basis-process.py','source/basis-process.py');add(Path(__file__),'source/prepare-publication.py')
 report=json.loads((Q/'functional-independent-recovery-report-v2/report.json').read_bytes());assert report['status']=='PASS_COMPLETE_ORIGINAL84_RESHAPE36_RECOVERY_AND_PURE_REPLAY'and report['scope']=='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED'
 dependency=dict(repository='TrillionniumFoundation/HeptaTorch',unreferenced_commit='6663bc1c30046640aedfcecfd5621735025c8f32',repository_prefix='tools/current_runtime/scan3924_portable_entry_v1/evidence/entry86359-complete-extant-failure-v1',publication_manifest=dict(bytes=443172,sha256='c5c119a969f37b389aaf8f3f74d7b644427801e17e8e2def1dbe714f6f6ca2d7',git_blob='d9d44840b47b2c779a6861aa5958cfe4813d7df1'),originals=1138,shared_witness_inputs=792,original_entry_outcome='FAIL',original_outer_exit_code=-9,original_outer_timeout_seconds=1200,original_entry_qualification_transferred=False)
 save(O/'shared-input-dependency.json',enc(dependency));add(O/'shared-input-dependency.json','shared-input-dependency.json')
 readme='''# Complete original84 / reshape36 evidence on the tracked-leaf single cold image

The actual original populations passed on the first cold c0d354 image from failed public-entry attempt 86359. AD84 passed all 84 cases, 504 snapshots and 7,056 fields, with 3,198 original raw frames and all 18 negative controls. Reshape36 passed all 36 cases, 179 snapshots and 2,240 fields, with 942 raw frames and all 21 negative controls. The 36 cases retain their original 24 successful operations and 12 exact refusals. No cases, reference observations or original comparison functions were replaced.

These are finite single-cold functional results. The parent entry failed under an extra external total 1200-second supervisor. The original paired-admission main was not executed by the explicitly named functional wrapper. Paired, public-entry, original35 and production qualification remain false; these results do not transfer to another physical build or to the later public c0 or 61ee images.

`archive/` transports all 1,345 original files, including raw frames, per-case observations, all five actual process phases and control streams, complete fixed references, 141 unchanged original consumer inputs, the closed 150-file wrapper package, original source gate results and the earlier failed wrapper attempt. Its 69,310,871 logical bytes are preserved by 792 unique blobs and 164 base64 parts. Every original witness input is joined to the complete 1,138-file archive named in `shared-input-dependency.json`; this dependency carries the whole source, toolchain, first cold products and failed parent terminal.

The independent reader restores all 1,345 files and modes, rechecks all 1,138 shared files and all 792 witness joins, then executes the unchanged original reference readers, raw replay engines, exact comparison functions and all 39 negative controls. It reproduced all 4,140 original request/response frames with zero differences. Native processes, Torch imports and network access are forbidden. Its complete terminal, streams and detailed reports are retained.

`independent-products/` additionally transports every independent pure-reader product and both recovery attempts: 172 files / 56,573,715 logical bytes, 164 unique blobs and 59 parts. The first recovery stopped on a manifest field-name error before numerical replay; its complete stderr, terminal, source and restored-input coverage are preserved. The successor changes only that reader's field name from `identity` to the archive's actual `physical` field, with a whole-source inverse. Original observer and comparator code is unchanged.

To reproduce the independent check, first run the shared failed-entry archive's `source/recover.py` into fresh destinations. Then run:

```sh
python3 -I -S -B source/recover-functional-single-cold-v2.py --archive-root archive --shared-originals /path/to/shared-recovery/originals --shared-report-root /path/to/shared-recovery-report --output /path/to/new-functional-recovery --report-root /path/to/new-functional-report
```

The new output and report destinations must be absent. The complete transport and source manifest pins are checked by the reader. A successful restoration verifies historical finite observations; it grants no fresh physical runtime or paired-build qualification.
'''
 save(O/'README.md',readme.encode());add(O/'README.md','README.md')
 manifest=dict(schema='tracked-leaf-v4.original84-reshape36.complete-publication.v1',scope=report['scope'],native_image=dict(bytes=13639680,sha256='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf'),complete_original_archive_files=1345,complete_original_archive_bytes=69310871,original_parts=164,independent_products_files=172,independent_products_bytes=56573715,independent_product_parts=59,results=report['results'],shared_input_dependency=dependency,files=[{k:r[k]for k in('path','mode','bytes','sha256','git_blob')}for r in rows],published_file_count_with_manifest=len(rows)+1,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False,production_qualification_granted=False)
 save(O/'publication-manifest.json',enc(manifest));add(O/'publication-manifest.json','publication-manifest.json');save(O/'prepared-rows.json',enc(rows));print(json.dumps(dict(status='PASS_COMPLETE_PACKET_PREPARED',files=len(rows),bytes=sum(r['bytes']for r in rows),manifest=rows[-1]),sort_keys=True))
if __name__=='__main__':main()
