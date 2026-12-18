"""Use an isolated evidence ref for ordinary Git upload, then independently CAS main."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'evidence-v2';OUT.mkdir(exist_ok=False)
original=(ROOT/'publication.py').read_bytes()
assert len(original)==20162 and hashlib.sha256(original).hexdigest()=='6528ede0ecb166c985a47f497c2406a4b10def39ef6cce1b4dcca21d50ee03b7'
data=original;edits=[]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def replace(old,new):
 global data
 a=old.encode();b=new.encode();assert data.count(a)==1
 at=data.index(a);edits.append(dict(offset=at,old=old,new=new));data=data[:at]+b+data[at+len(a):]
replace("O=Path('/tmp/heptatorch-branch252-native2962-complete-git-c10d-v1')","O=Path('/tmp/heptatorch-branch252-native2962-complete-git-c10d-v2')")
replace("result=dict(schema='heptatorch.branch252-native2962.complete-publication.v1',status='FAIL',entries=[],native_executed=False,Torch_executed=False,ref_changed=False)","result=dict(schema='heptatorch.branch252-native2962.evidence-publication.v2',status='FAIL',entries=[],native_executed=False,Torch_executed=False,ref_changed=False,main_ref_changed=False)")
start=data.index(b' succeeded=False\n')
end=data.index(b' for path,(b,meta)in list(snapshots.items()):',start)
replacement=''' evidence_ref='refs/heads/evidence/branch252-native2962-complete-originals-c10d-v2'
 result['target_ref']=evidence_ref
 observed,stderr,terminal=command('evidence-ref-admission',['--git-dir='+str(repository),'ls-remote','--exit-code','origin',evidence_ref],limit=120,permit_failure=True)
 assert not terminal['timed_out'] and terminal['exit_code']==2 and observed==b'','new exact evidence ref must be absent'
 command('evidence-empty-index',['--git-dir='+str(repository),'read-tree','--empty'])
 index_body=b''.join(('%s %s\\t%s\\n'%(row['mode'],row['sha'],row['path'])).encode()for row in entries)
 command('evidence-index',['--git-dir='+str(repository),'update-index','--index-info'],index_body)
 stdout,unused,terminal=command('evidence-write-tree',['--git-dir='+str(repository),'write-tree'])
 tree=stdout.decode().strip();assert len(tree)==40
 listing,unused,terminal=command('evidence-complete-tree',['--git-dir='+str(repository),'ls-tree','-r','-z','--full-tree',tree])
 assert parse_git_tree(listing)=={row['path']:(row['mode'],row['type'],row['sha'])for row in entries},'all and only the exact frozen evidence blobs'
 result['complete_owned_evidence_tree_verified']=True
 message=b'Preserve complete native252 immutable original corpus on isolated evidence ref\\n\\nThis is transport only; main is unchanged. All fixed archive members and whole local blobs were read. Independent main CAS and complete remote readback remain required.\\n'
 stdout,unused,terminal=command('evidence-commit',['--git-dir='+str(repository),'commit-tree',tree],message)
 commit=stdout.decode().strip();assert len(commit)==40
 result.update(prepared_commit=commit,tree=tree,ref_change_status='evidence_publication_requested')
 dump(O/'evidence-publication-intent.json',result)
 stdout,stderr,terminal=command('evidence-push',['--git-dir='+str(repository),'push','--porcelain','origin',commit+':'+evidence_ref],limit=300,permit_failure=True)
 if terminal['exit_code']!=0 or terminal['timed_out']:
  result['ref_change_status']='unknown_or_failed_requires_original_evidence_intent_reconciliation'
  raise AssertionError(('ordinary Git evidence push requires original-intent reconciliation',terminal))
 result.update(ref_changed=True,ref_change_status='confirmed_evidence_success',commit=commit,push_terminal=terminal,main_ref_changed=False)
'''
replace(data[start:end].decode(),replacement)
replace("status='PASS_STANDARD_GIT_PUSH_COMPLETE_NATIVE252_ORIGINALS_PENDING_INDEPENDENT_REMOTE_READBACK'","status='PASS_STANDARD_GIT_EVIDENCE_PUSH_COMPLETE_NATIVE252_PENDING_MAIN_CAS_AND_INDEPENDENT_REMOTE_READBACK'")
back=data
for e in reversed(edits):
 at=e['offset'];new=e['new'].encode();assert back[at:at+len(new)]==new
 back=back[:at]+e['old'].encode()+back[at+len(new):]
assert back==original
forward=original
for e in edits:
 at=e['offset'];old=e['old'].encode();assert forward[at:at+len(old)]==old
 forward=forward[:at]+e['new'].encode()+forward[at+len(old):]
assert forward==data
compile(data,'publication-evidence.py','exec')
def bodies(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.FunctionDef)}
assert bodies(data)==bodies(original),'every complete helper, archive admission and git capture function unchanged'
a=original[original.index(b' import tempfile\n'):original.index(b' import os,signal\n')]
b=data[data.index(b' import tempfile\n'):data.index(b' import os,signal\n')]
assert a==b
proof=dict(status='PASS_EVIDENCE_TRANSPORT_WHOLE_SOURCE_INVERSE',original=pin(original),derived=pin(data),edits=edits,whole_reverse=True,whole_forward=True,all_helper_bodies_unchanged=True,complete_archive_admission_block_unchanged=True,main_mutation_in_this_program=False,native_executed=False,Torch_executed=False)
(OUT/'publication.py').write_bytes(data)
(OUT/'whole-source-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
payload=json.loads((ROOT/'payload.json').read_bytes());payload['program']=data.decode()
proofs=payload['source_proof']
proofs['evidence-v2/whole-source-inverse.json']=(OUT/'whole-source-inverse.json').read_text()
proofs['evidence-v2/derive-evidence.py']=Path(__file__).read_text()
proofs['failed-main-fetch/program.py']=original.decode()
proofs['failed-main-fetch/payload.json']=(ROOT/'payload.json').read_text()
for name in ('report.json','attempt-00-fetch.stderr','attempt-00-fetch.stdout','attempt-00-fetch.terminal.json'):
 proofs['failed-main-fetch/'+name]=(ROOT/'failed-originals'/name).read_text()
for name in ('request.json','launch.json','terminal.json','streams.json'):
 proofs['failed-main-fetch/original-'+name]=(ROOT/name).read_text()
payload['readme']+='\n## Transport reconciliation\n\nThe first ordinary Git main fetch failed with curl56 connection reset and truncated sideband at197.691seconds. It exited128 before any ref publication was requested; the original failure, program and all captured logs remain in the frozen first directory. Its full small failure receipts are included here. The successor uses the same gh credentials and ordinary Git protocol to push only these bounded immutable blobs to an independently named evidence ref. It does not fetch or alter main. A separately verified fresh-main base tree/CAS and whole remote readback are required before final publication. No unknown numerical job is replayed.\n'
encoded=(json.dumps(payload,sort_keys=True,indent=2)+'\n').encode();assert len(encoded)<1<<20
(OUT/'payload.json').write_bytes(encoded)
print(json.dumps(dict(status=proof['status'],source=pin(data),payload=pin(encoded),edits=len(edits),native_executed=False,Torch_executed=False),sort_keys=True))
