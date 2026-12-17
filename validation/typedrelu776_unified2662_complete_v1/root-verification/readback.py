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

def restore_typed(config):
 main(config)
 out=pathlib.Path(config['output']);package=out/'repository/validation/typedrelu776_unified2662_complete_v1'
 spec=importlib.util.spec_from_file_location('root_complete_typed776_restore',package/'restore.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 result=module.restore(package,out/'restored-originals');need(result['files']==10669 and result['payload_bytes']==95122312 and result['Owner_archives']==3177,'all whole original population and Owner bodies')
 manifest=json.loads((package/'manifest.json').read_bytes());need(manifest['original_root']=='/data/heptatorch-26f138-typedrelu776-unified2662-v2','exact original run root');root=pathlib.Path(manifest['original_root']);verified={}
 for name,row in manifest['inventory'].items():
  path=root/name;a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary entire original')
  raw=path.read_bytes();b=path.stat();f=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
  need(f(a)==f(b) and dict(**ident(raw),mode=stat.S_IMODE(a.st_mode))==row,'all stable original bytes and mode')
  need((out/'restored-originals'/name).read_bytes()==raw,'every restored original equal')
  verified[name]=row
 proof=dict(status='PASS_ROOT_GIT9_AND_ALL10669_TYPED776_ORIGINALS_AND3177_OWNER_BODIES',restoration=result,originals=verified,original_root=str(root),native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
 save(out/'root-full-restoration.json',proof)
 print(json.dumps(dict(status=proof['status'],files=10669,root_proof=ident((out/'root-full-restoration.json').read_bytes()))),flush=True)

restore_typed(json.loads("{\"map\":{\"AD_factory_Torch_compatibility_claimed\":false,\"Owner_archives\":3177,\"Owner_logical_bytes\":2257499408,\"all35_qualified\":false,\"archive\":{\"bytes\":20043656,\"sha256\":\"2df9026a0f3c8f740d6f23c280815dcba8618eed7ab15320d55ae5ab56cad6f3\"},\"complete_pure_files\":10586,\"files\":[{\"blob_sha\":\"34779b6360ad368e4efd6a8621b1ba59f333e91d\",\"bytes\":2676,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/README.md\",\"encoding\":\"utf-8\",\"git_sha\":\"34779b6360ad368e4efd6a8621b1ba59f333e91d\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/README.md\",\"sha256\":\"59b70e455ee8e6716b84b958b6805e3fe04b6244f12b13f13b0d87d7d9e462da\"},{\"blob_sha\":\"cfc45b95a2383fff06fe581370c92b7972491cb4\",\"bytes\":20043656,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/complete.tar.xz\",\"encoding\":\"base64\",\"git_sha\":\"cfc45b95a2383fff06fe581370c92b7972491cb4\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/complete.tar.xz\",\"sha256\":\"2df9026a0f3c8f740d6f23c280815dcba8618eed7ab15320d55ae5ab56cad6f3\"},{\"blob_sha\":\"d46b5a2fcdbe7acd3092446c4dbdf32e419254b2\",\"bytes\":2213667,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/manifest.json\",\"encoding\":\"utf-8\",\"git_sha\":\"d46b5a2fcdbe7acd3092446c4dbdf32e419254b2\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/manifest.json\",\"sha256\":\"1b38be6021d1452d265ae597509e8fce665767fea893476fe1ec5902dd58c511\"},{\"blob_sha\":\"2b471f14d934ef196f103b2218cdb4127ea86653\",\"bytes\":123485,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/observed-controller-terminals.json\",\"encoding\":\"utf-8\",\"git_sha\":\"2b471f14d934ef196f103b2218cdb4127ea86653\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/observed-controller-terminals.json\",\"sha256\":\"cd7e274416271915c083ff76276a4e339e97f823098956e7f10fb4f86af8a8d6\"},{\"blob_sha\":\"3e9ebf7a964ff51e997ad1efceafb46e40e2ea42\",\"bytes\":34812,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/physical-qualification.json\",\"encoding\":\"utf-8\",\"git_sha\":\"3e9ebf7a964ff51e997ad1efceafb46e40e2ea42\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/physical-qualification.json\",\"sha256\":\"0b9f70e69128697fc6dfe9585e6f19099b478d8031448fccde74470e8cf70617\"},{\"blob_sha\":\"c8d60db308eb1be5cd6a23ea6dea4ed6e69a95ff\",\"bytes\":17414,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/publisher.py\",\"encoding\":\"utf-8\",\"git_sha\":\"c8d60db308eb1be5cd6a23ea6dea4ed6e69a95ff\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/publisher.py\",\"sha256\":\"0955fcea7f625e7649c342adfd95888b01c8fb6c936b2a5d4bcf0f663d159d6b\"},{\"blob_sha\":\"a3f788e239377cecb0bae6ff1605f7676b196389\",\"bytes\":7122,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/restore.py\",\"encoding\":\"utf-8\",\"git_sha\":\"a3f788e239377cecb0bae6ff1605f7676b196389\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/restore.py\",\"sha256\":\"93cbdd78baf8b0b432e0198ed2662a8da896d00ed196a59054f90271df5f7d35\"},{\"blob_sha\":\"5cabcdea9faee26eb3ed765f975a8a5d184745de\",\"bytes\":49196,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/suite-report.json\",\"encoding\":\"utf-8\",\"git_sha\":\"5cabcdea9faee26eb3ed765f975a8a5d184745de\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/suite-report.json\",\"sha256\":\"c18c490eb10d098b783343be22d23e923b593880a38b28fe3e4d7f93e698d928\"},{\"blob_sha\":\"0f5b45e1fe4a59c60dabe9f498e743695a132524\",\"bytes\":1110,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1/files/git-complete-originals-proof.json\",\"encoding\":\"utf-8\",\"git_sha\":\"0f5b45e1fe4a59c60dabe9f498e743695a132524\",\"path\":\"validation/typedrelu776_unified2662_complete_v1/git-complete-originals-proof.json\",\"sha256\":\"14e42e738904f6af5200d14471b87e8fc7a2313398fe70d3e44b96a0fa5712ea\"}],\"full_project_status\":\"HOLD\",\"git_ref_modified\":false,\"native_sha256\":\"631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de\",\"original_bytes\":95122312,\"original_files\":10669,\"previous_image_qualification_transferred\":false,\"schema\":\"heptatorch.typed776.unified2662.full-publication-map.v1\",\"source_sha256\":\"7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853\",\"status\":\"PASS_COMPLETE_GIT_BYTES_ALL10669_FILES_AND3177_OWNER_BODIES_RESTORED\"},\"output\":\"/data/heptatorch-26f138-root-typed9-complete10669-git-readback-v1\"}"))
