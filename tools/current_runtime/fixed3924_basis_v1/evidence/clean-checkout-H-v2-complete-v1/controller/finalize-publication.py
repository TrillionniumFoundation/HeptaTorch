from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,tarfile
B=Path('/run/heptatorch-fixed3924-H-v2-publication')
V=Path('/run/heptatorch-fixed3924-H-v2-portable-restoration')
C=Path('/run/heptatorch-fixed3924-H-v2-control')
NS='tools/current_runtime/fixed3924_basis_v1/evidence/clean-checkout-H-v2-complete-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_bytes(b);p.chmod(0o644);assert p.read_bytes()==b
report=json.loads((V/'report.json').read_text());assert report['status']=='PASS_COMPLETE_PORTABLE_ORIGINAL_AND_INDEPENDENT_RESTORATION'and report['original_files']==3544 and not report['native_or_Torch_or_network_executed']
for p in sorted(C.rglob('*')):
 if not p.is_file():continue
 dst=B/'controller'/p.relative_to(C)
 if dst.exists():assert dst.read_bytes()==p.read_bytes()
 else:save(dst,p.read_bytes())
files=[('report.json',V/'report.json'),('restoration-ledger.json',V/'restoration-ledger.json'),('restore-packet.py',B/'restore-packet.py'),('control.json',C/'portable-restoration-control.json')]
rows=[];contents={}
for name,p in files:
 b=p.read_bytes();rows.append(dict(path=name,**pin(b),mode=stat.S_IMODE(p.stat().st_mode)));contents[name]=b
mraw=enc(dict(schema='heptatorch.fixed3924.portable-restoration-products.v1',files=rows,logical_files=len(rows),logical_bytes=sum(r['bytes']for r in rows),all_3544_restored_payloads_are_identical_to_complete_originals_transport=True,restored_payload_complete_hashes_modes_and_new_identities_in_ledger=True,native_or_Torch_executed=False))
archive=C/'portable-restoration-products.tar.xz'
with lzma.open(archive,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as out:
 with tarfile.open(mode='w|',fileobj=out,format=tarfile.USTAR_FORMAT)as tar:
  for name,b,mode in [('manifest.json',mraw,0o644)]+[(r['path'],contents[r['path']],r['mode'])for r in rows]:
   info=tarfile.TarInfo(name);info.size=len(b);info.mode=mode;info.mtime=0;tar.addfile(info,io.BytesIO(b))
with tarfile.open(archive,'r:xz')as tf:
 members=tf.getmembers();assert len(members)==5 and {m.name for m in members}=={'manifest.json'}|set(contents)
 for m in members:
  assert m.isfile();b=tf.extractfile(m).read();assert b==(mraw if m.name=='manifest.json'else contents[m.name]);assert m.mode==(0o644 if m.name=='manifest.json'else next(r['mode']for r in rows if r['path']==m.name))
raw=archive.read_bytes();parts=[]
for i,offset in enumerate(range(0,len(raw),49152)):
 b=raw[offset:offset+49152];payload=enc(dict(schema='heptatorch.fixed3924.complete-H-part.v1',kind='portable-proof',index=i,offset=offset,raw=pin(b),data_base64=base64.b64encode(b).decode()));name='parts/part-%04d.json'%i
 save(B/'portable-proof'/name,payload);parts.append(dict(path=name,encoded=pin(payload)))
save(B/'portable-proof/transport-index.json',enc(dict(schema='heptatorch.fixed3924.complete-H-transport.v1',kind='portable-proof',archive=pin(raw),chunk_bytes=49152,parts=parts)))
save(B/'portable-proof/report.json',(V/'report.json').read_bytes())
save(B/'portable-proof/archive-manifest.json',mraw)
save(B/'portable-proof/archive-readback.json',enc(dict(status='PASS_COMPLETE_PORTABLE_PRODUCT_ARCHIVE_READBACK',archive=pin(raw),manifest=pin(mraw),all_five_members_read_back=True,logical_files=4,logical_bytes=sum(r['bytes']for r in rows),payload_files_represented_by_complete_originals_transport=3544)))
rows=[]
for p in sorted(B.rglob('*')):
 if not p.is_file():continue
 b=p.read_bytes();assert stat.S_IMODE(p.stat().st_mode)==0o644
 rows.append(dict(path=p.relative_to(B).as_posix(),**pin(b),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
manifest=dict(schema='heptatorch.fixed3924.complete-H-publication.v1',files=rows,listed_files=len(rows),logical_bytes=sum(r['bytes']for r in rows),source_commit='fdd6b11a809a2d3ce9505c4045cc6d9f3537f8ae',actual=dict(cases=363,tool_processes=64,units_per_build=31,paired_products=34,restored_basis_files=69,staged_public_inputs=182),complete_originals=dict(files=3544,logical_bytes=390521208,unique_blobs=2244),independent_metadata_files=8,portable_restore_actual_pass=True,complete_native_and_reference_inputs_in_originals_or_pinned_upstream_Git=True,original_metadata_v2_client_launch_ack_retained=False,metadata_v2_exact_request_terminal_full_streams_source_products_retained=True,old_Primary_raw_custody_incomplete_preserved=True,default_runtime_promoted=False,full_pytorch_rewrite_complete=False,project_gates_17='HOLD')
mb=enc(manifest);save(B/'publication-manifest.json',mb)
prepared=[]
for row in rows+[dict(path='publication-manifest.json',**pin(mb),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(mb)).encode()+b'\0'+mb).hexdigest())]:
 prepared.append(dict(row,path=NS+'/'+row['path'],source=str(B/row['path'])))
state=C/'publication-state';state.mkdir();save(state/'prepared-rows.json',enc(prepared))
print(json.dumps(dict(namespace=NS,files=len(prepared),bytes=sum(r['bytes']for r in prepared),manifest=dict(**pin(mb),git_blob=prepared[-1]['git_blob']),portable_proof_archive=pin(raw),rows_path=str(state/'prepared-rows.json'))))

