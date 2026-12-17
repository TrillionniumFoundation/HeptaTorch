import ast,hashlib,json,os,pathlib,stat,subprocess
config=json.loads("{\"root\":\"/data/heptatorch-26f138-root-signbit97-public-git12-readback-v1\",\"commit\":\"688a18c0fa87e7276b287f906b8c0170672dbf34\",\"files\":[{\"blob\":\"d01a3bb1b31c23f7ed7287642f71e70eaa822d31\",\"bytes\":1533157,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/manifest.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/manifest.json\",\"sha256\":\"e55932e663ef3705a1d4c77d001d8934e6936746fca4a43ebf03989ac1866c6a\"},{\"blob\":\"2fe48fc81a0d324886ed7ad563c7906e073c58bc\",\"bytes\":5161,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/qualification.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/qualification.json\",\"sha256\":\"70c6ec4c84e2c36da9a676eb3786f7d48261a3109e02cbc6a8534fe3934bb689\"},{\"blob\":\"7f5976f5b0306b80350f844831d9c5dec34fa18b\",\"bytes\":98585,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/selection.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/selection.json\",\"sha256\":\"308397a85e726102f2821f4f54083355268ac1f981fd2194be48d23eeac7fddb\"},{\"blob\":\"24e14d08909e5f9264d29638a63291bd63e30da7\",\"bytes\":19167,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/archive.py\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/archive.py\",\"sha256\":\"b5057b5af3ccd7ee9cb142f4894f252875cad908e9ac11916e24b70cc25cdd0d\"},{\"blob\":\"0aab6ac398fb192ffbd5564f3bc818e014d56171\",\"bytes\":22934,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/archive-source-inverse.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/archive-source-inverse.json\",\"sha256\":\"977a85e35d85383a8eeed00507bfca6bec300b72e040b2aa91f9a34700bc1de1\"},{\"blob\":\"c16f4365cefb5062627c7b12c1111ce9f00348f3\",\"bytes\":8388608,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/complete-cas.tar.xz.part-000\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/complete-cas.tar.xz.part-000\",\"sha256\":\"3a0170ccd9e1a6b8b7781fb42a2c9eba4f6dadd8db28fe1b81ebc60709571e43\"},{\"blob\":\"f1ea70ed05ffba44f833bb8f8a9441a78393f65d\",\"bytes\":8184608,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/package/complete-cas.tar.xz.part-001\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/complete-cas.tar.xz.part-001\",\"sha256\":\"e4aea5a1efe0da753e1c6ce44a1e886512bfc3e1e0ca1d4260a3bbdbb2918d68\"},{\"blob\":\"d86d830450b69c555dafc3fc758f3cf94cf6b1ba\",\"bytes\":19686,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-git-v1/inputs/restore.py\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/restore.py\",\"sha256\":\"ad5e3b3a0fec281d171fe0998f7451c97f1482251d8f58e90112c15ccfdb2fa8\"},{\"blob\":\"232c9eae41617e4ce9208d17abbc3312166f995a\",\"bytes\":4215,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-git-v1/inputs/root-capture-authority.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/root-capture-authority.json\",\"sha256\":\"63b75d5aed25a430e7c33651790710e7320b8a886cc6217b43c0e6d30de2a80d\"},{\"blob\":\"73ce2c1ddadde0604ef9b2b39455287b4d8b9a6f\",\"bytes\":1695,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-git-v1/inputs/README.md\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/README.md\",\"sha256\":\"2f148ac76c1840cfd34cfc80307a53e547e7e95217b210dfe8c2f7dcd73b18ea\"},{\"blob\":\"44b57f553644abb9358416b57134cb2ac7131575\",\"bytes\":5746,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-complete-archive-v4/restored-originals/report.json\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/root-original-capture-restoration.json\",\"sha256\":\"80fadfcb35f716bec3db06cab86d483b6f352d2ee9f9d76bb3fc022d570b20d6\"},{\"blob\":\"3678252ba223d2b29df9bc7156a2535ace027b2d\",\"bytes\":734525,\"local_path\":\"/data/heptatorch-26f138-root-signbit97-capture-transport-v4/runner.py\",\"mode\":384,\"path\":\"reports/signbit97_common2662_complete_execution_v1/root-complete-capture-controller.py\",\"sha256\":\"c07bf8553cebcf4e197337ef85ec3945bc68deb94026e71f0fd1549697df099f\"}],\"groups\":[{\"key\":\"signbit\",\"paths\":[\"reports/signbit97_common2662_complete_execution_v1/manifest.json\",\"reports/signbit97_common2662_complete_execution_v1/qualification.json\",\"reports/signbit97_common2662_complete_execution_v1/selection.json\",\"reports/signbit97_common2662_complete_execution_v1/archive.py\",\"reports/signbit97_common2662_complete_execution_v1/archive-source-inverse.json\",\"reports/signbit97_common2662_complete_execution_v1/complete-cas.tar.xz.part-000\",\"reports/signbit97_common2662_complete_execution_v1/complete-cas.tar.xz.part-001\",\"reports/signbit97_common2662_complete_execution_v1/restore.py\",\"reports/signbit97_common2662_complete_execution_v1/root-capture-authority.json\",\"reports/signbit97_common2662_complete_execution_v1/README.md\",\"reports/signbit97_common2662_complete_execution_v1/root-original-capture-restoration.json\",\"reports/signbit97_common2662_complete_execution_v1/root-complete-capture-controller.py\"]}]}")
P=pathlib.Path;root=P(config['root']);root.mkdir(parents=True,exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def gitid(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def whole(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary full original')
 raw=p.read_bytes();b=p.lstat()
 need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns) and len(raw)==a.st_size,'stable complete original')
 return raw,stat.S_IMODE(a.st_mode)
env=dict(os.environ);env['GIT_TERMINAL_PROMPT']='0';env['GIT_CONFIG_NOSYSTEM']='1';env['GIT_CONFIG_GLOBAL']='/dev/null'
def run(name,args,timeout=900):
 proc=subprocess.run(args,env=env,capture_output=True,timeout=timeout)
 for channel in ['stdout','stderr']:(root/(name+'.'+channel)).write_bytes(getattr(proc,channel))
 (root/(name+'.json')).write_bytes(encoded(dict(argv=args,exit_code=proc.returncode,stdout=ident(proc.stdout),stderr=ident(proc.stderr))))
 need(proc.returncode==0,name+' returned '+str(proc.returncode)+': '+proc.stderr.decode(errors='replace'))
 return proc.stdout
database=root/'objects.git'
run('init',['git','init','--bare',str(database)])
run('fetch',['git','-C',str(database),'-c','credential.helper=','-c','http.extraHeader=','fetch','--depth=1','https://github.com/TrillionniumFoundation/HeptaTorch.git',config['commit']])
tree=run('tree',['git','-C',str(database),'ls-tree','-r','-z',config['commit']])
entries={}
for raw in tree.split(b'\0'):
 if not raw:continue
 metadata,path=raw.split(b'\t',1);mode,kind,sha=metadata.decode().split()
 need(mode=='100644' and kind=='blob','ordinary review tree objects')
 entries[path.decode()]=sha
need(entries=={r['path']:r['blob'] for r in config['files']},'exact complete public Git tree')
rows=[]
for i,row in enumerate(config['files']):
 original,mode=whole(P(row['local_path']));need(ident(original)=={k:row[k] for k in ('bytes','sha256')} and gitid(original)==row['blob'],'entire immutable original pin')
 if row.get('mode') is not None:need(mode==row['mode'],'original pinned mode')
 proc=subprocess.run(['git','-C',str(database),'cat-file','blob',row['blob']],env=env,capture_output=True,timeout=120)
 need(proc.returncode==0 and not proc.stderr,'complete fetched Git object read')
 fetched=proc.stdout;need(fetched==original and gitid(fetched)==row['blob'],'every full public Git byte equals original')
 rel=pathlib.PurePosixPath(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'bounded repository object destination')
 dest=root/'repository'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(fetched);dest.chmod(mode)
 reread,rmode=whole(dest);need(reread==original and rmode==mode,'complete stored Git byte and original mode')
 need(whole(P(row['local_path']))==(original,mode),'whole original unchanged after full Git read')
 if dest.suffix=='.py':ast.parse(fetched.decode('utf-8'))
 rows.append(dict(path=row['path'],local_path=row['local_path'],blob=row['blob'],**ident(fetched),mode=mode,complete_original_and_Git_equal=True,complete_restored_mode_equal=True,Git_byte_custody='public Git fetch of explicit immutable review commit; full cat-file object'))
 if (i+1)%20==0:print(json.dumps(dict(stage='complete-public-Git-original-readback',files=i+1,total=len(config['files']))),flush=True)
report=dict(status='PASS_ALL_COMPLETE_ORIGINAL_AND_PUBLIC_GIT_BYTES',files=rows,review_commit=config['commit'],branch_modified=False,native_executed=False,Torch_executed=False,numerical_PASS_transferred=False)
raw=encoded(report);(root/'root-readback.json').write_bytes(raw)
proofs={}
for group in config['groups']:
 proof=dict(status='PASS_ROOT_COMPLETE_GIT_AND_ORIGINAL_READBACK',files=[r for r in rows if r['path'] in group['paths']],parent_complete_readback=ident(raw),complete_parent_files=len(rows),review_commit=config['commit'],native_executed=False,Torch_executed=False,numerical_PASS_transferred=False)
 need(len(proof['files'])==len(group['paths']),'whole group denominator')
 body=encoded(proof);p=root/(group['key']+'-root-readback.json');p.write_bytes(body);proofs[group['key']]=dict(path=str(p),**ident(body))
print(json.dumps(dict(status=report['status'],files=len(rows),proofs=proofs)),flush=True)
