"""Decode the eight fully pinned Git carriers into the original evidence files."""
import argparse,base64,hashlib,json,zlib,time
from pathlib import Path,PurePosixPath
TRANSPORT=(4522,"1aa805c5bb450a26aac6b81a557034b10d22e618e149a554d6f3d5e9b2778390")
AUX={"REPORT.json":(170969,"f4c3e3725623d1720a7f78a494fde1300531b953c12c6a8d4cb2d7fc498e1d85"),
"COMPLETE_PROFILE_INVERSE.json":(113587,"f824b103c9d1fedd88d9b72b18af8cd6274db7cdda6464aa680016dc84f311a3")}
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def check(b,w):
 got=pin(b);assert all(got[k]==w[k] for k in w),(got,w)
def path(root,name):
 p=PurePosixPath(name);assert not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name
 q=root
 for part in p.parts:q/=part;assert not q.is_symlink()
 return q
def main():
 a=argparse.ArgumentParser();a.add_argument("--root",type=Path,required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
 started=time.monotonic();out=x.output.resolve();out.mkdir(parents=True,exist_ok=False)
 raw=path(x.root,"relation-transport/TRANSPORT.json").read_bytes()
 check(raw,dict(zip(("bytes","sha256"),TRANSPORT)));m=json.loads(raw)
 assert m["schema"]=="heptatorch.exact.zlib-transport.v1" and m["decoded_exact_cap"]==3770655 and len(m["parts"])==8
 assert m["strict_EOF_required"] is True and m["single_stream_required"] is True
 parts=[];offset=0;names=set();rows=[]
 for entry in m["parts"]:
  assert entry["name"] not in names and entry["offset"]==offset;names.add(entry["name"])
  carrier=path(x.root,entry["name"]).read_bytes();check(carrier,entry["carrier"]);j=json.loads(carrier)
  assert set(j)=={"schema","offset","part_bytes","part_sha256","base64"} and j["schema"]=="heptatorch.exact.binary-part.v1"
  assert j["offset"]==offset and type(j["part_bytes"]) is int and 0<j["part_bytes"]<=65536
  b=base64.b64decode(j["base64"],validate=True);assert base64.b64encode(b).decode()==j["base64"]
  check(b,entry["raw"]);assert len(b)==j["part_bytes"] and hashlib.sha256(b).hexdigest()==j["part_sha256"]
  parts.append(b);rows.append({"name":entry["name"],"offset":offset,"carrier":pin(carrier),"raw":pin(b)});offset+=len(b)
 z=b"".join(parts);check(z,m["compressed"]);assert len(z)==497216
 d=zlib.decompressobj();decoded=d.decompress(z,3770656)
 assert d.eof and not d.unconsumed_tail and not d.unused_data;check(decoded,m["decoded"])
 assert len(decoded)==3770655
 (out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(z)
 outputs={"COMPLETE_SOURCE_RELATION.json.zlib":pin(z)}
 for name,expected in AUX.items():
  b=path(x.root,"actual-v1/"+name).read_bytes();check(b,dict(zip(("bytes","sha256"),expected)))
  (out/name).write_bytes(b);outputs[name]=pin(b)
 for name,p in outputs.items():check((out/name).read_bytes(),p)
 r={"schema":"heptatorch.total-fold.complete-transport-actual-readback.v1","status":"PASS",
    "parts":rows,"compressed":pin(z),"decoded":pin(decoded),"zlib_whole_EOF":True,
    "all_original_evidence_outputs":outputs,"elapsed_seconds":time.monotonic()-started,
    "native_executed":False,"source_models_started":False,"full_SOURCE_admission":False}
 rb=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();(out/"TRANSPORT_READBACK.json").write_bytes(rb)
 print(json.dumps({"status":"PASS","report":pin(rb)}))
if __name__=="__main__":main()
