import ast,base64,hashlib,importlib.util,json,pathlib,stat,subprocess,sys
REPOSITORY='TrillionniumFoundation/HeptaTorch'
def need(ok,message):
 if not ok:raise ValueError(message)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open('xb') as stream:stream.write((json.dumps(value,sort_keys=True,indent=2)+'\n').encode())
def main(config):
 out=pathlib.Path(config['output']);out.mkdir(parents=True,exist_ok=False);rows=[]
 save(out/'request.json',config)
 for row in config['map']['files']:
  blob=row.get('blob') or row.get('git_blob') or row.get('blob_sha')
  p=subprocess.run(['gh','api','repos/'+REPOSITORY+'/git/blobs/'+blob],capture_output=True,check=True,timeout=120)
  response=json.loads(p.stdout);need(response['sha']==blob and response['encoding']=='base64','exact complete Git object')
  raw=base64.b64decode(response['content'].encode(),validate=False)
  need(response['size']==len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'full Git bytes')
  need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob,'full Git object hash')
  original=pathlib.Path(row.get('local_path') or row.get('local') or row.get('desktop_path'))
  a=original.lstat();need(stat.S_ISREG(a.st_mode) and not original.is_symlink(),'ordinary original file')
  old=original.read_bytes();b=original.stat()
  physical=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
  need(physical(a)==physical(b) and old==raw,'complete stable original and Git equal')
  rel=pathlib.PurePosixPath(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'bounded source tree')
  target=out/'repository'/rel;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(raw)
  if target.suffix=='.py':ast.parse(raw,filename=str(target))
  rows.append(dict(path=row['path'],blob=blob,**ident(raw),complete_original_and_Git_equal=True))
  if len(rows)%8==0:print(json.dumps(dict(stage='whole-git-readback',files=len(rows))),flush=True)
 result=dict(status='PASS_ROOT_COMPLETE_GIT_AND_ORIGINAL_READBACK',files=rows,native_executed=False,Torch_executed=False)
 if config.get('restore'):
  package=out/'repository'/config['restore']['package'];script=package/config['restore']['script']
  spec=importlib.util.spec_from_file_location('root_exact_sqrt19_original_restore',script);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  restored=module.restore(package,out/'restored-originals')
  need(restored['original_files']==19 and restored['original_bytes']==271045738 and restored['old_failed_cases']==12 and restored['old_finite_1ulp_differences']==6251 and restored['new_word_differences']==0,'whole old failure and new success retained')
  result.update(status='PASS_ROOT_COMPLETE_GIT_AND19_ORIGINAL_RESTORATION',restoration=restored)
 save(out/'root-readback.json',result)
 print(json.dumps(dict(status=result['status'],files=len(rows),root_readback=dict(path=str(out/'root-readback.json'),**ident((out/'root-readback.json').read_bytes())))),flush=True)

def fresh_restore(config):
 main(config)
 out=pathlib.Path(config['output']);package=out/'repository/validation/f6448_original33_fresh_reference_v1'
 spec=importlib.util.spec_from_file_location('root_complete_fresh33_restore',package/'restore.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 result=module.restore(package,out/'restored-originals')
 need(result['files']==197 and result['payload_bytes']==59683868 and result['original_values']==1798174,'whole fresh33 population')
 manifest=json.loads((package/'manifest.json').read_bytes());originals={}
 original_root=pathlib.Path('/data/heptatorch-26f138-f6448-original33-fresh-reference-v1')
 for relative,expected in manifest['inventory'].items():
  original=original_root/relative
  a=original.lstat();need(stat.S_ISREG(a.st_mode) and not original.is_symlink(),'ordinary original')
  raw=original.read_bytes();b=original.stat()
  need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),'stable original')
  need(dict(**ident(raw),mode=stat.S_IMODE(a.st_mode))==expected,'all original bytes and modes')
  need((out/'restored-originals'/relative).read_bytes()==raw,'restored exact original')
  originals[relative]=expected
 result.update(status='PASS_ROOT_GIT9_AND_COMPLETE197_FRESH_REFERENCE_ORIGINALS',originals=originals,root_native_executed=False,root_Torch_executed=False)
 save(out/'root-full-restoration.json',result)
 print(json.dumps(dict(status=result['status'],files=197,root_proof=ident((out/'root-full-restoration.json').read_bytes()))),flush=True)

fresh_restore(json.loads("{\"map\":{\"archive\":{\"bytes\":18499200,\"sha256\":\"4fbce5824ba03eddcb6b372f9b76e4a0ffe8a063edb91b787fdb7fc52b74e724\"},\"complete_pure_bound_inputs\":17809,\"files\":[{\"blob_sha\":\"7a1ce81361b73d22a249455de46278ededc4c6b2\",\"bytes\":1839,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/README.md\",\"encoding\":\"utf-8\",\"git_sha\":\"7a1ce81361b73d22a249455de46278ededc4c6b2\",\"path\":\"validation/f6448_original33_fresh_reference_v1/README.md\",\"sha256\":\"cf85e1e9f609186cfe5de6b62ecf2c1b93a54ead183630f609a4ca73f4f55b29\"},{\"blob_sha\":\"0a4fcfa053732a3b4cd0323b8eeaf72568554962\",\"bytes\":18499200,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/complete.tar.xz\",\"encoding\":\"base64\",\"git_sha\":\"0a4fcfa053732a3b4cd0323b8eeaf72568554962\",\"path\":\"validation/f6448_original33_fresh_reference_v1/complete.tar.xz\",\"sha256\":\"4fbce5824ba03eddcb6b372f9b76e4a0ffe8a063edb91b787fdb7fc52b74e724\"},{\"blob_sha\":\"86e9d02752e5738caf44171b23c2e34eb684143a\",\"bytes\":6869,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/fresh_reference.py\",\"encoding\":\"utf-8\",\"git_sha\":\"86e9d02752e5738caf44171b23c2e34eb684143a\",\"path\":\"validation/f6448_original33_fresh_reference_v1/fresh_reference.py\",\"sha256\":\"37240e379294730564713794734430ad67a12da798b86ef00faaf0aaf35cf908\"},{\"blob_sha\":\"6e1c9f37467145fc228ce2ba33acff3cf36f31a5\",\"bytes\":42970,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/manifest.json\",\"encoding\":\"utf-8\",\"git_sha\":\"6e1c9f37467145fc228ce2ba33acff3cf36f31a5\",\"path\":\"validation/f6448_original33_fresh_reference_v1/manifest.json\",\"sha256\":\"b72cf9c43276ec193dbd7f923254fe4ae666d03efdd795aeec50d5fd484610d6\"},{\"blob_sha\":\"11a440b0e6dfe794c13e6798191778e87d2e129f\",\"bytes\":5094,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/observed-controller-terminals.json\",\"encoding\":\"utf-8\",\"git_sha\":\"11a440b0e6dfe794c13e6798191778e87d2e129f\",\"path\":\"validation/f6448_original33_fresh_reference_v1/observed-controller-terminals.json\",\"sha256\":\"2a3cdbfd849d91b13a9d35d67496f9e5eafff4aece4e3c627936891289cbe898\"},{\"blob_sha\":\"f5756bdc32df41ad3adb9a0ac51ac7f9b781b22d\",\"bytes\":13521,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/publisher.py\",\"encoding\":\"utf-8\",\"git_sha\":\"f5756bdc32df41ad3adb9a0ac51ac7f9b781b22d\",\"path\":\"validation/f6448_original33_fresh_reference_v1/publisher.py\",\"sha256\":\"037baf1bd3581a88483277fad52a191091966602d88fa6046fb50c50a689402b\"},{\"blob_sha\":\"1af7a5934b3d9e8ddb34b20a4f68cc733ff51a35\",\"bytes\":8802,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/read_fresh.py\",\"encoding\":\"utf-8\",\"git_sha\":\"1af7a5934b3d9e8ddb34b20a4f68cc733ff51a35\",\"path\":\"validation/f6448_original33_fresh_reference_v1/read_fresh.py\",\"sha256\":\"0ea01cb0c85d7f42af765c53ffded5e05db9db21f6d0d21c9c4a6de2c47e2575\"},{\"blob_sha\":\"588f9f71f11c0aec05a7759f535aa1087140bc16\",\"bytes\":4386,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/restore.py\",\"encoding\":\"utf-8\",\"git_sha\":\"588f9f71f11c0aec05a7759f535aa1087140bc16\",\"path\":\"validation/f6448_original33_fresh_reference_v1/restore.py\",\"sha256\":\"c47b322c9dbbb587faf1315042f62aa90ca50c394e9db651fa80717ec81fa382\"},{\"blob_sha\":\"8ece49ef401ae2f80e7f3bebaf3903416c78a27f\",\"bytes\":741,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-f6448-original33-fresh-publication-v1/files/git-complete-originals-proof.json\",\"encoding\":\"utf-8\",\"git_sha\":\"8ece49ef401ae2f80e7f3bebaf3903416c78a27f\",\"path\":\"validation/f6448_original33_fresh_reference_v1/git-complete-originals-proof.json\",\"sha256\":\"40372202241f5074426117f0ef18602e1970e50e1e9dcd88b31ba867a424b44e\"}],\"full_project_status\":\"HOLD\",\"git_ref_modified\":false,\"historical_gap_reconstructed\":false,\"native_qualification_claimed\":false,\"original_bytes\":59683868,\"original_files\":197,\"reference_report\":{\"bytes\":1016151,\"sha256\":\"fc5d56c2dc84ebd48b0a77c1a4f2fc72ea6b75fc7c1755b8eb38401e9605e10b\"},\"schema\":\"heptatorch.original33.fresh-reference.full-publication-map.v1\",\"status\":\"PASS_COMPLETE_GIT_BYTES_AND_ALL197_RESTORED\"},\"output\":\"/data/heptatorch-26f138-root-fresh33-complete9-git-readback-v1\"}"))
