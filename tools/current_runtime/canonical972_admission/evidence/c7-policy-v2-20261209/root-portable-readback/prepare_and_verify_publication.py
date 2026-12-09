from pathlib import Path,PurePosixPath
import hashlib,json,subprocess,sys,time
P=Path('/tmp/heptatorch-canonical972-c7v2-c8-publication-v1');O=Path('/tmp/heptatorch-c7v2-c8-git-publication-v1');O.mkdir();F=O/'files';F.mkdir();PARENT='d2ac8bd35808e9a4e054064bfad9362c1ff3ad44'
sha=lambda b:hashlib.sha256(b).hexdigest();gitsha=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();save=lambda p,o:p.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
manifest_raw=(P/'local-files-manifest.json').read_bytes();assert sha(manifest_raw)=='554cd8b3bfb4824173a039bbd2434d327d93240adddac3fc3e98a1be59dcd073';m=json.loads(manifest_raw);assert len(m['files'])==m['total_files']==184 and sum(x['bytes'] for x in m['files'])==m['total_bytes']==2482271
seen=set()
for r in m['files']:
 rel=PurePosixPath(r['path']);assert not rel.is_absolute() and '..' not in rel.parts and str(rel) not in seen and str(rel)==r['repository_path'];seen.add(str(rel));p=Path(r['local_path']);b=p.read_bytes();assert p.is_file() and not p.is_symlink() and len(b)==r['bytes'] and sha(b)==r['sha256'] and r['mode']=='100644';b.decode();q=F/str(rel);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
groups=[dict(name='c7v2',prefix='tools/current_runtime/canonical972_admission/evidence/c7-policy-v2-20261209',pin='f383d30e3322323735407f2a536ac81a3d75d956d1b360a49eb2865ada73973f',capsules=13,bytes=6089311,source_files=2),dict(name='c8',prefix='tools/current_runtime/canonical972_extensions/evidence/source-admission-20261209',pin='d04abd8335fa1fe70a35fc58b2329dfa677a370f03ce39e92bfea8b1b8974ded',capsules=97,bytes=2809278,source_files=32)]
checks=[]
for g in groups:
 E=F/g['prefix'];Q=E/'root-portable-readback';Q.mkdir();restored=Path('/tmp/heptatorch-'+g['name']+'-source-restored-v1');script=E/'verify_publication.py';argv=[sys.executable,'-I','-S','-B',str(script),'--directory',str(E),'--expected-manifest-sha256',g['pin'],'--repository',str(F),'--restore',str(restored)];t=time.monotonic();r=subprocess.run(argv,capture_output=True);(Q/'stdout').write_bytes(r.stdout);(Q/'stderr').write_bytes(r.stderr);save(Q/'process.json',dict(argv=argv,exit_code=r.returncode,elapsed_seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),actual_local_reader_process=True));assert r.returncode==0 and not r.stderr,r.stderr.decode();report=json.loads(r.stdout);assert report['status']=='PASS_COMPLETE_SOURCE_EVIDENCE_CAPSULE_READBACK' and report['capsules']==g['capsules'] and report['original_bytes']==g['bytes'] and report['source_files_checked']==g['source_files'] and not report['native_or_Torch_executed'] and not report['numeric_qualification_transferred']
 frozen=json.loads((E/'manifest.json').read_bytes());actual=[]
 for row in frozen['capsules']:
  p=restored/row['logical_name'];b=p.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'];actual.append(dict(path=row['logical_name'],bytes=len(b),sha256=sha(b)))
 save(Q/'root-verification.json',dict(schema='heptatorch.root-complete-source-evidence-readback.v1',status='PASS_COMPLETE_STORED_SOURCE_REPORT_BYTES',group=g['name'],original184_publication_files_unchanged=True,original_local_manifest_sha256=sha(manifest_raw),manifest_sha256=g['pin'],complete_entities_restored=g['capsules'],complete_bytes_restored=g['bytes'],source_files_checked=g['source_files'],reader_sha256=sha(script.read_bytes()),all_restored_files_read_back_again=True,restored_files=actual,native_or_Torch_executed=False,numerical_qualification_transferred=False))
 checks.append(dict(group=g['name'],capsules=g['capsules'],bytes=g['bytes'],reader_exit_code=0,root_report_sha256=sha((Q/'root-verification.json').read_bytes()),restored_directory=str(restored)))
 # Retain the exact root copy/verification procedure once, with both groups' pins.
 if g['name']=='c7v2':(Q/'prepare_and_verify_publication.py').write_bytes(Path(__file__).read_bytes())
def row(p):
 b=p.read_bytes();return dict(path=p.relative_to(F).as_posix(),mode='100644',bytes=len(b),sha256=sha(b),git_blob_sha1=gitsha(b))
files=[row(p) for p in sorted(F.rglob('*')) if p.is_file()];ip='validation/publication-indexes/20261209-canonical972-c7v2-c8-complete-source-evidence.json';p=F/ip;p.parent.mkdir(parents=True,exist_ok=True)
save(p,dict(schema='heptatorch.selected-publication-index.v1',parent_commit=PARENT,all_files=files,files_count=len(files),bytes=sum(x['bytes'] for x in files),scope='C7 explicit Half-policy source successor with all34 source gates and preserved zero-frame failure; C8 frozen complete33 source admission, complete snapshots, and exact Threshold page-cleanup metadata adapter. Numerical jobs remain separate.',root_actual_portable_readers=checks,all_original184_publication_files_unchanged=True,complete_restored_entities=110,complete_restored_bytes=8898589,native_or_Torch_executed_by_root=False,source_only=True,numerical_qualification_transferred=False,whole_pytorch_native_closed=0,whole_pytorch_derivatives_closed=0,whole_pytorch_system_contracts_closed=0,whole_goal_status='HOLD'))
files.append(row(p));files.sort(key=lambda x:x['path']);save(O/'local-files-manifest.json',dict(files=files));parts=[];current=[]
for x in files:
 e=dict(path=x['path'],mode='100644',type='blob',content=(F/x['path']).read_text())
 if current and len(json.dumps(current+[e],ensure_ascii=False).encode())>240000:parts.append(current);current=[]
 current.append(e)
if current:parts.append(current)
for i,g in enumerate(parts):save(O/f'content-group-{i:02d}.json',g)
meta=dict(directory=str(O),parent_commit=PARENT,files=len(files),bytes=sum(x['bytes'] for x in files),groups=len(parts),group_bytes=[(O/f'content-group-{i:02d}.json').stat().st_size for i in range(len(parts))],index_path=ip,index_sha256=sha(p.read_bytes()),source_prefixes=sorted({'/'.join(r['path'].split('/')[:3]) for r in files if r['path'].startswith('tools/current_runtime/')}))
save(O/'prepared-metadata.json',meta);print(json.dumps(meta,sort_keys=True))
