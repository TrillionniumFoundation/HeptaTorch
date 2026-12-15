from pathlib import Path,PurePosixPath
import hashlib,json,tarfile,stat
root=Path('/tmp/heptatorch_scope_addlayout2077_v4')
out=Path('/tmp/heptatorch_root_v326_cold')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
manifest_raw=(root/'archive-manifest.json').read_bytes()
assert pin(manifest_raw)==dict(bytes=77254,sha256='1031ce96c00a0c916b75fab187dab1351b57a1ce051c0c0d0ccd80229bb37b23',git_blob_sha1='4e19bfc295a1de582698d3eb2279dcc75e578ebd')
manifest=json.loads(manifest_raw)
raw=(root/'complete.tar.xz').read_bytes()
assert pin(raw)==dict(bytes=4257340,sha256='5297675f244004b016a0c045d0bf74f7b51f0cace447524851a709b3637a39b7',git_blob_sha1='357639d1ce994812574c8d73af7e8f3b1d980869')
seen={};directories=[];total=0;names=set()
with tarfile.open(root/'complete.tar.xz','r:xz')as t:
 for m in t:
  p=PurePosixPath(m.name);assert not p.is_absolute() and '..'not in p.parts and m.name not in names
  names.add(m.name)
  if m.isdir():directories.append(m.name);continue
  assert m.isreg() and m.name in manifest['members']
  b=t.extractfile(m).read();wanted=manifest['members'][m.name]
  assert len(b)==m.size and pin(b)=={k:wanted[k]for k in ('bytes','sha256','git_blob_sha1')} and m.mode==wanted['mode']
  assert len(wanted['physical'])==7 and all(type(x)is int for x in wanted['physical'])
  seen[m.name]={**pin(b),'mode':m.mode};total+=len(b)
assert set(seen)==set(manifest['members']) and len(seen)==181 and total==63975794
assert directories==[], 'archive contains only regular-file headers'
recorded_directories=manifest['directories']
expected_directories=set()
for name in seen:
 for parent in PurePosixPath(name).parents:
  if parent.as_posix()!='.':expected_directories.add(parent.as_posix())
assert set(recorded_directories)==expected_directories
for name,row in recorded_directories.items():
 assert set(row)=={'mode','physical'} and len(row['physical'])==7 and all(type(x)is int for x in row['physical'])
 assert stat.S_ISDIR(row['physical'][3]) and stat.S_IMODE(row['physical'][3])==row['mode']

post_raw=(out/'root-post-result.json').read_bytes();post=json.loads(post_raw)
original_post=json.loads((root/'post-verification/report.json').read_bytes())
diff=[k for k in original_post if original_post[k]!=post[k]]
assert diff==['post_source']
result=dict(schema='heptatorch.root2077.complete-cold-archive-and-post-reader.v326',status='PASS_ALL_ORIGINAL_ARCHIVE_BYTES_AND_CORRECTED_POST_READER',archive=pin(raw),manifest=pin(manifest_raw),regular_files=len(seen),original_bytes=total,directories=directories,recorded_source_directory_metadata=recorded_directories,all_original_members=seen,root_post_result=pin(post_raw),only_post_report_difference=diff,original_outer_exit_code=1,compile_link_processes=39,objects=38,all120_artifacts=True,new_inode_claimed_as_original=False,native_executed=False,Torch_executed=False)
(out/'root-archive-result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items()if k!='all_original_members'}))
