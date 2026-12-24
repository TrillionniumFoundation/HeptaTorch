#!/usr/bin/env python3
"""Restore the complete recorded source, cold-build and Saved24 evidence bytes."""
import argparse,base64,hashlib,io,json,os,pathlib,stat,sys,tarfile
P=pathlib.Path(__file__).absolute().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink(),str(p);b=p.read_bytes();z=p.lstat();assert(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
idx=json.loads(read(P/"INPUTS.json",a.inputs_sha256));actual=sorted(p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file());assert actual==sorted(["INPUTS.json"]+list(idx["files"]))
for n,e in idx["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(P/n,e)
M=json.loads(read(P/"EVIDENCE.json"));parts=[]
for row in M["archive"]["parts"]:
 raw=read(P/row["file"],row);payload=base64.b64decode(raw,validate=False);assert pin(payload)==row["decoded"];assert base64.b64encode(payload)+b"\n"==raw;parts.append(payload)
packed=b"".join(parts);assert pin(packed)=={k:M["archive"][k]for k in("bytes","sha256")}
O=pathlib.Path(a.output).absolute();assert not O.exists()and O!=P and O not in P.parents and P not in O.parents;assert not any(p.is_symlink()for p in O.parents);O.mkdir(parents=True,mode=0o700)
seen=set();total=0
with tarfile.open(fileobj=io.BytesIO(packed),mode="r:xz")as tf:
 for member in tf:
  name=member.name;path=pathlib.PurePosixPath(name);assert member.isfile()and name not in seen and name in M["files"]and not path.is_absolute()and".."not in path.parts and all(s not in("",".")for s in path.parts)
  expected=M["files"][name];assert member.size==expected["bytes"]and member.mode==expected["mode"];f=tf.extractfile(member);assert f is not None;b=f.read();assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
  p=O.joinpath(*path.parts);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as w:assert w.write(b)==len(b)
  os.chmod(p,expected["mode"]);read(p,expected);seen.add(name);total+=len(b)
assert seen==set(M["files"])and len(seen)==M["file_count"]and total==M["uncompressed_file_bytes"]
for n,e in M["files"].items():read(O/n,e)
report=dict(schema="heptatorch.saved-messages.evidence-restore.r46.v1",status="PASS_ALL_EVIDENCE_BYTES_RESTORED",files=len(seen),file_bytes=total,recorded_original_nine_fields_retained_in_index=True,restored_inode_identity_claimed=False,native_or_reference_reexecuted=False,all24_qualification=False)
p=O/"RESTORE_REPORT.json";b=enc(report)
with p.open("xb")as f:f.write(b)
print(json.dumps(dict(status=report["status"],report=dict(path=str(p),**pin(b))),sort_keys=True))
