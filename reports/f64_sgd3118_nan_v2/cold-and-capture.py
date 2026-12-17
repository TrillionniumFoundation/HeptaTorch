import pathlib,json,hashlib,os,importlib.util,inspect,sys,zipfile,stat
R=pathlib.Path('/tmp/heptatorch-f64sgd3118-r59-nan-v2')
OLD=pathlib.Path('/tmp/heptatorch-sgd3118-r59-cold-restored-v1')
def pin(p):
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return dict(bytes=p.stat().st_size,sha256=h)
manifest=json.loads(pathlib.Path('/tmp/heptatorch-sgd3118-r59-library-v1/HeptaTorch_F64SGD3118_CompleteCold_r58_v1.members.json').read_bytes())
rows={x['path']:x for x in manifest['members']};copies=[]
selected=['parent3112.hepta','toolchain/stack-module-compiler','toolchain/stack-linker-session']+[x for x in rows if x.startswith('repository/')]
for rel in selected:
 src=OLD/rel;p=R/rel;wanted={k:rows[rel][k] for k in ('bytes','sha256')};assert pin(src)==wanted
 p.parent.mkdir(parents=True,exist_ok=True)
 with src.open('rb') as a,p.open('xb') as b:
  while data:=a.read(1048576):b.write(data)
 os.chmod(p,rows[rel]['mode']);assert pin(p)==pin(src)==wanted and p.stat().st_ino!=src.stat().st_ino
 copies.append(dict(original=str(src),copy=str(p),mode=rows[rel]['mode'],**wanted))
(R/'cold-input-copies.json').write_text(json.dumps(copies,sort_keys=True,indent=2)+'\n')
spec=importlib.util.spec_from_file_location('canonical9586',R/'process.py');P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
authority=R/'cold-process';authority.mkdir();cmd=[sys.executable,'-I','-S','-B',str(R/'source/build.py'),'--project',str(R/'repository'),'--parent',str(R/'parent3112.hepta'),'--compiler',str(R/'toolchain/stack-module-compiler'),'--linker-image16',str(R/'toolchain/stack-linker-session'),'--output',str(R/'paired'),'--timeout','900']
(R/'cold-request.json').write_text(json.dumps(dict(argv=cmd,cwd=str(R),timeout_seconds=1800),sort_keys=True,indent=2)+'\n')
inspect.signature(P.execute).bind(cmd,authority,1800,cwd=R,mirror_stderr=True);receipt=P.execute(cmd,authority,1800,cwd=R,mirror_stderr=True)
assert receipt['argv']==cmd and receipt['started'] and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and not receipt.get('terminated_process_groups') and not receipt.get('cleanup_errors')
(R/'cold-terminal.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
if receipt['exit_code']!=0:raise SystemExit(receipt['exit_code'])
p=json.loads((R/'paired/report.json').read_bytes());assert p['status']=='PASS_F64_SGD3118_PAIRED_COLD_BUILD_ONLY' and p['functions']==3118 and p['source']==dict(bytes=10185161,sha256='8f46dc86faf40d79d34c43b263d5468b9c0870f9174ac147782a9987c6beb381')
assert p['paired_artifacts']==184 and p['complete_products_identical'] and all(x['units']==59 for x in p['builds'].values())
summary=dict(status='PASS_SGD3118_QUIET_PARAMETER_SUCCESSOR_DOUBLE_COLD_ONLY',source=p['source'],native=dict(bytes=(R/'paired/native-first/heptatorch').stat().st_size,sha256=p['native_sha256']),units=59,products_each=184,pair_report=pin(R/'paired/report.json'),numerical_executed=False)
(R/'cold-summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary),flush=True)
A=pathlib.Path('/tmp/HeptaTorch_F64SGD3118_NaN_Successor_CompleteCold_r59_v2.zip');members=[]
with zipfile.ZipFile(A,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for p in sorted(x for x in R.rglob('*') if x.is_file()):
  a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();row=dict(path=p.relative_to(R).as_posix(),mode=stat.S_IMODE(a.st_mode),**pin(p));z.write(p,row['path']);assert pin(p)=={k:row[k] for k in ('bytes','sha256')};members.append(row)
with zipfile.ZipFile(A) as z:
 assert len(z.infolist())==len(members)
 for row in members:
  b=z.read(row['path']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'] and stat.S_IMODE(z.getinfo(row['path']).external_attr>>16)==row['mode']
report=dict(status='PASS_COMPLETE_COLD_ARCHIVE_READBACK',schema='heptatorch.complete-cold-archive.v1',files=len(members),original_bytes=sum(x['bytes'] for x in members),archive=pin(A),members=members,all_CRC_SHA256_modes_verified=True)
M=A.with_suffix('.members.json');M.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='members'}),flush=True)
