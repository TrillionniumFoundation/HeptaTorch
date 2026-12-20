from pathlib import Path
import argparse,base64,hashlib,json,lzma,tarfile,time,traceback
ROOT=Path(__file__).resolve().parent;p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--restore',action='store_true');a=p.parse_args();R=a.output;R.mkdir(parents=True,exist_ok=False);T=ROOT/'transport-v1';start=time.monotonic();report=dict(status='FAIL_LOCAL_COMPLETE_HALF_CUSTODY_READBACK',native_executed=False,source_producer_reexecuted=False,source33_qualified=False,whole35_qualified=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
try:
 manifest=json.loads((T/'manifest.json').read_text());archive=R/'transport-container.tar.xz';h=hashlib.sha256();n=0
 with archive.open('wb')as f:
  for row in manifest['parts']:
   b=(T/row['path']).read_bytes();assert pin(b)==row['encoded'];raw=base64.b64decode(b,validate=True);assert pin(raw)==row['decoded'];f.write(raw);h.update(raw);n+=len(raw)
 assert (n,h.hexdigest())==(manifest['transport_container']['bytes'],manifest['transport_container']['sha256'])
 raw_hash=hashlib.sha256();raw_size=0;original_hash=hashlib.sha256();original_size=0;decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);compressor=lzma.LZMACompressor(format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=0)
 with archive.open('rb')as f,(R/'regenerated-exact-original-container.tar.xz').open('wb')as out:
  for b in iter(lambda:f.read(65536),b''):
   assert not decoder.eof;raw=decoder.decompress(b);assert not decoder.unused_data;raw_hash.update(raw);raw_size+=len(raw);c=compressor.compress(raw);out.write(c);original_hash.update(c);original_size+=len(c)
  assert decoder.eof and decoder.check==lzma.CHECK_CRC64;c=compressor.flush();out.write(c);original_hash.update(c);original_size+=len(c)
 assert dict(bytes=raw_size,sha256=raw_hash.hexdigest())==manifest['raw_tar'];assert (original_size,original_hash.hexdigest())==(manifest['original_container']['bytes'],manifest['original_container']['sha256'])
 index=None;expected={};seen=set();special={};suffixes=('/half-only-v1/inputs.json','/half-only-v1/proof.json','/half-only-v1/report.json','/half-canonical800-source-proof/source-closure.json')
 with tarfile.open(archive,'r|xz')as t:
  for m in t:
   assert m.isfile();b=t.extractfile(m).read()
   if m.name=='index.json':
    assert index is None;assert pin(b)==dict(bytes=1819219,sha256='1bef3e87be0b6faabeea1176a30b6d9cf6364db052c6d43912df9a493f04df04');index=json.loads(b);(R/'complete-original-input-index.json').write_bytes(b)
    for row in index['members']:expected.setdefault(row['sha256'],[]).append(row)
   else:
    digest=m.name.removeprefix('objects/');assert digest in expected and digest not in seen
    for row in expected[digest]:
     assert pin(b)=={k:row[k]for k in('bytes','sha256')}
     if a.restore:
      name=Path(row['path']);assert name.is_absolute()and '..'not in name.parts;dest=R/'restored-original-paths'/str(name).lstrip('/');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);dest.chmod(row['mode'])
     if row['path'].endswith(suffixes):special[row['path']]=b
    seen.add(digest)
 assert seen==set(expected)and len(seen)==1944 and len(index['members'])==3259 and sum(x['bytes']for x in index['members'])==585626649
 rows={x['path']:x for x in index['members']};assert len(rows)==3259
 root='/var/tmp/HeptaTorch-compatibility776-original35-ng-adapters-v1/ng-source33-candidate-v4';registry=json.loads(special[root+'/half-only-v1/inputs.json']);assert len(registry)==3251 and sum(x['bytes']for x in registry.values())==583933727
 for name,row in registry.items():assert rows[name]['original_registry_member']and all(rows[name][k]==row[k]for k in('bytes','sha256'))
 closure_path=root+'/candidate/tools/current_runtime/successor_admission/ng_original35_source_v1/half-canonical800-source-proof/source-closure.json';closure=json.loads(special[closure_path]);assert len(closure['files'])==1439
 for name,row in closure['files'].items():
  key=str(Path(closure_path).parent/name);assert key in registry and all(registry[key][k]==row[k]for k in('bytes','sha256'))
 assert pin(special[root+'/half-only-v1/proof.json'])==dict(bytes=149671,sha256='34a216833d393b5eb2829da0a469d7c5c00730b6da3883ebba0813e17ae6f52d');assert pin(special[root+'/half-only-v1/report.json'])==dict(bytes=378,sha256='43180bfef9b1942f3e0f1143ca1548c0ba2107c1b636d5058756dcc378f753f3')
 for name,b in special.items():
  p=R/'selected-originals'/Path(name).name
  if p.exists():p=R/'selected-originals'/('source-closure-'+Path(name).name)
  p.parent.mkdir(exist_ok=True);p.write_bytes(b)
 control=json.loads((ROOT/'control-index.json').read_text());ch=hashlib.sha256();cn=0;ca=R/'complete-control-originals.tar.xz'
 with ca.open('wb')as f:
  for row in control['parts']:
   b=(ROOT/row['path']).read_bytes();assert pin(b)==row['encoded'];decoded=base64.b64decode(b,validate=True);assert pin(decoded)==row['decoded'];f.write(decoded);ch.update(decoded);cn+=len(decoded)
 assert dict(bytes=cn,sha256=ch.hexdigest())==control['archive'];ce={x['path']:x for x in control['members']};cs=set()
 with tarfile.open(ca,'r|xz')as t:
  for m in t:
   assert m.isfile()and m.name in ce and m.name not in cs;b=t.extractfile(m).read();row=ce[m.name];assert pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode'];name=Path(m.name);assert not name.is_absolute()and '..'not in name.parts;dest=R/'restored-controls'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);dest.chmod(m.mode);cs.add(m.name)
 assert cs==set(ce)and len(cs)==28
 report['control_original_members']=len(cs);report['all_original_input_paths_restored']=bool(a.restore)
 report.update(status='PASS_LOCAL_ALL_HALF_INPUT_ORIGINALS_AND_EXACT_CONTAINER',members=3259,logical_bytes=585626649,unique_objects=1944,original_registry_members=3251,historical_closure_members=1439,all_original_input_contents_verified=True,all_logical_member_modes_and_physical_versions_preserved_in_index=True,original_container_regenerated_byte_exact=True,original_container=manifest['original_container'],transport_container=manifest['transport_container'],xz_crc64_single_eof=True)
except BaseException:report['error']=traceback.format_exc()
report['elapsed_seconds']=time.monotonic()-start;(R/'local-verification-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report),flush=True);raise SystemExit(report['status'].startswith('FAIL'))
