import json,hashlib,lzma,base64,os,stat,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-add2281-ci-readback-proof-transport-v2");ROOT.mkdir(exist_ok=False);os.umask(0o077)
(ROOT/"prepare.py").write_text(sys.argv[1])
SOURCE=Path("/data/heptatorch-1b03-add2281-ci-readback-proof-v1/complete.tar.xz")
def stamp(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
before=stamp(SOURCE.lstat());raw=SOURCE.read_bytes()
assert pin(raw)==dict(bytes=4060744,sha256="c2fc1d42065a960630349badbe81c7696ca58ba908dfdd808bbc406916cbf0cc")
v=os.statvfs(ROOT);assert v.f_bavail*v.f_frsize>8*(1<<30)+64*(1<<20)
tar=lzma.decompress(raw);encoded=lzma.compress(tar,filters=[dict(id=lzma.FILTER_LZMA2,preset=6,dict_size=32<<20)])
assert lzma.decompress(encoded)==tar and SOURCE.read_bytes()==raw and stamp(SOURCE.lstat())==before
out=ROOT/"complete.tar.xz";out.write_bytes(encoded);assert out.read_bytes()==encoded
chunks=[];(ROOT/"chunks").mkdir()
for i,start in enumerate(range(0,len(encoded),49152)):
 block=encoded[start:start+49152];text=base64.b64encode(block);p=ROOT/"chunks"/("%05d.b64"%i);p.write_bytes(text)
 assert base64.b64decode(p.read_bytes(),validate=True)==block
 chunks.append(dict(path=str(p),offset=start,raw=pin(block),encoded=pin(text)))
joined=b"".join(Path(r["path"]).read_bytes()for r in chunks)
assert base64.b64decode(joined,validate=True)==encoded
report=dict(status="PASS_IDENTICAL_COMPLETE607_MEMBER_TAR_TRANSPORT",original_archive=dict(path=str(SOURCE),**pin(raw)),
 original_complete_tar=pin(tar),transport_archive=dict(path=str(out),**pin(encoded),git_blob_sha1=hashlib.sha1(b"blob "+str(len(encoded)).encode()+b"\0"+encoded).hexdigest()),
 original_archive_unchanged=True,complete_decompressed_tar_byte_equal=True,all607_original_members_preserved=True,
 chunks=chunks,native_executed=False,Torch_executed=False)
(ROOT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in report.items()if k!="chunks"}),flush=True);print(json.dumps(dict(chunks=len(chunks))),flush=True)
