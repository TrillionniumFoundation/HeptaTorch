#!/usr/bin/env python3
"""Restore the complete fixed layout12 execution records; execute no recorded code."""
import argparse,base64,hashlib,io,json,pathlib,resource,signal,zipfile
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--archive",type=pathlib.Path,required=True);ap.add_argument("--index-sha256",required=True);ap.add_argument("--output",type=pathlib.Path,required=True);a=ap.parse_args()
iraw=(a.archive/"INDEX.json").read_bytes();need(hashlib.sha256(iraw).hexdigest()==a.index_sha256,"exact index");index=json.loads(iraw)
chunks=[];offset=0
for part in index["parts"]:
 raw=(a.archive/part["name"]).read_bytes();need(pin(raw)==part["content"],"whole transport part");need(raw.endswith(b"\n")and b"\n"not in raw[:-1],"canonical base64 line");decoded=base64.b64decode(raw[:-1],validate=True)
 need(pin(decoded)==part["decoded"]and part["offset"]==offset,"whole decoded part and exact offset");chunks.append(decoded);offset+=len(decoded)
archive=b"".join(chunks);need(pin(archive)==index["archive"],"whole original archive")
expected={x["name"]:x["content"]for x in index["files"]};expected["CAPTURE_MANIFEST.json"]=index["manifest"];need(len(expected)==index["members"],"exact member population")
a.output.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(io.BytesIO(archive))as z:
 need(set(z.namelist())==set(expected)and len(z.infolist())==len(expected),"all original member names")
 for info in z.infolist():
  rel=pathlib.PurePosixPath(info.filename);need(not rel.is_absolute()and all(x not in("","..",".")for x in rel.parts)and ((info.external_attr>>16)&0o170000)==0o100000,"ordinary relative file")
  raw=z.read(info);need(pin(raw)==expected[info.filename],"whole member CRC and three hashes");target=a.output.joinpath(*rel.parts);target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb")as f:need(f.write(raw)==len(raw),"complete create-only member")
  need(target.read_bytes()==raw,"complete closed-file readback")
print(json.dumps(dict(status="PASS_COMPLETE_LAYOUT12_ORIGINAL_RESTORATION",original_status=index["original_status"],original_files=index["originals"],members=index["members"],decoded_bytes=index["decoded_bytes"],physical_identity_inherited=False,native_or_reference_executed=False),sort_keys=True))
