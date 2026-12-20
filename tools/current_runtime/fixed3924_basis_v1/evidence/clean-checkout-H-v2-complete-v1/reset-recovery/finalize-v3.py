from pathlib import Path
import hashlib,json,stat
R=Path('/run/heptatorch-fixed3924-postreset-v1');B=R/'publication'
NS='tools/current_runtime/fixed3924_basis_v1/evidence/clean-checkout-H-v2-complete-v1'
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
old=json.loads((R/'old-prepared-rows.json').read_bytes());rows={}
for r in old:
 name=r['path'][len(NS)+1:]
 if name in ('README.md','publication-manifest.json')or name.startswith('portable-proof/'):continue
 rows[name]=dict(path=name,**{k:r[k]for k in('bytes','sha256','mode','git_blob')})
copy=B/'reset-recovery/finalize-v3.py';copy.write_bytes(Path(__file__).read_bytes());copy.chmod(0o644)
for p in sorted(B.rglob('*')):
 if not p.is_file():continue
 name=p.relative_to(B).as_posix();assert name!='publication-manifest.json'
 before=p.lstat();b=p.read_bytes();after=p.lstat();identity=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns);assert identity(before)==identity(after) and stat.S_IMODE(before.st_mode)==0o644 and not p.is_symlink()
 row=dict(path=name,**pin(b),mode='100644',git_blob=blob(b))
 if name in rows:assert row==rows[name],name
 rows[name]=row
ordered=[rows[k]for k in sorted(rows)]
manifest=dict(schema='heptatorch.fixed3924.complete-H-publication.v2',files=ordered,
 listed_files=len(ordered),logical_bytes=sum(r['bytes']for r in ordered),
 source_commit='fdd6b11a809a2d3ce9505c4045cc6d9f3537f8ae',
 actual=dict(cases=363,tool_processes=64,units_per_build=31,paired_products=34,restored_basis_files=69,staged_public_inputs=182),
 complete_originals=dict(files=3544,logical_bytes=390521208,unique_blobs=2244),
 original_archive_xz=dict(bytes=5467400,sha256='2480aa96f750de56d76589a505cb19af7439ad8c502fccf894fa2184f6189d3b'),
 independent_metadata_archive=dict(bytes=239516,sha256='2b75ef5d9a72b849ac6d7297e4d56ed41d77c2a50a7ef41ca76cddd9edc6e67c'),
 independent_metadata_files=8,
 new_H_portable_recovery=dict(status='PASS_NEW_PORTABLE_RESTORATION_AND_COMPLETE_SEALED_PROOF',job_id='1a2927af845-774e-bc6e',
  original_files=3544,proof_files=8,proof_logical_bytes=2070274,ledger_bytes=2041502,
  archive=dict(bytes=195308,sha256='20efd3820dbf3dde74e8d64e972acf8666f2bdea5c435dd60716ee8797372eb7'),
  unchanged_decoder=dict(bytes=9175,sha256='dd0dcc78c037ecaef0d4b81e242bc832f16e987c7e37ca9546e309a7c43a3a4a'),
  native_or_Torch_or_network_executed=False,complete_client_and_decoder_streams_retained=True,
  independent_primary_reader_all_3544_identity_joins_passed=True),
 original_metadata_v2_client_launch_ack_retained=False,
 metadata_v2_exact_request_terminal_full_streams_source_products_retained=True,
 old_Primary_native_attempt_raw_custody='INCOMPLETE_AFTER_RESET',
 old_Primary_portable_ledger_raw_custody='INCOMPLETE_AFTER_RESET',
 old_missing_primary_proof_archive=dict(bytes=188976,sha256='dd95dbfbb4218622cc94512a226afb6469e80908f0a9bb35ae9ce157b54378f5'),
 old_primary_prepared_manifest_and_missing_member_list_retained=True,
 complete_native_and_reference_inputs_in_originals_or_pinned_upstream_Git=True,
 restored_physical_qualification_transferred=False,default_runtime_promoted=False,
 full_pytorch_rewrite_complete=False,project_gates_17='HOLD')
raw=enc(manifest);out=B/'publication-manifest.json';out.write_bytes(raw);out.chmod(0o644)
ordered.append(dict(path='publication-manifest.json',**pin(raw),mode='100644',git_blob=blob(raw)))
prepared=[dict(r,path=NS+'/'+r['path'],source=str(B/r['path']))for r in ordered]
(R/'prepared-v2-rows.json').write_bytes(enc(prepared))
print(json.dumps(dict(namespace=NS,files=len(prepared),bytes=sum(r['bytes']for r in prepared),manifest=dict(**pin(raw),git_blob=blob(raw)),rows=str(R/'prepared-v2-rows.json')),sort_keys=True))
