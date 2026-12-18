"""Execute the exact new evidence-ref block against tiny private local Git repos."""
from pathlib import Path
import ast,hashlib,json,os,shutil,signal,subprocess,time,traceback
ROOT=Path(__file__).resolve().parent
source=(ROOT/'publication.py').read_bytes()
assert len(source)==19386 and hashlib.sha256(source).hexdigest()=='6016fc64dd836ff4224080239e80a6b88c38d92dbb570400be4f57cf42241788'
WORK=ROOT/'git-controls-v1';WORK.mkdir(exist_ok=False)
O=WORK/'first-processes';O.mkdir();calls=0
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
tree=ast.parse(source);wanted={'parse_git_tree','put','dump','command'}
functions=[node for node in ast.walk(tree) if isinstance(node,ast.FunctionDef) and node.name in wanted]
assert {node.name for node in functions}==wanted
exec(compile(ast.Module(body=functions,type_ignores=[]),'<exact-complete-source-helper>','exec'))
git_program=shutil.which('git');assert git_program
common=[git_program,'-c','credential.helper=','-c','core.autocrlf=false']
environment=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_AUTHOR_NAME='Deterministic Local Control',GIT_AUTHOR_EMAIL='control@invalid',GIT_COMMITTER_NAME='Deterministic Local Control',GIT_COMMITTER_EMAIL='control@invalid')
for name in list(environment):
 if name.startswith('GIT_TRACE') or name=='GIT_CURL_VERBOSE':environment.pop(name)
origin=WORK/'origin.git';repository=WORK/'client.git'
command('origin-init',['init','--bare','--template=',str(origin)])
old_bytes=b'unchanged original main\n'
old_blob,unused,terminal=command('origin-blob',['--git-dir='+str(origin),'hash-object','-w','--stdin'],old_bytes)
old_blob=old_blob.decode().strip()
old_tree,unused,terminal=command('origin-tree',['--git-dir='+str(origin),'mktree'],('100644 blob '+old_blob+'\toriginal.txt\n').encode())
old_tree=old_tree.decode().strip()
old_commit,unused,terminal=command('origin-commit',['--git-dir='+str(origin),'commit-tree',old_tree],b'Original local control main\n')
old_commit=old_commit.decode().strip()
command('origin-main',['--git-dir='+str(origin),'update-ref','refs/heads/main',old_commit])
command('client-init',['init','--bare','--template=',str(repository)])
command('client-remote',['--git-dir='+str(repository),'remote','add','origin',str(origin)])
uploads={'reports/only-owned/part-000.bin':b'first\x00\xff','reports/only-owned/part-001.bin':b'second','reports/only-owned/index.json':b'{"control_only":true}\n'}
entries=[]
for i,(name,body) in enumerate(sorted(uploads.items())):
 digest=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
 observed,unused,terminal=command('client-blob-'+str(i),['--git-dir='+str(repository),'hash-object','-w','--stdin'],body)
 assert observed.decode().strip()==digest
 entries.append(dict(path=name,sha=digest,mode='100644',type='blob'))
start=source.index(b" evidence_ref='refs/heads/evidence/")
end=source.index(b' for path,(b,meta)in list(snapshots.items()):',start)
import textwrap
block=textwrap.dedent(source[start:end].decode())
result={'main_ref_changed':False,'native_executed':False,'Torch_executed':False}
exec(compile(block,'<exact-evidence-branch-block>','exec'))
assert result['ref_changed'] is True and result['main_ref_changed'] is False and result['ref_change_status']=='confirmed_evidence_success'
main_after,unused,terminal=command('check-original-main',['--git-dir='+str(origin),'rev-parse','refs/heads/main'])
assert main_after.decode().strip()==old_commit
old_after,unused,terminal=command('check-original-tree',['--git-dir='+str(origin),'ls-tree','-r','-z','--full-tree',old_commit])
assert parse_git_tree(old_after)=={'original.txt':('100644','blob',old_blob)}
new_after,unused,terminal=command('check-evidence-tree',['--git-dir='+str(origin),'ls-tree','-r','-z','--full-tree',evidence_ref])
assert parse_git_tree(new_after)=={r['path']:(r['mode'],r['type'],r['sha']) for r in entries}
for i,row in enumerate(entries):
 output,unused,terminal=command('check-remote-whole-'+str(i),['--git-dir='+str(origin),'cat-file','blob',row['sha']])
 assert output==uploads[row['path']]
first_result=dict(result);O=WORK/'second-processes';O.mkdir();result={}
try:exec(compile(block,'<same-exact-evidence-branch-block>','exec'))
except AssertionError as error:
 assert str(error)=='new exact evidence ref must be absent';rejected=str(error)
else:raise AssertionError('existing ref was not rejected')
main_final,unused,terminal=command('check-final-main',['--git-dir='+str(origin),'rev-parse','refs/heads/main'])
assert main_final.decode().strip()==old_commit
report=dict(status='PASS_LOCAL_GIT_EXACT_EVIDENCE_REF_BLOCK',source=pin(source),exact_block=pin(source[start:end]),positive=1,rejected=1,rejection=rejected,original_main_commit=old_commit,original_main_tree=old_tree,entire_original_main_unchanged=True,complete_evidence_tree_equal=True,whole_three_evidence_blobs_retrieved=True,network_used=False,credentials_read_or_changed=False,Git_processes=calls,native_executed=False,Torch_executed=False,actual252_remote_custody_qualified_by_this_control=False)
(ROOT/'local-git-controls-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
