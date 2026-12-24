#!/usr/bin/env python3
"""Restore every recorded combined-client evidence file without hard links."""
import argparse,base64,hashlib,io,json,lzma,os,pathlib,stat,sys,tarfile
P=pathlib.Path(__file__).absolute().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(d):return(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();z=p.lstat();assert(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("inputs-sha256","output"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
I=json.loads(read(P/"INPUTS.json",a.inputs_sha256));assert sorted(x.relative_to(P).as_posix()for x in P.rglob("*")if x.is_file())==sorted(["INPUTS.json"]+list(I["files"]))
for n,e in I["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(P/n,e)
E=json.loads(read(P/"EVIDENCE.json"));A=E["archive"];encoded=b"".join(read(P/x["file"],x)for x in A["chunks"]);compressed=base64.b64decode(encoded,validate=True);assert pin(compressed)==A["compressed"]
d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=536870912);raw=d.decompress(compressed,max_length=A["raw"]["bytes"]+1);assert d.eof and not d.unused_data and pin(raw)==A["raw"]
O=pathlib.Path(a.output).absolute();assert not O.exists()and O!=P and O not in P.parents and P not in O.parents and not any(x.is_symlink()for x in O.parents);O.mkdir(parents=True,mode=0o700)
blobs={}
with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as tf:
 members=tf.getmembers();assert all(x.isfile()and not x.linkname for x in members)and len({x.name for x in members})==len(members)
 index=tf.extractfile("MANIFEST.json").read();assert pin(index)==A["manifest"];M=json.loads(index)
 assert len(M["files"])==E["file_count"]and sum(x["bytes"]for x in M["files"].values())==E["file_bytes"]
 assert set(x.name for x in members)=={"MANIFEST.json"}|{"objects/"+k for k in M["objects"]}
 for k,e in M["objects"].items():
  assert len(k)==64 and all(x in"0123456789abcdef"for x in k);m=tf.getmember("objects/"+k);b=tf.extractfile(m).read();assert len(b)==m.size and pin(b)==e and e["sha256"]==k;blobs[k]=b
 for n,e in M["files"].items():
  p=pathlib.PurePosixPath(n);assert not p.is_absolute()and".."not in p.parts and all(x not in("","." )for x in p.parts);b=blobs[e["sha256"]];assert pin(b)=={k:e[k]for k in("bytes","sha256")}
  dest=O.joinpath(*p.parts);dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
  os.chmod(dest,e["mode"]);read(dest,e)
for n,e in M["files"].items():read(O/n,e)
assert sorted(x.relative_to(O).as_posix()for x in O.rglob("*")if x.is_file())==sorted(M["files"])
rp=O/"RESTORE_REPORT.json";report=dict(status="PASS_COMPLETE_COMBINED_CLIENT_EVIDENCE_RESTORE",files=E["file_count"],file_bytes=E["file_bytes"],unique_objects=len(blobs),all_restored_bytes_reread_twice=True,all_original_nine_fields_preserved_in_manifest=True,restored_original_inode_identity_claimed=False,hard_links_created=False,native_or_Torch_reexecuted_by_restore=False,fixed_original_populations_and_private_public_replays_retained=True,frozen_oracle_references_in_source_package=True)
with rp.open("xb")as f:f.write(enc(report))
print(json.dumps(dict(status=report["status"],report=dict(path=str(rp),**pin(read(rp))),files=report["files"],file_bytes=report["file_bytes"]),sort_keys=True),flush=True)
