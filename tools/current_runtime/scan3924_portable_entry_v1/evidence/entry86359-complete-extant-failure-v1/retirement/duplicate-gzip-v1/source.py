from pathlib import Path
import base64,hashlib,json,os,stat
P=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4-portable-v1')
V=Path('/run/heptatorch-scan3924-tracked-leaf-portable-v4')
A=P/'entry86359-complete-extant-archive-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
idx=json.loads((A/'transport-index.json').read_bytes())
target=A/'complete-extant-originals.tar.gz';s=target.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
raw=target.read_bytes();assert pin(raw)==idx['archive']and ident(target.lstat())==ident(s)
restored=V/'entry86359-independent-recovery-v2/reconstructed.tar.gz'
assert restored.read_bytes()==raw
rows=json.loads((P/'entry86359-publication-v1/prepared-rows.json').read_bytes());assert all(r['source']!=str(target)for r in rows)
terminal=json.loads((P/'entry86359-independent-recovery-control-v2/terminal.json').read_bytes());assert terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['forced_cleanup']
offset=0;parts=[]
for r in idx['parts']:
 q=A/r['path'];b=q.read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')}
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob']
 c=base64.b64decode(b,validate=True);assert base64.b64encode(c)==b and pin(c)==r['decoded']and r['offset']==offset and raw[offset:offset+len(c)]==c
 offset+=len(c);parts.append(dict(path=str(q),**pin(b)))
assert offset==len(raw)and len(parts)==1241
before=dict(schema='entry86359.duplicate-compressed-file-retirement.v1',target=str(target),original_identity=ident(s),pin=pin(raw),parts=parts,independently_restored_duplicate=str(restored),independent_restore_terminal=terminal,whole_transport_equals_entire_gzip=True,publication_sources_exclude_duplicate_gzip=True,all_consumers_completed=True,reason='Shared persistent disk ENOSPC; complete canonical transport remains persistent and independently reconstructed.',qualification_granted=False)
stage=V/'entry86359-duplicate-gzip-retirement-v1';stage.mkdir(exist_ok=False);save(stage/'before.json',enc(before))
assert ident(target.lstat())==ident(s)and target.read_bytes()==raw
target.unlink();assert not target.exists()
O=P/'entry86359-duplicate-gzip-retirement-v1';O.mkdir(exist_ok=False)
save(O/'before.json',(stage/'before.json').read_bytes())
save(O/'source.py',Path(__file__).read_bytes())
report=dict(status='PASS_RETIRED_ONLY_LOSSLESS_DUPLICATE_GZIP',removed_file=str(target),freed_bytes=len(raw),archive_identity=pin(raw),transport_parts_retained=1241,whole_parts_and_reconstructed_gzip_equal=True,case_originals_changed=False,source_changed=False,qualification_granted=False,before=pin((stage/'before.json').read_bytes()))
save(O/'report.json',enc(report));print(json.dumps(report,sort_keys=True))

