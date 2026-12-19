from pathlib import Path
import base64,gzip,hashlib,json,lzma,os,stat,zlib
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
ident=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns)
root=Path('/tmp/HeptaTorch-saved3840-public84-complete-records-H-v1');out=Path('/tmp/HeptaTorch-saved3840-public84-records-xz-H-v1');assert not out.exists();os.umask(0o022)
p=root/'complete-records.json.gz';s=p.lstat();z=p.read_bytes();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and ident(s)==ident(p.lstat())
assert pin(z)=={"bytes":14712332,"sha256":"c2c1ea0bd082021e54a286a76652dc602bfed8ab93eae3d751ac32ad9d0a7c6b"}
d=zlib.decompressobj(31);raw=d.decompress(z,85659416);assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)=={"bytes":85659415,"sha256":"fe336a9159cd09962536b932c9cc40e970e3fbe9b9378f1787ed137b4878e8aa"}
report=(root/'report.json').read_bytes();a=json.loads(report);v=json.loads(raw)
assert a['gzip']==pin(z) and a['uncompressed']==pin(raw) and a['files']==len(v['files'])==830
assert [{k:x for k,x in r.items() if k!='base64'} for r in v['files']]==a['files_manifest']
for r in v['files']:
 b=base64.b64decode(r['base64'],validate=True);assert pin(b)=={k:r[k]for k in ('bytes','sha256')}
assert set(a['outcomes'])=={'ad84'} and all(r['path']=='expected-outers.json' or r['path'].startswith('ad84/')for r in v['files'])
x=lzma.compress(raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9)
assert lzma.decompress(x)==raw and p.read_bytes()==z and (root/'report.json').read_bytes()==report
out.mkdir()
for name,b in [('complete-records.json.xz',x),('original-pack-report.json',report)]:
 with(out/name).open('xb')as f:f.write(b)
 (out/name).chmod(0o644);assert(out/name).read_bytes()==b
r=dict(status='PASS_LOSSLESS_COMPLETE_ORIGINAL84_TRANSPORT',files=830,selected_matrices=['ad84'],original_gzip=pin(z),uncompressed=pin(raw),xz=pin(x),original_pack_report=pin(report),whole_original_gzip_CRC_SHA_EOF=True,every_original_member_SHA_checked=True,full_original_report_bytes_preserved=True,compression_only=True,native_executed=False,Torch_executed=False,original_descriptive_scope_string='The original archive_scope string says both references; its explicit --only ad84 selection and all830 members contain the one complete AD84 reference. Original bytes are preserved without editing.')
(out/'report.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r,sort_keys=True),flush=True)
