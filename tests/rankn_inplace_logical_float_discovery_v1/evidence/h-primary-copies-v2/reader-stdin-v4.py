from pathlib import Path, PurePosixPath
import collections, gzip, hashlib, io, json, os, stat, tarfile, time
ROOT=Path("/tmp/HeptaTorch-inplace-float-reference-originals-v2")
EXPECTED=json.loads("[{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v1/producer.py\",\"bytes\":14401,\"sha256\":\"7f09d0630b586e907c10254ea265cdf75d2e305cdaf64a6265c58741449eda8d\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v1/resource-derivation.json\",\"bytes\":7882,\"sha256\":\"341c38d4ebfb5ebb50a022550077c0d6d61f891665ec8d1cc66a24938032a00a\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v1/resource.py\",\"bytes\":3567,\"sha256\":\"b7ed7c6af4da25bf9dd27f0f413f8986d0567351ea8aec3d09e8714a8e6de3f9\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v1/source_preflight.py\",\"bytes\":5118,\"sha256\":\"398484e743410950120c8853b2658d1b704e252881ce08413fcf01196a6e3183\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v2/producer.py\",\"bytes\":14401,\"sha256\":\"7f09d0630b586e907c10254ea265cdf75d2e305cdaf64a6265c58741449eda8d\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v2/read_model.py\",\"bytes\":19758,\"sha256\":\"127245a44fdfabc0e2ea156680fbbb42bf9d55077be40ad880d58da505d18013\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v2/resource-derivation.json\",\"bytes\":7882,\"sha256\":\"341c38d4ebfb5ebb50a022550077c0d6d61f891665ec8d1cc66a24938032a00a\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v2/resource.py\",\"bytes\":3566,\"sha256\":\"ded24a79c7ddfe5418dfccb715d93deeb2ff41b355a960effd5b65238519f52a\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v2/source-preflight.json\",\"bytes\":2540,\"sha256\":\"d78bf5dccc45be5dba8472e2613d1746d43909b6f035a087caacee48c59a49e8\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v2/source-revision.json\",\"bytes\":2350,\"sha256\":\"c38ad77dc463abb48107bae49fee6e5ef8b9fb1c1331e9ab4c2c0e1045a619b8\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-v2/source_preflight.py\",\"bytes\":5118,\"sha256\":\"398484e743410950120c8853b2658d1b704e252881ce08413fcf01196a6e3183\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-preflight-failure-v1/process.json\",\"bytes\":1552,\"sha256\":\"9badf5846700d730be3c9a9332d4f1c16545e3da521f0dd59827eacc1baa3a76\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-preflight-failure-v1/process.stderr\",\"bytes\":505,\"sha256\":\"657a451fa485efd14f82f2d7c50c1c7f047b2ba280efa282fc85f2f82ead1e9d\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-discovery-source-preflight-failure-v1/process.stdout\",\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-v1/cases.json\",\"bytes\":710181,\"sha256\":\"03d190c46df882fcf50bff3ac7bc7994f1e1cc449cf71b76167f149088889b33\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-v1/maps-after.txt\",\"bytes\":47061,\"sha256\":\"87ff8da018baba010ec930f66468b57fed927485561828d5af37151eda7a1c3d\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-v1/maps-before.txt\",\"bytes\":47061,\"sha256\":\"051d5c683480c0bbe3deef219571f35894b30db901313256f85a0b08b426e9c4\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-v1/observations.jsonl.gz\",\"bytes\":1774977,\"sha256\":\"b3e234baaa6f92853d431e92f972dbbf886afd2b568ac41b89d711dde85c3518\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-v1/original-producer.py\",\"bytes\":11133,\"sha256\":\"1f47c0bcb5ca71db1a33e71e4d0d82ed2b39fd2a28bb687bda87b9eb3a3f66fd\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-v1/producer.py\",\"bytes\":14401,\"sha256\":\"7f09d0630b586e907c10254ea265cdf75d2e305cdaf64a6265c58741449eda8d\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-v1/report.json\",\"bytes\":6046,\"sha256\":\"a75d4951732c1fe5da35f54f72377b701cae41d9383b763e71073d9f783de786\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-control-v1/process/complete-process-derived.py\",\"bytes\":9918,\"sha256\":\"902188899df8ea30cf5a2448d5b0085c4e21f277b33fd7e85db07ed44a5172ce\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-control-v1/process/complete-process-inverse.json\",\"bytes\":1008,\"sha256\":\"778f15c9bb8fb415c6899a3710771e995dd778a38401a919a664e24ea70840f0\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-control-v1/process/resource-report.json\",\"bytes\":2641,\"sha256\":\"bc0690c69e9e02ffa74fb11a097ba4d5bc7662b44d1fbf32edd208a47b746380\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-control-v1/process/runner.json\",\"bytes\":1142,\"sha256\":\"76c7970d5d18f7a8c27bac2bda1feb3a15ca1e23d3dea4139b089d7d9b11e873\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-control-v1/process/runner.stderr\",\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-control-v1/process/runner.stdout\",\"bytes\":200,\"sha256\":\"9cf90309e41e334b0308710c5638c16c6af07a5bdb98fe25af2a6f6cecef2dc8\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-control-v1/process.json\",\"bytes\":1142,\"sha256\":\"76c7970d5d18f7a8c27bac2bda1feb3a15ca1e23d3dea4139b089d7d9b11e873\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-control-v1/request.json\",\"bytes\":1516,\"sha256\":\"8c290a37a382b2a0528ccf9fc710e800b9f38b4cd2a5d1db18699c5678b7877e\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-outer-v1/process.json\",\"bytes\":337,\"sha256\":\"02071010d592777db473dbdf2b5b54edc4a685e0046511e663a7baa1a6be9171\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-outer-v1/process.stderr\",\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-outer-v1/process.stdout\",\"bytes\":1304,\"sha256\":\"0648c3c892b19997ec5f254bcd52ffbb5d8c194d1ea9f52939ac5e971f385a94\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-reference-outer-v1/request.json\",\"bytes\":956,\"sha256\":\"5bccafad52c2d3d8d25a23261cd6a8a9b4c5f28543bd31ddaa45226109a65b6d\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-model-v1/report.json\",\"bytes\":68387,\"sha256\":\"ff6ec67798037dc1e179d536e80a572aee7d00630f0eedea7282682ceb4fd4cc\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-model-control-v1/process.json\",\"bytes\":325,\"sha256\":\"a42128acee35e51f33e28a1401626fc298737f6dbae4d1698573bcb9ae28a09c\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-model-control-v1/process.stderr\",\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-model-control-v1/process.stdout\",\"bytes\":395,\"sha256\":\"03662b87e593dc7ae8eb48dc90f92482c2bb5b78db179253c348738fb1a1de86\",\"mode\":420},{\"archive_path\":\"HeptaTorch-inplace-float-not-model-control-v1/request.json\",\"bytes\":528,\"sha256\":\"2bad3d6de1e0a6f649fb73f4ff0c99bdd6625b13cfee3029788b36d94a261f8f\",\"mode\":420},{\"archive_path\":\"complete-external-inputs/00-algorithms.hepta\",\"bytes\":1069,\"sha256\":\"6227ba67769bbe897f2d9ac5c0fbaede51f52c124309c1aba557979d9f95215d\",\"mode\":420},{\"archive_path\":\"complete-external-inputs/01-wrapper.hepta\",\"bytes\":1129,\"sha256\":\"e41949968cae93fbe92761f046b921a32c4bfddfad21be2f8df02a0e394444eb\",\"mode\":420},{\"archive_path\":\"complete-external-inputs/02-derive.py\",\"bytes\":4862,\"sha256\":\"56ab9aacca142dc2f061b114558a64a7aefd8004a72d46fe0e5667acd457032c\",\"mode\":420},{\"archive_path\":\"complete-external-inputs/03-kernel.hepta\",\"bytes\":11797,\"sha256\":\"209c9c29fcbf30998b89c5ab36f8ba20badeb9e932fcf77e918811953e9987d6\",\"mode\":420},{\"archive_path\":\"complete-external-inputs/04-discovery_resource.py\",\"bytes\":3484,\"sha256\":\"7c47b7eb43230451f1caeab37241bc33684f8d27e973c4525c81dd84507d92e7\",\"mode\":420},{\"archive_path\":\"complete-external-inputs/05-resource.py\",\"bytes\":7709,\"sha256\":\"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3\",\"mode\":420},{\"archive_path\":\"complete-external-inputs/06-current_runtime_process.py\",\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\",\"mode\":420},{\"archive_path\":\"complete-external-inputs/07-pack.py\",\"bytes\":6707,\"sha256\":\"025a71f6c331b0d1b3026df0e7cdf677952a274e2a918194474967a8dd12ab34\",\"mode\":420},{\"archive_path\":\"manifest.json\",\"bytes\":20979,\"sha256\":\"90fd8d4d812a1e86d195717087a1fef4ac1ae2fe5a65be5054d8534a1b525a9b\",\"mode\":384},{\"archive_path\":\"restoration-proof.json\",\"bytes\":10815,\"sha256\":\"86eaa16c2c3199cc48ae5ec4c67ee71d3c52c679a7ffeb9b4dbd4cd612156682\",\"mode\":420}]")
ARCHIVE=ROOT/"HeptaTorch_Inplace_Floating_Not_226_476_Actual_Discovery_20261216.tar.gz"
def digest(b): return hashlib.sha256(b).hexdigest()
start=time.monotonic()
raw=ARCHIVE.read_bytes()
assert len(raw)==963488 and digest(raw)=='0338718d2b334ced05829d0fc4349c3879fa523b658e41f4ff8ade91b052db49'
plain=gzip.decompress(raw)
members={}
with tarfile.open(fileobj=io.BytesIO(plain),mode='r:') as tar:
 for m in tar:
  p=PurePosixPath(m.name)
  assert m.isfile() and not m.linkname and not p.is_absolute() and '..' not in p.parts and m.name not in members
  b=tar.extractfile(m).read()
  assert len(b)==m.size
  members[m.name]=(b,m.mode)
assert len(members)==47 and 'manifest.json' in members
manifest_raw=members['manifest.json'][0]
assert digest(manifest_raw)=='90fd8d4d812a1e86d195717087a1fef4ac1ae2fe5a65be5054d8534a1b525a9b'
manifest=json.loads(manifest_raw)
assert manifest['file_count']==46 and len(manifest['files'])==46
original={x['archive_path']:x for x in manifest['files']}
assert len(original)==46 and set(members)==set(original)|{'manifest.json'}
for n,x in original.items():
 b,mode=members[n]
 assert len(b)==x['bytes'] and digest(b)==x['sha256'] and mode==x['mode'],n
expected={x['archive_path']:x for x in EXPECTED}
assert len(expected)==48 and set(expected)==set(members)|{'restoration-proof.json'}
for n,(b,mode) in members.items():
 x=expected[n]
 assert len(b)==x['bytes'] and digest(b)==x['sha256'] and mode==x['mode']
extra=ROOT/'restoration-proof.json'
assert extra.is_file() and not extra.is_symlink()
extra_raw=extra.read_bytes()
assert len(extra_raw)==expected['restoration-proof.json']['bytes'] and digest(extra_raw)==expected['restoration-proof.json']['sha256']
created=[];identical=[]
for n,(b,mode) in members.items():
 p=ROOT/n
 for parent in p.parents:
  if parent==ROOT: break
  assert parent.is_dir() and not parent.is_symlink(),str(parent)
 if p.exists():
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   s=os.fstat(fd);assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size==len(b)
   with os.fdopen(os.dup(fd),'rb') as f: actual=f.read()
   assert actual==b,n
   os.fchmod(fd,mode);os.fsync(fd)
  finally: os.close(fd)
  identical.append(n)
 else:
  fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
  try:
   with os.fdopen(os.dup(fd),'wb') as f: f.write(b);f.flush()
   os.fchmod(fd,mode);os.fsync(fd)
  finally: os.close(fd)
  created.append(n)
fd=os.open(extra,os.O_RDONLY|os.O_NOFOLLOW)
try:
 s=os.fstat(fd);assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 os.fchmod(fd,expected['restoration-proof.json']['mode']);os.fsync(fd)
finally: os.close(fd)
records=[]
for n,x in expected.items():
 p=ROOT/n;s0=p.stat();b=p.read_bytes();s1=p.stat()
 assert (s0.st_dev,s0.st_ino,s0.st_size,s0.st_mtime_ns,s0.st_ctime_ns)==(s1.st_dev,s1.st_ino,s1.st_size,s1.st_mtime_ns,s1.st_ctime_ns)
 assert stat.S_ISREG(s1.st_mode) and not p.is_symlink() and s1.st_nlink==1
 assert len(b)==x['bytes'] and digest(b)==x['sha256'] and stat.S_IMODE(s1.st_mode)==x['mode'],n
 records.append(dict(path=str(p),relative=n,bytes=len(b),sha256=digest(b),mode=stat.S_IMODE(s1.st_mode),device=s1.st_dev,inode=s1.st_ino,mtime_ns=s1.st_mtime_ns,ctime_ns=s1.st_ctime_ns))
observations=ROOT/'HeptaTorch-inplace-float-not-reference-v1/observations.jsonl.gz'
rows=[json.loads(line) for line in gzip.decompress(observations.read_bytes()).splitlines()]
assert len(rows)==238 and len({(x['id'],x['operator']) for x in rows})==238 and len({x['id'] for x in rows})==226
assert all(len(x['events'])==2 for x in rows)
noad=[x for x in rows if x['original_recipe']['mode']=='noad'];ad=[x for x in rows if x['original_recipe']['mode']!='noad']
assert len(noad)==206 and len(ad)==32
assert len({x['original_recipe']['id'] for x in rows})==226
assert len({x['original_recipe']['id'] for x in noad})==194
assert collections.Counter(x['operator'] for x in noad)=={'logical_not_':194,'bitwise_not_':12}
transport_files=json.loads("[{\"bytes\":0,\"mode\":384,\"name\":\".hepta-lock-86dbc42f1e97ed3c54d0ff02\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\".hepta-lock-d22337c45f3ebbc22143ee4a\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":424,\"mode\":384,\"name\":\".hepta-upload-166e3885c2ced74fe75a51213fb110c731849acdc14d89cc4bc5ce466a045799.json\",\"sha256\":\"9e9bb03881ebfb7c03d41748703787faab5094135c19c5c63bda300563018181\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-discovery-source-v1/.hepta-lock-27278994af3b20ef39fbb6e0\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-discovery-source-v1/.hepta-lock-53fe15aad3f36339ff7e02f2\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-discovery-source-v1/.hepta-lock-e0dbb3e28f5ef45b930a673e\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-discovery-source-v1/.hepta-lock-efb05efbb3309242bde2e1e6\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-discovery-source-v2/.hepta-lock-0b23ca4d0d45f08b6691f1c4\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-discovery-source-v2/.hepta-lock-53fe15aad3f36339ff7e02f2\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-discovery-source-v2/.hepta-lock-e0dbb3e28f5ef45b930a673e\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-discovery-source-v2/.hepta-lock-efb05efbb3309242bde2e1e6\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-reference-v1/.hepta-lock-15cb97e16622b7883ab3c733\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":0,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-reference-v1/.hepta-lock-8a8707b3766b45655e64bd03\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"bytes\":376,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-reference-v1/.hepta-upload-395ab5b24efc19d07a00d8519e04e80c2a0a2c28ad085fa9227156bec05db9e1.json\",\"sha256\":\"ed1b7e2c5b44c8dc1beee8e8599ce936cabe2e80729ff4b5879ca7367f2e38b5\"},{\"bytes\":362,\"mode\":384,\"name\":\"HeptaTorch-inplace-float-not-reference-v1/.hepta-upload-cefdec732ea91bcd8584c8eba863baffa1687b4aab82ee9205f7ce9975d07545.json\",\"sha256\":\"86e3c3fa5d53a72b3dffbc7039c7bbb8385d4b179569e16972a50f7776036a65\"}]")
for x in transport_files:
 p=ROOT/x['name'];b=p.read_bytes();s=p.stat()
 assert p.is_file() and not p.is_symlink() and s.st_nlink==1 and len(b)==x['bytes'] and digest(b)==x['sha256'] and stat.S_IMODE(s.st_mode)==x['mode']
assert set(p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file())==set(expected)|{ARCHIVE.name}|{x['name'] for x in transport_files}
report={'schema':'heptatorch.inplace-float.primary-reference-copies.v4','status':'PASS_PRIMARY_REFERENCE_COPIES','qualification':'Same-byte copies of the original primary reference, source, controls, failure and model records. No H Torch or native execution. Original timestamps remain only in the unchanged original manifest; current copied-file identities are recorded separately.','archive':{'path':str(ARCHIVE),'bytes':len(raw),'sha256':digest(raw),'gzip_complete_crc_eof':True,'pax_members':47},'all_48_complete_files':records,'complete_original_members_verified_before_extract':True,'complete_observed_transport_sidecars':transport_files,'created_files':created,'preexisting_files_complete_equal':identical,'existing_original_source_overwritten':False,'full_observation_census':{'recipes':226,'rows':238,'calls':476,'noad_recipes':194,'noad_rows':206,'noad_calls':412,'ad_rows':32,'ad_calls':64},'elapsed_seconds':time.monotonic()-start}
out=ROOT/'primary-reference-copy-readback-v4.json'
body=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
fd=os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
try:
 with os.fdopen(os.dup(fd),'wb') as f:f.write(body);f.flush()
 os.fsync(fd)
finally:os.close(fd)
print(json.dumps({'status':report['status'],'files':len(records),'pax_members':47,'report':str(out),'bytes':len(body),'sha256':digest(body),'census':report['full_observation_census']},sort_keys=True))
