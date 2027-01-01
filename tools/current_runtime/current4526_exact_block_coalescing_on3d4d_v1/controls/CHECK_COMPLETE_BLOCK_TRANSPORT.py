"""Independent exact twelve-part inverse of both complete block relations."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
INDEX=(8186,"2ed07110d1ec9c38a7ed2b475553e56f9938095363d8ccacfdacf9b6f780c427")
EXPECTED={"census":(343689,2245480),"source":(356155,2403208)}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def main():
 p=argparse.ArgumentParser();p.add_argument("--transport",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);raw=(a.transport/"TRANSPORT.json").read_bytes()
 assert(len(raw),hashlib.sha256(raw).hexdigest())==INDEX
 index=json.loads(raw);assert [o["role"]for o in index["objects"]]==["census","source"]
 expected_names={"TRANSPORT.json"};observed=[]
 for obj in index["objects"]:
  role=obj["role"];total,cap=EXPECTED[role];assert len(obj["parts"])==6 and obj["exact_decoded_cap"]==cap
  chunks=[];offset=0
  for i,row in enumerate(obj["parts"]):
   expected_name=role+"/part-%03d.json"%i;expected_names.add(expected_name)
   assert row["name"]==expected_name and type(row["offset"])is int and row["offset"]==offset
   path=a.transport/row["name"];assert not any(q.is_symlink()for q in(path,*path.parents))
   raw=path.read_bytes();assert pin(raw)==row["carrier"]
   carrier=json.loads(raw);assert carrier["schema"]=="heptatorch.exact.binary-part.v1"and type(carrier["offset"])is int and carrier["offset"]==offset
   part=base64.b64decode(carrier["base64"],validate=True);assert base64.b64encode(part).decode()==carrier["base64"]
   assert pin(part)==row["raw"]and type(carrier["part_bytes"])is int and carrier["part_bytes"]==len(part)and carrier["part_sha256"]==pin(part)["sha256"]
   assert len(part)==min(65536,total-offset);chunks.append(part);offset+=len(part)
  packed=b"".join(chunks);assert len(packed)==total and pin(packed)==obj["compressed"]
  d=zlib.decompressobj();decoded=d.decompress(packed,cap+1)
  assert d.eof and not d.unconsumed_tail and not d.unused_data and len(decoded)==cap and pin(decoded)==obj["decoded"]
  out=a.output/(role+".json.zlib");out.write_bytes(packed);assert out.read_bytes()==packed
  observed.append({"role":role,"compressed":pin(packed),"decoded":pin(decoded),"whole_zlib_EOF":True})
 assert {str(p.relative_to(a.transport))for p in a.transport.rglob("*")if p.is_file()}==expected_names
 report={"status":"PASS_COMPLETE12_PARTS_AND_BOTH_WHOLE_ZLIB_INVERSES","objects":observed,
  "native_executed":False,"models_executed":False}
 (a.output/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report))
if __name__=="__main__":main()
