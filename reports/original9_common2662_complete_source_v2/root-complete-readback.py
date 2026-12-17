import ast,hashlib,json,os,pathlib,stat,subprocess
bootstrap=json.loads("{\"root\":\"/data/heptatorch-26f138-root-source472-half47v4-git483-readback-v1\",\"commit\":\"b87d5d9d5ef9a01c07f895f7e1e13d5924a8eb8c\",\"request_blob\":\"17ff2b33485d7d90ed2d783d782e072c65d2e651\",\"request_path\":\"root-public-readback-request.json\",\"expected_files\":483}")
P=pathlib.Path;root=P(bootstrap['root']);root.mkdir(parents=True,exist_ok=False)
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
database=root/'objects.git';run('init',['git','init','--bare',str(database)])
run('fetch',['git','-C',str(database),'-c','credential.helper=','-c','http.extraHeader=','fetch','--depth=1','https://github.com/TrillionniumFoundation/HeptaTorch.git',bootstrap['commit']])
request=run('request',['git','-C',str(database),'cat-file','blob',bootstrap['request_blob']])
need(gitid(request)==bootstrap['request_blob'],'entire immutable connector-verified input manifest')
config=json.loads(request);need(len(config['files'])==bootstrap['expected_files'],'exact original source file denominator')
(root/'request.json').write_bytes(request)
tree=run('tree',['git','-C',str(database),'ls-tree','-r','-z',bootstrap['commit']]);entries={}
for raw in tree.split(b'\0'):
 if not raw:continue
 metadata,path=raw.split(b'\t',1);mode,kind,sha=metadata.decode().split()
 need(mode=='100644' and kind=='blob','ordinary review tree objects');entries[path.decode()]=sha
expected={r['path']:r['blob'] for r in config['files']};expected[bootstrap['request_path']]=bootstrap['request_blob']
need(entries==expected and len(expected)==bootstrap['expected_files']+1,'exact complete public Git tree with one whole input manifest')
rows=[]
for i,row in enumerate(config['files']):
 original,mode=whole(P(row['local_path']));need(ident(original)=={k:row[k] for k in ('bytes','sha256')} and gitid(original)==row['blob'],'entire immutable original pin')
 if row.get('mode') is not None:need(mode==row['mode'],'original pinned mode')
 proc=subprocess.run(['git','-C',str(database),'cat-file','blob',row['blob']],env=env,capture_output=True,timeout=120)
 need(proc.returncode==0 and not proc.stderr,'complete fetched Git object read');fetched=proc.stdout
 need(fetched==original and gitid(fetched)==row['blob'],'every full public Git byte equals original')
 rel=pathlib.PurePosixPath(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'bounded full repository path')
 dest=root/'repository'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(fetched);dest.chmod(mode)
 need(whole(dest)==(original,mode) and whole(P(row['local_path']))==(original,mode),'whole Git byte/original mode and unchanged complete original')
 if dest.suffix=='.py':ast.parse(fetched.decode('utf-8'))
 rows.append(dict(path=row['path'],local_path=row['local_path'],blob=row['blob'],**ident(fetched),mode=mode,complete_original_and_Git_equal=True,complete_restored_mode_equal=True,Git_byte_custody='public Git fetch of explicit immutable review commit; full cat-file object'))
 if (i+1)%40==0:print(json.dumps(dict(stage='complete-public-Git-original-readback',files=i+1,total=len(config['files']))),flush=True)
report=dict(status='PASS_ALL_COMPLETE_ORIGINAL_AND_PUBLIC_GIT_BYTES',files=rows,review_commit=bootstrap['commit'],request=dict(blob=bootstrap['request_blob'],**ident(request)),branch_modified=False,native_executed=False,Torch_executed=False,numerical_PASS_transferred=False)
raw=encoded(report);(root/'root-readback.json').write_bytes(raw);proofs={}
for group in config['groups']:
 proof=dict(status='PASS_ROOT_COMPLETE_GIT_AND_ORIGINAL_READBACK',files=[r for r in rows if r['path'] in group['paths']],parent_complete_readback=ident(raw),complete_parent_files=len(rows),review_commit=bootstrap['commit'],request=report['request'],native_executed=False,Torch_executed=False,numerical_PASS_transferred=False)
 need(len(proof['files'])==len(group['paths']),'whole group denominator')
 body=encoded(proof);p=root/(group['key']+'-root-readback.json');p.write_bytes(body);proofs[group['key']]=dict(path=str(p),blob=gitid(body),**ident(body))
print(json.dumps(dict(status=report['status'],files=len(rows),proofs=proofs)),flush=True)
