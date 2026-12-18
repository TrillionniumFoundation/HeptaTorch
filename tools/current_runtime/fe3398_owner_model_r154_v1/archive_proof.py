"""Lossless compression and complete raw-byte restoration of the completed FE proof."""
import base64,gzip,hashlib,io,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXPECTED=dict(bytes=100930197,sha256="56a1f9baa3147fcdad58365128a20f86fea51af35493ddf5bf769b309422afbc")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def file_pin(p):
 h,n=hashlib.sha256(),0
 with Path(p).open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 assert p.read_bytes()==b
def restore(directory,output):
 directory,output=Path(directory),Path(output)
 m=json.loads((directory/"transport.json").read_bytes());parts=[]
 for row in m["parts"]:
  p=directory/row["path"];assert not p.is_symlink() and p.resolve().is_relative_to(directory.resolve())
  b=p.read_bytes();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"])
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_sha"];parts.append(b)
 text=b"".join(parts);assert pin(text)==m["base64"] and text.endswith(b"\n")
 zipped=base64.b64decode(text[:-1],validate=True);assert pin(zipped)==m["gzip"]
 h,n=hashlib.sha256(),0
 with gzip.GzipFile(fileobj=io.BytesIO(zipped),mode="rb") as src,output.open("xb") as dst:
  while b:=src.read(1048576):h.update(b);n+=len(b);dst.write(b)
 actual=dict(bytes=n,sha256=h.hexdigest());assert actual==m["raw"]==EXPECTED and file_pin(output)==actual
 return actual
def main():
 source=HERE/"actual-v1/complete-source-proof.json";assert file_pin(source)==EXPECTED
 directory=HERE/"portable-proof-v1";directory.mkdir(exist_ok=False)
 stream,h,n=io.BytesIO(),hashlib.sha256(),0
 with source.open("rb") as original,gzip.GzipFile(fileobj=stream,mode="wb",filename="",mtime=0,compresslevel=9) as compressed:
  while b:=original.read(1048576):h.update(b);n+=len(b);compressed.write(b)
 assert dict(bytes=n,sha256=h.hexdigest())==EXPECTED
 zipped=stream.getvalue();text=base64.b64encode(zipped)+b"\n";parts=[]
 for i,offset in enumerate(range(0,len(text),400000)):
  b=text[offset:offset+400000];name="parts/complete-source-proof-%03d.b64"%i;write(directory/name,b)
  parts.append(dict(path=name,**pin(b),git_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()))
 manifest=dict(schema="heptatorch.FE3398.complete100MB-proof-transport.r154.v1",raw=EXPECTED,gzip=pin(zipped),base64=pin(text),parts=parts,source="../actual-v1/complete-source-proof.json",method="one complete gzip plus exact base64 fragments",report_summary_substituted=False,source_or_native_reexecuted=False)
 write(directory/"transport.json",encode(manifest))
 target=directory/"restored-complete-source-proof.json";restored=restore(directory,target);compared=0
 with source.open("rb") as a,target.open("rb") as b:
  while chunk:=a.read(1048576):assert chunk==b.read(len(chunk));compared+=len(chunk)
  assert b.read(1)==b""
 assert compared==EXPECTED["bytes"] and file_pin(source)==EXPECTED
 report=dict(status="PASS_COMPLETE_FE_PROOF_GZIP_AND_ALL_PARTS_RAW_BYTE_ROUNDTRIP",original=EXPECTED,restored=restored,compared_bytes=compared,gzip=pin(zipped),base64=pin(text),parts=len(parts),full_manifest=file_pin(directory/"transport.json"),complete_gzip_CRC_ISIZE_and_EOF=True,all_part_full_SHA_and_git_objects_checked=True,entire_original_and_restored_raw_bytes_equal=True,original_report_unchanged=True,source_or_native_or_Torch_reexecuted=False)
 write(directory/"complete-roundtrip.json",encode(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
 if len(sys.argv)==4 and sys.argv[1]=="restore":print(json.dumps(restore(sys.argv[2],sys.argv[3]),sort_keys=True))
 else:assert len(sys.argv)==1;main()
