from pathlib import Path,PurePosixPath
import hashlib,json,os,posixpath,stat,sys,tarfile
CFG=json.loads("{\"archive\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":2,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle.tar.zst\",\"sha256\":\"a6c204a0bd11c149f9da1245a3cbe772e2ec569a29d78dd3bc4766698ab496dc\",\"size\":331369594,\"version\":\"66306:91357484:331369594:1797154157828040054:1797214835822664763\"},\"base\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"expected_python\":{\"bytes\":31062600,\"mode\":493,\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"},\"installed_bytes\":751277549,\"installed_members\":12567,\"original_expected\":{\"backend_versions\":{\"cuda\":null,\"hip\":null,\"rocm\":null,\"xpu\":null},\"distribution\":\"torch\",\"git_commit\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"install_report\":\"build/pytorch-install.json\",\"platform\":{\"machine\":\"x86_64\",\"sys_platform\":\"linux\"},\"python\":{\"implementation\":\"cpython\",\"version\":[3,12]},\"version\":\"2.15.0+cpu\",\"wheel\":{\"abi_tag\":\"cp312\",\"filename\":\"torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl\",\"metadata_sha256\":\"8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3\",\"platform_tag\":\"manylinux_2_28_x86_64\",\"python_tag\":\"cp312\",\"sha256\":\"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3\",\"url\":\"https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl\"}},\"original_failed_job\":\"1a27042f033-10ced-142f9\",\"original_failure_capsule\":{\"bytes\":286878,\"git_blob_sha1\":\"dc60e3726890506b6cb21e04c0b68052c7014b74\",\"sha256\":\"e9b28c09876d70968801d9e44eff1f5f80a81c5e69bebdda0461a957177697ef\"},\"original_installed_members\":{\"bytes\":4952640,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/preparation/installed-members.json\",\"sha256\":\"fd097a4bdda56f931ab3c9c7e0ee01ac69b3b096e43d4a4eaea6f8d70de803d8\",\"version\":\"66306:91421979:4952640:1796893951841059257:1796893951841059257\",\"mode\":384,\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"original_lock\":{\"bytes\":0,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/strict-oracle.lock\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"mode\":384,\"version\":\"66306:91421982:0:1796893958105918914:1796893958105918914\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"original_physical_inventory\":{\"bytes\":12386963,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/preparation/physical-inventory.json\",\"sha256\":\"100718a68d311e5c96394709b1baa8a4245bd3559ec4abcbb43413b0fa3d5b1f\",\"version\":\"66306:91421980:12386963:1796893957682934120:1796893957682934120\",\"mode\":384,\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"original_python_base\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/python-base\",\"original_python_base_executable\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":493,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":493,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/python-base/bin/python3.12\",\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\",\"size\":31062600,\"version\":\"66306:91394738:31062600:1796893870413406699:1796893870423408693\"},\"original_reference_inputs\":{\"inventory-lock.json\":{\"bytes\":2743,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/upstream-lock.json\",\"sha256\":\"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49\",\"version\":\"66306:87347663:2743:1796887149294504691:1796887149294504691\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"numpy-pip-install.json\":{\"bytes\":56696,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-support-install.json\",\"sha256\":\"74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948\",\"version\":\"66306:87992857:56696:1796887732233716999:1796887732233716999\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"oracle-lock.json\":{\"bytes\":5018,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-oracle-lock.json\",\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\",\"version\":\"66306:87347660:5018:1796887149293504731:1796887149293504731\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"pip-install.json\":{\"bytes\":158235,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-install.json\",\"sha256\":\"f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c\",\"version\":\"66306:87992856:158235:1796887732233272080:1796887732233272080\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"python.bin\":{\"bytes\":31062600,\"mode\":493,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/bin/python\",\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"},\"reference-requirements.txt\":{\"bytes\":447,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-reference-requirements.txt\",\"sha256\":\"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89\",\"version\":\"66306:87347661:447:1796887149293504731:1796887149293504731\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"support.py\":{\"bytes\":61783,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tests/pytorch_oracle.py\",\"sha256\":\"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae\",\"version\":\"66306:87356032:61783:1796887149361989732:1796887149361989732\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"torch-INSTALLER\":{\"bytes\":4,\"mode\":420,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/lib/python3.12/site-packages/torch-2.15.0+cpu.dist-info/INSTALLER\",\"sha256\":\"ceebae7b8927a3227e5303cf5e0f1f7b34bb542ad7250ac03fbcde36ec2f1508\"},\"torch-METADATA\":{\"bytes\":35446,\"mode\":420,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/lib/python3.12/site-packages/torch-2.15.0+cpu.dist-info/METADATA\",\"sha256\":\"8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3\"},\"torch-RECORD\":{\"bytes\":1513726,\"mode\":420,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/lib/python3.12/site-packages/torch-2.15.0+cpu.dist-info/RECORD\",\"sha256\":\"fe17ab7f1a71be7b47206ea2a12eb6b102f2022376561bb492728c432d169688\"},\"torch-WHEEL\":{\"bytes\":117,\"mode\":420,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/lib/python3.12/site-packages/torch-2.15.0+cpu.dist-info/WHEEL\",\"sha256\":\"4702bc42c02dec9626fa98252620ea23b96f45b590eb1231f0f1eee9e7c704a2\"},\"torch-direct_url.json\":{\"bytes\":298,\"mode\":420,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/lib/python3.12/site-packages/torch-2.15.0+cpu.dist-info/direct_url.json\",\"sha256\":\"438ccf416e13e4878c2a13534052969b6ddd2570c6a74010dadd6ed667af2d4f\"},\"torch-extension.bin\":{\"bytes\":10721,\"mode\":493,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/lib/python3.12/site-packages/torch/_C.cpython-312-x86_64-linux-gnu.so\",\"sha256\":\"b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0\"},\"torch-init.py\":{\"bytes\":133486,\"mode\":420,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/lib/python3.12/site-packages/torch/__init__.py\",\"sha256\":\"7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db\"},\"torch-version.py\":{\"bytes\":313,\"mode\":420,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle/lib/python3.12/site-packages/torch/version.py\",\"sha256\":\"a513ea7b2abed29b28946bdecc9053297ac41717603fa4e87827daa0a739fff3\"}},\"original_report\":{\"bytes\":6428,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/report.json\",\"sha256\":\"652bee4ab90aa593fa2def9791baa3bf38ea25f94cd0657b94f0a87c36fb0646\",\"version\":\"66306:91421983:6428:1796893958133759555:1796893958133759555\",\"mode\":384,\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},\"original_snapshot_pins\":[{\"bytes\":4956172,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/reference-capsule/installed-before.json\",\"sha256\":\"3a3e62574b8f6ac8bf9aecc17c6e78409f83b6ff6e1a4844ffa8069b456f18b7\",\"version\":\"66306:87979193:4956172:1797136034819457364:1797136034819457364\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}},{\"bytes\":4956171,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/reference-capsule/installed-after.json\",\"sha256\":\"da8922c38ce91a9cea63dd8ba1556bc415b1152c4e97d65dd3b56568130a7695\",\"version\":\"66306:87979199:4956171:1797136042291212375:1797136042291212375\",\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}}}],\"original_target\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/oracle\",\"output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-original-oracle-recovery-inspection-v1\",\"private_regular_files\":26687,\"schema\":\"heptatorch.overlap-vjp167-original-parallel-oracle-archive-inspection-config.v1\",\"current_trigger\":{\"kind\":\"FILE_NOT_FOUND_ORIGINAL_ORACLE_ROOT\",\"read_only_evidence_git\":\"cf4b7b85e7259aaa749e4fa2ead8f2b2ce253347\",\"fixed48_oracle_job_started\":false,\"source1719f_root_closure\":\"f883211261ec7c1b3df4ef9bc4c2716d57ad0f11\"},\"archive_read_policy\":{\"expected_link_count\":2,\"original_inode_and_all_links_retained\":true,\"write_chmod_unlink_archive_forbidden\":true,\"full_SHA_and_before_after_signature_required\":true,\"all_other_regular_inputs_single_link\":true},\"ancestor_inspection\":{\"job_id\":\"1a2705e84c4-10ced-1446a\",\"actual_git\":\"2cae06e461660508748685c81f366ab2b2d9a63d\",\"root_closure_git\":\"ab21d56d2af90d1f66ae0b21145d6bd08d4f8eb6\"}}")
B=Path(CFG['base'])
archive=Path(CFG['archive']['path'])
target=Path(CFG['original_target'])
base=Path(CFG['original_python_base'])
out=Path(CFG['output'])
def need(x,m):
 if not x:raise ValueError(m)
def signature(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def absent(p):
 try:p.lstat()
 except FileNotFoundError:return True
 return False
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,raw):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==0o600,'exact new inspection file')
 return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=0o600)
def version(s):return ':'.join(map(str,(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)))
def metadata(s):
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),type_mode=s.st_mode,links=s.st_nlink,bytes=s.st_size,uid=s.st_uid,gid=s.st_gid,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,version=version(s))
def safe_relative(name):
 pp=PurePosixPath(name)
 need(name and not pp.is_absolute()and '..'not in pp.parts and str(pp)==name and '\\'not in name,'strict relative path '+name)
 return pp
def no_symlink_parents(p):
 need(p.is_absolute(),'absolute pinned input')
 for parent in reversed(p.parents):
  need(stat.S_ISDIR(parent.lstat().st_mode),'ordinary input ancestor '+str(parent))
INPUTS={}
def pinned_file(spec,keep=False):
 p=Path(spec['path']);no_symlink_parents(p)
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'regular single-link input '+str(p))
 need(s.st_size==spec.get('bytes',spec.get('size')),'complete input size '+str(p))
 if 'mode'in spec:need(stat.S_IMODE(s.st_mode)==spec['mode'],'input mode '+str(p))
 if 'version'in spec:need(version(s)==spec['version'],'input original version '+str(p))
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 chunks=[];digest=hashlib.sha256();total=0
 with os.fdopen(fd,'rb')as stream:
  need(signature(os.fstat(stream.fileno()))==signature(s),'input descriptor identity')
  while True:
   chunk=stream.read(1024*1024)
   if not chunk:break
   total+=len(chunk);digest.update(chunk)
   if keep:chunks.append(chunk)
  need(signature(os.fstat(stream.fileno()))==signature(s)and signature(p.lstat())==signature(s),'complete input unchanged '+str(p))
 need(total==s.st_size and digest.hexdigest()==spec['sha256'],'whole input SHA '+str(p))
 row=dict(path=str(p),bytes=total,sha256=digest.hexdigest(),metadata=metadata(s))
 if str(p)in INPUTS:need(INPUTS[str(p)]==row,'repeated input identity '+str(p))
 INPUTS[str(p)]=row
 return b''.join(chunks)if keep else row
def json_input(spec):return json.loads(pinned_file(spec,True))
def archive_projection(row):
 return dict(bytes=row['bytes'],sha256=row['sha256'],mode=row['mode'])
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated read-only system Python')
need(absent(target)and absent(out),'original oracle and new inspection output absent')
report=json_input(CFG['original_report'])
need(report['schema']=='heptatorch.independent-oracle-replica.v1'and report['status']=='PREPARED_PHYSICALLY_INDEPENDENT_ORACLE_ONLY','original environment report')
need(report['python']==str(target/'bin/python')and report['python_base']==str(base)and report['oracle_lock']==CFG['original_lock']['path'],'original three environment paths')
need(report['installed_members']==CFG['installed_members']and report['installed_bytes']==CFG['installed_bytes']and report['private_regular_files']==CFG['private_regular_files'],'complete original census')
need(report['all_private_regular_files_single_link']is True and report['complete_cpython_and_site_byte_copies']is True,'complete private byte copies')
physical=json_input(CFG['original_physical_inventory'])
installed=json_input(CFG['original_installed_members'])
snapshots=[json_input(spec)for spec in CFG['original_snapshot_pins']]
need(type(physical)is dict and type(installed.get('members'))is dict,'original complete manifest schemas')
need(installed['installed_members']==12567 and installed['installed_bytes']==751277549,'original installed denominator')
need(installed['python']==str(target/'bin/python')and installed['base_prefix']==str(base),'original installation environment')
members=installed['members']
need(len(members)==12567 and sum(row['bytes']for row in members.values())==751277549,'all installed files and bytes')
for snapshot in snapshots:
 need(snapshot['members']==members,'all historical1150a members retain exact path/byte/mode/hash/inode fields')
 need(snapshot['distribution_root']==str(target/'lib/python3.12/site-packages'),'historical exact distribution root')
 need(snapshot['actual_process']['python']==dict(CFG['expected_python'],path=str(target/'bin/python')),'historical exact Python')
original_regular=sum(row['kind']=='file'for row in physical.values())
need(original_regular==26687,'whole original26687 physical private files')
for name,row in physical.items():
 pp=safe_relative(name);need(pp.parts[0]in('oracle','python-base'),'only the two original roots in physical inventory')
 need(row['kind']in('file','directory','symlink'),'original physical member kind')
 need(type(row['mode'])is int and 0<=row['mode']<=0o777,'original permission bits')
 if row['kind']=='file':need(row['physical']['links']==1,'historical private single-link member')
oracle_expected={name:row for name,row in physical.items()if name.startswith('oracle/')}
base_expected={name:row for name,row in physical.items()if name.startswith('python-base/')}
need(oracle_expected and base_expected,'both complete original private roots')
archive_required={}
for label,spec in CFG['original_reference_inputs'].items():
 path=spec['path'];p=Path(path)
 if p==target or target in p.parents:
  archive_required['oracle/'+p.relative_to(target).as_posix()]=spec
 else:
  pinned_file(dict(spec,path=path))
lock=json_input(CFG['original_reference_inputs']['oracle-lock.json'])
need(lock['oracle']==CFG['original_expected'],'complete original wheel lock values unchanged')
need(lock['oracle']['wheel']['sha256']=='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3','original wheel identity')
pinned_file(CFG['original_lock'])
pinned_file(CFG['original_python_base_executable'])
s=archive.lstat();a=CFG['archive']
need(stat.S_ISREG(s.st_mode)and s.st_nlink==a['metadata']['link_count']==CFG['archive_read_policy']['expected_link_count']==2 and s.st_size==a['size']and stat.S_IMODE(s.st_mode)==a['mode']and version(s)==a['version'],'exact original archive metadata; both original links retained read-only')
no_symlink_parents(archive)
fd=os.open(archive,os.O_RDONLY|os.O_NOFOLLOW)
records=[];seen=set();reg_bytes=0;regular=directories=symlinks=hardlinks=0;small_original={}
with os.fdopen(fd,'rb')as stream:
 need(signature(os.fstat(stream.fileno()))==signature(s),'descriptor matches original archive')
 digest=hashlib.file_digest(stream,'sha256').hexdigest()
 need(digest==a['sha256'],'whole original archive hash')
 stream.seek(0)
 with tarfile.open(fileobj=stream,mode='r|*')as tar:
  for m in tar:
   original=m.name;name=original[2:]if original.startswith('./')else original
   pp=PurePosixPath(name)
   need(name and not pp.is_absolute()and '..'not in pp.parts and str(pp)==name.rstrip('/')and '\\'not in name and pp.parts[0]=='oracle','archive member within exact original root '+original)
   name=str(pp);need(name not in seen,'unique archive member '+name);seen.add(name)
   need(name=='oracle'or name in oracle_expected,'only declared original oracle members')
   need(m.mode&~0o777==0 and m.size>=0,'no privileged permission bits or negative size')
   row=dict(name=name,original_name=original,mode=m.mode,bytes=m.size,uid=m.uid,gid=m.gid)
   if m.isdir():
    directories+=1;row['kind']='directory';need(m.size==0,'directory size')
   elif m.isfile():
    regular+=1;row['kind']='regular';source=tar.extractfile(m);digest=hashlib.sha256();actual=0
    need(name!='oracle'and oracle_expected[name]['kind']=='file'and m.size==oracle_expected[name]['physical']['bytes'],'original regular member size')
    collect=name=='oracle/pyvenv.cfg';parts=[]
    while True:
     chunk=source.read(1024*1024)
     if not chunk:break
     actual+=len(chunk);digest.update(chunk)
     if collect:parts.append(chunk)
    need(actual==m.size,'complete regular member');row['sha256']=digest.hexdigest();reg_bytes+=actual
    if collect:small_original[name]=b''.join(parts).decode('utf-8')
   elif m.issym()or m.islnk():
    row['kind']='symlink'if m.issym()else'hardlink'
    symlinks+=int(m.issym());hardlinks+=int(m.islnk())
    link=m.linkname;need(link and not PurePosixPath(link).is_absolute()and '\\'not in link,'relative archive link')
    resolved=posixpath.normpath(posixpath.join(posixpath.dirname(name),link))if m.issym()else posixpath.normpath(link[2:]if link.startswith('./')else link)
    need(resolved=='oracle'or resolved.startswith('oracle/'),'archive link stays in original root')
    row.update(linkname=link,resolved_target=resolved)
   else:raise ValueError('non-file archive member '+name)
   records.append(row)
 need(signature(os.fstat(stream.fileno()))==signature(s)and signature(archive.lstat())==signature(s),'whole original archive unchanged')
byname={r['name']:r for r in records}
need(set(byname)==set(oracle_expected)|{'oracle'},'complete exact original oracle tree, including directory and symlink census')
need(byname['oracle']['kind']=='directory'and hardlinks==0,'ordinary original oracle root and no hardlink substitutions')
for row in records:
 for parent in PurePosixPath(row['name']).parents:
  key=str(parent)
  if key=='.':continue
  need(key in byname and byname[key]['kind']=='directory','every parent declared ordinary directory')
 if row['kind']in('symlink','hardlink'):need(row['resolved_target']in byname,'link resolves to declared archive member')
 if row['name']=='oracle':continue
 expected=oracle_expected[row['name']]
 need(row['kind']=={'file':'regular','directory':'directory','symlink':'symlink'}[expected['kind']]and row['mode']==expected['mode'],'all original member kind and mode '+row['name'])
 if row['kind']=='regular':need(row['bytes']==expected['physical']['bytes']and row['sha256']==expected['sha256'],'all original regular bytes '+row['name'])
 if row['kind']=='symlink':need(row['linkname']==expected['target'],'original exact symlink target '+row['name'])
for name,spec in archive_required.items():
 need(name in byname and byname[name]['kind']=='regular'and archive_projection(byname[name])=={key:spec[key]for key in('bytes','sha256','mode')},'all original1150a reference input bytes '+name)
for name,spec in members.items():
 safe_relative(name);full='oracle/lib/python3.12/site-packages/'+name
 need(spec['path']==str(target/'lib/python3.12/site-packages'/name),'complete historical installed member path')
 need(full in byname and byname[full]['kind']=='regular'and archive_projection(byname[full])=={key:spec[key]for key in('bytes','sha256','mode')},'all12567 installed members '+name)
python=byname.get('oracle/bin/python')
need(python and python['kind']=='regular'and archive_projection(python)==CFG['expected_python'],'exact original fixed Python31062600/4a1fe4/0755')
cfg=small_original['oracle/pyvenv.cfg']
need('include-system-site-packages = false'in cfg and ('home = '+str(base/'bin'))in cfg,'original venv points only to original base')
base_rows={};base_issues=[]
need(stat.S_ISDIR(base.lstat().st_mode),'existing original Python base ordinary directory')
stack=[base]
while stack:
 directory=stack.pop()
 for entry in sorted(os.scandir(directory),key=lambda x:x.name):
  p=Path(entry.path);st=p.lstat();name='python-base/'+p.relative_to(base).as_posix();row=dict(name=name,metadata=metadata(st))
  if stat.S_ISDIR(st.st_mode):row['kind']='directory';stack.append(p)
  elif stat.S_ISREG(st.st_mode):row['kind']='file'
  elif stat.S_ISLNK(st.st_mode):row['kind']='symlink';row['target']=os.readlink(p)
  else:row['kind']='special'
  need(name not in base_rows,'unique existing base census')
  base_rows[name]=row
for name in sorted(set(base_expected)|set(base_rows)):
 expected=base_expected.get(name);row=base_rows.get(name)
 if expected is None:base_issues.append(dict(name=name,issue='EXTRA',actual=row));continue
 if row is None:base_issues.append(dict(name=name,issue='MISSING',expected=expected));continue
 if row['kind']!=expected['kind']or row['metadata']['mode']!=expected['mode']:
  base_issues.append(dict(name=name,issue='KIND_OR_MODE',expected=expected,actual=row));continue
 if row['kind']=='file':
  p=base/str(PurePosixPath(name).relative_to('python-base'));spec=dict(path=str(p),bytes=expected['physical']['bytes'],sha256=expected['sha256'],mode=expected['mode'])
  actual=pinned_file(spec);row['sha256']=actual['sha256'];row['bytes']=actual['bytes']
 if row['kind']=='symlink'and row['target']!=expected['target']:
  base_issues.append(dict(name=name,issue='LINK_TARGET',expected=expected,actual=row))
for path,row in INPUTS.items():
 s0=Path(path).lstat();need(metadata(s0)==row['metadata'],'all inspected input metadata unchanged '+path)
for name,row in base_rows.items():
 p=base/str(PurePosixPath(name).relative_to('python-base'));need(metadata(p.lstat())==row['metadata'],'complete existing base metadata unchanged')
need(absent(target)and absent(out),'no oracle tree restored during inspection')
need(signature(archive.lstat())==signature(s),'archive unchanged after full external comparisons')
out.mkdir(mode=0o700)
manifest=dict(schema='heptatorch.overlap-vjp167-original-parallel-oracle-archive-member-index.v1',archive=dict(path=str(archive),bytes=s.st_size,sha256=a['sha256'],mode=stat.S_IMODE(s.st_mode),metadata=metadata(s)),records=records)
index=put(out/'member-index.json',encoded(manifest))
base_index=put(out/'original-base-census.json',encoded(dict(schema='heptatorch.overlap-vjp167-original-python-base-census.v1',root=str(base),expected_members=len(base_expected),actual_members=len(base_rows),records=base_rows,issues=base_issues)))
missing=put(out/'missing-original-oracle.json',encoded(dict(schema='heptatorch.overlap-vjp167-missing-original-oracle-census.v1',root=str(target),root_absent=True,members=[dict(path=str(target/PurePosixPath(name).relative_to('oracle')),expected=oracle_expected[name])for name in sorted(oracle_expected)])))
inputs=put(out/'inspection-inputs.json',encoded(dict(schema='heptatorch.overlap-vjp167-original-oracle-inspection-inputs.v1',files=INPUTS)))
result=dict(schema='heptatorch.overlap-vjp167-original-parallel-oracle-archive-inspection.v1',status='PASS_READONLY_ORIGINAL_ARCHIVE_INSPECTION',archive=manifest['archive'],members=len(records),regular_files=regular,directories=directories,symlinks=symlinks,hardlinks=hardlinks,regular_bytes=reg_bytes,whole_original_physical_files=original_regular,original_oracle_expected_members=len(oracle_expected),original_base_expected_members=len(base_expected),existing_base_issues=len(base_issues),existing_base_ready=not base_issues,python=python,installed_members=12567,installed_bytes=751277549,original1150a_snapshots_fully_compared=2,original_reference_input_count=len(CFG['original_reference_inputs']),original_eleven_checks_reexecuted=False,index=index,base_index=base_index,missing=missing,inputs=inputs,original_target_absent=True,archive_unchanged=True,environment_restored=False,qualification_interpreter_executed=False,Torch_executed=False,native_executed=False,diagnostic_python_version=sys.version,historical_original_failed_job=CFG['original_failed_job'],current_trigger=CFG['current_trigger'],archive_read_policy=CFG['archive_read_policy'],ancestor_inspection=CFG['ancestor_inspection'])
receipt=put(out/'inspection.json',encoded(result));print(json.dumps(dict(result=result,receipt=receipt),sort_keys=True),flush=True)
