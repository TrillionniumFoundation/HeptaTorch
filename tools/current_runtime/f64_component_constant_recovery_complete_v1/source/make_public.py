"""Assemble immutable complete-recovery public namespace from frozen checkpoints."""
import base64,hashlib,json,os,shutil,stat
from pathlib import Path
P=Path(__file__).resolve().parent.parent
N='tools/current_runtime/f64_component_constant_recovery_complete_v1'
U=P/'repository'/N
S=Path('/workspace/HeptaTorch-component-constant-recovery-publication-v1')
T=Path('/workspace/HeptaTorch-component-constant-reexecution129-checkpoints-v1')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def js(v):return (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def exact_tree(source,target):
 for p in sorted(source.rglob('*')):
  if p.is_file():
   b=p.read_bytes();q=target/p.relative_to(source);write(q,b);q.chmod(stat.S_IMODE(p.stat().st_mode));assert q.read_bytes()==b
def inventory(root):
 return {p.relative_to(root).as_posix():pin(p.read_bytes())for p in sorted(root.rglob('*'))if p.is_file()}
U.mkdir(parents=True,exist_ok=False)
exact_tree(S/'repository/tools/current_runtime/f64_component_constant_recovery_stage1_v1',U/'checkpoints/source-cold')
exact_tree(T/'git-finite284/repository/tools/current_runtime/f64_component_constant_recovery_finite284_v1',U/'checkpoints/finite284')
H=U/'history';H.mkdir();archive=(P/'history-sealed/complete-originals.tar.xz').read_bytes();report=json.loads((P/'history-sealed/report.json').read_bytes());assert pin(archive)==report['archive'];parts=[]
for i,at in enumerate(range(0,len(archive),45000)):
 b=archive[at:at+45000];raw=base64.b64encode(b)+b'\n';name=f'parts/{i:04d}.b64';write(H/name,raw);parts.append({'path':name,**pin(raw),'decoded':pin(b)})
write(H/'archive.json',js({'schema':'heptatorch.cas-checkpoint.v1','parts':parts,'archive':report['archive'],'tar':report['tar'],'index':report['index'],'original_files':report['original_files'],'original_bytes':report['original_bytes']}))
write(H/'verify.py',(T/'checkpoint_verify.py').read_bytes())
for name in ['history-sealed/report.json','history-plan.json','history-restore-report.json']:
 write(H/'observations'/Path(name).name,(P/name).read_bytes())
write(H/'manifest.json',js({'files':[{'path':name,**row}for name,row in inventory(H).items()],'manifest_excluded_from_self':True}))
write(U/'verify.py',(P/'source/verify_complete.py').read_bytes())
for name in ['restore_history.py','make_public.py']:
 write(U/'source'/name,(P/'source'/name).read_bytes())
write(U/'source/seal_integration.py',(S/'source/seal_integration.py').read_bytes())
for name in ['history-restore-control-v1','history-seal-control-v1']:
 exact_tree(P/name,U/'observations'/name)
write(U/'observations/new129-handoff.json',Path('/workspace/HeptaTorch-component-constant-reexecution129-v1/handoff.json').read_bytes())
write(U/'README.md',b'''# F64 component constants: complete new-identity recovery\n\n## One command\n\n```sh\npython3 -I -S -B verify.py --restore /absolute/new/output --replay\n```\n\nUse a fresh directory and at least 1.1 GB free disk. The entry restores every included member and mode, rebuilds the exact source with the original materializer, checks all 31 objects and the original linker/stack records, and consumes every recorded request/response/observation of the new finite populations. It starts no compiler, native tensor process or Torch capture. The source-materializer and offline readers run with their original assertions and numerical comparison policy.\n\n## Implemented scope\n\nThe frozen runtime admits bounded no-AD F64 real/imag component descriptors as constant operands in the existing bounded F64 DAG. Real and imaginary views continue sharing the complex parent's Storage and Version. It retains the actual source/root through graph lifetime, observes Saved-version mismatches, preserves the retained root gradient prefix on the selected failed backward path, and merges private gradient contributions before leaf accumulation. Explicit seed Storage is excluded from reuse. Reuse is based on the monotonically checked descriptor birth ordinal and a bounded storage census, not a reusable slot or direct Version manipulation. A distinct implicit seed may be reused only under its actual creation policy.\n\nThe runtime is 12,271,448 bytes / cfad9bae14b823db1c0bc57b55b80a5729f13508f47c63c7f92b4f1f4a136cf0. The freshly rebuilt native image is 14,196,736 bytes / a35d8f5647928297b438d7c049b50dbb1c6d70ed053b98ebd54d320589c27767. There are 3,816 functions and 32,365 external calls. The original fourteen compiler/linker limits are unchanged. All eight replaced functions, eleven additions, two whole-function moves and complete aggregate/unit/manifest inverses are included.\n\n## New observed results\n\n| Population | Sessions | Complete frames | Result |\n|---|---:|---:|---|\n| Original fixed Torch40 component-constant comparison | 40 | 5,954 | 40/40 strict observations, including Version, Saved failure prefix and cleanup |\n| Existing public component50 | 50 | 2,678 | 50/50 |\n| Existing complex fill44 | 44 | 1,338 | 44/44 and unchanged fixed reference comparison |\n| Existing fill21 boundaries | 21 | 481 | 21/21 |\n| Existing DAG64 | 64 | 8,363 | 64/64 |\n| Existing reduction65 | 65 | 5,030 | 65/65 |\n| Total | 284 | 23,844 | All complete offline readers passed |\n\nThe one original Torch40 reference is preserved completely; it was not recaptured. DAG64 preserves its original older eleven binding files, while reduction65 preserves its own later eleven binding files. Their profiles only bind the actual new image/source/build and copied input paths.\n\n## Failed history and reset boundary\n\nBoth surviving workspace checkpoints are restored as 1,959 exact old members with their original recorded physical ledgers kept separate from the new restore identities. They retain baseline v1/v2 captures 0/40, first candidate capture 39/40 with strict comparison 13/40, and second candidate capture 40/40 with strict comparison 13/40. Earlier compiler/resource failures and their complete streams remain members of those checkpoints.\n\nAn executor reset lost the old final40/129/286 raw-record trees and an unpublished rootfs archive. Those historical observations are explicitly retained as a custody gap. The current source/cold and 284 sessions are new executions with new physical identities; matching bytes do not make them recovered historical executions. The previous two extra analytic sessions are not claimed newly rerun.\n\nThe two surviving gzip backup containers remain locally durable and are identified by full SHA/size/physical restore receipts. This publication contains all their exact members and original indices, not duplicate gzip transport bytes. The `provenance.md` member remains the original source-checkpoint note that said cold execution had not yet happened; the new source/cold and execution records establish the later results separately.\n\n## Qualifications\n\nThese are finite functional observations under the existing valid owner/caller and internal-producer contracts. No source33/original35/default gate, arbitrary-owner theorem, general public-buffer uniqueness or general complex autograd claim is made. Other existing capability refusals remain outside this increment. ROOT alone integrates refs; this capsule is published as an unreferenced commit.\n''')
write(U/'checkpoint-lineage.json',js({'source_cold':{'commit':'4db36c4dc3ef2f8a3d6489f67b6de1e134a73693','namespace':'tools/current_runtime/f64_component_constant_recovery_stage1_v1','files':225,'copy':'checkpoints/source-cold'},'new_records':{'commit':'0c5335505d269c12b728211de1566bcc956be66f','namespace':'tools/current_runtime/f64_component_constant_recovery_finite284_v1','files':32,'copy':'checkpoints/finite284'},'reset_gap_commit':'1b1898af92836864dc3a7d11bf94136dfef7232f','copies_all_full_bytes_identical':True,'ref_updates_performed':False}))
write(U/'manifest.json',js({'schema':'heptatorch.component-constant.complete-recovery.v1','files':inventory(U)}))
rows=[];ledger=[]
for f in sorted(U.rglob('*')):
 if not f.is_file():continue
 b=f.read_bytes();s=f.lstat();rows.append({'path':N+'/'+f.relative_to(U).as_posix(),'source':str(f),**pin(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'mode':'100755'if stat.S_IMODE(s.st_mode)&0o111 else'100644'})
 ledger.append({'path':str(f),'physical':{k:getattr(s,k)for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}})
write(P/'prepared-rows.json',js(rows));write(P/'publication-physical-before.json',js(ledger))
for name in ['git_batch_io.py','upload_batch.js','persist_sdk.js','git_final_io.py','persist_generic.js']:
 b=(S/name).read_text().replace(str(S),str(P)).replace('component_stage1_inflight_sdk','component_complete_inflight_sdk');write(P/name,b.encode())
print(json.dumps({'files':len(rows),'bytes':sum(r['bytes']for r in rows),'root':str(U)}))
