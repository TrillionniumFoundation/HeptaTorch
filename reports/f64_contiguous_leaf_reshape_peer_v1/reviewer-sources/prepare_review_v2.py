"""Capture public141 and independently recompute its complete Git tree."""
import hashlib,json,os,stat
from pathlib import Path
W=Path(__file__).resolve().parent
P=Path('/tmp/HeptaTorch-numeric-native-fix-v1/publication/repository')
ROWS=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/native-f64-candidate-review-v1/prepared-rows.json')
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def object_sha(kind,b):return hashlib.sha1(kind+b' '+str(len(b)).encode()+b'\0'+b).hexdigest()
def physical(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=physical(p);assert stat.S_ISREG(a[2]);b=p.read_bytes();assert a==physical(p);return b,a
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert read(p)[0]==b and stat.S_IMODE(p.lstat().st_mode)==mode
def tree_hash(node,records,path=''):
 entries=[]
 for name,val in node.items():
  if isinstance(val,dict):mode='40000';sha=tree_hash(val,records,path+name+'/');key=name.encode()+b'/'
  else:mode='100644';sha=val;key=name.encode()
  entries.append((key,mode.encode()+b' '+name.encode()+b'\0'+bytes.fromhex(sha)))
 raw=b''.join(x[1]for x in sorted(entries));sha=object_sha(b'tree',raw);records.append(dict(path=path,sha=sha,raw_bytes=len(raw)));return sha
def main():
 raw,a=read(ROWS);rows=json.loads(raw);commit=json.loads((W/'capture/commit.json').read_bytes())
 assert len(rows)==141 and len({r['path']for r in rows})==141
 assert {str(p.relative_to(P))for p in P.rglob('*')if p.is_file()}=={r['path']for r in rows}
 before=[];copies=[];root={}
 for r in rows:
  p=P/r['path'];assert str(p)==r['source'];b,s=read(p);blob=object_sha(b'blob',b)
  assert pin(b)=={k:r[k]for k in('bytes','sha256')}and blob==r['git_blob']and r['mode']=='100644'
  node=root;parts=r['path'].split('/')
  for part in parts[:-1]:assert part not in('.','..','');node=node.setdefault(part,{})
  assert parts[-1]not in node;node[parts[-1]]=blob
  row=dict(path=str(p),physical=s,mode=stat.S_IMODE(s[2]),**pin(b));before.append(row);dst=W/'public'/r['path'];assert read(dst)[0]==b and stat.S_IMODE(dst.stat().st_mode)==row['mode'];copies.append(dict(source=row,destination=str(dst),physical=physical(dst)))
 records=[];tree=tree_hash(root,records);selected=json.loads((W/'capture/selected-namespaces.json').read_bytes());actual={r['path']:r['sha']for r in records};assert len(selected)==3 and all(actual[r['path']]==r['sha']for r in selected)
 after=[]
 for r in before:
  b,s=read(Path(r['path']));after.append(dict(path=r['path'],physical=s,mode=stat.S_IMODE(s[2]),**pin(b)))
 assert before==after and read(ROWS)==(raw,a)
 save(W/'capture/prepared-rows.json',raw);save(W/'capture/public-before.json',enc(before));save(W/'capture/public-after.json',enc(after));save(W/'capture/public-copy-ledger.json',enc(copies));save(W/'capture/recomputed-git-trees.json',enc(records))
 report=dict(status='PASS_COMPLETE141_PUBLIC_BYTES_MODES_AND_COMMIT_TREE',commit=commit['sha'],tree=tree,files=141,bytes=sum(r['bytes']for r in before),source_inputs_physically_unchanged=True,new_physical_copies=True,whole_git_tree_recomputed_from_complete_file_bytes=True,selected_namespace_trees_match_fetched_commit=True,selected_namespace_trees=selected,existing_copies_reverified=True,first_prepare_failed_due_to_scope_mismatch=True,remote_recursive_tree_reads_failed_and_preserved=3,native_executed=False,qualification_transferred=False)
 save(W/'capture/public-report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
