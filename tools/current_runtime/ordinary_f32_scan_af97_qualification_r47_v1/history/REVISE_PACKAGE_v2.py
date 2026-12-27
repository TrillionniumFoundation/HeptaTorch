import hashlib,json,os,pathlib,shutil,stat,sys
q=json.load(sys.stdin)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def read(p):
 b=pathlib.Path(p['path']).read_bytes();need(all(pin(b)[k]==p[k] for k in ('bytes','sha256')),'pin '+p['path']);return b
def js(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'copy readback');return {'path':str(p),**pin(b)}
PF=json.loads(read(q['old_package_files']));old=pathlib.Path(q['old_root']);out=pathlib.Path(q['output'])
F=q['failure'];A=F['api_status'];need(A['state']=='failed' and A['exit_code']==1 and A['output_complete'] and A['output_durable'] and not A['timed_out'],'preserve first full1')
raw={name:pathlib.Path(F['job_dir'],name).read_bytes() for name in ('request.json','stdin.bin','stdout.log','stderr.log','exit.json','exit.witness.json')}
E=json.loads(raw['exit.json']);W=json.loads(raw['exit.witness.json']);need(all(A[k]==v for k,v in E.items()),'API and original exit')
need(W['job_id']==E['job_id']==A['job_id'] and W['launch_nonce']==E['launch_nonce']==A['launch_nonce'] and W['exit_sha256']==pin(raw['exit.json'])['sha256'],'failure witness')
need(raw['stdout.log']==b'' and raw['stderr.log'].endswith(b"KeyError: 'state'\n"),'exact failure retained')
for stream,name in (('stdout','stdout.log'),('stderr','stderr.log')):
 x=F['api_read'][stream];need(x['offset']==0 and x['eof'] and bytes.fromhex(x['bytes_hex'])==raw[name],'failure API stream')
rev=q['revision'];v=rev['verifier'];x=v['whole_before']
for edit in v['edits']:need(x.count(edit['before'])==1,'unique forward');x=x.replace(edit['before'],edit['after'],1)
need(x==v['whole_after'],'verifier forward')
for edit in reversed(v['edits']):need(x.count(edit['after'])==1,'unique inverse');x=x.replace(edit['after'],edit['before'],1)
need(x==v['whole_before'],'verifier inverse')
need(pin(x.encode())['sha256']==v['before']['sha256'] and pin(v['whole_after'].encode())['sha256']==v['after']['sha256'],'whole verifier pins')
out.mkdir(parents=True,exist_ok=False)
for row in PF['files']:
 rel=row['package_relative_path'];p=pathlib.Path(row['path']);b=p.read_bytes();need(pin(b)=={k:row[k] for k in ('bytes','sha256','git_blob_sha1')},'frozen v1 '+rel)
 if rel not in ('LOCK.json','PACKAGE_MANIFEST.json'):save(out/rel,q['changes'].get(rel,b.decode()).encode())
save(out/'history/verify_records_v1.py',v['whole_before'].encode())
for name in ('LOCK.json','PACKAGE_MANIFEST.json'):save(out/'history'/('v1_'+name),(old/name).read_bytes())
failure={'schema':'heptatorch.af97.packaging-first-failure.v1','job_id':A['job_id'],'nonce':A['launch_nonce'],'api_status':A,'api_read':F['api_read'],'whole_six_utf8':{name:b.decode() for name,b in raw.items()},'six':{name:{'path':str(pathlib.Path(F['job_dir'],name)),**pin(b)} for name,b in raw.items()},'original_launch':F['original_launch'],'original_package_files':q['old_package_files'],'native_executed':False,'archive_bytes_unchanged':True}
save(out/'PACKAGING_V1_FAILURE.json',js(failure));save(out/'PACKAGING_REVISION.json',js(rev))
rows=[]
for p in sorted(out.rglob('*')):
 if not p.is_file():continue
 b=p.read_bytes();b.decode();need(len(b)<=900000,'UTF8 chunk max');rows.append({'path':p.relative_to(out).as_posix(),**pin(b)})
rows.sort(key=lambda x:x['path'])
manifest={'schema':'heptatorch.af97.qualification-records.package.v1','namespace':q['namespace'],'files':rows};MP=save(out/'PACKAGE_MANIFEST.json',js(manifest))
by={r['path']:r for r in rows};ident=lambda p:{k:p[k] for k in ('bytes','sha256')}
lock={'schema':'heptatorch.af97.qualification-records.lock.v1','physical_files':len(rows)+2,'package_manifest':ident(MP),'streams':ident(by['STREAMS.json']),'qualification':ident(by['QUALIFICATION.json']),'record_verification_only':True,'native_execution':False}
LP=save(out/'LOCK.json',js(lock));rows.extend([{'path':'PACKAGE_MANIFEST.json',**{k:MP[k] for k in ('bytes','sha256','git_blob_sha1')}},{'path':'LOCK.json',**{k:LP[k] for k in ('bytes','sha256','git_blob_sha1')}}]);rows.sort(key=lambda x:x['path'])
tree={}
for r in rows:
 here=tree;parts=r['path'].split('/')
 for k in parts[:-1]:here=here.setdefault(k,{})
 here[parts[-1]]=r['git_blob_sha1']
def tree_sha(t):
 raw=b''
 for name,v in sorted(t.items(),key=lambda x:(x[0]+('/' if isinstance(x[1],dict) else '')).encode()):
  folder=isinstance(v,dict);s=tree_sha(v) if folder else v
  raw+=(b'40000' if folder else b'100644')+b' '+name.encode()+b'\0'+bytes.fromhex(s)
 return hashlib.sha1(b'tree '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
files=[]
for i,r in enumerate(rows):
 p=out/r['path'];b=p.read_bytes();need(pin(b)=={k:r[k] for k in ('bytes','sha256','git_blob_sha1')},'final pin')
 size=len(json.dumps({'repository_full_name':'TrillionniumFoundation/HeptaTorch','encoding':'utf-8','content':b.decode()},ensure_ascii=False).encode());need(size<16777216,'Git request')
 files.append({'index':i,'path':str(p),'package_relative_path':r['path'],'repo_relative_path':q['namespace']+'/'+r['path'],**{k:r[k] for k in ('bytes','sha256','git_blob_sha1')},'create_blob_request_json_bytes':size})
meta=pathlib.Path(q['metadata_output']);PFP=save(meta/'PACKAGE_FILES.json',js({'namespace':q['namespace'],'package_root':str(out),'file_count':len(files),'total_bytes':sum(x['bytes'] for x in files),'expected_namespace_tree_sha1':tree_sha(tree),'files':files}))
R={'status':'SCHEMA_REVISED_PACKAGE_FROZEN_PENDING_ACTUAL_CLI','files':len(files),'bytes':sum(x['bytes'] for x in files),'expected_namespace_tree_sha1':tree_sha(tree),'package_files':PFP,'manifest':MP,'lock':LP,'all_original_archive_chunks_byte_identical':True,'old_failure_preserved':True,'maximum_create_blob_request_json_bytes':max(x['create_blob_request_json_bytes'] for x in files),'native_executed':False}
RP=save(meta/'PACKAGE_REPORT.json',js(R));print(json.dumps({'report':RP,**R},sort_keys=True),flush=True)
