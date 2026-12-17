from pathlib import Path,PurePosixPath
import hashlib,json,stat,zipfile,gzip
root=Path('/dev/shm/root-heptatorch-recovery-c10d-v4')
p=root/'legacy-archive/HeptaTorch_LegacyLinkerImage16_Generator131Variants_CompleteOriginals_v1.zip'
before=p.stat();assert p.stat().st_size==49210607
assert hashlib.sha256(p.read_bytes()).hexdigest()=='d6663868abf1834de66dbf7910b06640576414f3963151a92faa85f89de5330b'
out=root/'fixed-reversed-request-v1';out.mkdir(exist_ok=False)
with zipfile.ZipFile(p) as z:
 rows=json.loads(z.read('MANIFEST.json'))['files'];assert len(rows)==1035
 assert len(z.infolist())==len(set(z.namelist()))==1036 and set(z.namelist())==set(rows)|{'MANIFEST.json'}
 total=0
 for name,row in rows.items():
  n=PurePosixPath(name);assert not n.is_absolute() and '..' not in n.parts and str(n)==name and '\\' not in name
  info=z.getinfo(name);assert stat.S_ISREG(info.external_attr>>16)
  b=z.read(name);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
  assert stat.S_IMODE(info.external_attr>>16)==row['mode'];total+=len(b)
 prefix='actual-variants/processes/12-original-reordered-service-link/'
 request=z.read(prefix+'input.bin');assert len(request)==13600076 and hashlib.sha256(request).hexdigest()=='ecf7e1237dae2fa127c9d32a18b2188f496637f4dac1511be256108fa8b5a100'
 (out/'input.bin').write_bytes(request);(out/'input.bin').chmod(0o400)
 packed=gzip.compress(request,compresslevel=9,mtime=0);assert gzip.decompress(packed)==request
 (out/'input.bin.gz').write_bytes(packed)
 for name in ['request.json','terminal.json','birth.proc-stat.bin']:
  (out/('original-variant-'+name)).write_bytes(z.read(prefix+name))
 assert hashlib.sha256(z.read(prefix+'stdout.bin')).hexdigest()=='b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893'
 assert hashlib.sha256(z.read(prefix+'actual-exe.bin')).hexdigest()=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
 result=dict(schema='heptatorch.linker-lookup-hoist.fixed-reversed54-input.v1',status='PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_IDENTICAL_INPUT',source_library_file_id='libfile_fde3_f-33365239d0188191884f6bf5d64fdafc_8da960a3c0b48191a74898256d846263',source_archive=dict(bytes=49210607,sha256='d6663868abf1834de66dbf7910b06640576414f3963151a92faa85f89de5330b'),original_member=prefix+'input.bin',complete_original_files=1035,complete_zip_members=1036,complete_original_bytes=total,every_original_SHA_mode_CRC_EOF=True,input=dict(bytes=len(request),sha256=hashlib.sha256(request).hexdigest()),gzip=dict(bytes=len(packed),sha256=hashlib.sha256(packed).hexdigest()),original_completed_output=dict(bytes=10674176,sha256='b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893'),same_input_as_entry96_attempt1_process70=True,no_historical_process_restarted=True,native_executed=False)
after=p.stat();assert all(getattr(before,k)==getattr(after,k) for k in ['st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'])
(out/'source-admission.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,sort_keys=True))
