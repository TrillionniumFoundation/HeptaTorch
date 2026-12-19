"""Publish the already verified complete five-matrix archive with a normal Git push."""
import base64,hashlib,json,os,stat,subprocess,sys,traceback
from pathlib import Path
R=Path('/tmp/HeptaTorch-joint3837-five-complete-publication-H-v2')
E=Path('/tmp/HeptaTorch-joint3837-retain800-five-matrices-complete-evidence-v1')
M=Path('/tmp/HeptaTorch-joint3837-retain800-five-matrices-H-v1')
G=Path('/tmp/HeptaTorch-joint3836-retain800-public-Make-v1/repository')
PREFIX='tests/joint3837_frozen_public_matrices_v1/evidence/complete-originals-v1'
R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,b):
 p=R/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole publication record')
def stable(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary owned original')
 b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))and len(b)==s.st_size,'stable complete original');return b
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw);save('request-payload.json',payload_raw)
need(payload['expected_parent']=='5bfbc622e43ea79b4150072707e97fdaacd9087b','fixed parent publication lease')
env=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_INDEX_FILE=str(R/'publication.index'),GIT_AUTHOR_NAME='HeptaTorch workspace agent',GIT_AUTHOR_EMAIL='heptatorch-agent@users.noreply.github.com',GIT_COMMITTER_NAME='HeptaTorch workspace agent',GIT_COMMITTER_EMAIL='heptatorch-agent@users.noreply.github.com')
counter=0
def git(args,raw=None):
 global counter
 counter+=1;p=subprocess.run(['git',*args],cwd=G,env=env,input=raw,capture_output=True,timeout=1200)
 if p.returncode or args[0]in('fetch','push','ls-remote'):
  tag='%04d-%s'%(counter,args[0]);save(tag+'.stdout',p.stdout);save(tag+'.stderr',p.stderr);save(tag+'.json',dump(dict(argv=['git',*args],exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr))))
 need(p.returncode==0,'git phase '+args[0]+' failed; complete streams retained');return p.stdout
try:
 archive_report=stable(E/'report.json');need(pin(archive_report)==dict(bytes=2473,sha256='255708034fafad2dcf1120c4244c5ec8652af0beaa729665c3f74d74a238a10f'),'complete actual archive report')
 proof=json.loads(archive_report);need(proof['status']=='PASS_ALL_FIVE_MATRIX_ORIGINALS_ARCHIVED_AND_INDEPENDENTLY_VERIFIED'and proof['files']==3257 and proof['total_file_bytes']==849434472,'complete verified archive scope')
 index_raw=stable(E/'complete-index.json');need(pin(index_raw)==dict(bytes=1668585,sha256='3c31c22bb6a6d0a8cdf1ee926f0c70a3d87e352eabe6f90820334728253a5a63'),'entire complete file inventory')
 transport_raw=stable(E/'transport-index.json');need(pin(transport_raw)==dict(bytes=36250,sha256='d8142a37c327a0321b19a77cfade36cb9691158e57f42ad1dcdf653addda7b4f'),'entire actual transport index')
 transport=json.loads(transport_raw);need(len(transport['parts'])==101,'complete101 transport parts')
 original_verification=stable(E/'verification.json');need(pin(original_verification)==dict(bytes=659,sha256='8ff091e80b2761407bbec1b0392b65a1052e22628784484a21a5d6860e5c4641'),'whole independent original archive verification')
 rows=[];decoded_hash=hashlib.sha256();offset=0
 def add(name,raw):
  path=Path(name);need(not path.is_absolute()and '..'not in path.parts,'closed archive repository member')
  raw.decode('utf-8');rows.append(dict(path=PREFIX+'/'+name,raw=raw,**pin(raw),mode='100644'))
 for row in transport['parts']:
  need(row['offset']==offset,'contiguous complete transport')
  raw=stable(E/row['path']);need(pin(raw)==row['encoded'],'entire original encoded part')
  need(raw.endswith(b'\n')and raw.count(b'\n')==1,'canonical complete base64 line')
  b=base64.b64decode(raw[:-1],validate=True);need(pin(b)==row['decoded'],'complete decoded archive part');decoded_hash.update(b);offset+=len(b);add(row['path'],raw)
 need(dict(bytes=offset,sha256=decoded_hash.hexdigest())==transport['archive']==proof['archive']==dict(bytes=52937644,sha256='3d35e8373c74cd0dd1fd0115bc9ee046c7aced8c7983f0a73a5ae695058a61b0'),'whole actual archive reassembly')
 for name,b in [('complete-index.json',index_raw),('transport-index.json',transport_raw),('archive-report.json',archive_report),('verification.json',original_verification)]:add(name,b)
 restorer=stable(E/'restore.py');need(pin(restorer)==dict(bytes=3360,sha256='5b64f7e1f4915dd4b6f4b391b664e6bebd52ae2b0b3b51a0f5c29c15a97194b5'),'whole unchanged original archive restorer');add('restore.py',restorer)
 for p in sorted((E/'verification-control').iterdir()):
  if p.is_file():add('verification-control/'+p.name,stable(p))
 for relative,expected in [('report.json',dict(bytes=10575,sha256='cefe14de24fdaa6256565760fc06e21e4d6df8930e20e4323fefed4b6d7f2066')),('actual/report.json',dict(bytes=27714,sha256='20c2b75b45d6ff22a9ddf5165715d3b1e0ca3796bf635a76535780dffdcbb862'))]:
  b=stable(M/relative);need(pin(b)==expected,'complete actual five-matrix report '+relative);add('actual-records/'+relative,b)
 for tag,jobid in [('actual','1a28e86342f-774e-8bb4'),('archive','1a28ea272ec-774e-8ccb')]:
  job=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs')/jobid
  for name in ('request.json','started.json','exit.json','exit.witness.json','stdout.log','stderr.log'):add(tag+'-authority/'+name,stable(job/name))
 failed=Path('/tmp/HeptaTorch-joint3837-five-complete-publication-H-v1')
 add('publication-failure-v1/failure.json',stable(failed/'failure.json'))
 failed_job=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28ec12cd4-774e-8dea')
 for name in ('request.json','started.json','exit.json','exit.witness.json','stdout.log','stderr.log'):add('publication-failure-v1/'+name,stable(failed_job/name))
 add('publication-failure-v1/basis-publisher.py',payload['basis_publisher'].encode())
 add('publication-failure-v1/whole-path-fix-inverse.json',dump(payload['whole_inverse']))
 controller=payload['controller_source'].encode();need(pin(controller)==payload['controller_pin'],'whole reviewed publisher');add('publish_complete_archive.py',controller)
 readme=b'''# Complete joint3837 five-matrix originals

This package contains all3257 actual original files (849434472 bytes) bound to the3837 source e8565547 and native image c201ef5f. The archive includes every complete numerical report, raw public frame, frozen reference, consumer source and admitted native input. The original five matrices contain176 cases. All four exact numerical comparisons and all88 boundary transactions pass under the original consumers and budgets.

The101 complete base64 transport parts reconstruct the52937644-byte XZ archive. Run the unchanged restore.py with python3 -I -S -B, --transport-root pointing here, and --output pointing to a new directory; --verify-only checks every archive member and mode without extracting. The original archive verification and actual H authorities are preserved. Restored objects have new physical identities and require their own admission before execution.

This finite result applies to3837. The3838 incoming-counter successor and the original35/full PyTorch contracts require their corresponding complete qualification.
''';add('README.md',readme)
 seen=set()
 for row in rows:
  need(row['path']not in seen,'unique complete publication paths');seen.add(row['path'])
 for row in rows:
  row['git_blob']=git(['hash-object','-w','--stdin'],row['raw']).decode().strip()
 manifest=dict(schema='heptatorch.immutable-publication-manifest.v1',scope='Complete actual3837 five-matrix archive:3257 originals,176 finite cases; successor and original35 qualification not transferred',files=[{k:r[k]for k in('path','bytes','sha256','git_blob','mode')}for r in rows])
 add('publication-manifest.json',dump(manifest));rows[-1]['git_blob']=git(['hash-object','-w','--stdin'],rows[-1]['raw']).decode().strip();seen.add(rows[-1]['path'])
 git(['fetch','--filter=blob:none','--no-tags','--depth=1','origin','main']);parent=git(['rev-parse','FETCH_HEAD']).decode().strip();need(parent==payload['expected_parent'],'exact current main lease')
 git(['read-tree',parent]);git(['update-index','--index-info'],b''.join(('100644 '+r['git_blob']+'\t'+r['path']+'\n').encode()for r in rows));tree=git(['write-tree','--missing-ok']).decode().strip()
 commit=git(['commit-tree',tree,'-p',parent],b'Preserve complete3837 five-matrix originals and independent archive verification\n').decode().strip()
 changes=git(['diff-tree','--no-commit-id','--name-status','-r',parent,commit]).decode().splitlines();need({line for line in changes}=={'A\t'+p for p in seen}and len(changes)==len(rows),'exact complete additive change set')
 for row in rows:need(git(['cat-file','blob',commit+':'+row['path']])==row['raw'],'whole committed original readback '+row['path'])
 save('prepared.json',dump(dict(parent=parent,commit=commit,files=len(rows),bytes=sum(r['bytes']for r in rows),manifest=pin(rows[-1]['raw']),all_complete_committed_readbacks=True)))
 print(json.dumps(dict(phase='complete-originals-committed-readback',parent=parent,commit=commit,files=len(rows))),flush=True)
 git(['push','--porcelain','origin',commit+':refs/heads/main']);remote=git(['ls-remote','origin','refs/heads/main']).decode().split();need(remote==[commit,'refs/heads/main'],'whole ordinary remote head')
 report=dict(status='PASS_COMPLETE_ARCHIVE_NORMAL_PUSHED',parent=parent,commit=commit,files=len(rows),bytes=sum(r['bytes']for r in rows),original_files=3257,original_bytes=849434472,archive=proof['archive'],complete_committed_readbacks=len(rows),force=False,worktree_modified=False,native_executed=False,Torch_executed=False)
 save('report.json',dump(report));print(json.dumps(report,sort_keys=True),flush=True)
except BaseException:
 save('failure.json',dump(dict(status='FAIL_COMPLETE_ARCHIVE_PUBLICATION',error=traceback.format_exc())));raise
